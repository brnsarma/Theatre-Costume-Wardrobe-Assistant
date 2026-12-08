import logging

import pytest

from modules import logger as logger_module
from modules.logger import ROOT_LOGGER_NAME, get_logger, setup_logging


@pytest.fixture
def restore_logging():
    """Put the shared 'wardrobe' logger back the way it was after each test."""
    root = logging.getLogger(ROOT_LOGGER_NAME)
    handlers, level = list(root.handlers), root.level
    yield root
    for handler in list(root.handlers):
        if handler not in handlers:
            root.removeHandler(handler)
            handler.close()
    root.handlers[:] = handlers
    root.setLevel(level)
    logger_module._configured = True


def test_get_logger_uses_wardrobe_namespace():

    assert get_logger("modules.alteration").name == "wardrobe.modules.alteration"
    assert get_logger("wardrobe.pages.x").name == "wardrobe.pages.x"
    assert get_logger().name == ROOT_LOGGER_NAME


def test_setup_is_idempotent_and_adds_no_duplicate_handlers():

    root = setup_logging()
    count = len(root.handlers)

    setup_logging()
    get_logger("anything")

    assert len(logging.getLogger(ROOT_LOGGER_NAME).handlers) == count


def test_log_level_comes_from_environment(monkeypatch, restore_logging):

    monkeypatch.setenv("LOG_LEVEL", "debug")
    setup_logging(force=True)

    assert restore_logging.level == logging.DEBUG


def test_invalid_log_level_falls_back_to_info(monkeypatch, restore_logging):

    monkeypatch.setenv("LOG_LEVEL", "banana")
    setup_logging(force=True)

    assert restore_logging.level == logging.INFO


def test_file_logging_writes_messages(tmp_path, monkeypatch, restore_logging):

    monkeypatch.setenv("LOG_TO_FILE", "true")
    monkeypatch.setenv("LOG_DIR", str(tmp_path))
    monkeypatch.setenv("LOG_LEVEL", "INFO")
    setup_logging(force=True)

    get_logger("tests.file").info("hello from the test")
    for handler in restore_logging.handlers:
        handler.flush()

    content = (tmp_path / "wardrobe.log").read_text(encoding="utf-8")
    assert "hello from the test" in content
    assert "INFO" in content


def test_file_logging_can_be_disabled(tmp_path, monkeypatch, restore_logging):

    monkeypatch.setenv("LOG_TO_FILE", "false")
    monkeypatch.setenv("LOG_DIR", str(tmp_path))
    setup_logging(force=True)

    get_logger("tests.nofile").info("nothing written")

    assert not (tmp_path / "wardrobe.log").exists()


def test_unwritable_log_dir_does_not_crash(tmp_path, monkeypatch, restore_logging):

    blocker = tmp_path / "not_a_dir"
    blocker.write_text("x")  # a file where a directory is expected

    monkeypatch.setenv("LOG_TO_FILE", "true")
    monkeypatch.setenv("LOG_DIR", str(blocker / "logs"))

    setup_logging(force=True)  # must not raise

    get_logger("tests.fallback").info("still works")
