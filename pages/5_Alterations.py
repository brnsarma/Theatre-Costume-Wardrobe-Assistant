import sqlite3
from datetime import date

import pandas as pd
import streamlit as st

from modules.alteration import (
    COMMON_ALTERATION_TYPES,
    AlterationError,
    add_alteration,
    get_all_costume_names,
    get_alteration_history,
    get_alteration_summary,
    get_costumes_with_alterations,
)
from modules.logger import get_logger

logger = get_logger("pages.alterations")

st.title("✂️ Alteration History")

try:
    # ---------- Overall summary ----------
    overall = get_alteration_summary()

    col1, col2, col3 = st.columns(3)
    col1.metric("Total Alterations", overall["total"])
    col2.metric("Latest Alteration", overall["latest_date"] or "—")
    top_tailor = next(iter(overall["by_tailor"]), "—")
    col3.metric("Busiest Tailor", top_tailor)

    st.divider()

    # ---------- History viewer ----------
    costume_list = get_costumes_with_alterations()

    if not costume_list:
        st.warning("⚠ No alteration records exist in the database yet.")
    else:
        selected_costume = st.selectbox(
            "Select a Costume to view its Alteration History",
            costume_list,
        )

        history = get_alteration_history(selected_costume)

        if history:
            df = pd.DataFrame(history).rename(
                columns={
                    "date": "Date",
                    "tailor": "Tailor",
                    "type": "Type",
                    "remarks": "Remarks",
                }
            )

            st.success(
                f"✅ Found {len(df)} alteration(s) for **{selected_costume}**."
            )
            st.dataframe(df, width="stretch", hide_index=True)
        else:
            st.info(f"ℹ️ No alterations found for {selected_costume}.")

    # ---------- Add a new alteration ----------
    with st.expander("➕ Record a new alteration"):
        with st.form("add_alteration_form", clear_on_submit=True):
            costume = st.selectbox("Costume", get_all_costume_names())
            tailor = st.text_input("Tailor name")
            alt_type = st.selectbox("Alteration type", COMMON_ALTERATION_TYPES)
            alt_date = st.date_input("Date", value=date.today(), max_value=date.today())
            remarks = st.text_area("Remarks (optional)")

            submitted = st.form_submit_button("Save alteration")

        if submitted:
            try:
                new_id = add_alteration(costume, tailor, alt_type, remarks, alt_date)
                st.toast(f"Alteration #{new_id} saved for {costume}", icon="✅")
                st.rerun()
            except AlterationError as exc:
                st.error(f"⚠ {exc}")

except sqlite3.Error as exc:
    logger.exception("Alterations page failed")
    st.error(f"Database error: {exc}")
