import streamlit as st

from modules.analytics import (
    costume_status_chart,
    assignment_by_scene_chart,
    alteration_trend_chart,
    performer_workload_chart,
    costume_categories_chart
)

st.title("📊 Theatre Analytics Dashboard")

st.plotly_chart(
    costume_status_chart(),
    use_container_width=True
)

st.plotly_chart(
    assignment_by_scene_chart(),
    use_container_width=True
)

st.plotly_chart(
    costume_categories_chart(),
    use_container_width=True
)

st.plotly_chart(
    alteration_trend_chart(),
    use_container_width=True
)

st.plotly_chart(
    performer_workload_chart(),
    use_container_width=True
)