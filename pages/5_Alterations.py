import streamlit as st
import pandas as pd
import sqlite3

st.title("✂️ Alteration History")

costume = st.text_input(
    "Costume Name"
)

if costume:

    conn = sqlite3.connect(
        "database/wardrobe.db"
    )

    query = """

    SELECT

        c.costume_name,

        a.alteration_date,

        a.tailor_name,

        a.alteration_type,

        a.remarks

    FROM alterations a

    JOIN costumes c

    ON c.costume_id=a.costume_id

    WHERE c.costume_name=?

    """

    df = pd.read_sql(
        query,
        conn,
        params=[costume]
    )

    st.dataframe(df)

    conn.close()