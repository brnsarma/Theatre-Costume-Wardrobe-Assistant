import sqlite3

import streamlit as st

from modules.analytics import get_kpi_summary
from modules.database import get_connection, table_exists

st.set_page_config(
    page_title="Theatre Costume Assistant",
    page_icon=":material/theater_comedy:",
    layout="wide",
)


def get_overview_data() -> dict:
    """Fetch production metadata and core entity counts from SQLite."""
    conn = get_connection()
    try:
        performers_count = conn.execute("SELECT COUNT(*) FROM performers").fetchone()[0]
        costumes_count = conn.execute("SELECT COUNT(*) FROM costumes").fetchone()[0]
        scenes_count = conn.execute("SELECT COUNT(*) FROM scenes").fetchone()[0]

        production = None
        if table_exists(conn, "productions"):
            row = conn.execute(
                """
                SELECT title, season, director, status
                FROM productions
                ORDER BY production_id
                LIMIT 1
                """
            ).fetchone()
            if row:
                production = {
                    "title": row[0],
                    "season": row[1],
                    "director": row[2],
                    "status": row[3],
                }

        kpis = get_kpi_summary()
        return {
            "performers": performers_count,
            "costumes": costumes_count,
            "scenes": scenes_count,
            "production": production,
            "kpis": kpis,
        }
    except sqlite3.Error:
        return {
            "performers": 0,
            "costumes": 0,
            "scenes": 0,
            "production": None,
            "kpis": {
                "active_conflicts": 0,
                "attention_costumes": 0,
                "total_value": 0.0,
            },
        }
    finally:
        conn.close()


overview = get_overview_data()
kpis = overview["kpis"]

st.title("Theatre Costume & Wardrobe Continuity Assistant")

if overview["production"]:
    prod = overview["production"]
    st.caption(
        f"Active production: {prod['title']} | Season: {prod['season']} | "
        f"Director: {prod['director']} | Status: {prod['status']}"
    )

st.markdown("""
### Welcome

This system assists theatre productions by managing:

- Costume assignments & performer sizing
- Inventory status & audit logs
- Continuity verification & scene reviews
- Conflict detection
- Tailoring & alteration tracking
- Production analytics

**📌 Navigation Guide:**
Use the left sidebar to navigate between modules.
- **Wardrobe Assistant Chat:** Your AI conversational assistant.
- **Assignments:** View what performers are wearing.
- **Inventory & Inventory Log:** Track costume status and history.
- **Performers:** View the full cast list and roles. *(New!)*
- **Continuity, Conflicts, Alterations:** Production management tools.
- **Analytics:** View production statistics.
""")

col1, col2, col3, col4, col5 = st.columns(5)
col1.metric("Performers", overview["performers"], border=True, height="stretch")
col2.metric("Costumes", overview["costumes"], border=True, height="stretch")
col3.metric("Scenes", overview["scenes"], border=True, height="stretch")
col4.metric("Active conflicts", kpis["active_conflicts"], border=True, height="stretch")
col5.metric(
    "Needs attention",
    kpis["attention_costumes"],
    border=True,
    height="stretch",
)

st.image(
    "https://images.unsplash.com/photo-1503095396549-807759245b35",
    caption="Theatre Production Dashboard",
    alt="Illuminated theatre stage and seating inside an auditorium",
)