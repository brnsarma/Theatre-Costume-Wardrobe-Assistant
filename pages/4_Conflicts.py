import streamlit as st
import pandas as pd
import sqlite3
import os

st.title("⚠️ Conflict Detector")

# Safely locate the database
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DB_PATH = os.path.join(BASE_DIR, "database", "wardrobe.db")

try:
    conn = sqlite3.connect(DB_PATH)

    # Improved query: Joins with costumes and scenes to show names, not just IDs
    query = """
    SELECT 
        c.costume_name,
        s.scene_name,
        COUNT(*) as conflict_count
    FROM assignments a
    JOIN costumes c ON a.costume_id = c.costume_id
    JOIN scenes s ON a.scene_id = s.scene_id
    GROUP BY a.costume_id, a.scene_id
    HAVING COUNT(*) > 1
    """

    # Use read_sql_query to avoid pandas warnings
    df = pd.read_sql_query(query, conn)

    if df.empty:
        st.success("✅ No Conflicts Detected")
    else:
        st.error("❌ Conflicts Found: The following costumes are assigned to the same scene multiple times.")
        
        # Display the dataframe with renamed columns for better UX
        df.columns = ["Costume Name", "Scene Name", "Times Assigned"]
        st.dataframe(df, use_container_width=True)

except sqlite3.Error as e:
    st.error(f"Database error: {e}")

finally:
    if 'conn' in locals():
        conn.close()