from modules.intent import detect_intent

def test_assignment_intent():

    assert detect_intent(
        "show assignment"
    ) == "assignment"

def test_inventory_intent():

    assert detect_intent(
        "show missing costumes"
    ) == "inventory"

def test_conflict_intent():

    assert detect_intent(
        "check conflict"
    ) == "conflict"