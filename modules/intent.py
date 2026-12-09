import difflib
import json
import time
import os
from pathlib import Path
import re
import sys

import requests

# Weighted regex rules per intent.
# Word boundaries (\b) prevent substring false positives (e.g. "unavailable" -> "available").
# Higher weights resolve overlapping terms (e.g. "repair history" -> alteration vs "need repair" -> inventory).
_INTENT_PATTERNS: dict[str, list[tuple[re.Pattern[str], int]]] = {
    "alteration": [
        (re.compile(r"\balterations?\b"), 4),
        (re.compile(r"\btailor(?:ed|ing|s)?\b"), 4),
        (re.compile(r"\bmodif(?:y|ied|ies|ying|ication|ications)\b"), 3),
        (re.compile(r"\brepair\s+history\b"), 4),
        (re.compile(r"\bpast\s+repairs?\b"), 4),
        (re.compile(r"\brepair\s+(?:log|logs|record|records)\b"), 4),
        (re.compile(r"\b(?:has|was|been)\s+repaired\b"), 4),
        (re.compile(r"\b(?:sleeve|size)\s+adjustments?\b"), 4),
        (re.compile(r"\bhem\s+repairs?\b"), 4),
        (re.compile(r"\b(?:button|zipper)\s+replacements?\b"), 4),
        (re.compile(r"\bcolor\s+touch[- ]?ups?\b"), 4),
        (re.compile(r"\b(?:altered|altering|alter|adjusted|adjustments?|resized?|resizing|hemmed|hemming|mended|mending|sewn|stitched|fitted|fitting)\b"), 3),
    ],
    "inventory": [
        (re.compile(r"\binventory\b"), 4),
        (re.compile(r"\bmissing\b"), 3),
        (re.compile(r"\bmissing\s+costumes?\b"), 2),
        (re.compile(r"\bunaccounted\b"), 3),
        (re.compile(r"\b(?:un)?availab(?:le|ility)\b"), 3),
        (re.compile(r"\bin\s+stock\b"), 3),
        (re.compile(r"\bstock\b"), 2),
        (re.compile(r"\bstorage(?:\s+location)?\b"), 3),
        (re.compile(r"\bwardrobe\s+room\b"), 3),
        (re.compile(r"\bwhere\s+is\b.*\bstored\b"), 4),
        (re.compile(r"\bwhere\s+is\b"), 2),
        (re.compile(r"\b(?:need|needs|needed|in|under|for)\s+repairs?\b"), 4),
        (re.compile(r"\brepair\s+status\b"), 4),
        (re.compile(r"\b(?:damaged|broken|torn|lost)\b"), 3),
        (re.compile(r"\b(?:list|show)\s+all\s+costumes\b"), 3),
        (re.compile(r"\blist\s+costumes\b"), 3),
        (re.compile(r"\bshow\s+costumes(?:\s+in\s+(?:inventory|stock))?\s*$"), 3),
        (re.compile(r"\bcostume\s+status\b"), 3),
        (re.compile(r"\bstatus\s+of\b"), 3),
        (re.compile(r"\brepairs?\b"), 1),
        (re.compile(r"\bstatus\b"), 1),
    ],
    "conflict": [
        (re.compile(r"\bconflicts?\b"), 4),
        (re.compile(r"\bconflicting\b"), 4),
        (re.compile(r"\bduplicates?\b"), 4),
        (re.compile(r"\bduplicated\b"), 4),
        (re.compile(r"\bduplication\b"), 4),
        (re.compile(r"\boverlaps?\b"), 4),
        (re.compile(r"\boverlapping\b"), 4),
        (re.compile(r"\bdouble[- ]?book(?:ed|ing)?\b"), 4),
        (re.compile(r"\bclash(?:es|ing)?\b"), 4),
        (re.compile(r"\bcollisions?\b"), 4),
        (re.compile(r"\bassigned\s+(?:twice|multiple\s+times)\b"), 5),
        (re.compile(r"\bsame\s+scene\b"), 2),
    ],
    "continuity": [
        (re.compile(r"\bcontinuity\b"), 5),
        (re.compile(r"\bscene[- ]by[- ]scene\b"), 5),
        (re.compile(r"\bact[- ]by[- ]act\b"), 5),
        (re.compile(r"\bacross\s+(?:scenes|acts)\b"), 5),
        (re.compile(r"\b(?:each|every|all)\s+scenes?\b"), 5),
        (re.compile(r"\b(?:costume|wardrobe)\s+(?:timeline|sequence|progression|order|changes?)\b"), 5),
        (re.compile(r"\bquick[- ]?changes?\b"), 5),
        (re.compile(r"\bscene\s+order\b"), 4),
        (re.compile(r"\btimeline\b"), 4),
    ],
    "assignment": [
        (re.compile(r"\bassignments?\b"), 3),
        (re.compile(r"\bassigned\b"), 3),
        (re.compile(r"\bwho\s+(?:wears|is\s+wearing|'s\s+wearing|will\s+wear|wore)\b"), 4),
        (re.compile(r"\bwhat\b.*\bwearing\b"), 4),
        (re.compile(r"\bwhat\s+(?:does|did|will)\b.*\bwear\b"), 4),
        (re.compile(r"\bwearing\b"), 3),
        (re.compile(r"\bwears?\b"), 2),
        (re.compile(r"\bworn\s+by\b"), 3),
        (re.compile(r"'s\s+(?:costumes?|wardrobes?|outfits?)\b"), 3),
        (re.compile(r"\b(?:costumes?|wardrobes?|outfits?)\s+for\s+(?!repairs?\b|alterations?\b)"), 3),
        (re.compile(r"\b(?:which|what)\s+costumes?\s+(?:does|did|has|have)\b"), 3),
        (re.compile(r"\ballocated\s+to\b"), 3),
    ],
}

