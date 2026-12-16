import json
from pathlib import Path
import pandas as pd
import plotly.express as px
import streamlit as st

DATA = Path(__file__).resolve().parent.parent / "data" / "LAPORAN TRANSAKSI Jahis Coffee - Data Dummy.csv"
HARI = ["Senin", "Selasa", "Rabu", "Kamis", "Jumat", "Sabtu", "Minggu"]
BROWN, CREMA, COLORS = "#6F4330", "#B98552", ["#4A2C1D", "#8A5A3B", "#B98552", "#D3B089", "#7C7259", "#E5D3B8"]

@st.cache_data
def load():
    d = pd.read_csv(DATA)
    d = d[(d.payment_status == "settlement") & (d.order_status == "completed")].copy()
    d["waktu"] = pd.to_datetime(d.order_created_at).dt.tz_localize(None)  # sudah WIB
    d["tanggal"] = d.waktu.dt.normalize()
    d["penerbit"] = d.raw_notification.map(lambda s: json.loads(s).get("acquirer", "Tidak diketahui"))
    return d

def rp(x):
    return "Rp" + f"{x:,.0f}".replace(",", ".")

def kpis(d):
    revenue, orders = int(d.subtotal.sum()), d.order_code.nunique()
    return revenue, orders, revenue / orders if orders else 0, int(d.quantity.sum())

def show(fig, title, height=330, left=64):
    fig.update_layout(title=dict(text=title, font=dict(size=16)), height=height,
        margin=dict(l=left, r=20, t=48, b=44), paper_bgcolor="#FFFFFF", plot_bgcolor="#FFFFFF",
        font=dict(family="Figtree, sans-serif", color="#32201A"), xaxis_title=None, yaxis_title=None,
        separators=",.")
    st.plotly_chart(fig, width="stretch", theme=None, config={"displayModeBar": False})

st.set_page_config(page_title="Jahis Coffee Sales Dashboard", page_icon="☕", layout="wide")
st.markdown("""<style>
@import url('https://fonts.googleapis.com/css2?family=Bricolage+Grotesque:wght@600;700&family=Figtree:wght@400;600&display=swap');
html,body,[class*="st-"]{font-family:Figtree,sans-serif}
[data-testid="stIconMaterial"]{font-family:"Material Symbols Rounded"!important}
[data-testid="stSidebar"],[data-testid="stSidebarCollapsedControl"],[data-testid="stHeader"]{display:none}
.block-container{max-width:1360px;padding:1.5rem 2rem 3rem}
.hero{background:#3B2218;color:#FAF6EF;border-radius:18px;padding:26px 32px}
.hero h1{font-family:'Bricolage Grotesque',sans-serif;color:#FAF6EF;font-size:2.2rem;margin:0;padding:0}
.hero p{margin:6px 0 0;color:#E9DCC7}
.kpi{background:#FFF;border:1px solid #E9DCC7;border-radius:12px;padding:16px 20px}
.kpi span{color:#7A6256}.kpi b{display:block;font:700 1.8rem 'Bricolage Grotesque',sans-serif;color:#4A2C1D}
</style>""", unsafe_allow_html=True)

df = load()
awal, akhir = df.tanggal.min().date(), df.tanggal.max().date()
st.markdown(f"""<div class="hero"><h1>Jahis Coffee Sales Dashboard</h1>
<p>Penjualan selesai dan terbayar, dari dataset berlabel “Data Dummy”.</p>
<p>Periode data: {awal:%d-%m-%Y} sampai {akhir:%d-%m-%Y} (WIB)</p></div>""", unsafe_allow_html=True)

a, b = st.columns([1, 2])
rentang = a.date_input("Rentang tanggal", (awal, akhir), min_value=awal, max_value=akhir, format="DD/MM/YYYY", key="tgl")
semua = sorted(df.category_name.unique())
kategori = b.multiselect("Kategori produk", semua, default=semua, key="kat")
if len(rentang) != 2:
    st.info("Pilih tanggal akhir untuk melengkapi rentang."); st.stop()
