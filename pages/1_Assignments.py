import streamlit as st
import pandas as pd
import sqlite3

st.title("🎭 Costume Assignments")

actor = st.text_input("Enter Performer Name")

if actor:

    conn = sqlite3.connect("database/wardrobe.db")

    query = f"""
    SELECT
        p.performer_name,
        c.costume_name,
        s.scene_name

    FROM assignments a

    JOIN performers p
        ON p.performer_id=a.performer_id

    JOIN costumes c
        ON c.costume_id=a.costume_id

    JOIN scenes s
        ON s.scene_id=a.scene_id

    WHERE p.performer_name LIKE '%{actor}%'
    """

    df = pd.read_sql(query, conn)

    st.dataframe(df)

    conn.close()