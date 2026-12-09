import sqlite3

import streamlit as st

from modules.analytics import (
    alteration_trend_chart,
    alteration_types_chart,
    assignment_by_scene_chart,
    costume_categories_chart,
    costume_status_chart,
    get_kpi_summary,
    performer_workload_chart,
    tailor_workload_chart,
)
from modules.logger import get_logger

logger = get_logger("pages.analytics")

st.title("📊 Theatre Analytics Dashboard")

try:
    # ---------- Headline numbers ----------
    kpis = get_kpi_summary()

    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Total Costumes", kpis["total_costumes"])
    c2.metric("Availability", f"{kpis['availability_rate']}%")
    c3.metric("Missing", kpis["missing_costumes"])
    c4.metric("In Repair", kpis["in_repair_costumes"])

    c5, c6, c7 = st.columns(3)
    c5.metric("Assignments", kpis["total_assignments"])
    c6.metric("Alterations", kpis["total_alterations"])
    c7.metric("Wardrobe Value", f"${kpis['total_value']:,.0f}")

    st.divider()

    # ---------- Charts ----------
    tab_inventory, tab_assign, tab_alter = st.tabs(
        ["🧥 Inventory", "🎭 Assignments", "✂️ Alterations"]
    )

    with tab_inventory:
        st.plotly_chart(costume_status_chart(), width="stretch")
        st.plotly_chart(costume_categories_chart(), width="stretch")

    with tab_assign:
        st.plotly_chart(assignment_by_scene_chart(), width="stretch")
        st.plotly_chart(performer_workload_chart(), width="stretch")

    with tab_alter:
        st.plotly_chart(alteration_trend_chart(), width="stretch")
        st.plotly_chart(alteration_types_chart(), width="stretch")
        st.plotly_chart(tailor_workload_chart(), width="stretch")

except sqlite3.Error as exc:
    logger.exception("Analytics page failed")
    st.error(f"Database error: {exc}")
