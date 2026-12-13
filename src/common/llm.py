"""Single entry point for all LLM calls (Gemini).

Every other module calls generate() and never touches the SDK directly, so the
provider can be swapped by editing only this file. Responses are cached on disk
by a hash of the full request, so reruns of evals do not spend free-tier quota.
"""
import hashlib
import json
import os
import time
from pathlib import Path

from dotenv import load_dotenv
from google import genai
from google.genai import types

load_dotenv()

MODEL = os.getenv("LLM_MODEL", "gemini-2.0-flash")
CACHE_DIR = Path("data/llm_cache")
MAX_RETRIES = 5
NO_RETRY_STATUS = (400, 401, 403, 404)  # bad request, key or model: retrying will not help

_client = None


def _get_client():
    global _client
    if _client is None:
        api_key = os.getenv("GEMINI_API_KEY")
        if not api_key:
            raise RuntimeError("GEMINI_API_KEY is not set. Add it to your .env file.")
        _client = genai.Client(api_key=api_key)
    return _client


def generate(prompt, system="", json_output=False):
    """Return the model's text for a prompt. Cached; retries on transient errors."""
    key = json.dumps([MODEL, system, prompt, json_output], sort_keys=True)
    cache_file = CACHE_DIR / f"{hashlib.sha256(key.encode('utf-8')).hexdigest()}.txt"
    if cache_file.exists():
        return cache_file.read_text(encoding="utf-8")

    config = types.GenerateContentConfig(
        temperature=0,
        system_instruction=system or None,
        response_mime_type="application/json" if json_output else None,
    )

    for attempt in range(MAX_RETRIES):
        try:
            response = _get_client().models.generate_content(
                model=MODEL, contents=prompt, config=config
            )
            text = response.text or ""
            CACHE_DIR.mkdir(parents=True, exist_ok=True)
            cache_file.write_text(text, encoding="utf-8")
            return text
        except Exception as exc:
            status = getattr(exc, "status_code", None) or getattr(exc, "code", None)
            if status in NO_RETRY_STATUS:
                raise
            wait = 2**attempt * 5
            print(f"LLM call failed ({exc.__class__.__name__}), retrying in {wait}s")
            time.sleep(wait)
    raise RuntimeError("LLM call failed after retries")