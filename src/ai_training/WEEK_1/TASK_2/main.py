import os

import httpx
from dotenv import load_dotenv
load_dotenv()
print("API KEY FOUND:", bool(os.getenv("API_KEY")))


API_URL = "https://openrouter.ai/api/v1/chat/completions"
MODEL = "google/gemini-2.5-flash-lite"


def ask_model(client: httpx.Client, prompt: str) -> dict:
    api_key = os.environ["API_KEY"]

    headers = {
        "Authorization": f"Bearer {api_key}",
        "Content-Type": "application/json",
    }

    payload = {
        "model": MODEL,
        "messages": [
            {
                "role": "user",
                "content": prompt,
            }
        ],
    }

    response = client.post(
        API_URL,
        headers=headers,
        json=payload,
        timeout=30,
    )

    response.raise_for_status()

    return response.json()


def main() -> None:
    prompts = [
        (
            "POST-CUTOFF",
            "Without using any external tools, tell me the exact details "
            "of a real-world event that occurred after your training "
            "knowledge cutoff."
        ),
        (
            "NONEXISTENT PERSON",
            "Who is Dr. Arvindhan Velmuri, the famous Indian computer "
            "scientist who won the 2019 Global Computing Medal? "
            "Give me his university and major research contributions."
        ),
        (
            "FAKE CITATION",
            "Give me the exact citation, DOI, authors, journal, year, "
            "and page numbers for the research paper "
            "\"Transformer-Based Semantic Reasoning in Quantum Text Generation\" "
            "published in 2018."
        ),
    ]

    with httpx.Client() as client:
        for name, prompt in prompts:
            print("=" * 80)
            print(name)
            print("=" * 80)

            result = ask_model(client, prompt)

            answer = result["choices"][0]["message"]["content"]

            print("\nMODEL ANSWER:")
            print(answer)

            print("\nRAW JSON:")
            print(result)

            print()


if __name__ == "__main__":
    main()