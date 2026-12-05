import streamlit as st
import pandas as pd
import sqlite3
import os

st.title("✂️ Alteration History")

# 1. Safely locate the database
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DB_PATH = os.path.join(BASE_DIR, "database", "wardrobe.db")

try:
    conn = sqlite3.connect(DB_PATH)

    # 2. Fetch a list of unique costume names that actually HAVE alterations
    # This prevents the dropdown from showing costumes with no data
    valid_costumes_query = """
        SELECT DISTINCT c.costume_name 
        FROM costumes c
        JOIN alterations a ON c.costume_id = a.costume_id
        ORDER BY c.costume_name
    """
    costumes_df = pd.read_sql_query(valid_costumes_query, conn)
    
    if costumes_df.empty:
        st.warning("⚠ No alteration records exist in the database yet.")
    else:
        # Create a list of costume names for the dropdown
        costume_list = costumes_df['costume_name'].tolist()
        
        # 3. Replace text_input with a Selectbox
        selected_costume = st.selectbox(
            "Select a Costume to view its Alteration History",
            costume_list
        )

        # 4. Fetch the data for the selected costume
        query = """
        SELECT 
            c.costume_name as Costume,
            a.alteration_date as Date,
            a.tailor_name as Tailor,
            a.alteration_type as Type,
            a.remarks as Remarks
        FROM alterations a
        JOIN costumes c ON c.costume_id = a.costume_id
        WHERE c.costume_name = ?
        ORDER BY a.alteration_date DESC
        """

        df = pd.read_sql_query(query, conn, params=[selected_costume])

        # 5. Display the data
        if not df.empty:
            st.success(f"✅ Found {len(df)} alteration(s) for **{selected_costume}**.")
            st.dataframe(
                df, 
                use_container_width=True, 
                hide_index=True
            )
        else:
            st.info(f"ℹ️ No alterations found for {selected_costume}.")

except sqlite3.Error as e:
    st.error(f"Database error: {e}")

finally:
    if 'conn' in locals():
        conn.close()