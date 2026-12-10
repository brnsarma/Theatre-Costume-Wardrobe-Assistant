import streamlit as st
import pandas as pd
from modules.database import get_connection

st.title("📦 Inventory Log")
st.write("Track the history of costume check-ins, check-outs, and status changes.")

try:
    conn = get_connection()
    
    # Assuming your inventory_log table has columns like: log_id, costume_name, action, date, performer_name
    # Adjust the column names below to match your schema.sql exactly
    query = """
        SELECT * FROM inventory_log 
        ORDER BY log_id DESC
    """
    df = pd.read_sql_query(query, conn)
    conn.close()

    if df.empty:
        st.info("No inventory logs recorded yet.")
    else:
        st.dataframe(df, use_container_width=True, hide_index=True)

except Exception as e:
    st.error(f"Error loading inventory log: {str(e)}")