from modules.intent import detect_intent
from modules.assignment import resolve_performer, get_assignments_by_performer, get_assignment
from modules.inventory import get_missing_costumes
from modules.continuity import resolve_performer, get_continuity_by_performer, verify_continuity
from modules.conflict import detect_conflicts
from modules.alteration import get_alterations

from modules.entity_extractor import (
    extract_actor,
    extract_costume
)

from modules.inventory_helper import (
    get_costume_status
)


def process_query(query, memory):

    query_lower = query.lower().strip()

    # ==================================================
    # PENDING CONFIRMATION HANDLER (must be first)
    # ==================================================

    pending = memory.get_pending_action()

    if pending:

        action_type = pending["type"]
        data = pending["data"]

        if action_type == "awaiting_scene_details":

            affirmative = ("yes", "y", "yeah", "yep", "sure", "ok", "okay")
            negative = ("no", "n", "nope", "nah")

            if query_lower in affirmative:

                memory.clear_pending_action()

                actor = data.get("actor")

                rows = get_assignment(actor)

                if len(rows) == 0:
                    return (
                        f"❌ No scene details found "
                        f"for {actor}"
                    )

                response = (
                    f"✅ Scene Details for "
                    f"{actor}\n\n"
                )

                # Track unique scene + costume combinations
                seen = set()

                for row in rows:

                    scene = row[2]
                    costume = row[1]

                    combo = (scene, costume)

                    if combo not in seen:

                        seen.add(combo)

                        # Added \n\n for proper Streamlit line breaks
                        response += (
                            f"• {scene} "
                            f"→ "
                            f"{costume}\n\n"
                        )

                return response

            if query_lower in negative:

                memory.clear_pending_action()

                return (
                    "Okay. Let me know if you need "
                    "anything else."
                )

            # Unrecognized reply → clear and continue normal processing
            memory.clear_pending_action()

    # ==================================================
    # AVAILABILITY FOLLOW-UP
    # ==================================================

    if (
        "is it available" in query_lower
        or query_lower == "available"
    ):

        assignments = memory.get_assignments()

        if len(assignments) == 0:

            return (
                "⚠ I don't know which costume "
                "you are referring to."
            )

        if len(assignments) == 1:

            costume = assignments[0][1]

            status = get_costume_status(costume)

            return (
                f"✅ {status[0]}\n\n"
                f"Status: {status[1]}\n"
                f"Location: {status[2]}"
            )

        response = (
            "⚠ Multiple costumes were "
            "found previously.\n\n"
            "Which costume would you like "
            "me to check?\n\n"
        )

        unique_costumes = list(
            set(x[1] for x in assignments)
        )

        for costume in unique_costumes:

            response += f"• {costume}\n\n"

        return response

    # ==================================================
    # ASSIGNMENT
    # ==================================================

    intent = detect_intent(query)

    if intent == "assignment":

        actor = extract_actor(query)

        if actor is None:

            return (
                "⚠ Please specify "
                "a performer name."
            )

        memory.update_actor(actor)

        rows = get_assignment(actor)

        if len(rows) == 0:

            return (
                f"❌ No assignments found "
                f"for {actor}"
            )

        memory.update_assignments(rows)

        response = (
            f"✅ Assignments for "
            f"{actor}\n\n"
        )

        unique_costumes = []

        for row in rows:

            if row[1] not in unique_costumes:

                unique_costumes.append(row[1])

        for costume in unique_costumes:

            response += f"• {costume}\n\n"

        response += (
            "\nWould you like "
            "scene details?"
        )

        # Register pending action so the next "yes" works
        memory.set_pending_action(
            "awaiting_scene_details",
            {"actor": actor}
        )

        return response

    # ==================================================
    # INVENTORY
    # ==================================================

    if (
        "missing costume" in query_lower
        or "missing costumes" in query_lower
    ):

        rows = get_missing_costumes()

        response = "⚠ Missing Costumes\n\n"

        unique_items = set()

        for row in rows:
            unique_items.add(row[0])

        for item in sorted(unique_items):
            response += f"• {item}\n\n"

        return response

    # ==================================================
    # CONTINUITY
    # ==================================================

    if intent == "continuity":
        resolution = resolve_performer(query)

        if resolution["status"] == "missing":
            actor_name = memory.get_actor()
            if actor_name:
                resolution = resolve_performer(actor_name)
            else:
                return (
                    "⚠ Which performer or character should I check? "
                    "Please provide a name or role."
                )

        if resolution["status"] == "ambiguous":
            choices = ", ".join(
                f"{item['performer_name']} ({item['role_name']})"
                for item in resolution["candidates"]
            )
            return (
                f"⚠ I found more than one match: {choices}. "
                "Please specify the performer's full name."
            )

        if resolution["status"] == "not_found":
            return (
                "❌ I couldn't find a performer or character matching that "
                "name. Please check the spelling or choose a listed performer."
            )

        performer = resolution["performer"]
        actor_name = performer["performer_name"]
        memory.update_actor(actor_name)
        rows = get_continuity_by_performer(performer["performer_id"])

        if not rows:
            return f"❌ No costume assignments found for {actor_name}."

        response = f"✅ Continuity Report for {actor_name}\n\n"
        for scene, costume, status in rows:
            response += f"• {scene} → {costume} (inventory: {status})\n\n"

        distinct_costumes = {row[1] for row in rows}
        if len(distinct_costumes) > 1:
            response += (
                f"ℹ {len(distinct_costumes)} different costumes are assigned. "
                "Review the changes against the script; a costume change is not "
                "automatically a continuity error.\n\n"
            )

        unavailable = [row for row in rows if (row[2] or "Unknown").casefold() != "available"]
        if unavailable:
            response += "⚠ Assigned costumes not marked Available:\n"
            for scene, costume, status in unavailable:
                response += f"• {scene}: {costume} — {status or 'Unknown'}\n"
        else:
            response += "✅ All assigned costumes are marked Available in inventory."

        return response

    # ==================================================
    # ALTERATION
    # ==================================================

    if intent == "alteration":

        costume = extract_costume(query)

        if costume is None:

            return (
                "⚠ Please specify "
                "a costume name."
            )

        rows = get_alterations(costume)

        if len(rows) == 0:

            return "❌ No alteration records found."

        response = "✅ Alteration History\n\n"

        for row in rows:

            response += (
                f"Date: {row[0]}\n"
                f"Tailor: {row[1]}\n"
                f"Type: {row[2]}\n"
                f"Notes: {row[3]}\n\n"
            )

        return response

    # ==================================================
    # CONFLICTS
    # ==================================================

    if intent == "conflict":

        rows = detect_conflicts()

        if len(rows) == 0:

            return "✅ No costume conflicts detected."

        response = "⚠ Conflicts Detected\n\n"

        for row in rows:

            response += (
                f"Costume "
                f"{row[0]} "
                f"in Scene "
                f"{row[1]} "
                f"assigned "
                f"{row[2]} times\n\n"
            )

        return response

    # ==================================================
    # FALLBACK
    # ==================================================

    return (
        "I didn't understand that request.\n\n"
        "Examples:\n"
        "• Show assignments for Emma Johnson\n"
        "• Show missing costumes\n"
        "• Check continuity for Emma Johnson\n"
        "• Show alterations for Royal Velvet Gown"
    )
