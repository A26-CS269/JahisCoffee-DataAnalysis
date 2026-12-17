import json
from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st


DATA_FILE = (
    Path(__file__).resolve().parent.parent
    / "data"
    / "LAPORAN TRANSAKSI Jahis Coffee - Data Dummy.csv"
)
DAYS = ["Senin", "Selasa", "Rabu", "Kamis", "Jumat", "Sabtu", "Minggu"]
BROWN = "#6F4330"
CREMA = "#B98552"
COLORS = ["#4A2C1D", "#8A5A3B", "#B98552", "#D3B089", "#7C7259", "#E5D3B8"]


@st.cache_data
def load_data() -> pd.DataFrame:
    data = pd.read_csv(DATA_FILE)
    data = data[
        (data["payment_status"] == "settlement")
        & (data["order_status"] == "completed")
    ].copy()
    data["waktu"] = pd.to_datetime(data["order_created_at"]).dt.tz_localize(None)
    data["tanggal"] = data["waktu"].dt.normalize()
    data["penerbit"] = data["raw_notification"].map(
        lambda value: json.loads(value).get("acquirer", "Tidak diketahui")
    )
    return data


def format_rupiah(value: float) -> str:
    return "Rp" + f"{value:,.0f}".replace(",", ".")


def calculate_kpis(data: pd.DataFrame) -> tuple[int, int, float, int]:
    revenue = int(data["subtotal"].sum())
    orders = data["order_code"].nunique()
    average_order_value = revenue / orders if orders else 0
    items = int(data["quantity"].sum())
    return revenue, orders, average_order_value, items


def show_chart(fig, title: str, height: int = 330, left: int = 64) -> None:
    fig.update_layout(
        title={"text": title, "font": {"size": 16}},
        height=height,
        margin={"l": left, "r": 20, "t": 48, "b": 44},
        paper_bgcolor="#FFFFFF",
        plot_bgcolor="#FFFFFF",
        font={"family": "Figtree, sans-serif", "color": "#32201A"},
        xaxis_title=None,
        yaxis_title=None,
        separators=",.",
    )
    st.plotly_chart(
        fig,
        width="stretch",
        theme=None,
        config={"displayModeBar": False},
    )


def render_css() -> None:
    st.markdown(
        """
            <style>
            @import url('https://fonts.googleapis.com/css2?family=Bricolage+Grotesque:wght@600;700&family=Figtree:wght@400;600&display=swap');
            html, body, [class*="st-"] {
                font-family: Figtree, sans-serif;
            }
            [data-testid="stIconMaterial"] {
                font-family: "Material Symbols Rounded" !important;
            }
            [data-testid="stSidebar"],
            [data-testid="stSidebarCollapsedControl"],
            [data-testid="stHeader"] {
                display: none;
            }
            .block-container {
                max-width: 1360px;
                padding: 1.5rem 2rem 3rem;
            }
            .hero {
                background: #3B2218;
                color: #FAF6EF;
                border-radius: 18px;
                padding: 26px 32px;
            }
            .hero h1 {
                font-family: "Bricolage Grotesque", sans-serif;
                color: #FAF6EF;
                font-size: 2.2rem;
                margin: 0;
                padding: 0;
            }
            .hero p {
                margin: 6px 0 0;
                color: #E9DCC7;
            }
            .kpi {
                background: #FFFFFF;
                border: 1px solid #E9DCC7;
                border-radius: 12px;
                padding: 16px 20px;
                min-width: 0;
            }
            .kpi span {
                display: block;
                color: #7A6256;
                font-size: clamp(0.75rem, 1.2vw, 0.95rem);
                line-height: 1.25;
                overflow-wrap: anywhere;
            }
            .kpi b {
                display: block;
                font: 700 clamp(1rem, 2vw, 1.8rem) "Bricolage Grotesque", sans-serif;
                color: #4A2C1D;
                line-height: 1.15;
                overflow-wrap: anywhere;
            }
            @media (max-width: 700px) {
                .kpi {
                    padding: 12px;
                }
                .kpi span {
                    font-size: clamp(0.7rem, 3vw, 0.85rem);
                }
                .kpi b {
                    font-size: clamp(0.9rem, 5vw, 1.35rem);
                }
            }
            </style>
        """,
        unsafe_allow_html=True,
    )


