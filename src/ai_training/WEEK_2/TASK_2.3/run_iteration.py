"""
Runs every prompt version in prompts/versions.py against the same model,
so you can compare outputs side by side and write CHANGELOG.md from real
results instead of guessing what would happen.
"""
import os
import sys

import httpx
from dotenv import load_dotenv

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from prompts.versions import VERSIONS, TEST_MESSAGE

load_dotenv()
API_KEY = os.environ["API_KEY"]

URL = "https://openrouter.ai/api/v1/chat/completions"
HEADERS = {
    "Authorization": f"Bearer {API_KEY}",
    "Content-Type": "application/json",
    "HTTP-Referer": "https://example.com",
    "X-Title": "Task 2.3 - Prompt Iteration",
}

MODEL = "openai/gpt-4o-mini"  # keep this FIXED across all versions —
                                # you're testing the prompt, not the model


def call_model(prompt: str) -> str:
    body = {
        "model": MODEL,
        "messages": [{"role": "user", "content": prompt}],
        "max_tokens": 300,
    }
    with httpx.Client(timeout=30.0) as client:
        response = client.post(URL, headers=HEADERS, json=body)
        response.raise_for_status()
        data = response.json()
    return data["choices"][0]["message"]["content"]


def main():
    print("Fixed test message for every version:")
    print(f"  {TEST_MESSAGE}\n")

    for v in VERSIONS:
        print("=" * 70)
        print(f"VERSION {v['version']}")
        print(f"Change: {v['change']}")
        print("-" * 70)
        print("Prompt sent:")
        print(v["prompt"])
        print("-" * 70)

        try:
            answer = call_model(v["prompt"])
            print("Actual output:")
            print(answer)
        except httpx.HTTPStatusError as exc:
            print(f"CALL FAILED: {exc.response.status_code} {exc.response.text[:200]}")
        except httpx.RequestError as exc:
            print(f"CALL FAILED: {type(exc).__name__}: {exc}")

        print()


if __name__ == "__main__":
    main()