from datetime import date
import sqlite3

import pandas as pd
import streamlit as st

from modules.alteration import add_alteration, get_alteration_details
from modules.assignment import get_performers
from modules.inventory import get_inventory_items

st.title("Alteration History")

try:
    all_records = get_alteration_details()
    costumes = get_inventory_items()
    performers = get_performers()

    if not all_records:
        st.warning("No alteration records exist in the database yet.")
    else:
        costume_names = sorted({row["costume_name"] for row in all_records})
        selected_costume = st.selectbox(
            "Select a costume to view its alteration history",
            ["All"] + costume_names,
            key="alterations_costume_select",
        )

        records = (
            all_records
            if selected_costume == "All"
            else get_alteration_details(selected_costume)
        )

        if records:
            st.success(f"Found {len(records)} alteration record(s).")
            df = pd.DataFrame(records).rename(
                columns={
                    "asset_tag": "Asset Tag",
                    "costume_name": "Costume",
                    "performer_name": "Fitted For",
                    "alteration_date": "Date",
                    "tailor_name": "Tailor",
                    "alteration_type": "Type",
                    "status": "Status",
                    "cost": "Cost ($)",
                    "remarks": "Remarks",
                }
            )[
                [
                    "Asset Tag",
                    "Costume",
                    "Fitted For",
                    "Date",
                    "Tailor",
                    "Type",
                    "Status",
                    "Cost ($)",
                    "Remarks",
                ]
            ]
            st.dataframe(
                df,
                hide_index=True,
                column_config={
                    "Cost ($)": st.column_config.NumberColumn("Cost ($)", format="$%.2f"),
                },
                alt="Costume tailoring and alteration history records",
            )
        else:
            st.info(f"No alterations found for {selected_costume}.")

    if costumes:
        with st.expander("Log a new alteration", expanded=False):
            costume_map = {
                c["costume_id"]: f"[{c['asset_tag']}] {c['costume_name']}"
                for c in costumes
            }
            performer_map = {None: "Unassigned / Stock"} | {
                p["performer_id"]: f"{p['performer_name']} ({p['role_name']})"
                for p in performers
            }
            with st.form("add_alteration_form"):
                c_id = st.selectbox(
                    "Costume",
                    options=list(costume_map),
                    format_func=lambda cid: costume_map[cid],
                )
                p_id = st.selectbox(
                    "Fitted for performer",
                    options=list(performer_map),
                    format_func=lambda pid: performer_map[pid],
                )
                tailor_name = st.text_input("Tailor name", value="Sarah Mitchell")
                alteration_type = st.selectbox(
                    "Alteration type",
                    [
                        "Sleeve Adjustment",
                        "Hem Repair",
                        "Button Replacement",
                        "Size Adjustment",
                        "Zipper Replacement",
                        "Color Touch-up",
                    ],
                )
                status = st.selectbox(
                    "Alteration status",
                    ["Requested", "In Progress", "Completed"],
                    index=2,
                )
                cost = st.number_input("Cost ($)", min_value=0.0, value=45.0, step=5.0)
                remarks = st.text_input("Remarks", placeholder="Details of tailoring work")
                submitted = st.form_submit_button("Save alteration", icon=":material/add:")

            if submitted:
                if not tailor_name.strip():
                    st.error("Please enter a tailor name.")
                else:
                    add_alteration(
                        costume_id=c_id,
                        tailor_name=tailor_name,
                        alteration_type=alteration_type,
                        alteration_date=date.today().isoformat(),
                        performer_id=p_id,
                        status=status,
                        cost=cost,
                        remarks=remarks,
                    )
                    st.success("Alteration record added.")
                    st.rerun()

except sqlite3.Error as exc:
    st.error(f"Database error: {exc}")
