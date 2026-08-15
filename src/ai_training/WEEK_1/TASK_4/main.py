import json
import os
import time

import httpx
from dotenv import load_dotenv

load_dotenv()

API_KEY = os.environ["API_KEY"]

URL = "https://openrouter.ai/api/v1/chat/completions"

MODEL = "google/gemini-2.5-flash-lite"

HEADERS = {
    "Authorization": f"Bearer {API_KEY}",
    "Content-Type": "application/json",
}


def call_model(prompt: str, temperature: float = 0.0, max_tokens: int = 100):
    body = {
        "model": MODEL,
        "messages": [
            {
                "role": "user",
                "content": prompt,
            }
        ],
        "temperature": temperature,
        "max_tokens": max_tokens,
    }

    start = time.perf_counter()

    with httpx.Client(timeout=30.0) as client:
        response = client.post(
            URL,
            headers=HEADERS,
            json=body,
        )

    latency_ms = (time.perf_counter() - start) * 1000

    response.raise_for_status()

    data = response.json()

    answer = data["choices"][0]["message"]["content"]

    return answer, data, latency_ms

def temperature_zero_test():
    prompt = "Complete this sentence: The sky is"

    print("\n" + "=" * 70)
    print("TEMPERATURE 0")
    print("=" * 70)

    outputs = []

    for i in range(10):
        answer, _, _ = call_model(
            prompt,
            temperature=0.0,
            max_tokens=20,
        )

        outputs.append(answer)

        print(f"{i + 1}. {answer}")

    return outputs

def temperature_one_test():
    prompt = "Complete this sentence: The sky is"

    print("\n" + "=" * 70)
    print("TEMPERATURE 1.0")
    print("=" * 70)

    outputs = []

    for i in range(10):
        answer, _, _ = call_model(
            prompt,
            temperature=1.0,
            max_tokens=20,
        )

        outputs.append(answer)

        print(f"{i + 1}. {answer}")

    return outputs

def max_tokens_test():
    prompt = "Explain machine learning in detail."

    print("\n" + "=" * 70)
    print("VERY SMALL MAX TOKENS")
    print("=" * 70)

    answer, data, _ = call_model(
        prompt,
        temperature=0.0,
        max_tokens=5,
    )

    print("ANSWER:")
    print(answer)

    print("\nFINISH REASON:")
    print(data["choices"][0]["finish_reason"])

def context_window_test():
    print("\n" + "=" * 70)
    print("CONTEXT WINDOW TEST")
    print("=" * 70)

    huge_text = "This is a test sentence. " * 100000

    prompt = (
        "Read the following text and tell me the last word:\n\n"
        + huge_text
    )

    try:
        answer, data, _ = call_model(
            prompt,
            temperature=0.0,
            max_tokens=10,
        )

        print("MODEL ANSWER:")
        print(answer)

    except httpx.HTTPStatusError as exc:
        print("REQUEST FAILED")
        print("Status code:", exc.response.status_code)
        print("Response:")
        print(exc.response.text)

def main():
    temperature_zero_test()
    temperature_one_test()
    max_tokens_test()
    context_window_test()


if __name__ == "__main__":
    main()