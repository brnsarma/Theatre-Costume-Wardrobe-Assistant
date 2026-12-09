from modules.intent import detect_intent
from modules.assignment import (
    get_performers,
    get_assignment,
    get_assignments_by_costume,
)
from modules.inventory import get_missing_costumes
from modules.continuity import (
    resolve_performer,
    get_continuity_by_performer,
)
from modules.conflict import detect_conflicts
from modules.alteration import get_alterations, get_all_costume_names
from modules.entity_extractor import extract_actor, extract_costume
from modules.inventory_helper import get_costume_status
from modules.llm_assistant import extract_nlu_with_llm, generate_reply_with_llm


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

                if not rows:
                    return f"❌ No scene details found for {actor}"

                seen = set()
                scene_details = []
                fallback = f"✅ Scene Details for {actor}\n\n"

                for row in rows:
                    scene = row[2]
                    costume = row[1]
                    combo = (scene, costume)
                    if combo not in seen:
                        seen.add(combo)
                        scene_details.append({"scene": scene, "costume": costume})
                        fallback += f"• {scene} → {costume}\n\n"

                return generate_reply_with_llm(
                    f"Show scene details for {actor}",
                    "assignment",
                    {"actor": actor, "scene_details": scene_details},
                    fallback,
                )

            if query_lower in negative:
                memory.clear_pending_action()
                return "Okay. Let me know if you need anything else."

            memory.clear_pending_action()

    # ==================================================
    # AVAILABILITY FOLLOW-UP
    # ==================================================

    if "is it available" in query_lower or query_lower == "available":
        assignments = memory.get_assignments()

        if len(assignments) == 0:
            last_costume = memory.get_costume()
            if last_costume:
                status = get_costume_status(last_costume)
                if status:
                    fallback = (
                        f"✅ {status[0]}\n\n"
                        f"Status: {status[1]}\n"
                        f"Location: {status[2]}"
                    )
                    return generate_reply_with_llm(
                        query,
                        "inventory",
                        {
                            "costume": status[0],
                            "status": status[1],
                            "location": status[2],
                        },
                        fallback,
                    )
            return "⚠ I don't know which costume you are referring to."

        unique_costumes = sorted({x[1] for x in assignments})

        if len(unique_costumes) == 1:
            costume = unique_costumes[0]
            memory.update_costume(costume)
            status = get_costume_status(costume)
            if not status:
                return f"❌ Could not find inventory status for {costume}."

            fallback = (
                f"✅ {status[0]}\n\n"
                f"Status: {status[1]}\n"
                f"Location: {status[2]}"
            )
            return generate_reply_with_llm(
                query,
                "inventory",
                {
                    "costume": status[0],
                    "status": status[1],
                    "location": status[2],
                },
                fallback,
            )

        response = (
            "⚠ Multiple costumes were found previously.\n\n"
            "Which costume would you like me to check?\n\n"
        )
        for costume in unique_costumes:
            response += f"• {costume}\n\n"
        return response

    # ==================================================
    # NLU: GEMINI INTENT + ENTITY EXTRACTION (WITH FALLBACK)
    # ==================================================

    performer_names = [p["performer_name"] for p in get_performers()]
    costume_names = get_all_costume_names()

    nlu = extract_nlu_with_llm(query, performer_names, costume_names, memory)
    if nlu:
        intent = nlu["intent"]
        llm_actor = nlu["performer"]
        llm_costume = nlu["costume"]
    else:
        intent = detect_intent(query)
        llm_actor = None
        llm_costume = None

    memory.update_intent(intent)

    # ==================================================
    # ASSIGNMENT
    # ==================================================

    if intent == "assignment":
        actor = llm_actor or extract_actor(query)
        costume = llm_costume or extract_costume(query)

        if actor:
            memory.update_actor(actor)
            rows = get_assignment(actor)

            if not rows:
                fallback = f"❌ No assignments found for {actor}"
                return generate_reply_with_llm(
                    query, intent, {"actor": actor, "assignments": []}, fallback
                )

            memory.update_assignments(rows)

            unique_costumes = []
            for row in rows:
                if row[1] not in unique_costumes:
                    unique_costumes.append(row[1])

            fallback = f"✅ Assignments for {actor}\n\n"
            for item in unique_costumes:
                fallback += f"• {item}\n\n"
            fallback += "\nWould you like scene details?"

            memory.set_pending_action("awaiting_scene_details", {"actor": actor})

            return generate_reply_with_llm(
                query,
                intent,
                {
                    "actor": actor,
                    "unique_costumes": unique_costumes,
                    "assignments": [{"costume": r[1], "scene": r[2]} for r in rows],
                    "follow_up_hint": "Offer to share scene-by-scene details if the user wants them.",
                },
                fallback,
            )

        if costume:
            memory.update_costume(costume)
            rows = get_assignments_by_costume(costume)

            if not rows:
                fallback = f"❌ No performer is currently assigned {costume}."
                return generate_reply_with_llm(
                    query, intent, {"costume": costume, "assignments": []}, fallback
                )

            memory.update_assignments(rows)
            fallback = f"✅ Assignments for {costume}\n\n"
            for performer_name, _, scene_name in rows:
                fallback += f"• {performer_name} — {scene_name}\n\n"

            return generate_reply_with_llm(
                query,
                intent,
                {
                    "costume": costume,
                    "assignments": [
                        {"performer": r[0], "scene": r[2]} for r in rows
                    ],
                },
                fallback,
            )

        return "⚠ Please specify a performer or costume name."

    # ==================================================
    # INVENTORY
    # ==================================================

    if (
        intent == "inventory"
        or "missing costume" in query_lower
        or "missing costumes" in query_lower
    ):
        costume = llm_costume or extract_costume(query)

        if costume and "missing" not in query_lower:
            memory.update_costume(costume)
            status = get_costume_status(costume)

            if not status:
                fallback = f"❌ Costume '{costume}' was not found in inventory."
                return generate_reply_with_llm(
                    query, intent, {"costume": costume, "found": False}, fallback
                )

            fallback = (
                f"✅ {status[0]}\n\n"
                f"Status: {status[1]}\n"
                f"Location: {status[2]}"
            )
            return generate_reply_with_llm(
                query,
                intent,
                {
                    "costume": status[0],
                    "status": status[1],
                    "location": status[2],
                },
                fallback,
            )

        rows = get_missing_costumes()
        unique_items = sorted({row[0] for row in rows})

        fallback = "⚠ Missing Costumes\n\n"
        for item in unique_items:
            fallback += f"• {item}\n\n"
        if not unique_items:
            fallback = "✅ No missing costumes in inventory."

        return generate_reply_with_llm(
            query,
            "inventory",
            {
                "missing_costumes": [
                    {"costume": r[0], "storage_location": r[1]} for r in rows
                ]
            },
            fallback,
        )

    # ==================================================
    # CONTINUITY
    # ==================================================

    if intent == "continuity":
        target_text = llm_actor or query
        resolution = resolve_performer(target_text)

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
            fallback = f"❌ No costume assignments found for {actor_name}."
            return generate_reply_with_llm(
                query, intent, {"actor": actor_name, "timeline": []}, fallback
            )

        fallback = f"✅ Continuity Report for {actor_name}\n\n"
        for scene, costume, status in rows:
            fallback += f"• {scene} → {costume} (inventory: {status})\n\n"

        distinct_costumes = sorted({row[1] for row in rows})
        unavailable = [
            {"scene": r[0], "costume": r[1], "status": r[2] or "Unknown"}
            for r in rows
            if (r[2] or "Unknown").casefold() != "available"
        ]

        return generate_reply_with_llm(
            query,
            intent,
            {
                "actor": actor_name,
                "role": performer.get("role_name"),
                "timeline": [
                    {"scene": r[0], "costume": r[1], "inventory_status": r[2]}
                    for r in rows
                ],
                "distinct_costume_count": len(distinct_costumes),
                "unavailable_items": unavailable,
            },
            fallback,
        )

    # ==================================================
    # ALTERATION
    # ==================================================

    if intent == "alteration":
        costume = llm_costume or extract_costume(query) or memory.get_costume()

        if costume is None:
            return "⚠ Please specify a costume name."

        memory.update_costume(costume)
        rows = get_alterations(costume)

        if not rows:
            fallback = f"❌ No alteration records found for {costume}."
            return generate_reply_with_llm(
                query, intent, {"costume": costume, "alterations": []}, fallback
            )

        fallback = f"✅ Alteration History for {costume}\n\n"
        for row in rows:
            fallback += (
                f"Date: {row[0]}\n"
                f"Tailor: {row[1]}\n"
                f"Type: {row[2]}\n"
                f"Notes: {row[3]}\n\n"
            )

        return generate_reply_with_llm(
            query,
            intent,
            {
                "costume": costume,
                "alterations": [
                    {
                        "date": r[0],
                        "tailor": r[1],
                        "type": r[2],
                        "notes": r[3],
                    }
                    for r in rows
                ],
            },
            fallback,
        )

    # ==================================================
    # CONFLICTS
    # ==================================================

    if intent == "conflict":
        rows = detect_conflicts()

        if not rows:
            fallback = "✅ No costume conflicts detected."
            return generate_reply_with_llm(
                query, intent, {"conflicts": []}, fallback
            )

        fallback = "⚠ Conflicts Detected\n\n"
        for row in rows:
            fallback += (
                f"Costume {row[0]} in Scene {row[1]} assigned {row[2]} times\n\n"
            )

        return generate_reply_with_llm(
            query,
            intent,
            {
                "conflicts": [
                    {"costume_id": r[0], "scene_id": r[1], "assignment_count": r[2]}
                    for r in rows
                ]
            },
            fallback,
        )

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