# Core single-word keywords used only as a strict typo fallback when rules & LLM do not resolve.
_FUZZY_KEYWORDS: dict[str, str] = {
    "alteration": "alteration",
    "alterations": "alteration",
    "tailoring": "alteration",
    "modified": "alteration",
    "inventory": "inventory",
    "missing": "inventory",
    "available": "inventory",
    "availability": "inventory",
    "conflict": "conflict",
    "conflicts": "conflict",
    "duplicate": "conflict",
    "overlap": "conflict",
    "continuity": "continuity",
    "assignment": "assignment",
    "assignments": "assignment",
    "assigned": "assignment",
    "wearing": "assignment",
}

# Tie-break order preserves the original priority if two intents score identically.
_INTENT_PRIORITY: tuple[str, ...] = (
    "alteration",
    "inventory",
    "conflict",
    "continuity",
    "assignment",
)

_VALID_INTENTS: frozenset[str] = frozenset(_INTENT_PRIORITY) | {"unknown"}

_DEFAULT_GEMINI_MODEL = "gemini-3.5-flash-lite"
_FALLBACK_MODELS = ("gemini-3.5-flash-lite", "gemini-flash-latest")
_GEMINI_INTERACTIONS_ENDPOINT = (
    "https://generativelanguage.googleapis.com/v1beta/interactions"
)
_GEMINI_API_REVISION = "2026-05-20"
_LLM_TIMEOUT_SECONDS = 15
_RETRYABLE_STATUS_CODES = {500, 502, 503, 504}
_ENV_FILE_PATH = Path(__file__).resolve().parent.parent / ".env"

