import json
from collections.abc import AsyncIterator

import httpx

from config import get_settings
from logging_setup import get_logger


logger = get_logger(__name__)


OPENROUTER_URL = "https://openrouter.ai/api/v1/chat/completions"


async def chat(message: str) -> str:
    settings = get_settings()

    headers = {
        "Authorization": f"Bearer {settings.api_key}",
        "Content-Type": "application/json",
    }

    payload = {
        "model": settings.model,
        "temperature": settings.temperature,
        "messages": [
            {
                "role": "user",
                "content": message,
            }
        ],
    }

    logger.info(
        "LLM call started model=%s",
        settings.model,
    )

    try:
        async with httpx.AsyncClient(
            timeout=settings.timeout_seconds
        ) as client:

            response = await client.post(
                OPENROUTER_URL,
                headers=headers,
                json=payload,
            )

            response.raise_for_status()

            data = response.json()

            answer = data["choices"][0]["message"]["content"]

            logger.info("LLM call completed")

            return answer

    except httpx.TimeoutException:
        logger.error("LLM request timed out")
        raise

    except httpx.HTTPStatusError as exc:
        logger.error(
            "LLM request failed with status=%s",
            exc.response.status_code,
        )
        raise


async def stream_chat(message: str) -> AsyncIterator[str]:
    settings = get_settings()

    headers = {
        "Authorization": f"Bearer {settings.api_key}",
        "Content-Type": "application/json",
    }

    payload = {
        "model": settings.model,
        "temperature": settings.temperature,
        "messages": [
            {
                "role": "user",
                "content": message,
            }
        ],
        "stream": True,
    }

    logger.info(
        "LLM streaming call started model=%s",
        settings.model,
    )

    try:
        timeout = httpx.Timeout(
            settings.timeout_seconds
        )

        async with httpx.AsyncClient(
            timeout=timeout
        ) as client:

            async with client.stream(
                "POST",
                OPENROUTER_URL,
                headers=headers,
                json=payload,
            ) as response:

                response.raise_for_status()

                async for line in response.aiter_lines():

                    if not line:
                        continue

                    if line.startswith("data: "):
                        data = line[6:]

                        if data == "[DONE]":
                            break

                        try:
                            chunk = json.loads(data)

                            content = (
                                chunk["choices"][0]
                                .get("delta", {})
                                .get("content")
                            )

                            if content:
                                yield content

                        except json.JSONDecodeError:
                            logger.warning(
                                "Received invalid streaming chunk"
                            )

        logger.info("LLM streaming call completed")

    except httpx.TimeoutException:
        logger.error("LLM streaming request timed out")
        raise

    except httpx.HTTPStatusError as exc:
        logger.error(
            "LLM streaming request failed with status=%s",
            exc.response.status_code,
        )
        raise