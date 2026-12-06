import sqlite3

import streamlit as st

from modules.continuity import get_continuity_by_performer, get_performers


st.title("🔄 Continuity Checker")
st.write(
    "Review each performer's costume assignments by scene. Costume changes "
    "are shown for review; a change is not automatically a continuity error."
)

try:
    performers = get_performers()
    if not performers:
        st.warning("No performers are available. Initialize the database first.")
    else:
        options = [None] + performers
        selected = st.selectbox(
            "Select a performer or character/role",
            options,
            format_func=lambda item: (
                "Choose a performer..." if item is None
                else f"{item['performer_name']} — {item['role_name']}"
            ),
        )

        if selected is not None:
            rows = get_continuity_by_performer(selected["performer_id"])
            if not rows:
                st.warning(
                    f"No costume assignments found for {selected['performer_name']}."
                )
            else:
                records = [
                    {"Scene": scene, "Costume": costume, "Inventory status": status}
                    for scene, costume, status in rows
                ]
                st.dataframe(records, use_container_width=True, hide_index=True)

                distinct_costumes = {row[1] for row in rows}
                unavailable = [
                    row for row in rows if (row[2] or "Unknown").casefold() != "available"
                ]

                if len(distinct_costumes) == 1:
                    st.success(
                        f"Same costume assigned across the listed scenes: "
                        f"{next(iter(distinct_costumes))}."
                    )
                else:
                    st.info(
                        f"{len(distinct_costumes)} different costumes appear in these "
                        "assignments. Review the changes against the script/continuity "
                        "plan; changes are not automatically errors."
                    )

                if unavailable:
                    st.error(
                        "⚠ Some assigned costumes are not marked Available. "
                        "Resolve these before relying on the assignments:"
                    )
                    for scene, costume, status in unavailable:
                        st.write(f"• {scene}: {costume} — {status or 'Unknown'}")
                else:
                    st.success("All assigned costumes are marked Available in inventory.")
except (sqlite3.Error, OSError) as exc:
    st.error(f"Could not load continuity data: {exc}")
