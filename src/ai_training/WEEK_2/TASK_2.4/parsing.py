"""
Local (no model call needed) repair layer for common malformed-JSON
patterns. This handles 3 of the 4 required failure modes entirely
offline — no retry needed. The 4th (truncation) genuinely can't be
fixed locally, since the data is actually missing; it correctly raises
so the caller knows to fall through to the model-repair retry (2.27).
"""
import json
import re


class ParseError(Exception):
    """Raised when local repair could not produce valid JSON. Caller
    should treat this as 'needs a model-repair retry', not a crash."""


def strip_markdown_fences(text: str) -> str:
    """Handles: markdown fences around the JSON."""
    text = text.strip()
    text = re.sub(r"^```(?:json)?\s*", "", text)
    text = re.sub(r"\s*```$", "", text)
    return text.strip()


def extract_json_substring(text: str) -> str:
    """
    Handles: prose before the JSON (and after).
    Finds the first '{' and scans forward tracking brace depth, correctly
    ignoring braces that appear inside string values, to find the actual
    matching closing brace — not just "last '}' in the text", which would
    break if there's trailing prose too.

    If the braces never balance (truncated mid-object), this raises
    ParseError — that's the correct, honest signal that local repair
    cannot fix this one; the data is genuinely incomplete.
    """
    start = text.find("{")
    if start == -1:
        raise ParseError("No opening brace found in response")

    depth = 0
    in_string = False
    escape = False

    for i in range(start, len(text)):
        char = text[i]
        if in_string:
            if escape:
                escape = False
            elif char == "\\":
                escape = True
            elif char == '"':
                in_string = False
        else:
            if char == '"':
                in_string = True
            elif char == "{":
                depth += 1
            elif char == "}":
                depth -= 1
                if depth == 0:
                    return text[start : i + 1]

    raise ParseError("Braces never balanced — response likely truncated mid-object")


def fix_trailing_commas(text: str) -> str:
    """Handles: a trailing comma before a closing } or ]."""
    return re.sub(r",\s*([}\]])", r"\1", text)


def try_parse(raw_text: str, model_cls):
    """
    Runs the full local repair chain, then validates with Pydantic (2.26).
    Returns (validated_object, None) on success, or (None, error_message)
    on failure. Never raises — every failure mode is caught and reported.
    """
    try:
        cleaned = strip_markdown_fences(raw_text)
        candidate = extract_json_substring(cleaned)
        candidate = fix_trailing_commas(candidate)
        data = json.loads(candidate)
        obj = model_cls.model_validate(data)
        return obj, None
    except ParseError as e:
        return None, f"parse error: {e}"
    except json.JSONDecodeError as e:
        return None, f"json decode error: {e}"
    except Exception as e:
        # Pydantic ValidationError and anything else land here — this is
        # the "structurally valid JSON, but wrong shape/type" case (2.26).
        return None, f"validation error: {e}"