import streamlit as st
import pandas as pd
import sqlite3

st.title("📦 Costume Inventory")

conn = sqlite3.connect(
    "database/wardrobe.db"
)

df = pd.read_sql(
    "SELECT * FROM costumes",
    conn
)

status = st.selectbox(
    "Filter By Status",
    ["All","Available","Missing","Repair"]
)

if status != "All":
    df = df[df["status"] == status]

st.dataframe(df)

conn.close()