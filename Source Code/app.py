import sys
from pathlib import Path
import streamlit as st

BASE = Path(__file__).parent
for folder in ["pages", "queries"]:
    sys.path.append(str(BASE / folder))

# hanya jalankan Overview, menu atas disembunyikan
pg = st.navigation([st.Page("pages/Overview.py")], position="hidden")
pg.run()