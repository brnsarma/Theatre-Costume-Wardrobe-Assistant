import streamlit as st
import pandas as pd
import sqlite3

st.title("⚠️ Conflict Detector")

conn = sqlite3.connect(
    "database/wardrobe.db"
)

query = """

SELECT

    costume_id,

    scene_id,

    COUNT(*) as count

FROM assignments

GROUP BY costume_id, scene_id

HAVING COUNT(*) > 1

"""

df = pd.read_sql(
    query,
    conn
)

if len(df) == 0:

    st.success(
        "No Conflicts Detected"
    )

else:

    st.error(
        "Conflicts Found"
    )

    st.dataframe(df)

conn.close()