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
LOGO_FILE = Path(__file__).resolve().parent / "assets" / "jahis-logo-mark.png"
DAYS = ["Senin", "Selasa", "Rabu", "Kamis", "Jumat", "Sabtu", "Minggu"]
BROWN = "#5B3C2D"
CREMA = "#C28047"
CREAM = "#FAF6F0"
ESPRESSO = "#2C1A12"
CARD = "#FFFCF7"
GRID = "#E7D6BE"
MUTED = "#876351"
COLORS = [
    "#2C1A12",
    "#3D261C",
    "#5B3C2D",
    "#876351",
    "#A46835",
    "#C28047",
    "#F5B027",
    "#E7D6BE",
]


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
    has_pie = any(trace.type == "pie" for trace in fig.data)
    has_horizontal_bars = any(
        trace.type == "bar" and trace.orientation == "h" for trace in fig.data
    )
    fig.update_layout(
        title={
            "text": title,
            "font": {"size": 16, "color": ESPRESSO},
            "x": 0.02,
            "xanchor": "left",
        },
        height=height,
        margin={"l": left, "r": 132 if has_pie else 24, "t": 58, "b": 46},
        paper_bgcolor=CARD,
        plot_bgcolor=CARD,
        font={"family": "Plus Jakarta Sans, sans-serif", "color": ESPRESSO},
        xaxis_title=None,
        yaxis_title=None,
        separators=",.",
        hoverlabel={
            "bgcolor": ESPRESSO,
            "bordercolor": ESPRESSO,
            "font": {"family": "Plus Jakarta Sans, sans-serif", "color": CREAM},
        },
        legend={
            "orientation": "v",
            "x": 1.03,
            "xanchor": "left",
            "y": 0.5,
            "yanchor": "middle",
            "font": {"size": 11, "color": MUTED},
            "title_text": "",
        }
        if has_pie
        else {"font": {"size": 11, "color": MUTED}},
    )
    fig.update_xaxes(
        showgrid=has_horizontal_bars,
        gridcolor=GRID,
        gridwidth=1,
        zeroline=False,
        showline=False,
        ticks="outside",
        tickcolor=GRID,
        tickfont={"size": 11, "color": MUTED},
        automargin=True,
    )
    fig.update_yaxes(
        showgrid=not has_horizontal_bars,
        gridcolor=GRID,
        gridwidth=1,
        zeroline=False,
        showline=False,
        ticks="outside",
        tickcolor=GRID,
        tickfont={"size": 11, "color": MUTED},
        automargin=True,
    )
    fig.update_traces(marker_line_color=CARD, marker_line_width=1)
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
            @import url('https://fonts.googleapis.com/css2?family=Fraunces:wght@600;700&family=Plus+Jakarta+Sans:wght@400;500;600;700&display=swap');
            html, body, [class*="st-"] {
                font-family: 'Plus Jakarta Sans', sans-serif;
            }
            [data-testid="stAppViewContainer"] {
                background: #FAF6F0;
                color: #2C1A12;
                --text-color: #2C1A12;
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
                background: linear-gradient(125deg, #20120B 0%, #2C1A12 68%, #5B3C2D 100%);
                color: #FAF6EF;
                border: 1px solid rgba(245, 176, 39, 0.2);
                border-radius: 20px;
                padding: 28px 32px;
                box-shadow: 0 16px 36px rgba(32, 18, 11, 0.12);
            }
            .hero h1 {
                font-family: Fraunces, Georgia, serif;
                color: #FAF6EF;
                font-size: 2.2rem;
                margin: 0;
                padding: 0;
            }
            .hero p {
                margin: 6px 0 0;
                color: #F3E8D8;
            }
            [data-testid="stPlotlyChart"] {
                overflow: hidden;
                border: 1px solid #E7D6BE;
                border-radius: 16px;
                background: #FFFCF7;
                box-shadow: 0 8px 22px rgba(32, 18, 11, 0.045);
            }
            .kpi {
                background: #FFFCF7;
                border: 1px solid #E7D6BE;
                border-top: 3px solid #F5B027;
                border-radius: 14px;
                padding: 16px 20px;
                min-width: 0;
                box-shadow: 0 6px 18px rgba(32, 18, 11, 0.04);
            }
            .kpi span {
                display: block;
                color: #876351;
                font-size: clamp(0.75rem, 1.2vw, 0.95rem);
                line-height: 1.25;
                overflow-wrap: anywhere;
            }
            .kpi b {
                display: block;
                font: 700 clamp(1rem, 2vw, 1.8rem) Fraunces, Georgia, serif;
                color: #2C1A12;
                line-height: 1.15;
                overflow-wrap: anywhere;
            }
            [data-testid="stDateInput"] input,
            [data-testid="stMultiSelect"] [data-baseweb="select"] > div {
                background: #FFFCF7;
                border-color: #E7D6BE;
                border-radius: 10px;
            }
            [data-testid="stDateInput"] input,
            [data-testid="stMultiSelect"] input,
            [data-testid="stMultiSelect"] [role="combobox"] {
                color: #2C1A12 !important;
                -webkit-text-fill-color: #2C1A12;
            }
            [data-testid="stDateInput"] input:focus,
            [data-testid="stMultiSelect"] [data-baseweb="select"]:focus-within > div {
                border-color: #C28047;
                box-shadow: 0 0 0 1px #C28047;
            }
            [data-testid="stWidgetLabel"],
            [data-testid="stWidgetLabel"] p,
            [data-testid="stCaptionContainer"],
            [data-testid="stCaptionContainer"] p,
            [data-testid="stAlert"] p,
            [data-testid="stMarkdownContainer"] li {
                color: #2C1A12;
            }
            [data-testid="stMultiSelect"] [data-baseweb="tag"] {
                background: #F3E8D8;
                color: #3D261C;
            }
            [data-baseweb="popover"] [role="option"] {
                background: #FFFCF7;
                color: #2C1A12;
            }
            h2, h3 {
                color: #2C1A12;
                font-family: Fraunces, Georgia, serif;
            }
            @media (max-width: 700px) {
                .block-container {
                    padding: 1rem 1rem 2rem;
                }
                .hero {
                    border-radius: 16px;
                    padding: 22px 20px;
                }
                .hero h1 {
                    font-size: 1.8rem;
                }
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
        page_icon=str(LOGO_FILE),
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
        line={"color": BROWN, "width": 3},
        fillcolor="rgba(91, 60, 45, 0.12)",
        marker={"color": CREMA, "size": 6, "line": {"color": CARD, "width": 2}},
        hovertemplate="%{x|%d-%m-%Y}<br><b>Rp%{y:,.0f}</b><extra></extra>",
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
            ).update_traces(
                hovertemplate="%{x}<br><b>%{y} pesanan</b><extra></extra>"
            ),
            "Jumlah pesanan per jam",
        )
    with right:
        show_chart(
            px.bar(
                x=[DAYS[index] for index in average_by_weekday.index],
                y=average_by_weekday.values,
                color_discrete_sequence=[CREMA],
            ).update_traces(
                hovertemplate="%{x}<br><b>Rp%{y:,.0f}</b><extra></extra>"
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
            ).update_traces(
                hovertemplate="%{y}<br><b>%{x} unit</b><extra></extra>"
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
                hole=0.64,
                color_discrete_sequence=COLORS,
            ).update_traces(
                hovertemplate="%{label}<br><b>Rp%{value:,.0f}</b> (%{percent})<extra></extra>"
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
        ).update_traces(
            hovertemplate="%{y}<br><b>%{x} pesanan</b><extra></extra>"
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
