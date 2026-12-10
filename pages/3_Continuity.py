from datetime import date
import sqlite3

import pandas as pd
import streamlit as st

from modules.continuity import (
    get_continuity_timeline_details,
    get_performers,
    upsert_continuity_review,
)

st.title("Continuity Checker")
st.write(
    "Review each performer's costume timeline ordered by scene sequence, inspect quick-change "
    "requirements, and record scene-level continuity sign-offs."
)

try:
    performers = get_performers()
    if not performers:
        st.warning("No performers are in the database. Please initialize the database.")
    else:
        performer_labels = {
            performer["performer_id"]: (
                f"{performer['performer_name']} — {performer['role_name']}"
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
            key="continuity_performer_select",
        )

        if selected_id is not None:
            selected_name = next(
                performer["performer_name"]
                for performer in performers
                if performer["performer_id"] == selected_id
            )
            timeline = get_continuity_timeline_details(selected_id)

            if not timeline:
                st.warning(f"No costume assignments found for {selected_name}.")
            else:
                df = pd.DataFrame(
                    [
                        {
                            "Order": row["scene_order"],
                            "Act": row["act_number"],
                            "Scene": row["scene_name"],
                            "Quick Change": row["quick_change_required"],
                            "Asset Tag": row["asset_tag"],
                            "Costume": row["costume_name"],
                            "Inventory Status": row["inventory_status"],
                            "Review Status": row["review_status"],
                            "Notes": row["review_notes"],
                        }
                        for row in timeline
                    ]
                )
                st.dataframe(
                    df,
                    hide_index=True,
                    alt=f"Scene-by-scene costume continuity timeline for {selected_name}",
                )

                distinct_costumes = {row["costume_name"] for row in timeline}
                if len(distinct_costumes) == 1:
                    st.success(
                        f"Same costume assigned across the listed scenes: {next(iter(distinct_costumes))}."
                    )
                else:
                    st.info(
                        f"{len(distinct_costumes)} different costumes appear in these assignments. "
                        "Review them against the script; a costume change is not automatically a continuity error."
                    )

                unavailable = [
                    row for row in timeline
                    if (row["inventory_status"] or "Unknown").casefold() != "available"
                ]
                if unavailable:
                    st.warning("Some assigned costumes are not marked Available:")
                    for row in unavailable:
                        st.write(
                            f"• {row['scene_name']}: {row['costume_name']} — {row['inventory_status']}"
                        )
                else:
                    st.success("All assigned costumes are marked Available in inventory.")

                with st.expander("Record continuity sign-off", expanded=False):
                    scene_options = {
                        row["scene_id"]: f"{row['scene_name']} ({row['costume_name']})"
                        for row in timeline
                    }
                    with st.form("continuity_review_form"):
                        review_scene_id = st.selectbox(
                            "Scene",
                            options=list(scene_options),
                            format_func=lambda sid: scene_options[sid],
                        )
                        review_status = st.selectbox(
                            "Review status",
                            ["Verified", "Flagged", "Pending"],
                        )
                        reviewed_by = st.text_input("Reviewed by", value="Continuity Lead")
                        review_notes = st.text_input(
                            "Review notes",
                            placeholder="Optional verification or discrepancy notes",
                        )
                        saved = st.form_submit_button("Save review", icon=":material/check:")

                    if saved:
                        expected_costume = next(
                            row["costume_id"]
                            for row in timeline
                            if row["scene_id"] == review_scene_id
                        )
                        upsert_continuity_review(
                            performer_id=selected_id,
                            scene_id=review_scene_id,
                            expected_costume_id=expected_costume,
                            review_status=review_status,
                            reviewed_by=reviewed_by,
                            review_date=date.today().isoformat(),
                            notes=review_notes,
                        )
                        st.success("Continuity review saved.")
                        st.rerun()

except (sqlite3.Error, OSError) as exc:
    st.error(f"Could not load continuity data: {exc}")
