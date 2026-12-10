import streamlit as st

from modules.analytics import (
    alteration_cost_by_type_chart,
    alteration_trend_chart,
    assignment_by_scene_chart,
    costume_categories_chart,
    costume_condition_chart,
    costume_status_chart,
    get_kpi_summary,
    performer_workload_chart,
)

st.title("Theatre Analytics Dashboard")

kpis = get_kpi_summary()

col1, col2, col3, col4 = st.columns(4)
col1.metric("Inventory Value", f"${kpis['total_value']:,.0f}", border=True, height="stretch")
col2.metric("Available Costumes", f"{kpis['available_costumes']}/{kpis['total_costumes']}", border=True, height="stretch")
col3.metric("Alteration Spend", f"${kpis['total_alteration_cost']:,.2f}", border=True, height="stretch")
col4.metric(
    "Continuity Verified",
    f"{kpis['verified_reviews']}/{kpis['total_reviews']}",
    border=True,
    height="stretch",
)

st.plotly_chart(
    costume_status_chart(),
    alt="Donut chart showing distribution of costume inventory statuses",
)
st.plotly_chart(
    costume_condition_chart(),
    alt="Bar chart showing costume counts across condition grades",
)
st.plotly_chart(
    assignment_by_scene_chart(),
    alt="Bar chart of active costume assignments ordered by scene",
)
st.plotly_chart(
    costume_categories_chart(),
    alt="Treemap showing costume inventory breakdown by category",
)
st.plotly_chart(
    alteration_trend_chart(),
    alt="Line chart of costume alterations over time",
)
st.plotly_chart(
    alteration_cost_by_type_chart(),
    alt="Bar chart comparing total alteration spend by alteration type",
)
st.plotly_chart(
    performer_workload_chart(),
    alt="Bar chart of active costume assignments per performer",
)
