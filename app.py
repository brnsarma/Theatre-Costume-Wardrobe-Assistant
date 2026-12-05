import streamlit as st
import sqlite3
import os

st.set_page_config(
    page_title="Theatre Costume Assistant",
    page_icon="🎭",
    layout="wide"
)

# --- DATABASE CONNECTION HELPER ---
def get_db_counts():
    # Safely locate the database file
    BASE_DIR = os.path.dirname(os.path.abspath(__file__))
    DB_PATH = os.path.join(BASE_DIR, "database", "wardrobe.db")
    
    try:
        conn = sqlite3.connect(DB_PATH)
        cursor = conn.cursor()
        
        # Query actual counts from the database tables
        cursor.execute("SELECT COUNT(*) FROM performers")
        performers_count = cursor.fetchone()[0]
        
        cursor.execute("SELECT COUNT(*) FROM costumes")
        costumes_count = cursor.fetchone()[0]
        
        cursor.execute("SELECT COUNT(*) FROM scenes")
        scenes_count = cursor.fetchone()[0]
        
        conn.close()
        return performers_count, costumes_count, scenes_count
        
    except sqlite3.Error as e:
        # If the DB or tables don't exist, fall back to 0 so the app doesn't crash
        return 0, 0, 0

# --- FETCH DATA ---
performers, costumes, scenes = get_db_counts()

st.title("🎭 Theatre Costume & Wardrobe Continuity Assistant")

st.markdown("""
### Welcome

This system assists theatre productions by managing:

✅ Costume Assignments

✅ Inventory Tracking

✅ Continuity Verification

✅ Conflict Detection

✅ Alteration Tracking

✅ Analytics Dashboard

Use the left sidebar to navigate between modules.
""")

col1, col2, col3 = st.columns(3)

# --- DISPLAY DYNAMIC METRICS ---
with col1:
    st.metric("Performers", performers)

with col2:
    st.metric("Costumes", costumes)

with col3:
    st.metric("Scenes", scenes)

st.image(
    "https://images.unsplash.com/photo-1503095396549-807759245b35",
    caption="Theatre Production Dashboard"
)