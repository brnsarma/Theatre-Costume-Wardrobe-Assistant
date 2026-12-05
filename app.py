import streamlit as st

st.set_page_config(
    page_title="Theatre Costume Assistant",
    page_icon="🎭",
    layout="wide"
)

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

with col1:
    st.metric("Performers", "100")

with col2:
    st.metric("Costumes", "200")

with col3:
    st.metric("Scenes", "50")

st.image(
    "https://images.unsplash.com/photo-1503095396549-807759245b35",
    caption="Theatre Production Dashboard"
)