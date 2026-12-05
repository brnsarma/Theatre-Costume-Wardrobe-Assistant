from modules.memory import (
    ConversationMemory
)

def test_memory():

    memory = ConversationMemory()

    memory.update_actor(
        "Emma"
    )

    assert (
        memory.get_actor()
        == "Emma"
    )