import streamlit as st
import pandas as pd
import sqlite3
import os

st.title("🔄 Continuity Checker")

actor = st.text_input("Performer Name")

if actor:
    # 1. Safely locate the database
    BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    DB_PATH = os.path.join(BASE_DIR, "database", "wardrobe.db")

    try:
        conn = sqlite3.connect(DB_PATH)

        # Added COLLATE NOCASE for case-insensitive search
        query = """
        SELECT 
            s.scene_name,
            c.costume_name
        FROM assignments a
        JOIN performers p ON p.performer_id = a.performer_id
        JOIN costumes c ON c.costume_id = a.costume_id
        JOIN scenes s ON s.scene_id = a.scene_id
        WHERE p.performer_name = ? COLLATE NOCASE
        ORDER BY s.scene_id
        """

        df = pd.read_sql_query(query, conn, params=[actor.strip()])

        # 2. Handle the case where the actor has no assignments
        if df.empty:
            st.warning(f"⚠ No records found for performer: {actor}")
        else:
            # Rename columns for better UI display
            df.columns = ["Scene", "Costume"]
            st.dataframe(df, use_container_width=True)

            # 3. Check continuity
            unique_costumes = df["Costume"].unique()
            
            if len(unique_costumes) == 1:
                st.success(f"✅ Continuity Maintained: {actor} wears the same costume ({unique_costumes[0]}) throughout.")
            else:
                st.warning(f"⚠ Potential Continuity Change Found: {actor} wears {len(unique_costumes)} different costumes.")
                
                # Optional: Show exactly which costumes changed
                with st.expander("See Costume Changes"):
                    for costume in unique_costumes:
                        st.write(f"- {costume}")

    except sqlite3.Error as e:
        st.error(f"Database error: {e}")

    finally:
        if 'conn' in locals():
            conn.close()