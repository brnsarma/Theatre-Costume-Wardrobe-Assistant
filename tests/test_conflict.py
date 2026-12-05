from modules.conflict import (
    detect_conflicts
)

def test_conflict_engine():

    result = detect_conflicts()

    assert isinstance(
        result,
        list
    )