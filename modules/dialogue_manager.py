"""Conversational dialogue manager routing user queries across wardrobe modules."""

from modules.alteration import get_alteration_details
from modules.assignment import (
    get_assignment,
    get_assignments_by_performer,
    resolve_performer as resolve_assignment_performer,
)
from modules.conflict import detect_detailed_conflicts
from modules.continuity import (
    get_continuity_by_performer,
    get_continuity_timeline_details,
    resolve_performer as resolve_continuity_performer,
)
from modules.entity_extractor import extract_costume
from modules.intent import detect_intent
from modules.inventory import (
    get_costumes_by_status,
    get_inventory_items,
    get_missing_costumes,
)
from modules.inventory_helper import get_costume_details, get_costume_status


def _handle_inventory_query(query: str) -> str:
    """Handle inventory status, missing, repair, storage, and availability queries."""
    query_lower = query.lower().strip()

    if any(term in query_lower for term in ("missing", "lost", "unaccounted")):
        rows = get_missing_costumes()
        if not rows:
            return "✅ No missing costumes right now."
        response = "⚠ Missing Costumes\n\n"
        for costume_name, location in rows:
            response += f"• {costume_name} ({location})\n\n"
        return response

    if any(term in query_lower for term in ("repair", "damaged", "broken", "torn")):
        rows = get_costumes_by_status("Repair")
        if not rows:
            return "✅ No costumes are currently marked for repair."
        response = "🔧 Costumes Under Repair\n\n"
        for costume_name, location, asset_tag in rows:
            tag = f"[{asset_tag}] " if asset_tag else ""
            response += f"• {tag}{costume_name} ({location})\n\n"
        return response

    costume = extract_costume(query)
    if costume:
        details = get_costume_details(costume)
        if not details:
            return f"❌ No inventory record found for {costume}."
        tag = f" ({details['asset_tag']})" if details.get("asset_tag") else ""
        size = f"Size: {details['size']}\n" if details.get("size") else ""
        return (
            f"✅ {details['costume_name']}{tag}\n\n"
            f"Status: {details['status']}\n"
            f"Condition: {details['condition_grade']}\n"
            f"{size}"
            f"Location: {details['storage_location']}"
        )

    if "in use" in query_lower:
        items = get_inventory_items(status="In Use")
        if not items:
            return "ℹ No costumes are currently checked out (In Use)."
        response = "🎭 Costumes In Use\n\n"
        for item in items:
            response += f"• [{item['asset_tag']}] {item['costume_name']} ({item['storage_location']})\n\n"
        return response

    items = get_inventory_items()
    if not items:
        return "⚠ The costume inventory is empty."

    counts: dict[str, int] = {}
    for item in items:
        counts[item["status"]] = counts.get(item["status"], 0) + 1

    summary = ", ".join(f"{status}: {count}" for status, count in sorted(counts.items()))
    response = f"📦 Inventory Summary ({len(items)} costumes — {summary})\n\n"
    for item in items[:10]:
        response += (
            f"• [{item['asset_tag']}] {item['costume_name']} — "
            f"{item['status']} ({item['condition_grade']}, {item['storage_location']})\n\n"
        )
    if len(items) > 10:
        response += f"...and {len(items) - 10} more. Visit the Inventory page for full filtering."
    return response


def _handle_performer_query() -> str:
    """Fetch and list all performers from the database."""
    try:
        # Import here to avoid circular import at startup
        from modules.database import get_connection
        
        conn = get_connection()
        cursor = conn.cursor()
        
        # Join performers and roles to get the role_name
        cursor.execute("""
            SELECT p.performer_name, r.role_name 
            FROM performers p
            LEFT JOIN roles r ON p.role_id = r.role_id
            ORDER BY p.performer_name
        """)
        rows = cursor.fetchall()
        conn.close()

        if not rows:
            return "⚠ No performers found in the database."

        response = "🎭 Performers in the Production\n\n"
        for name, role in rows:
            role_text = f" as {role}" if role else ""
            response += f"• {name}{role_text}\n"
        return response
    except Exception as e:
        return f"❌ Error fetching performers: {str(e)}"


