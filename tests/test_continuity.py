from modules.continuity import (
    verify_continuity
)

def test_continuity_lookup():

    data = verify_continuity(
        "Actor_2"
    )

    assert len(data) > 0