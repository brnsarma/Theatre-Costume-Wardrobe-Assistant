import sqlite3

import pandas as pd
import streamlit as st

from modules.inventory import (
    get_inventory_items,
    get_inventory_logs,
    update_costume_status,
)

st.title("Costume Inventory & Audit Log")

try:
    all_items = get_inventory_items()
    if not all_items:
        st.warning("The costume inventory is currently empty.")
    else:
        col1, col2 = st.columns(2)
        with col1:
            status = st.selectbox(
                "Filter by status",
                ["All", "Available", "In Use", "Missing", "Repair", "Retired"],
                key="inventory_status_filter",
            )
        with col2:
            condition = st.selectbox(
                "Filter by condition grade",
                ["All", "New", "Good", "Fair", "Damaged"],
                key="inventory_condition_filter",
            )

        filtered_items = get_inventory_items(status=status, condition_grade=condition)

        if not filtered_items:
            st.info(f"No costumes found matching status '{status}' and condition '{condition}'.")
        else:
            st.success(f"Showing {len(filtered_items)} costume(s).")
            df = pd.DataFrame(filtered_items).rename(
                columns={
                    "costume_id": "ID",
                    "asset_tag": "Asset Tag",
                    "costume_name": "Costume Name",
                    "category": "Category",
                    "size": "Size",
                    "color": "Color",
                    "condition_grade": "Condition",
                    "status": "Status",
                    "storage_location": "Storage Location",
                    "estimated_value": "Estimated Value ($)",
                }
            )
            st.dataframe(
                df,
                hide_index=True,
                column_config={
                    "Estimated Value ($)": st.column_config.NumberColumn(
                        "Estimated Value ($)", format="$%.2f"
                    ),
                },
                alt="Filtered costume inventory with asset tags, condition grades, and locations",
            )

        with st.expander("Update costume status & record audit log", expanded=False):
            costume_choices = {
                item["costume_id"]: f"[{item['asset_tag']}] {item['costume_name']} ({item['status']})"
                for item in all_items
            }
            with st.form("update_inventory_status_form"):
                selected_costume_id = st.selectbox(
                    "Costume",
                    options=list(costume_choices),
                    format_func=lambda cid: costume_choices[cid],
                )
                new_status = st.selectbox(
                    "New status",
                    ["Available", "In Use", "Missing", "Repair", "Retired"],
                )
                performed_by = st.text_input("Recorded by", value="Wardrobe Manager")
                notes = st.text_input("Audit notes", placeholder="Reason for status update")
                submitted = st.form_submit_button("Update status", icon=":material/save:")

            if submitted:
                prev_status, costume_name = update_costume_status(
                    selected_costume_id,
                    new_status,
                    performed_by=performed_by,
                    notes=notes,
                )
                st.success(
                    f"Updated {costume_name} from {prev_status} to {new_status} and logged to inventory_log."
                )
                st.rerun()

        st.subheader("Recent Inventory Audit Log")
        logs = get_inventory_logs(limit=30)
        if not logs:
            st.info("No inventory audit entries recorded yet.")
        else:
            log_df = pd.DataFrame(logs).rename(
                columns={
                    "log_id": "Log ID",
                    "asset_tag": "Asset Tag",
                    "costume_name": "Costume",
                    "action_type": "Action",
                    "previous_status": "Previous Status",
                    "new_status": "New Status",
                    "action_date": "Date",
                    "performed_by": "Recorded By",
                    "notes": "Notes",
                }
            )
            st.dataframe(
                log_df,
                hide_index=True,
                alt="Inventory audit history showing status transitions and check-in/out actions",
            )

except (sqlite3.Error, ValueError) as exc:
    st.error(f"Database error: {exc}")
