import streamlit as st
import pandas as pd
import sqlite3
import os

st.title("🎭 Costume Assignments")

actor = st.text_input("Enter Performer Name")

if actor:
    # Safely locate the database
    BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    DB_PATH = os.path.join(BASE_DIR, "database", "wardrobe.db")

    try:
        conn = sqlite3.connect(DB_PATH)

        # SECURE QUERY: Use ? for parameters instead of f-strings
        query = """
        SELECT 
            p.performer_name,
            c.costume_name,
            s.scene_name
        FROM assignments a
        JOIN performers p ON p.performer_id = a.performer_id
        JOIN costumes c ON c.costume_id = a.costume_id
        JOIN scenes s ON s.scene_id = a.scene_id
        WHERE p.performer_name LIKE ?
        ORDER BY s.scene_id
        """

        # Add % wildcards to the parameter value, NOT the SQL string
        search_term = f"%{actor.strip()}%"
        
        df = pd.read_sql_query(query, conn, params=[search_term])

        if df.empty:
            st.warning(f"⚠ No assignments found for performer matching: '{actor}'")
        else:
            # Rename columns for better UX
            df.columns = ["Performer", "Costume", "Scene"]
            
            st.success(f"✅ Found {len(df)} assignment(s).")
            st.dataframe(
                df, 
                use_container_width=True, 
                hide_index=True
            )

    except sqlite3.Error as e:
        st.error(f"Database error: {e}")

    finally:
        if 'conn' in locals():
            conn.close()