from modules.assignment import (
    get_assignment
)


def test_actor_exists():

    result = get_assignment(
        "Emma Johnson"
    )

    assert len(result) > 0


def test_invalid_actor():

    result = get_assignment(
        "UnknownActor"
    )

    assert result == []
