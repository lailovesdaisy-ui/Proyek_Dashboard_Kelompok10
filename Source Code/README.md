# chinook/classicmodels → SQLAlchemy → Streamlit (Praktikum proyek Basis Data Statistika)

## Quick start
1. Instal database Chinook resmi: 
    https://github.com/lerocha/chinook-database
    Instal database Classismodels resmi:
    https://www.mysqltutorial.org/getting-started-with-mysql/mysql-sample-database
2. Buat 2 user MySQL khusus SELECT, misalnya `chinook_reader21` dan `classic_reader21`.
3. Salin `.streamlit/secrets.toml.example` menjadi `.streamlit/secrets.toml`, lalu atur username dan password.
4. `python -m venv .venv` lalu aktifkan environment.
5. `pip install -r requirements.txt`
6. `streamlit run Overview.py` (dashboard lengkap).

## Isi proyek
- `MODUL_PRAKTIKUM.md`: materi 8 pertemuan, wireframe, SQL, tugas & rubrik.
- `ExChinook.py` & `ExChinook.py`: SQLAlchemy Engine & cache.
- `app.py`: dashboard rental analytics.
- `sql/eksplorasi.sql`: kueri eksplorasi & audit.
- `.streamlit/secrets.toml.example`: conector.

**Penting:** jangan commit file `.streamlit/secrets.toml` atau password. Dashboard mengakses server MySQL milik pengguna; tidak mengemas data chinook/classicmodels dan tidak dapat berjalan tanpa koneksi.
