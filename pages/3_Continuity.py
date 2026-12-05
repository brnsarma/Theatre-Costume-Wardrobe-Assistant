import streamlit as st
import pandas as pd
import sqlite3

st.title("🔄 Continuity Checker")

actor = st.text_input(
    "Performer Name"
)

if actor:

    conn = sqlite3.connect(
        "database/wardrobe.db"
    )

    query = """
    SELECT

        s.scene_name,

        c.costume_name

    FROM assignments a

    JOIN performers p
        ON p.performer_id=a.performer_id

    JOIN costumes c
        ON c.costume_id=a.costume_id

    JOIN scenes s
        ON s.scene_id=a.scene_id

    WHERE p.performer_name=?

    ORDER BY s.scene_id
    """

    df = pd.read_sql(
        query,
        conn,
        params=[actor]
    )

    st.dataframe(df)

    if len(
        df["costume_name"].unique()
    ) == 1:
        st.success(
            "Continuity Maintained"
        )
    else:
        st.warning(
            "Potential Continuity Change Found"
        )

    conn.close()