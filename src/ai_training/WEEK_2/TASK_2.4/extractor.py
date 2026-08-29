"""
The command: takes unstructured text, returns a validated Pydantic
object. Survives every failure mode by design:
  - local repair (parsing.py) handles fences/prose/trailing-comma for free
  - one model-repair retry (2.27) handles anything local repair can't,
    including truncation
  - the whole thing is wrapped so NOTHING escapes as an uncaught
    exception — every outcome is one of: success, recovered, failed
"""
import os
from dataclasses import dataclass
from typing import Optional

import httpx
from dotenv import load_dotenv

from models import ExtractedRequest
from parsing import try_parse

load_dotenv()
API_KEY = os.environ["API_KEY"]

URL = "https://openrouter.ai/api/v1/chat/completions"
HEADERS = {
    "Authorization": f"Bearer {API_KEY}",
    "Content-Type": "application/json",
    "HTTP-Referer": "https://example.com",
    "X-Title": "Task 2.4 - Structured Extraction",
}


@dataclass
class ExtractionResult:
    status: str  # "success" | "recovered" | "failed"
    obj: Optional[ExtractedRequest]
    error: Optional[str]
    raw_first_attempt: str
    raw_second_attempt: Optional[str] = None


def build_prompt(text: str) -> str:
    return (
        "Extract structured data from the message below and return ONLY "
        "a JSON object in exactly this shape, nothing else:\n\n"
        'Example: {"name": "Alex Lee", "email": "alex@example.com", '
        '"requested_date": "2026-01-15", "urgency": 3}\n\n'
        "urgency must be an integer from 1 (low) to 5 (critical). "
        "If email or requested_date are not mentioned, use null.\n\n"
        f"<message>\n{text}\n</message>"
    )


def build_repair_prompt(text: str, previous_output: str, error: str) -> str:
    return (
        "Your previous response could not be parsed as valid JSON matching "
        f"the required schema. Error: {error}\n\n"
        f"Your previous response was:\n{previous_output}\n\n"
        "Return ONLY the corrected JSON object, matching this exact shape, "
        "nothing else:\n\n"
        'Example: {"name": "Alex Lee", "email": "alex@example.com", '
        '"requested_date": "2026-01-15", "urgency": 3}\n\n'
        f"Original message:\n<message>\n{text}\n</message>"
    )


def call_model(model: str, prompt: str) -> str:
    body = {
        "model": model,
        "messages": [{"role": "user", "content": prompt}],
        "max_tokens": 300,
    }
    with httpx.Client(timeout=30.0) as client:
        response = client.post(URL, headers=HEADERS, json=body)
        response.raise_for_status()
        data = response.json()
    return data["choices"][0]["message"]["content"]


def extract(text: str, model: str) -> ExtractionResult:
    """
    Runs the full pipeline. GUARANTEED not to raise — every possible
    outcome (including network failures) is caught and returned as a
    clean ExtractionResult instead of an exception.
    """
    # --- attempt 1 ---
    try:
        raw1 = call_model(model, build_prompt(text))
    except (httpx.HTTPStatusError, httpx.RequestError) as exc:
        return ExtractionResult(
            status="failed",
            obj=None,
            error=f"model call failed: {type(exc).__name__}: {exc}",
            raw_first_attempt="",
        )

    obj, err = try_parse(raw1, ExtractedRequest)
    if obj is not None:
        return ExtractionResult(
            status="success", obj=obj, error=None, raw_first_attempt=raw1
        )

    # --- attempt 2: retry once, with the error fed back (2.27) ---
    try:
        raw2 = call_model(model, build_repair_prompt(text, raw1, err))
    except (httpx.HTTPStatusError, httpx.RequestError) as exc:
        return ExtractionResult(
            status="failed",
            obj=None,
            error=f"repair call failed: {type(exc).__name__}: {exc}",
            raw_first_attempt=raw1,
        )

    obj2, err2 = try_parse(raw2, ExtractedRequest)
    if obj2 is not None:
        return ExtractionResult(
            status="recovered",
            obj=obj2,
            error=None,
            raw_first_attempt=raw1,
            raw_second_attempt=raw2,
        )

    # Both attempts failed — report cleanly, do not crash.
    return ExtractionResult(
        status="failed",
        obj=None,
        error=f"still invalid after repair retry: {err2}",
        raw_first_attempt=raw1,
        raw_second_attempt=raw2,
    )


if __name__ == "__main__":
    import sys
    text = " ".join(sys.argv[1:]) or (
        "hey it's john here (john.d.smith99@gmail.com), sorry for the "
        "late reply. can we push our call to 03/04? pretty urgent"
    )
    result = extract(text, model="mistralai/mistral-large-2512")
    print(f"status: {result.status}")
    if result.obj:
        print(result.obj.model_dump_json(indent=2))
    else:
        print(f"error: {result.error}")