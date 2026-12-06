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
        )

        if selected_id is not None:
            selected_name = next(
                performer["performer_name"]
                for performer in performers
                if performer["performer_id"] == selected_id
            )
            rows = get_continuity_by_performer(selected_id)

            if not rows:
                st.warning(f"No costume assignments found for {selected_name}.")
            else:
                st.dataframe(
                    [
                        {"Scene": scene, "Costume": costume, "Inventory status": status}
                        for scene, costume, status in rows
                    ],
                    use_container_width=True,
                    hide_index=True,
                )

                distinct_costumes = {row[1] for row in rows}
                if len(distinct_costumes) == 1:
                    st.success(
                        "Same costume assigned across the listed scenes: "
                        f"{next(iter(distinct_costumes))}."
                    )
                else:
                    st.info(
                        f"{len(distinct_costumes)} different costumes appear in these "
                        "assignments. Review them against the script; a costume "
                        "change is not automatically a continuity error."
                    )

                unavailable = [
                    row for row in rows
                    if (row[2] or "Unknown").casefold() != "available"
                ]
                if unavailable:
                    st.warning("Some assigned costumes are not marked Available:")
                    for scene, costume, status in unavailable:
                        st.write(f"• {scene}: {costume} — {status or 'Unknown'}")
                else:
                    st.success("All assigned costumes are marked Available in inventory.")
except (sqlite3.Error, OSError) as exc:
    st.error(f"Could not load continuity data: {exc}")
