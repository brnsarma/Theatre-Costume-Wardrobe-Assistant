import streamlit as st
import pandas as pd
from modules.database import get_connection

st.title("🎭 Performers & Cast")
st.write("View and manage the actors in the production.")

try:
    conn = get_connection()
    
    # Fetch performers joined with their roles
    query = """
        SELECT p.performer_id, p.performer_name, r.role_name, p.size, p.experience_level, p.contact_email
        FROM performers p
        LEFT JOIN roles r ON p.role_id = r.role_id
    """
    df = pd.read_sql_query(query, conn)
    conn.close()

    if df.empty:
        st.warning("No performers found in the database.")
    else:
        # Add a search box
        search = st.text_input("Search by performer name or role:")
        if search:
            df = df[df['performer_name'].str.contains(search, case=False) | 
                    df['role_name'].str.contains(search, case=False, na=False)]
        
        st.dataframe(df, use_container_width=True, hide_index=True)
        
        st.subheader("Cast Statistics")
        col1, col2 = st.columns(2)
        with col1:
            st.metric("Total Performers", len(df))
        with col2:
            st.metric("Unique Roles", df['role_name'].nunique())

except Exception as e:
    st.error(f"Error loading performers: {str(e)}")