def process_query(query: str, memory) -> str:
    """Process a single conversational turn using intent, entity extraction, and memory."""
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
                    return f"❌ No scene details found for {actor}"

                response = f"✅ Scene Details for {actor}\n\n"
                seen = set()
                for row in rows:
                    scene = row[2]
                    costume = row[1]
                    combo = (scene, costume)
                    if combo not in seen:
                        seen.add(combo)
                        response += f"• {scene} → {costume}\n\n"
                return response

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
            return "⚠ I don't know which costume you are referring to."

        if len(assignments) == 1:
            costume = assignments[0][1]
            status = get_costume_status(costume)
            if not status:
                return f"❌ No inventory record found for {costume}."
            return f"✅ {status[0]}\n\nStatus: {status[1]}\nLocation: {status[2]}"

        response = (
            "⚠ Multiple costumes were found previously.\n\n"
            "Which costume would you like me to check?\n\n"
        )
        for costume in sorted({x[1] for x in assignments}):
            response += f"• {costume}\n\n"
        return response

    # ==================================================
    # INTENT CLASSIFICATION & ROUTING
    # ==================================================
    intent = detect_intent(query)
    memory.update_intent(intent)

    if intent == "assignment":
        resolution = resolve_assignment_performer(query)

        if resolution["status"] == "missing":
            return "⚠ Please specify a performer name."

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
                "❌ I couldn't find a performer or character matching that name. "
                "Please check the spelling or choose a listed performer."
            )

        performer = resolution["performer"]
        actor = performer["performer_name"]
        memory.update_actor(actor)

        rows = get_assignments_by_performer(performer["performer_id"])
        if len(rows) == 0:
            return f"❌ No assignments found for {actor}"

        memory.update_assignments(rows)

        response = f"✅ Assignments for {actor} ({performer['role_name']})\n\n"
        unique_costumes = []
        for row in rows:
            if row[1] not in unique_costumes:
                unique_costumes.append(row[1])

        for costume in unique_costumes:
            response += f"• {costume}\n\n"

        response += "\nWould you like scene details?"
        memory.set_pending_action("awaiting_scene_details", {"actor": actor})
        return response

    if intent == "inventory":
        return _handle_inventory_query(query)

    if intent == "continuity":
        resolution = resolve_continuity_performer(query)

        if resolution["status"] == "missing":
            actor_name = memory.get_actor()
            if actor_name:
                resolution = resolve_continuity_performer(actor_name)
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

        timeline_details = get_continuity_timeline_details(performer["performer_id"])
        flagged = [item for item in timeline_details if item["review_status"] == "Flagged"]
        if flagged:
            response += f"⚠ {len(flagged)} scene(s) flagged in continuity_reviews.\n\n"

        unavailable = [row for row in rows if (row[2] or "Unknown").casefold() != "available"]
        if unavailable:
            response += "⚠ Assigned costumes not marked Available:\n"
            for scene, costume, status in unavailable:
                response += f"• {scene}: {costume} — {status or 'Unknown'}\n"
        else:
            response += "✅ All assigned costumes are marked Available in inventory."

        return response

    if intent == "alteration":
        costume = extract_costume(query)
        if costume is None:
            return "⚠ Please specify a costume name."

        memory.update_costume(costume)
        rows = get_alteration_details(costume)
        if len(rows) == 0:
            return f"❌ No alteration records found for {costume}."

        response = f"✅ Alteration History for {costume}\n\n"
        for row in rows:
            tag = f"[{row['asset_tag']}] " if row.get("asset_tag") else ""
            response += (
                f"Date: {row['alteration_date']}\n"
                f"Costume: {tag}{row['costume_name']}\n"
                f"Fitted For: {row['performer_name']}\n"
                f"Tailor: {row['tailor_name']}\n"
                f"Type: {row['alteration_type']} ({row['status']}, ${row['cost']:.2f})\n"
                f"Notes: {row['remarks']}\n\n"
            )
        return response

    if intent == "conflict":
        rows = detect_detailed_conflicts()
        if len(rows) == 0:
            return "✅ No costume conflicts detected."

        response = "⚠ Conflicts Detected\n\n"
        for row in rows:
            tag = f"[{row['asset_tag']}] " if row.get("asset_tag") else ""
            response += (
                f"• {tag}{row['costume_name']} in {row['scene_name']} "
                f"assigned {row['conflict_count']} times ({row['performers']})\n\n"
            )
        return response

    if intent == "performer":
        return _handle_performer_query()

    return (
        "I didn't understand that request.\n\n"
        "Examples:\n"
        "• Show assignments for Emma Johnson\n"
        "• Show missing costumes\n"
        "• Who are the performers?\n"
        "• Check continuity for Emma Johnson\n"
        "• Show alterations for Royal Velvet Gown"
    )