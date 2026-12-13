import pandas as pd
import plotly.express as px
import streamlit as st
from sqlalchemy.exc import SQLAlchemyError
from ExChinook import read_query, test_connection

st.set_page_config(page_title="Chinook ", page_icon="🎵",layout="wide")
st.title("🎵 Chinook ")

INVOICE_SQL = """
SELECT i.InvoiceId, i.CustomerId, i.InvoiceDate, i.BillingAddress, i.BillingCity, i.BillingState, i.BillingCountry, i.BillingPostalCode, i.Total,
       c.FirstName, c.LastName, c.Company, c.Address, c.City, c.State, c.Country As CustomerCountry, c.Email, il.invoiceLineId, il.TrackId, il.UnitPrice,
       il.Quantity, t.Name AS TrackName, t.Composer, t.Milliseconds, t.Bytes, al.title AS AlbumTitle, ar.Name AS ArtistName, g.Name AS GenreName, mt.Name AS MediaTypeName
FROM Invoice i
JOIN Customer c ON i.CustomerId = c.CustomerId
JOIN InvoiceLine il ON i.InvoiceId = il.InvoiceId
JOIN Track t ON il.TrackId = t.TrackId
LEFT JOIN Album al ON t.AlbumId = al.AlbumId
LEFT JOIN Artist ar ON al.ArtistId = ar.ArtistId
LEFT JOIN Genre g ON t.GenreId = g.GenreId
LEFT JOIN MediaType mt ON t.MediaTypeId = mt.MediaTypeId
"""
TRACK_PLAYLIST_SQL = """ 
SELECT t.TrackId, t.Name AS TrackName, t.Composer, t.Milliseconds, t.Bytes, t.UnitPrice,
       al.AlbumId, al.Title AS AlbumTitle,
       ar.ArtistId, g.Name AS GenreName, mt.Name AS MediaTypeName,
       p.PlaylistId, p.Name AS PlaylistName
FROM Track t
LEFT JOIN Album al ON t.AlbumId = al.AlbumId
LEFT JOIN Artist ar ON al.ArtistId = ar.ArtistId
LEFT JOIN Genre g ON t.GenreId = g.GenreId
LEFT JOIN MediaType mt ON t.MediaTypeId = mt.MediaTypeId
LEFT JOIN PlaylistTrack pt ON t.TrackId = pt.TrackId
LEFT JOIN Playlist p ON pt.PlaylistId = p.PlaylistId
"""
CUSTOMER_EMPLOYEE_SQL = """
SELECT c.CustomerId, c.FirstName, c.LastName, c.Company,
       c.City AS CustomerCity, c.Country AS CustomerCountry, c.Email AS CustomerEmail,
       e.EmployeeId AS SupportRepId, e.FirstName AS RepFirstName, e.LastName AS RepLastName, e.Title AS RepTitle,
       m.EmployeeId AS ManagerId, m.FirstName AS ManagerFirstName, m.LastName AS ManagerLastName
FROM Customer c
LEFT JOIN Employee e ON c.SupportRepId = e.EmployeeId
LEFT JOIN Employee m ON e.ReportsTo = m.EmployeeId
"""
def render_Chinook():
    st.markdown("### Dashboard: Database 1 (Chinook)")
    st.caption("Ringkasan analisis penjualan musik, performa genre, dan transaksi pelanggan pada database Chinook.")
    st.divider()
    try:
        if not test_connection():
            st.error("Koneksi database gagal diuji.")
            st.stop()
        invoice = read_query(INVOICE_SQL)
        track_playlist = read_query(TRACK_PLAYLIST_SQL)
        customer_employee = read_query(CUSTOMER_EMPLOYEE_SQL)    
    except (SQLAlchemyError, KeyError, OSError) as exc:
        st.error("Tidak dapat memuat Chinook. Periksa MYSQL, nama database, dan Streamlit/Chinook.toml.")
        with st.expander("Detail teknis"):
            st.code(type(exc).__name__ + ": " + str(exc))
        st.stop()

    if invoice.empty or track_playlist.empty or customer_employee.empty:
        st.error("Tabel invoice, track_playlist, atau customer_employee tidak memilki data yang cukup untuk dashboard.")
        st.stop()


    all_countries = sorted(invoice["BillingCountry"].dropna().unique().tolist())
    all_genres = sorted(track_playlist["GenreName"].dropna().unique().tolist()) 

    if "d1_country" not in st.session_state:
        st.session_state.d1_country = []
    if "d1_genre" not in st.session_state:
        st.session_state.d1_genre = []
    def reset_filters():
        st.session_state.d1_country = []
        st.session_state.d1_genre = []

    col_f1, col_f2, col_spacer, col_reset = st.columns([3, 3, 4, 1.5], vertical_alignment="bottom")

    with col_f1:
        selected_countries = st.multiselect(
            "Filter 1: Negara",
            options = all_countries,
            placeholder="Semua Negara",
            key="d1_country"
        )

    with col_f2:
        selected_genres = st.multiselect(
            "Filter 2: Genre",
            options =all_genres,
            placeholder="Semua Genre",
            key="d1_genre"
        )

    with col_reset:
        st.button("Reset Filter", on_click=reset_filters, use_container_width=True, key="d1_reset")

    df = invoice.copy()
    df["LineTotal"] = df["UnitPrice"] * df["Quantity"]
    df["Bulan"] = pd.to_datetime(df["InvoiceDate"]).dt.to_period("M").astype(str)

    df_filtered = df.copy()
    if selected_countries:
        df_filtered = df_filtered[df_filtered["BillingCountry"].isin(selected_countries)]
    if selected_genres:
        df_filtered = df_filtered[df_filtered["GenreName"].isin(selected_genres)]

    st.write("")

    # 2. 3 KPI Utama
    total_revenue = df_filtered["LineTotal"].sum()
    total_invoices = df_filtered["InvoiceId"].nunique()
    total_tracks_sold = int(df_filtered["Quantity"].sum())

    kpi1, kpi2, kpi3 = st.columns(3)
    with kpi1:
        st.metric(label="KPI 1: Total Pendapatan", value=f"${total_revenue:,.2f}")
    with kpi2:
        st.metric(label="KPI 2: Total Invoice", value=f"{total_invoices:,}")
    with kpi3:
        st.metric(label="KPI 3: Total Track Terjual", value=f"{total_tracks_sold:,}")

    st.write("")

    # 3. 3 Visualisasi Data Sejajar (Bar Chart, Line Chart, Donut Chart)
    chart1, chart2, chart3 = st.columns(3)

    with chart1:
        with st.container(border=True):
            st.markdown("**Pendapatan per Genre (Top 10)**")
            genre_rev = (
                df_filtered.groupby("GenreName", as_index=False)["LineTotal"]
                .sum()
                .sort_values("LineTotal", ascending=False)
                .head(10)
            )
            fig_bar = px.bar(
                genre_rev,
                x="GenreName",
                y="LineTotal",
                labels={"GenreName": "Genre", "LineTotal": "Pendapatan ($)"},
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
            st.markdown("**Proporsi Tipe Media**")
            media_rev = (
                df_filtered.groupby("MediaTypeName", as_index=False)["Quantity"]
                .sum()
            )
            fig_donut = px.pie(
                media_rev,
                names="MediaTypeName",
                values="Quantity",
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
                df_filtered.groupby(["BillingCountry", "GenreName"], as_index=False)
                .agg(
                    Jumlah_Invoice=("InvoiceId", "nunique"),
                    Track_Terjual=("Quantity", "sum"),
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
                top_genre = df_filtered.groupby("GenreName")["LineTotal"].sum().idxmax()
                top_genre_val = df_filtered.groupby("GenreName")["LineTotal"].sum().max()
                top_country = df_filtered.groupby("BillingCountry")["LineTotal"].sum().idxmax()
                top_media = df_filtered.groupby("MediaTypeName")["Quantity"].sum().idxmax()

                st.markdown(f"""
                - **Genre Terlaris:** Genre **{top_genre}** mencatatkan pendapatan tertinggi sebesar **${top_genre_val:,.2f}** pada data yang tampil.
                - **Negara Dominan:** **{top_country}** menjadi negara dengan kontribusi penjualan terbesar.
                - **Tipe Media Utama:** Format **{top_media}** paling banyak dibeli oleh pelanggan.
                """)
            else:
                st.warning("Data kosong untuk pilihan filter ini.")