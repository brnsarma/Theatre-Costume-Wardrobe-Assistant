from modules.alteration import (
    get_alterations
)

def test_alteration_history():

    result = get_alterations(
        "Royal Coat"
    )

    assert isinstance(
        result,
        list
    )