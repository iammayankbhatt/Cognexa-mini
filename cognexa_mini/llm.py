"""Groq LLM access through its OpenAI-compatible API, with automatic offline mode.

Live mode needs both GROQ_API_KEY and GROQ_MODEL in the environment (or .env).
Any failure returns None so callers fall back to the offline path instead of crashing.
"""

from __future__ import annotations

import json
import os
import re
from functools import cache

from dotenv import load_dotenv
from openai import OpenAI

GROQ_BASE_URL = "https://api.groq.com/openai/v1"
last_error: str | None = None  # shown in the UI / trace when a live call fails


def model_name() -> str:
    load_dotenv()
    return os.getenv("GROQ_MODEL", "").strip()


def is_live() -> bool:
    """True when a key and a model are configured. Offline mode otherwise."""
    load_dotenv()
    return bool(os.getenv("GROQ_API_KEY", "").strip() and model_name())


@cache
def _client() -> OpenAI:
    return OpenAI(api_key=os.getenv("GROQ_API_KEY"), base_url=GROQ_BASE_URL,
                  timeout=30, max_retries=1)


def chat(system: str, user: str, json_mode: bool = False, max_tokens: int = 1200) -> str | None:
    """One chat completion. Returns the text, or None if offline or the call failed."""
    global last_error
    if not is_live():
        return None
    try:
        kwargs = {"response_format": {"type": "json_object"}} if json_mode else {}
        response = _client().chat.completions.create(
            model=model_name(),
            messages=[{"role": "system", "content": system}, {"role": "user", "content": user}],
            temperature=0.2,
            max_completion_tokens=max_tokens,
            **kwargs,
        )
        last_error = None
        return response.choices[0].message.content or None
    except Exception as err:  # network, auth, rate limit, bad model id ...
        last_error = f"{type(err).__name__}: {err}"[:300]
        return None


def parse_json(text: str | None) -> dict | None:
    """Parse a JSON object from model output, tolerating code fences. None if invalid."""
    if not text:
        return None
    match = re.search(r"\{.*\}", text, re.DOTALL)
    if not match:
        return None
    try:
        data = json.loads(match.group(0))
    except json.JSONDecodeError:
        return None
    return data if isinstance(data, dict) else None
