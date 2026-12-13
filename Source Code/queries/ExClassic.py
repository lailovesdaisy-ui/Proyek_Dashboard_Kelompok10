import pandas as pd
import streamlit as st
from sqlalchemy import create_engine, text
from sqlalchemy.engine import URL

@st.cache_resource
def get_engine():
    config = st.secrets["classic"]
    url = URL.create(
        drivername="mysql+pymysql",
        username=config["user"],
        password=config["password"],
        host=config.get("host", "localhost"),
        port=int(config.get("port", 3306)),
        database=config.get("database", "classic models"),
    )
    return create_engine(url, pool_pre_ping=True, pool_recycle=1800)

@st.cache_data(ttl=600, show_spinner="Memuat data Classic models...")
def read_query(query: str, params: dict | None = None) -> pd.DataFrame:
    with get_engine().connect() as conn:
        return pd.read_sql_query(text(query), conn, params=params or {})


def test_connection() -> bool:
    with get_engine().connect() as conn:
        return conn.execute(text("SELECT 1")).scalar_one() 