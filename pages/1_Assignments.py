import sqlite3
import streamlit as st

from modules.assignment import get_assignments_by_performer
from modules.continuity import get_performers

st.title("🎭 Costume Assignments")

st.write(
    "Review costume assignments for each performer across scenes."
)

try:
    performers = get_performers()

    if not performers:
        st.warning(
            "No performers are in the database. Please initialize the database."
        )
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
        )

        if selected_id is not None:
            selected_name = next(
                performer["performer_name"]
                for performer in performers
                if performer["performer_id"] == selected_id
            )

            rows = get_assignments_by_performer(selected_id)

            if not rows:
                st.warning(
                    f"No assignments found for {selected_name}."
                )
            else:
                st.success(
                    f"Found {len(rows)} assignment(s) for {selected_name}."
                )

                st.dataframe(
                    [
                        {
                            "Performer": performer,
                            "Costume": costume,
                            "Scene": scene,
                        }
                        for performer, costume, scene in rows
                    ],
                    use_container_width=True,
                    hide_index=True,
                )

except (sqlite3.Error, OSError) as exc:
    st.error(f"Could not load assignment data: {exc}")