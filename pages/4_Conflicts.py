import sqlite3

import pandas as pd
import streamlit as st

from modules.assignment import get_assignment_size_mismatches
from modules.conflict import detect_detailed_conflicts

st.title("Conflict & Fit Detector")

try:
    st.subheader("Double-Booked Costume Conflicts")
    conflicts = detect_detailed_conflicts()

    if not conflicts:
        st.success("No double-booked costume conflicts detected.")
    else:
        st.error(
            "Conflicts found: the following costumes are assigned to multiple performers in the same scene."
        )
        conflict_df = pd.DataFrame(conflicts).rename(
            columns={
                "asset_tag": "Asset Tag",
                "costume_name": "Costume Name",
                "scene_name": "Scene Name",
                "conflict_count": "Times Assigned",
                "performers": "Performers Involved",
            }
        )[["Asset Tag", "Costume Name", "Scene Name", "Times Assigned", "Performers Involved"]]
        st.dataframe(
            conflict_df,
            hide_index=True,
            alt="Double-booked costume assignments within the same scene",
        )

    st.subheader("Performer & Costume Size Mismatches")
    mismatches = get_assignment_size_mismatches()
    if not mismatches:
        st.success("All active costume assignments match the performer's recorded size.")
    else:
        st.warning(
            f"Found {len(mismatches)} active assignment(s) where performer and costume sizes differ."
        )
        mismatch_df = pd.DataFrame(mismatches).rename(
            columns={
                "performer_name": "Performer",
                "role_name": "Role",
                "performer_size": "Performer Size",
                "asset_tag": "Asset Tag",
                "costume_name": "Costume",
                "costume_size": "Costume Size",
                "scene_name": "Scene",
                "assignment_status": "Status",
            }
        )
        st.dataframe(
            mismatch_df,
            hide_index=True,
            alt="Active assignments where performer size differs from costume size",
        )

except sqlite3.Error as exc:
    st.error(f"Database error: {exc}")
