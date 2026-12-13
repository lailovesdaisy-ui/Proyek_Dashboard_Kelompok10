import streamlit as st
from Dashboard1 import render_Chinook
from Dashboard2 import render_Classicmodels
from Tentang import render_tentang

st.set_page_config(page_title="Database Analytics Dashboard", page_icon="📊", layout="wide")

if "halaman" not in st.session_state:
    st.session_state.halaman = "Overview"

def pindah_halaman(nama_halaman: str):
    st.session_state.halaman = nama_halaman

with st.sidebar:
    st.markdown("## 📊 Analytics Dashboard")
    st.radio(
        "Navigasi",
        ["Overview", "Database 1", "Database 2", "Tentang"],
        key="halaman",
        label_visibility="collapsed"
    )

if st.session_state.halaman == "Overview":
    st.title("Database Analytics Dashboard")
    st.caption("Analisis dan visualisasi data dari dua database relasional.")
    st.divider()

    k1, k2 = st.columns(2)
    with k1:
        with st.container(border=True):
            st.markdown("### 🗄️ Database 1: Chinook")
            st.write("Analisis penjualan toko musik digital berdasarkan negara, genre terlaris, dan tren pendapatan.")
            st.button("Buka Dashboard 1 →", on_click=pindah_halaman, args=("Database 1",), use_container_width=True)

    with k2:
        with st.container(border=True):
            st.markdown("### 🗄️ Database 2: Classicmodels")
            st.write("Analisis pesanan dan penjualan produk berdasarkan tren penjualan, produk terlaris, dan negara.")
            st.button("Buka Dashboard 2 →", on_click=pindah_halaman, args=("Database 2",), use_container_width=True)

    with st.container(border=True):
        st.markdown("### 🎯 Tujuan Proyek")
        st.write("Menyajikan hasil analisis dua database relasional dalam satu dashboard interaktif berbasis Streamlit.")

elif st.session_state.halaman == "Database 1":
    render_Chinook()

elif st.session_state.halaman == "Database 2":
    render_Classicmodels()

elif st.session_state.halaman == "Tentang":
    render_tentang()

