"""
Runs all 5 prompts through 4 models via OpenRouter, using raw httpx.
Measures latency and pulls cost directly from OpenRouter's response JSON
(the "usage.cost" field — no need to compute it manually).

Saves everything to results_openrouter.csv. The "usable" column is left
blank on purpose — YOU judge that by reading the "answer" column, per the
task's requirement ("judged by you, and written down").
"""
import csv
import json
import os
import time

import httpx
from dotenv import load_dotenv

from prompts import PROMPTS

load_dotenv()
API_KEY = os.environ["API_KEY"]

URL = "https://openrouter.ai/api/v1/chat/completions"
HEADERS = {
    "Authorization": f"Bearer {API_KEY}",
    "Content-Type": "application/json",
    "HTTP-Referer": "https://example.com",
    "X-Title": "Task 2.1 - Model Bake-off",
}

# 2 closed models + 2 open-weight models, all cheap per-call so cost
# numbers are real (not just $0 from a free tier, which wouldn't let you
# compare cost meaningfully). Verified live Aug 2026 — check
# https://openrouter.ai/models if any of these go stale again.
MODELS = [
    "openai/gpt-4o-mini",                     # closed
    "anthropic/claude-haiku-4.5",              # closed
    "meta-llama/llama-3.1-8b-instruct",        # open-weight
    "mistralai/mistral-large-2512",            # open-weight (Apache 2.0)
]


def call_model(model: str, prompt: str) -> tuple[dict, float]:
    """Returns (response_json, latency_seconds)."""
    body = {
        "model": model,
        "messages": [{"role": "user", "content": prompt}],
        # Without this, OpenRouter defaults to the model's max possible
        # output (64k+ tokens for some models) and pre-checks your credit
        # balance against THAT worst case — even though these prompts only
        # need a couple hundred tokens. Capping it avoids a false 402.
        "max_tokens": 500,
    }
    start = time.perf_counter()
    with httpx.Client(timeout=60.0) as client:
        response = client.post(URL, headers=HEADERS, json=body)
        response.raise_for_status()
        data = response.json()
    elapsed = time.perf_counter() - start
    return data, elapsed


def run_bakeoff():
    rows = []

    for model in MODELS:
        for item in PROMPTS:
            print(f"\n{model} | {item['label']}...")
            try:
                data, elapsed = call_model(model, item["prompt"])
                answer = data["choices"][0]["message"]["content"]
                cost = data.get("usage", {}).get("cost", None)
                total_tokens = data.get("usage", {}).get("total_tokens", None)

                print(f"  latency={elapsed:.2f}s  cost=${cost}  tokens={total_tokens}")
                print(f"  answer: {answer[:150]}...")

                rows.append({
                    "model": model,
                    "prompt_id": item["id"],
                    "prompt_label": item["label"],
                    "latency_sec": round(elapsed, 3),
                    "cost_usd": cost,
                    "total_tokens": total_tokens,
                    "answer": answer.replace("\n", " \\n "),
                    "usable": "",  # <-- fill this in by hand after reading "answer"
                })

            except httpx.HTTPStatusError as exc:
                print(f"  FAILED: {exc.response.status_code}")
                rows.append({
                    "model": model,
                    "prompt_id": item["id"],
                    "prompt_label": item["label"],
                    "latency_sec": None,
                    "cost_usd": None,
                    "total_tokens": None,
                    "answer": f"CALL FAILED: {exc.response.status_code} {exc.response.text[:200]}",
                    "usable": "N",  # a failed call is definitionally not usable
                })
            except httpx.RequestError as exc:
                print(f"  FAILED: {type(exc).__name__}")
                rows.append({
                    "model": model,
                    "prompt_id": item["id"],
                    "prompt_label": item["label"],
                    "latency_sec": None,
                    "cost_usd": None,
                    "total_tokens": None,
                    "answer": f"CALL FAILED: {type(exc).__name__}: {exc}",
                    "usable": "N",
                })

    with open("results_openrouter.csv", "w", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)

    print(f"\n\nSaved {len(rows)} rows to results_openrouter.csv")
    print("Next: open that file, read each 'answer', and fill in 'usable' as Y or N.")


if __name__ == "__main__":
    run_bakeoff()