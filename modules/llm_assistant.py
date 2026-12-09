"""LLM-powered NLU (intent + entity extraction) and NLG (natural replies)."""

import json
import os
import re
import time

import requests

from modules.intent import (
    _FALLBACK_MODELS,
    _GEMINI_API_REVISION,
    _GEMINI_INTERACTIONS_ENDPOINT,
    _LLM_TIMEOUT_SECONDS,
    _RETRYABLE_STATUS_CODES,
    _get_gemini_api_key,
    _read_dotenv_values,
)


def call_gemini(system_instruction: str, user_input: str, timeout: float = _LLM_TIMEOUT_SECONDS) -> str | None:
    """Send a prompt to the Gemini Interactions API and return the text response."""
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
            "system_instruction": system_instruction,
            "input": user_input,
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
                    break
                if response.status_code in _RETRYABLE_STATUS_CODES:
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

                text = "".join(text_parts).strip()
                if text:
                    return text
            except requests.HTTPError:
                break
            except Exception:
                time.sleep(0.8 * (attempt + 1))

    return None


def _extract_json_object(raw_text: str) -> dict | None:
    """Parse a JSON object even if wrapped in ```json ... ``` fences."""
    cleaned = re.sub(r"^```(?:json)?\s*|\s*```$", "", raw_text.strip(), flags=re.IGNORECASE)
    try:
        parsed = json.loads(cleaned)
        return parsed if isinstance(parsed, dict) else None
    except ValueError:
        match = re.search(r"\{.*\}", cleaned, flags=re.DOTALL)
        if match:
            try:
                parsed = json.loads(match.group(0))
                return parsed if isinstance(parsed, dict) else None
            except ValueError:
                return None
    return None


def extract_nlu_with_llm(query: str, performers: list[str], costumes: list[str], memory) -> dict | None:
    """Use Gemini to extract intent and resolve performer/costume entities from the query."""
    system_prompt = f"""You are the NLU engine for a Theatre Costume & Wardrobe Assistant.
Given the user's message, conversation context, and known database entities, return ONLY valid JSON:
{{
  "intent": "assignment" | "inventory" | "conflict" | "continuity" | "alteration" | "unknown",
  "performer": "<exact name from Known Performers, or null>",
  "costume": "<exact name from Known Costumes, or null>"
}}

Rules:
- Match partial names or typos to the closest exact name in Known Performers / Known Costumes (e.g. "velvet gown" -> "Royal Velvet Gown").
- Resolve pronouns ("he", "she", "his", "her", "it") using the Recent Context if applicable.
- If no performer or costume is mentioned or implied, set that field to null.

Known Performers: {json.dumps(performers)}
Known Costumes: {json.dumps(costumes)}
Recent Context: {{"last_actor": {json.dumps(memory.get_actor())}, "last_costume": {json.dumps(memory.get_costume())}}}
"""
    raw = call_gemini(system_prompt, query)
    if not raw:
        return None

    parsed = _extract_json_object(raw)
    if not parsed:
        return None

    valid_intents = {"assignment", "inventory", "conflict", "continuity", "alteration", "unknown"}
    intent = str(parsed.get("intent", "unknown")).strip().lower()
    if intent not in valid_intents:
        intent = "unknown"

    performer = parsed.get("performer")
    costume = parsed.get("costume")
    return {
        "intent": intent,
        "performer": performer if performer in performers else None,
        "costume": costume if costume in costumes else None,
    }


def generate_reply_with_llm(query: str, intent: str, db_data: dict, fallback_text: str) -> str:
    """Generate a natural, grounded reply using Gemini, falling back to fallback_text if unavailable."""
    system_prompt = """You are a helpful, concise Theatre Costume & Wardrobe Continuity Assistant.
Answer the user's question naturally using ONLY the provided Database Results.
- Never invent performers, costumes, scenes, statuses, or alteration dates not present in Database Results.
- If Database Results show no records, state that clearly and helpfully.
- Keep replies clear, friendly, and easy to scan (use short bullet points when listing multiple items)."""

    user_payload = (
        f"User Question: {query}\n"
        f"Detected Intent: {intent}\n"
        f"Database Results (JSON): {json.dumps(db_data, default=str)}"
    )
    reply = call_gemini(system_prompt, user_payload)
    return reply if reply else fallback_text