mulai, selesai = map(pd.Timestamp, rentang)
f = df[df.tanggal.between(mulai, selesai) & df.category_name.isin(kategori)]
if f.empty:
    st.warning("Tidak ada transaksi. Perluas rentang tanggal atau pilih kategori."); st.stop()

revenue, orders, aov, items = kpis(f)
for col, label, val in zip(st.columns(4), ["Total Revenue", "Total Orders", "Average Order Value", "Total Items Sold"],
                           [rp(revenue), f"{orders:,}".replace(",", "."), rp(aov), f"{items:,}".replace(",", ".")]):
    col.markdown(f'<div class="kpi"><span>{label}</span><b>{val}</b></div>', unsafe_allow_html=True)
if len(kategori) < len(semua):
    st.caption("Dengan filter kategori, revenue dan AOV hanya menghitung item dari kategori terpilih.")

hari_penuh = pd.date_range(mulai, selesai)
harian = f.groupby("tanggal").subtotal.sum().reindex(hari_penuh, fill_value=0)
fig = px.area(x=harian.index, y=harian.values, color_discrete_sequence=[BROWN], markers=True)
fig.update_traces(hovertemplate="%{x|%d-%m-%Y}<br>Rp%{y:,.0f}<extra></extra>")
show(fig, "Tren revenue harian")

jam = f.groupby(f.waktu.dt.hour).order_code.nunique()
jam = jam.reindex(range(jam.index.min(), jam.index.max() + 1), fill_value=0)
rev_hari = f.groupby(f.waktu.dt.dayofweek).subtotal.sum().reindex(range(7), fill_value=0)
jumlah_hari = pd.Series(hari_penuh.dayofweek).value_counts().reindex(range(7), fill_value=0)
rata = (rev_hari / jumlah_hari.where(jumlah_hari > 0)).dropna()

a, b = st.columns(2)
with a:
    show(px.bar(x=[f"{h:02d}.00" for h in jam.index], y=jam.values, color_discrete_sequence=[BROWN]), "Jumlah pesanan per jam")
with b:
    show(px.bar(x=[HARI[i] for i in rata.index], y=rata.values, color_discrete_sequence=[CREMA]), "Rata-rata revenue per hari kalender")

produk = f.groupby("product_name").quantity.sum().sort_values(ascending=False)
kat = f.groupby("category_name").subtotal.sum().sort_values(ascending=False)
a, b = st.columns(2)
with a:
    top = produk.head(10)[::-1]
    show(px.bar(x=top.values, y=top.index, orientation="h", color_discrete_sequence=[BROWN]), "10 produk terlaris (unit)", 390, 150)
with b:
    show(px.pie(names=kat.index, values=kat.values, hole=.6, color_discrete_sequence=COLORS), "Revenue per kategori", 390)

per_order = f.drop_duplicates("order_code")
bank = per_order.penerbit.value_counts().head(8)[::-1]
metode = ", ".join(per_order.payment_method.str.upper().unique())
show(px.bar(x=bank.values, y=bank.index, orientation="h", color_discrete_sequence=[CREMA]),
     f"Pembayaran: {metode} 100%. Pesanan menurut bank/e-wallet (8 teratas)", left=190)

st.subheader("Business insight")
j = jam.idxmax()
terlaris = ", ".join(produk[produk == produk.max()].index)
st.markdown(f"""
- **Jam tersibuk:** {j:02d}.00–{j:02d}.59 dengan {jam.max()} pesanan ({jam.max()/orders:.1%} dari total).
- **Produk terlaris:** {terlaris}, {produk.max()} unit ({produk.max()/items:.1%} unit terjual).
- **Kategori unggulan:** {kat.index[0]}, {rp(kat.iloc[0])} ({kat.iloc[0]/revenue:.1%} revenue).
- **Hari terkuat:** {HARI[rata.idxmax()]} (rata-rata {rp(rata.max())}); **terlemah:** {HARI[rata.idxmin()]} ({rp(rata.min())}).
- **Hari tanpa penjualan:** {int((harian == 0).sum())} dari {len(harian)} hari pada pilihan ini.
""")
st.caption("Data berlabel dummy: validasi dengan data POS asli sebelum mengambil keputusan. Profit tidak dihitung karena HPP tidak tersedia.")
