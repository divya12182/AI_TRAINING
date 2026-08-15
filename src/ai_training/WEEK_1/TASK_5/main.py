import asyncio
import logging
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
    "HTTP-Referer": "https://example.com",
    "X-Title": "Task 1.5 - Batch Mode",
}


logging.basicConfig(
    level=logging.INFO,
    format="%(asctime)s %(levelname)s %(message)s",
)

logger = logging.getLogger(__name__)


def load_prompts(filename: str) -> list[str]:
    """Read prompts from a text file."""

    with open(filename, "r", encoding="utf-8") as file:
        prompts = [
            line.strip()
            for line in file
            if line.strip()
        ]

    return prompts


async def ask_model(
    client: httpx.AsyncClient,
    prompt: str,
) -> dict:
    """Send one prompt to OpenRouter."""

    start_time = time.perf_counter()

    body = {
        "model": MODEL,
        "messages": [
            {
                "role": "user",
                "content": prompt,
            }
        ],
    }

    response = await client.post(
        URL,
        headers=HEADERS,
        json=body,
    )

    response.raise_for_status()

    data = response.json()

    elapsed_ms = (time.perf_counter() - start_time) * 1000

    usage = data.get("usage", {})

    prompt_tokens = usage.get("prompt_tokens", 0)
    completion_tokens = usage.get("completion_tokens", 0)
    cost_usd = usage.get("cost", 0.0)

    answer = data["choices"][0]["message"]["content"]

    logger.info(
        "model_call model=%s prompt_tokens=%d "
        "completion_tokens=%d latency_ms=%.2f cost_usd=%.8f",
        MODEL,
        prompt_tokens,
        completion_tokens,
        elapsed_ms,
        cost_usd,
    )

    return {
        "prompt": prompt,
        "answer": answer,
        "prompt_tokens": prompt_tokens,
        "completion_tokens": completion_tokens,
        "cost_usd": cost_usd,
        "latency_ms": elapsed_ms,
    }


async def run_sequential(
    prompts: list[str],
) -> tuple[list[dict], float]:
    """Run prompts one after another."""

    results = []

    start_time = time.perf_counter()

    async with httpx.AsyncClient(timeout=30.0) as client:

        for prompt in prompts:
            result = await ask_model(client, prompt)
            results.append(result)

    total_time_ms = (time.perf_counter() - start_time) * 1000

    return results, total_time_ms


async def run_concurrent(
    prompts: list[str],
) -> tuple[list[dict], float]:
    """Run all prompts concurrently."""

    start_time = time.perf_counter()

    async with httpx.AsyncClient(timeout=30.0) as client:

        tasks = [
            ask_model(client, prompt)
            for prompt in prompts
        ]

        results = await asyncio.gather(*tasks)

    total_time_ms = (time.perf_counter() - start_time) * 1000

    return results, total_time_ms


def calculate_total_cost(results: list[dict]) -> float:
    """Calculate total cost of all requests."""

    return sum(
        result["cost_usd"]
        for result in results
    )


def print_summary(
    mode: str,
    results: list[dict],
    elapsed_ms: float,
) -> None:

    total_cost = calculate_total_cost(results)

    average_cost = (
        total_cost / len(results)
        if results
        else 0
    )

    print()
    print("=" * 70)
    print(mode)
    print("=" * 70)

    print(f"Prompts: {len(results)}")
    print(f"Total elapsed time: {elapsed_ms:.2f} ms")
    print(f"Total cost: ${total_cost:.8f}")
    print(f"Average cost per prompt: ${average_cost:.8f}")


async def main():

    prompts = load_prompts("prompts.txt")

    print(f"Loaded {len(prompts)} prompts.")

    if len(prompts) != 20:
        print("WARNING: Task requires exactly 20 prompts.")

    # -----------------------------------------
    # Sequential
    # -----------------------------------------

    sequential_results, sequential_time = (
        await run_sequential(prompts)
    )

    print_summary(
        "SEQUENTIAL MODE",
        sequential_results,
        sequential_time,
    )

    # -----------------------------------------
    # Concurrent
    # -----------------------------------------

    concurrent_results, concurrent_time = (
        await run_concurrent(prompts)
    )

    print_summary(
        "CONCURRENT MODE",
        concurrent_results,
        concurrent_time,
    )

    # -----------------------------------------
    # Comparison
    # -----------------------------------------

    print()
    print("=" * 70)
    print("COMPARISON")
    print("=" * 70)

    print(
        f"Sequential time: {sequential_time:.2f} ms"
    )

    print(
        f"Concurrent time: {concurrent_time:.2f} ms"
    )

    if concurrent_time > 0:

        speedup = sequential_time / concurrent_time

        print(
            f"Speedup: {speedup:.2f}x"
        )


if __name__ == "__main__":
    asyncio.run(main())