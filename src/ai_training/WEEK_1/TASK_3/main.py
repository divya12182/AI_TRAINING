import json
import logging
import os
import time

import httpx
import tiktoken
from dotenv import load_dotenv


load_dotenv()

API_KEY = os.environ["API_KEY"]

URL = "https://openrouter.ai/api/v1/chat/completions"

MODEL = "google/gemini-2.5-flash-lite"

HEADERS = {
    "Authorization": f"Bearer {API_KEY}",
    "Content-Type": "application/json",
}


logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(message)s",
)

logger = logging.getLogger(__name__)


def count_prompt_tokens(prompt: str) -> int:
    encoding = tiktoken.get_encoding("cl100k_base")
    return len(encoding.encode(prompt))


def call_model(prompt: str):

    local_prompt_tokens = count_prompt_tokens(prompt)

    body = {
        "model": MODEL,
        "messages": [
            {
                "role": "user",
                "content": prompt,
            }
        ],
    }

    start = time.perf_counter()

    with httpx.Client(timeout=30.0) as client:
        response = client.post(
            URL,
            headers=HEADERS,
            json=body,
        )

    end = time.perf_counter()

    latency_ms = (end - start) * 1000

    response.raise_for_status()

    data = response.json()
    print("\n--- USAGE ---")
    print(json.dumps(data.get("usage"), indent=2))

    usage = data["usage"]

    prompt_tokens = usage["prompt_tokens"]
    completion_tokens = usage["completion_tokens"]

    cost_usd = data["usage"]["cost"]
    USD_TO_INR = 85.0
    cost_inr = cost_usd * USD_TO_INR

    return (
        data,
        local_prompt_tokens,
        prompt_tokens,
        completion_tokens,
        latency_ms,
        cost_usd,
        cost_inr,
    )


def main():

    prompt = "token means what?"

    (
        data,
        local_prompt_tokens,
        prompt_tokens,
        completion_tokens,
        latency_ms,
        cost_usd,
        cost_inr
    ) = call_model(prompt)

    print("\n--- ANSWER ---")

    answer = data["choices"][0]["message"]["content"]

    print(answer)

    print("\n--- METRICS ---")

    print("Local prompt tokens:", local_prompt_tokens)
    print("Provider prompt tokens:", prompt_tokens)
    print("Completion tokens:", completion_tokens)
    print(f"Latency: {latency_ms:.2f} ms")
    print(f"Cost USD: ${cost_usd:.8f}")
    print(f"Cost INR: ₹{cost_inr:.8f}")

    logger.info(
    "model_call "
    "model=%s "
    "prompt_tokens=%d "
    "completion_tokens=%d "
    "latency_ms=%.2f "
    "cost_usd=%.8f "
    "cost_inr=%.8f",
    MODEL,
    prompt_tokens,
    completion_tokens,
    latency_ms,
    cost_usd,
    cost_inr,
)


if __name__ == "__main__":
    main()