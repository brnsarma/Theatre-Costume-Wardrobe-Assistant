def detect_intent(query):

    query = query.lower()
    
     # Check alteration BEFORE inventory
    if any(word in query for word in [
        "alteration", "modified", "repair history", "tailoring"
    ]):
        return "alteration"

    elif any(word in query for word in [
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
        "costume",
        "assignment",
        "assigned",
        "who wears"
    ]):
        return "assignment"

    return "unknown"