def main() -> None:
    st.set_page_config(
        page_title="Jahis Coffee Sales Dashboard",
        page_icon="☕",
        layout="wide",
    )
    render_css()

    data = load_data()
    start_date, end_date = data["tanggal"].min().date(), data["tanggal"].max().date()
    st.markdown(
        f"""
            <div class="hero">
                <h1>Jahis Coffee Sales Dashboard</h1>
                <p>Penjualan selesai dan terbayar, dari dataset berlabel “Data Dummy”.</p>
                <p>Periode data: {start_date:%d-%m-%Y} sampai {end_date:%d-%m-%Y} (WIB)</p>
            </div>
        """,
        unsafe_allow_html=True,
    )

    st.space(size="xxsmall")
    left, right = st.columns([1, 2])
    date_range = left.date_input(
        "Rentang tanggal",
        (start_date, end_date),
        min_value=start_date,
        max_value=end_date,
        format="DD/MM/YYYY",
        key="tgl",
    )
    categories = sorted(data["category_name"].unique())
    selected_categories = right.multiselect(
        "Kategori produk",
        categories,
        default=categories,
        key="kat",
    )

    if len(date_range) != 2:
        st.info("Pilih tanggal akhir untuk melengkapi rentang.")
        st.stop()

    start, end = map(pd.Timestamp, date_range)
    filtered = data[
        data["tanggal"].between(start, end)
        & data["category_name"].isin(selected_categories)
    ]
    if filtered.empty:
        st.warning(
            "Tidak ada transaksi. Perluas rentang tanggal atau pilih kategori."
        )
        st.stop()

    revenue, orders, average_order_value, items = calculate_kpis(filtered)
    kpi_values = [
        ("Total Revenue", format_rupiah(revenue)),
        ("Total Orders", f"{orders:,}".replace(",", ".")),
        ("Average Order Value", format_rupiah(average_order_value)),
        ("Total Items Sold", f"{items:,}".replace(",", ".")),
    ]
    for column, (label, value) in zip(st.columns(4), kpi_values):
        column.markdown(
            f'<div class="kpi"><span>{label}</span><b>{value}</b></div>',
            unsafe_allow_html=True,
        )
    st.space(size="xxsmall")

    if len(selected_categories) < len(categories):
        st.caption(
            "Dengan filter kategori, revenue dan AOV hanya menghitung item "
            "dari kategori terpilih."
        )

    full_date_range = pd.date_range(start, end)
    daily = (
        filtered.groupby("tanggal")["subtotal"]
        .sum()
        .reindex(full_date_range, fill_value=0)
    )
    daily_fig = px.area(
        x=daily.index,
        y=daily.values,
        color_discrete_sequence=[BROWN],
        markers=True,
    )
    daily_fig.update_traces(
        hovertemplate="%{x|%d-%m-%Y}<br>Rp%{y:,.0f}<extra></extra>"
    )
    show_chart(daily_fig, "Tren revenue harian")

    hourly = filtered.groupby(filtered["waktu"].dt.hour)["order_code"].nunique()
    hourly = hourly.reindex(
        range(hourly.index.min(), hourly.index.max() + 1),
        fill_value=0,
    )
    revenue_by_weekday = (
        filtered.groupby(filtered["waktu"].dt.dayofweek)["subtotal"]
        .sum()
        .reindex(range(7), fill_value=0)
    )
    calendar_days = (
        pd.Series(full_date_range.dayofweek)
        .value_counts()
        .reindex(range(7), fill_value=0)
    )
    average_by_weekday = (
        revenue_by_weekday
        / calendar_days.where(calendar_days > 0)
    ).dropna()

    left, right = st.columns(2)
    with left:
        show_chart(
            px.bar(
                x=[f"{hour:02d}.00" for hour in hourly.index],
                y=hourly.values,
                color_discrete_sequence=[BROWN],
            ),
            "Jumlah pesanan per jam",
        )
    with right:
        show_chart(
            px.bar(
                x=[DAYS[index] for index in average_by_weekday.index],
                y=average_by_weekday.values,
                color_discrete_sequence=[CREMA],
            ),
            "Rata-rata revenue per hari kalender",
        )

    products = (
        filtered.groupby("product_name")["quantity"]
        .sum()
        .sort_values(ascending=False)
    )
    categories_revenue = (
        filtered.groupby("category_name")["subtotal"]
        .sum()
        .sort_values(ascending=False)
    )

    left, right = st.columns(2)
    with left:
        top_products = products.head(10)[::-1]
        show_chart(
            px.bar(
                x=top_products.values,
                y=top_products.index,
                orientation="h",
                color_discrete_sequence=[BROWN],
            ),
            "10 produk terlaris (unit)",
            390,
            150,
        )
    with right:
        show_chart(
            px.pie(
                names=categories_revenue.index,
                values=categories_revenue.values,
                hole=0.6,
                color_discrete_sequence=COLORS,
            ),
            "Revenue per kategori",
            390,
        )

    per_order = filtered.drop_duplicates("order_code")
    banks = per_order["penerbit"].value_counts().head(8)[::-1]
    payment_methods = ", ".join(
        per_order["payment_method"].str.upper().unique()
    )
    show_chart(
        px.bar(
            x=banks.values,
            y=banks.index,
            orientation="h",
            color_discrete_sequence=[CREMA],
        ),
        (
            f"Pembayaran: {payment_methods} 100%. "
            "Pesanan menurut bank/e-wallet (8 teratas)"
        ),
        left=190,
    )

    st.subheader("Business insight")
    busiest_hour = hourly.idxmax()
    top_product_names = ", ".join(
        products[products == products.max()].index
    )
    st.markdown(
        f"""
            - **Jam tersibuk:** {busiest_hour:02d}.00–{busiest_hour:02d}.59 dengan {hourly.max()} pesanan ({hourly.max() / orders:.1%} dari total).
            - **Produk terlaris:** {top_product_names}, {products.max()} unit ({products.max() / items:.1%} unit terjual).
            - **Kategori unggulan:** {categories_revenue.index[0]}, {format_rupiah(categories_revenue.iloc[0])} ({categories_revenue.iloc[0] / revenue:.1%} revenue).
            - **Hari terkuat:** {DAYS[average_by_weekday.idxmax()]} (rata-rata {format_rupiah(average_by_weekday.max())}); **terlemah:** {DAYS[average_by_weekday.idxmin()]} ({format_rupiah(average_by_weekday.min())}).
            - **Hari tanpa penjualan:** {int((daily == 0).sum())} dari {len(daily)} hari pada pilihan ini.
        """
    )
    st.caption(
        "Data berlabel dummy: validasi dengan data POS asli sebelum mengambil "
        "keputusan. Profit tidak dihitung karena HPP tidak tersedia."
    )


if __name__ == "__main__":
    main()
