from modules.inventory import (
    get_missing_costumes
)

def test_missing_costumes():

    result = get_missing_costumes()

    assert isinstance(
        result,
        list
    )