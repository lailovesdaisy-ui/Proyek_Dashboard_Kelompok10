import streamlit as st

def render_tentang():
    st.title("ℹ️ Tentang Aplikasi")
    st.caption("Informasi proyek, identitas pengembang, dan deskripsi database yang dianalisis.")
    st.divider()

    with st.container(border=True):
        st.markdown("### 👤 Identitas Pengembang")
        st.markdown("""
        - **Nama:** 
        Zikri Firmansyah A,
        Laila Nur Fajar,
        Belva Amanta Engrasia,
        Zahrania Ainur Hikmah
        - **NIM:** 
        25031030099,
        25031030027,
        25031030113,
        25031030087
        - **Program Studi / Kelas:** Statistika H
        - **Mata Kuliah:** Basis Data untuk Statistika
        - **Dosen Pengampu:** 
        Nur Insani S.Si,M.Sc.,Ph.D. (Thesa Adi Saputra Yusri M.Cs.),
        Dr. Nur Hadi Waryanto S.Si.,M.Eng.
        """)

    with st.container(border=True):
        st.markdown("### 🗄️ Deskripsi Database")
        st.markdown("""
        - **Database 1 — Chinook:** Basis data toko musik digital yang mencakup tabel transaksi (*Invoice*, *InvoiceLine*), pelanggan (*Customer*), dan katalog musik (*Track*, *Album*, *Artist*, *Genre*, *MediaType*).
        - **Database 2 — Classicmodels:** Basis data penjualan model kendaraan yang mencakup tabel pesanan (*Orders*, *OrderDetails*), pelanggan (*Customers*), serta katalog produk (*Products*, *ProductLines*).
        """)

    with st.container(border=True):
        st.markdown("### ⚙️ Teknologi & Cara Penggunaan")
        st.markdown("""
        - **Teknologi:** Python, Streamlit, pandas, SQLAlchemy, Plotly, dan MySQL.
        - **Cara Penggunaan:** Gunakan menu navigasi di sidebar atau tombol di halaman *Overview* untuk berpindah dashboard, lalu manfaatkan filter interaktif untuk menyaring metrik KPI, grafik, tabel, dan *insight*.
        """)