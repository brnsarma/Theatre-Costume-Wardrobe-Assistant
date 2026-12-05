def detect_intent(query):

    query = query.lower()

    if any(word in query for word in [
        "missing",        
        "inventory",
        "available",
        "repair"
    ]):
        return "inventory"

    elif any(word in query for word in [
        "conflict",
        "duplicate",
        "overlap"
    ]):
        return "conflict"

    elif "continuity" in query:
        return "continuity"

    elif any(word in query for word in [
        "alteration",
        "modified",
        "repair history"
    ]):
        return "alteration"

    elif any(word in query for word in [
        "assignment",
        "assigned",
        "who wears"
    ]):
        return "assignment"

    return "unknown"