_LLM_SYSTEM_PROMPT = """You classify user chat queries for a Theatre Costume & Wardrobe Assistant into exactly one intent:
- assignment: asking what costumes a performer/actor wears or is assigned, or who wears a costume.
- inventory: asking about costume stock, missing items, availability, storage location, condition/status, or costumes needing/under repair.
- conflict: asking about duplicate assignments, double-booked costumes, overlaps, or clashes in the same scene.
- continuity: asking about a performer's scene-by-scene costume sequence, timeline, progression, or quick changes across scenes/acts.
- alteration: asking about tailoring, modifications, adjustments, or past repair history for a costume.
- unknown: greetings, small talk, or requests unrelated to the five intents above.

Respond with JSON containing only {"intent": "<label>"}."""


def _normalize_query(query: str) -> str:
    """Normalize user text for consistent pattern matching."""
    return re.sub(r"\s+", " ", query.strip().lower())


def _read_dotenv_values(env_path: Path | None = None) -> dict[str, str]:
    """Parse KEY=VALUE pairs from the project's .env file if it exists."""
    target = env_path or _ENV_FILE_PATH
    if not target.is_file():
        return {}

    values: dict[str, str] = {}
    try:
        for raw_line in target.read_text(encoding="utf-8").splitlines():
            line = raw_line.strip()
            if not line or line.startswith("#") or "=" not in line:
                continue
            if line.startswith("export "):
                line = line[len("export "):].strip()
            key, val = line.split("=", 1)
            key = key.strip()
            val = val.strip()
            if len(val) >= 2 and val[0] == val[-1] and val[0] in ('"', "'"):
                val = val[1:-1]
            if key and val:
                values[key] = val
    except OSError:
        return {}

    return values


def _get_gemini_api_key() -> str | None:
    """Read the Gemini API key from env vars, .env file, or Streamlit secrets."""
    api_key = os.getenv("GEMINI_API_KEY") or os.getenv("GOOGLE_API_KEY")
    if api_key and api_key.strip():
        return api_key.strip()

    dotenv = _read_dotenv_values()
    dotenv_key = dotenv.get("GEMINI_API_KEY") or dotenv.get("GOOGLE_API_KEY")
    if dotenv_key:
        return dotenv_key

    if "streamlit" in sys.modules:
        try:
            st = sys.modules["streamlit"]
            if hasattr(st, "secrets") and (
                os.path.exists(".streamlit/secrets.toml")
                or os.path.exists(os.path.expanduser("~/.streamlit/secrets.toml"))
            ):
                secret_key = st.secrets.get("GEMINI_API_KEY") or st.secrets.get("GOOGLE_API_KEY")
                if isinstance(secret_key, str) and secret_key.strip():
                    return secret_key.strip()
        except Exception:
            return None

    return None


def _parse_llm_intent(raw_text: str) -> str | None:
    """Extract and validate an intent label from the LLM response text."""
    text = raw_text.strip()
    if not text:
        return None

    try:
        parsed = json.loads(text)
        if isinstance(parsed, dict):
            label = str(parsed.get("intent", "")).strip().lower()
            if label in _VALID_INTENTS:
                return label
    except (ValueError, TypeError):
        pass

    match = re.search(
        r"\b(alteration|inventory|conflict|continuity|assignment|unknown)\b",
        text.lower(),
    )
    if match:
        return match.group(1)

    return None

