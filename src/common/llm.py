"""Single entry point for LLM calls: disk cache + retry with backoff."""
import hashlib
import json
import os
import time
from pathlib import Path

from dotenv import load_dotenv
from google import genai
from google.genai import types

load_dotenv()
CACHE_DIR = Path("data/llm_cache")
CACHE_DIR.mkdir(parents=True, exist_ok=True)

MODEL = os.environ["LLM_MODEL"]
_client = genai.Client(api_key=os.environ["GEMINI_API_KEY"])


def generate(prompt: str, system: str | None = None, json_output: bool = False) -> str:
    key = hashlib.sha256(json.dumps([MODEL, system, prompt, json_output]).encode()).hexdigest()
    cache_file = CACHE_DIR / f"{key}.txt"
    if cache_file.exists():
        return cache_file.read_text(encoding="utf-8")

    config = types.GenerateContentConfig(
        temperature=0,
        system_instruction=system,
        response_mime_type="application/json" if json_output else None,
    )
    for attempt in range(6):
        try:
            resp = _client.models.generate_content(model=MODEL, contents=prompt, config=config)
            text = resp.text or ""
            cache_file.write_text(text, encoding="utf-8")
            return text
        except Exception as exc:  # rate limit or transient error
            wait = 2 ** attempt * 5
            print(f"LLM call failed ({exc.__class__.__name__}), retrying in {wait}s")
            time.sleep(wait)
    raise RuntimeError("LLM call failed after retries")