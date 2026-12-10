import sqlite3

import pandas as pd
import streamlit as st

from modules.assignment import get_assignment_details_by_performer, get_performers

st.title("Costume Assignments")
st.write(
    "Review costume assignments, character roles, asset tags, and performer size fits across scenes."
)

try:
    performers = get_performers()

    if not performers:
        st.warning("No performers are in the database. Please initialize the database.")
    else:
        performer_labels = {
            performer["performer_id"]: (
                f"{performer['performer_name']} — {performer['role_name']}"
                + (f" (Size {performer['size']})" if performer.get("size") else "")
            )
            for performer in performers
        }

        st.caption(f"Loaded {len(performers)} performers from the database.")

        selected_id = st.selectbox(
            "Select a performer or character/role",
            options=list(performer_labels),
            format_func=lambda performer_id: performer_labels[performer_id],
            index=None,
            placeholder="Choose a performer...",
            key="assignments_performer_select",
        )

        if selected_id is not None:
            selected_name = next(
                performer["performer_name"]
                for performer in performers
                if performer["performer_id"] == selected_id
            )

            rows = get_assignment_details_by_performer(selected_id)

            if not rows:
                st.warning(f"No assignments found for {selected_name}.")
            else:
                st.success(f"Found {len(rows)} assignment(s) for {selected_name}.")

                df = pd.DataFrame(
                    [
                        {
                            "Role": row["role_name"],
                            "Scene": row["scene_name"],
                            "Act": row["act_number"],
                            "Asset Tag": row["asset_tag"],
                            "Costume": row["costume_name"],
                            "Performer Size": row["performer_size"],
                            "Costume Size": row["costume_size"],
                            "Size Fit": row["size_match"],
                            "Inventory": row["inventory_status"],
                            "Assignment Status": row["assignment_status"],
                        }
                        for row in rows
                    ]
                )
                st.dataframe(
                    df,
                    hide_index=True,
                    alt=f"Costume assignments and size fit details for {selected_name}",
                )

                mismatches = [r for r in rows if r["size_match"].startswith("Mismatch")]
                if mismatches:
                    st.warning(
                        f"{len(mismatches)} assignment(s) have a performer-to-costume size mismatch "
                        "and may require tailoring."
                    )

except (sqlite3.Error, OSError) as exc:
    st.error(f"Could not load assignment data: {exc}")
