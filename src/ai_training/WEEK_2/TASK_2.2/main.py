"""
Task 2.2 - A real conversation.

A CLI chat loop that:
  1. Keeps and resends the full message history every turn (2.12, 2.13)
  2. Streams tokens as they arrive instead of waiting for the full reply (2.14)
  3. Falls back to a second model if the primary one fails (2.15)
  4. Prints the running total cost after every turn (2.13, 2.16)
"""
import json
import os

import httpx
from dotenv import load_dotenv

load_dotenv()
API_KEY = os.environ["API_KEY"]

URL = "https://openrouter.ai/api/v1/chat/completions"
HEADERS = {
    "Authorization": f"Bearer {API_KEY}",
    "Content-Type": "application/json",
    "HTTP-Referer": "https://example.com",
    "X-Title": "Task 2.2 - Real Conversation",
}

PRIMARY_MODEL = "openai/gpt-4o-mini"
FALLBACK_MODEL = "meta-llama/llama-3.1-8b-instruct"

# Set this to True to deliberately break the primary model and prove the
# fallback actually fires. This is step 3's "break it on purpose."
FORCE_PRIMARY_FAILURE = True


def stream_completion(model: str, messages: list[dict]) -> tuple[str, dict]:
    """
    Streams one completion. Prints tokens as they arrive (2.14).
    Returns (full_text, usage_dict) once the stream is done.

    OpenRouter's stream sends Server-Sent Events: lines starting with
    "data: " followed by a JSON chunk, ending with a literal "data: [DONE]".
    The very last chunk before [DONE] carries the usage/cost info.
    """
    body = {
        "model": model,
        "messages": messages,
        "max_tokens": 500,
        "stream": True,
        "usage": {"include": True},  # ask OpenRouter to include cost in the stream
    }

    if FORCE_PRIMARY_FAILURE and model == PRIMARY_MODEL:
        # Deliberately hit a URL that doesn't exist, to simulate the
        # primary model being down. This is step 3's induced failure.
        request_url = URL.replace("chat/completions", "chat/completions-BROKEN")
    else:
        request_url = URL

    full_text = ""
    usage = {}

    with httpx.Client(timeout=60.0) as client:
        with client.stream("POST", request_url, headers=HEADERS, json=body) as response:
            response.raise_for_status()
            for line in response.iter_lines():
                if not line or not line.startswith("data: "):
                    continue
                payload = line[len("data: "):]
                if payload.strip() == "[DONE]":
                    break
                chunk = json.loads(payload)

                delta = chunk.get("choices", [{}])[0].get("delta", {})
                token = delta.get("content", "")
                if token:
                    print(token, end="", flush=True)  # <-- this is the streaming effect
                    full_text += token

                if chunk.get("usage"):
                    usage = chunk["usage"]

    print()  # newline after the streamed answer
    return full_text, usage


def get_completion_with_fallback(messages: list[dict]) -> tuple[str, dict, str]:
    """
    Tries the primary model. If it fails for any reason, transparently
    retries the SAME turn against the fallback model instead — this is
    what makes the failure invisible to the user (Done-when criterion).
    Returns (answer_text, usage_dict, model_that_actually_answered).
    """
    try:
        text, usage = stream_completion(PRIMARY_MODEL, messages)
        return text, usage, PRIMARY_MODEL
    except (httpx.HTTPStatusError, httpx.RequestError) as exc:
        print(f"\n[primary model failed: {type(exc).__name__} — falling back]")
        text, usage = stream_completion(FALLBACK_MODEL, messages)
        return text, usage, FALLBACK_MODEL


def main():
    print("=" * 70)
    print("Task 2.2 - Real Conversation (type 'quit' to exit)")
    print("=" * 70)

    messages: list[dict] = [
        {"role": "system", "content": "You are a concise, helpful assistant."}
    ]
    running_cost = 0.0
    turn = 0

    while True:
        user_input = input("\nYou: ").strip()
        if user_input.lower() in ("quit", "exit"):
            break
        if not user_input:
            continue

        turn += 1
        messages.append({"role": "user", "content": user_input})

        print("Assistant: ", end="", flush=True)
        answer, usage, used_model = get_completion_with_fallback(messages)

        messages.append({"role": "assistant", "content": answer})

        cost_this_turn = usage.get("cost", 0.0) or 0.0
        running_cost += cost_this_turn

        print(f"[model: {used_model} | this turn: ${cost_this_turn:.6f} | "
              f"running total: ${running_cost:.6f} | messages in history: {len(messages)}]")


if __name__ == "__main__":
    main()