import streamlit as st
import pandas as pd
import sqlite3
import os

st.title("📦 Costume Inventory")

# 1. Safely locate the database
BASE_DIR = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DB_PATH = os.path.join(BASE_DIR, "database", "wardrobe.db")

try:
    # 2. Use a context manager for safer connection handling
    conn = sqlite3.connect(DB_PATH)
    
    # 3. Use read_sql_query to avoid pandas warnings
    df = pd.read_sql_query("SELECT * FROM costumes", conn)
    
    if df.empty:
        st.warning("⚠ The costume inventory is currently empty.")
    else:
        # Create the filter dropdown
        status = st.selectbox(
            "Filter By Status",
            ["All", "Available", "Missing", "Repair"]
        )

        # Apply the filter
        if status != "All":
            filtered_df = df[df["status"] == status]
        else:
            filtered_df = df

        # Check if the filter returned results
        if filtered_df.empty:
            st.info(f"ℹ️ No costumes found with status: '{status}'")
        else:
            st.success(f"✅ Showing {len(filtered_df)} costume(s).")
            
            # Display the dataframe, dynamically using available width
            st.dataframe(
                filtered_df, 
                use_container_width=True, 
                hide_index=True
            )

except sqlite3.Error as e:
    st.error(f"Database error: {e}")

finally:
    if 'conn' in locals():
        conn.close()