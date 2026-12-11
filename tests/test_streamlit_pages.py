from pathlib import Path

from streamlit.testing.v1 import AppTest

ROOT_DIR = Path(__file__).resolve().parent.parent


def test_home_and_pages_render_without_errors():
    at = AppTest.from_file(ROOT_DIR / "app.py", default_timeout=120).run()
    assert not at.exception
    assert len(at.metric) == 5

    for page_path in [
        "pages/0_Wardrobe_Assistant_Chat.py",
        "pages/1_Assignments.py",
        "pages/2_Inventory.py",
        "pages/3_Continuity.py",
        "pages/4_Conflicts.py",
        "pages/5_Alterations.py",
        "pages/6_Analytics.py",
    ]:
        page_at = at.switch_page(page_path).run()
        assert not page_at.exception, f"Exception on {page_path}: {page_at.exception}"


def test_chat_and_inventory_pages_interactive():
    at = AppTest.from_file(ROOT_DIR / "app.py", default_timeout=120).run()
    chat = at.switch_page("pages/0_Wardrobe_Assistant_Chat.py").run()
    chat.chat_input[0].set_value("Show missing costumes").run()
    assert not chat.exception
    assert len(chat.chat_message) == 2

    inv = chat.switch_page("pages/2_Inventory.py").run()
    inv.selectbox(key="inventory_status_filter").select("Missing").run()
    assert not inv.exception
