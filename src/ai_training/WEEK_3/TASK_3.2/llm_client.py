from openai import OpenAI

from config import settings


client = OpenAI(
    api_key=settings.api_key,
    base_url="https://openrouter.ai/api/v1",
)


def get_llm_response(message: str) -> str:
    response = client.chat.completions.create(
        model=settings.model,
        messages=[
            {
                "role": "user",
                "content": message,
            }
        ],
        temperature=settings.temperature,
        timeout=settings.timeout_seconds,
    )

    return response.choices[0].message.content