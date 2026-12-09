from unittest.mock import MagicMock

import pytest
import requests

import modules.intent as intent_module
from modules.intent import classify_intent_with_llm, detect_intent, score_intents


@pytest.fixture(autouse=True)
def _clear_api_keys(monkeypatch, tmp_path):
    """Keep offline intent tests deterministic regardless of host env vars or .env."""
    monkeypatch.delenv("GEMINI_API_KEY", raising=False)
    monkeypatch.delenv("GOOGLE_API_KEY", raising=False)
    monkeypatch.delenv("GEMINI_MODEL", raising=False)
    monkeypatch.setattr(intent_module, "_ENV_FILE_PATH", tmp_path / "missing.env")


def test_assignment_intent():
    assert detect_intent("show assignment") == "assignment"


def test_assignment_natural_language():
    queries = [
        "Show assignments for Emma Johnson",
        "Could you tell me what Emma Johnson is wearing?",
        "Show Emma Johnson's costumes",
        "Show costumes for Emma Johnson",
        "What costumes does David Miller have?",
        "Who wears Royal Velvet Gown?",
        "Who is wearing the Golden Crown?",
        "What does Queen Eleanor wear?",
    ]
    for query in queries:
        assert detect_intent(query) == "assignment", f"Failed for: {query}"


def test_inventory_intent():
    assert detect_intent("show missing costumes") == "inventory"


def test_inventory_natural_language():
    queries = [
        "Which costumes are missing?",
        "Check inventory",
        "List all costumes",
        "Show all costumes",
        "Is Royal Velvet Gown available?",
        "Check availability of Golden Crown",
        "Where is Royal Velvet Gown stored?",
        "Which costumes need repair?",
        "Show costumes under repair",
        "Check unavailable costumes",
    ]
    for query in queries:
        assert detect_intent(query) == "inventory", f"Failed for: {query}"


def test_conflict_intent():
    assert detect_intent("check conflict") == "conflict"


def test_conflict_natural_language():
    queries = [
        "Are there any costume conflicts?",
        "Find duplicate assignments",
        "Check for overlapping costumes in scenes",
        "Are any costumes double-booked?",
        "Who is assigned twice in the same scene?",
    ]
    for query in queries:
        assert detect_intent(query) == "conflict", f"Failed for: {query}"


def test_continuity_intent():
    queries = [
        "Check continuity for Emma Johnson",
        "Show scene-by-scene costumes for Emma Johnson",
        "What is David Miller's costume timeline across scenes?",
        "Does Emma Johnson have any quick changes?",
        "Show wardrobe progression for Queen Eleanor",
    ]
    for query in queries:
        assert detect_intent(query) == "continuity", f"Failed for: {query}"


def test_alteration_intent():
    queries = [
        "Show alterations for Royal Velvet Gown",
        "Any tailoring done on Golden Crown?",
        "Has Royal Velvet Gown been modified?",
        "Check repair history for Royal Velvet Gown",
        "Has Royal Velvet Gown been repaired?",
        "Was there a sleeve adjustment on Royal Velvet Gown?",
    ]
    for query in queries:
        assert detect_intent(query) == "alteration", f"Failed for: {query}"


def test_disambiguation_and_boundaries():
    assert detect_intent("unassigned") == "unknown"
    assert detect_intent("repair history for Royal Velvet Gown") == "alteration"
    assert detect_intent("which costumes need repair") == "inventory"
    assert detect_intent("what costumes does Emma wear across scenes") == "continuity"


def test_typo_fallback():
    assert detect_intent("check continuty for Emma") == "continuity"
    assert detect_intent("show assignmnt for Emma") == "assignment"
    assert detect_intent("check invntory") == "inventory"
    assert detect_intent("check confict") == "conflict"
    assert detect_intent("show alteraton for Royal Velvet Gown") == "alteration"


def test_unknown_and_edge_cases():
    for query in ["", "   ", "???", "hello", "what is the weather today?", None]:
        assert detect_intent(query) == "unknown"


def test_score_intents_structure():
    scores = score_intents("Show alterations for Royal Velvet Gown")
    assert scores["alteration"] > 0
    assert scores["inventory"] == 0


def test_regex_match_skips_llm(monkeypatch):
    monkeypatch.setenv("GEMINI_API_KEY", "test-key")
    mock_post = MagicMock()
    monkeypatch.setattr(intent_module.requests, "post", mock_post)

    assert detect_intent("Show assignments for Emma Johnson") == "assignment"
    mock_post.assert_not_called()


def test_llm_fallback_when_rules_fail(monkeypatch):
    monkeypatch.setenv("GEMINI_API_KEY", "test-key")
    monkeypatch.setenv("GEMINI_MODEL", "gemini-flash-latest")

    mock_response = MagicMock()
    mock_response.json.return_value = {
        "candidates": [
            {"content": {"parts": [{"text": '{"intent": "assignment"}'}]}}
        ]
    }
    mock_post = MagicMock(return_value=mock_response)
    monkeypatch.setattr(intent_module.requests, "post", mock_post)

    result = detect_intent("Who got picked to put on the crown?")
    assert result == "assignment"
    mock_post.assert_called_once()
    call_kwargs = mock_post.call_args.kwargs
    assert call_kwargs["headers"]["x-goog-api-key"] == "test-key"
    assert mock_post.call_args.args[0].endswith("/v1beta/interactions")
    assert call_kwargs["json"]["model"] == "gemini-flash-latest"

def test_llm_returns_unknown(monkeypatch):
    monkeypatch.setenv("GOOGLE_API_KEY", "test-key")

    mock_response = MagicMock()
    mock_response.json.return_value = {
        "candidates": [
            {"content": {"parts": [{"text": '{"intent": "unknown"}'}]}}
        ]
    }
    monkeypatch.setattr(intent_module.requests, "post", MagicMock(return_value=mock_response))

    assert detect_intent("Can you book me a ticket for tonight?") == "unknown"


def test_llm_error_falls_back_gracefully(monkeypatch):
    monkeypatch.setenv("GEMINI_API_KEY", "test-key")
    monkeypatch.setattr(
        intent_module.requests,
        "post",
        MagicMock(side_effect=requests.Timeout("timed out")),
    )

    assert detect_intent("check continuty for Emma") == "continuity"
    assert detect_intent("tell me a joke") == "unknown"
    assert classify_intent_with_llm("tell me a joke") is None


def test_dotenv_loading(monkeypatch, tmp_path):
    env_file = tmp_path / ".env"
    env_file.write_text(
        '# Comment\nGEMINI_API_KEY="dotenv-secret-key"\nGEMINI_MODEL=gemini-3.8-flash\n',
        encoding="utf-8",
    )
    monkeypatch.setattr(intent_module, "_ENV_FILE_PATH", env_file)

    mock_response = MagicMock()
    mock_response.json.return_value = {
        "candidates": [
            {"content": {"parts": [{"text": '{"intent": "inventory"}'}]}}
        ]
    }
    mock_post = MagicMock(return_value=mock_response)
    monkeypatch.setattr(intent_module.requests, "post", mock_post)

    assert detect_intent("Are any hats left in the back?") == "inventory"
    assert mock_post.call_args.kwargs["headers"]["x-goog-api-key"] == "dotenv-secret-key"
    assert mock_post.call_args.args[0].endswith("/v1beta/interactions")
    assert mock_post.call_args.kwargs["json"]["model"] == "gemini-3.8-flash"
