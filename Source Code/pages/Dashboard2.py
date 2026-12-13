import pandas as pd
import plotly.express as px
import streamlit as st
from sqlalchemy.exc import SQLAlchemyError
from ExClassic import read_query, test_connection

st.set_page_config(page_title="Classicmodels", page_icon="🚗", layout="wide")
st.title("🚗 Classicmodels")

ORDER_SQL = """
SELECT
    o.orderNumber,
    o.orderDate,
    o.requiredDate,
    o.shippedDate,
    o.status,
    o.customerNumber,
    c.customerName,
    c.country AS CustomerCountry,
    c.city AS CustomerCity,
    c.creditLimit,
    e.employeeNumber AS SalesRepId,
    CONCAT(e.firstName, ' ', e.lastName) AS SalesRepName,
    ofc.officeCode,
    ofc.city AS OfficeCity,
    ofc.country AS OfficeCountry,
    od.orderLineNumber,
    od.productCode,
    od.quantityOrdered,
    od.priceEach,
    p.productName,
    p.productLine,
    p.productScale,
    p.productVendor,
    p.buyPrice,
    p.MSRP,
    pl.textDescription AS ProductLineDescription
FROM orders o
JOIN customers c ON o.customerNumber = c.customerNumber
JOIN orderdetails od ON o.orderNumber = od.orderNumber
JOIN products p ON od.productCode = p.productCode
LEFT JOIN productlines pl ON p.productLine = pl.productLine
LEFT JOIN employees e ON c.salesRepEmployeeNumber = e.employeeNumber
LEFT JOIN offices ofc ON e.officeCode = ofc.officeCode
"""
def render_Classicmodels() -> None:
    st.markdown("### Dashboard: Database 2 (Classicmodels)")
    st.caption("Ringkasan analisis penjualan produk, performa lini produk, dan transaksi pelanggan pada database Classicmodels.")
    st.divider()
    try:
        if not test_connection():
            st.error("Koneksi database gagal diuji.")
            st.stop()
        classic = read_query(ORDER_SQL)
        classic["LineTotal"] = classic["quantityOrdered"] * classic["priceEach"]
        classic["Bulan"] = pd.to_datetime(classic["orderDate"]).dt.to_period("M").astype(str)
    except (SQLAlchemyError, KeyError, OSError) as exc:
        st.error("Tidak dapat memuat data Classic models. Periksa MySQL, nama database, dan konfigurasi koneksi.")
        with st.expander("Detail teknis"):
            st.code(f"{type(exc).__name__}: {exc}")
        st.stop()
    except Exception as exc:
        st.error(f"Gagal memuat data: {exc}")
        st.stop()

    if classic.empty:
        st.error("Tabel orders atau detail pesanan tidak memilki data yang cukup untuk dashboard.")
        st.stop()


    all_countries = sorted(classic["CustomerCountry"].dropna().unique().tolist())
    all_product_lines = sorted(classic["productLine"].dropna().unique().tolist())

    if "d2_country" not in st.session_state:
        st.session_state.d2_country = []
    if "d2_product_line" not in st.session_state:
        st.session_state.d2_product_line = []

    def reset_filters():
        st.session_state.d2_country = []
        st.session_state.d2_product_line = []

    col_f1, col_f2, col_spacer, col_reset = st.columns([3, 3, 4, 1.5], vertical_alignment="bottom")

    with col_f1:
        selected_countries = st.multiselect(
            "Filter 1: Negara Pelanggan",
            options=all_countries,
            placeholder="Semua Negara",
            key="d2_country"
        )

    with col_f2:
        selected_product_lines = st.multiselect(
            "Filter 2: Lini Produk",
            options=all_product_lines,
            placeholder="Semua Lini Produk",
            key="d2_product_line"
        )

    with col_reset:
        st.button("Reset Filter", on_click=reset_filters, use_container_width=True, key="d2_reset")

    df_filtered = classic.copy()
    if selected_countries:
        df_filtered = df_filtered[df_filtered["CustomerCountry"].isin(selected_countries)]
    if selected_product_lines:
        df_filtered = df_filtered[df_filtered["productLine"].isin(selected_product_lines)]

    st.write("")

    # 2. 3 KPI Utama
    total_revenue = df_filtered["LineTotal"].sum()
    total_orders = df_filtered["orderNumber"].nunique()
    total_units_sold = int(df_filtered["quantityOrdered"].sum())

    kpi1, kpi2, kpi3 = st.columns(3)
    with kpi1:
        st.metric(label="KPI 1: Total Pendapatan", value=f"${total_revenue:,.2f}")
    with kpi2:
        st.metric(label="KPI 2: Total Order", value=f"{total_orders:,}")
    with kpi3:
        st.metric(label="KPI 3: Total Unit Terjual", value=f"{total_units_sold:,}")

    st.write("")

    # 3. 3 Visualisasi Data Sejajar (Bar Chart, Line Chart, Donut Chart)
    chart1, chart2, chart3 = st.columns(3)

    with chart1:
        with st.container(border=True):
            st.markdown("**Pendapatan per Lini Produk**")
            line_rev = (
                df_filtered.groupby("productLine", as_index=False)["LineTotal"]
                .sum()
                .sort_values("LineTotal", ascending=False)
            )
            fig_bar = px.bar(
                line_rev,
                x="productLine",
                y="LineTotal",
                labels={"productLine": "Lini Produk", "LineTotal": "Pendapatan ($)"},
                color_discrete_sequence=["#4C78A8"]
            )
            fig_bar.update_layout(height=280, margin=dict(l=10, r=10, t=10, b=10))
            st.plotly_chart(fig_bar, use_container_width=True)

    with chart2:
        with st.container(border=True):
            st.markdown("**Tren Pendapatan Bulanan**")
            monthly_rev = (
                df_filtered.groupby("Bulan", as_index=False)["LineTotal"]
                .sum()
                .sort_values("Bulan")
            )
            fig_line = px.line(
                monthly_rev,
                x="Bulan",
                y="LineTotal",
                markers=True,
                labels={"Bulan": "Bulan", "LineTotal": "Pendapatan ($)"},
                color_discrete_sequence=["#2E86AB"]
            )
            fig_line.update_layout(height=280, margin=dict(l=10, r=10, t=10, b=10))
            st.plotly_chart(fig_line, use_container_width=True)

    with chart3:
        with st.container(border=True):
            st.markdown("**Proporsi Status Pesanan**")
            status_qty = (
                df_filtered.groupby("status", as_index=False)["quantityOrdered"]
                .sum()
            )
            fig_donut = px.pie(
                status_qty,
                names="status",
                values="quantityOrdered",
                hole=0.55,
                color_discrete_sequence=px.colors.qualitative.Set2
            )
            fig_donut.update_layout(height=280, margin=dict(l=10, r=10, t=10, b=10))
            st.plotly_chart(fig_donut, use_container_width=True)

    st.write("")

    # 4. Tabel Hasil Analisis (Kiri) & Insight Utama (Kanan)
    col_table, col_insight = st.columns([1.8, 1])

    with col_table:
        with st.container(border=True):
            st.markdown("#### Tabel Hasil Analisis")
            summary_table = (
                df_filtered.groupby(["CustomerCountry", "productLine"], as_index=False)
                .agg(
                    Jumlah_Order=("orderNumber", "nunique"),
                    Unit_Terjual=("quantityOrdered", "sum"),
                    Total_Pendapatan=("LineTotal", "sum")
                )
                .sort_values("Total_Pendapatan", ascending=False)
            )
            st.dataframe(
                summary_table,
                use_container_width=True,
                height=260,
                hide_index=True
            )

    with col_insight:
        with st.container(border=True):
            st.markdown("#### Insight Utama")
            if not df_filtered.empty:
                top_line = df_filtered.groupby("productLine")["LineTotal"].sum().idxmax()
                top_line_val = df_filtered.groupby("productLine")["LineTotal"].sum().max()
                top_country = df_filtered.groupby("CustomerCountry")["LineTotal"].sum().idxmax()
                top_status = df_filtered.groupby("status")["quantityOrdered"].sum().idxmax()

                st.markdown(f"""
                - **Lini Produk Terlaris:** Kategori **{top_line}** mencatatkan pendapatan tertinggi sebesar **${top_line_val:,.2f}** pada data yang tampil.
                - **Negara Dominan:** **{top_country}** menjadi negara dengan kontribusi penjualan terbesar.
                - **Status Pesanan Terbanyak:** Status **{top_status}** mendominasi volume unit pesanan.
                """)
            else:
                st.warning("Data kosong untuk pilihan filter ini.")