def classify_intent_with_llm(query: str, timeout: float = _LLM_TIMEOUT_SECONDS) -> str | None:
    """Classify a query using the Gemini Interactions API when regex rules do not match."""
    api_key = _get_gemini_api_key()
    if not api_key:
        return None

    dotenv = _read_dotenv_values()
    configured_model = (os.getenv("GEMINI_MODEL") or dotenv.get("GEMINI_MODEL") or "").strip()
    models_to_try = (configured_model,) if configured_model else _FALLBACK_MODELS

    headers = {
        "Content-Type": "application/json",
        "x-goog-api-key": api_key,
        "Api-Revision": _GEMINI_API_REVISION,
    }

    for model in models_to_try:
        payload = {
            "model": model,
            "system_instruction": _LLM_SYSTEM_PROMPT,
            "input": query,
        }
        for attempt in range(2):
            try:
                response = requests.post(
                    _GEMINI_INTERACTIONS_ENDPOINT,
                    headers=headers,
                    json=payload,
                    timeout=timeout,
                )
                if response.status_code == 429:
                    print(f"[intent LLM quota] {model} HTTP 429 — switching model")
                    break

                if response.status_code in _RETRYABLE_STATUS_CODES:
                    print(f"[intent LLM retry] {model} HTTP {response.status_code}: {response.text[:160]}")
                    time.sleep(0.8 * (attempt + 1))
                    continue

                response.raise_for_status()
                data = response.json()

                text_parts = []
                for step in data.get("steps") or []:
                    if isinstance(step, dict) and step.get("type") == "model_output":
                        for block in step.get("content") or []:
                            if isinstance(block, dict) and block.get("text"):
                                text_parts.append(block["text"])

                if not text_parts:
                    for item in data.get("outputs") or []:
                        if isinstance(item, dict) and item.get("text"):
                            text_parts.append(item["text"])

                if not text_parts:
                    candidates = data.get("candidates") or []
                    if candidates:
                        parts = candidates[0].get("content", {}).get("parts") or []
                        for part in parts:
                            if isinstance(part, dict) and part.get("text"):
                                text_parts.append(part["text"])

                text = "".join(text_parts)
                return _parse_llm_intent(text)
            except requests.HTTPError as exc:
                body = exc.response.text[:200] if exc.response is not None else ""
                print(f"[intent LLM error] {model}: {exc} | {body}")
                break
            except Exception as exc:
                print(f"[intent LLM error] {model}: {exc}")
                time.sleep(0.8 * (attempt + 1))

    return None


def score_intents(query: str) -> dict[str, int]:
    """Compute weighted match scores for each supported intent."""
    if not isinstance(query, str):
        return {intent: 0 for intent in _INTENT_PRIORITY}

    normalized = _normalize_query(query)
    if not normalized:
        return {intent: 0 for intent in _INTENT_PRIORITY}

    scores: dict[str, int] = {}
    for intent in _INTENT_PRIORITY:
        matched_weights = [
            weight
            for pattern, weight in _INTENT_PATTERNS[intent]
            if pattern.search(normalized)
        ]
        # Use strongest matched rule so overlapping sub-patterns don't double-count one cue.
        scores[intent] = max(matched_weights, default=0)

    return scores


def _fuzzy_fallback(normalized: str) -> str:
    """Recover obvious single-word typos when no explicit rule matched."""
    tokens = re.findall(r"[a-z]{5,}", normalized)
    known_words = list(_FUZZY_KEYWORDS.keys())
    negation_prefixes = ("un", "non", "dis")

    for token in tokens:
        matches = difflib.get_close_matches(token, known_words, n=1, cutoff=0.82)
        if matches:
            match = matches[0]
            if any(
                token.startswith(p) and not match.startswith(p)
                for p in negation_prefixes
            ):
                continue
            return _FUZZY_KEYWORDS[match]

    return "unknown"


def detect_intent(query: str) -> str:
    """Determine the user's primary wardrobe assistant intent from a chat query.

    Evaluation order:
    1. Weighted regex and natural-language rules.
    2. Gemini LLM classification when all regex rules fail (if an API key is set).
    3. Typo fallback and final "unknown" fallback.
    """
    if not isinstance(query, str):
        return "unknown"

    normalized = _normalize_query(query)
    if not normalized or not re.search(r"[a-z0-9]", normalized):
        return "unknown"

    scores = score_intents(normalized)
    best_score = max(scores.values())

    if best_score > 0:
        for intent in _INTENT_PRIORITY:
            if scores[intent] == best_score:
                return intent

    llm_intent = classify_intent_with_llm(query.strip())
    if llm_intent is not None:
        return llm_intent

    return _fuzzy_fallback(normalized)
