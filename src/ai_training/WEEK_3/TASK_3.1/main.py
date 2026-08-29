import logging

from fastapi import FastAPI, Request
from fastapi.responses import StreamingResponse

from llm_client import chat, stream_chat
from logging_setup import setup_logging
from middleware import RequestIdMiddleware
from models import ChatRequest, ChatResponse, HealthResponse


setup_logging()

logger = logging.getLogger(__name__)


app = FastAPI(
    title=" AI Service",
    description="Week 3 FastAPI AI service",
    version="1.0.0",
)


app.add_middleware(RequestIdMiddleware)


@app.get(
    "/health",
    response_model=HealthResponse,
)
async def health_check():
    return HealthResponse(
        status="ok"
    )


@app.post(
    "/chat",
    response_model=ChatResponse,
)
async def chat_endpoint(
    request: ChatRequest,
    http_request: Request,
):

    answer = await chat(request.message)

    request_id = http_request.state.request_id

    logger.info(
        "Chat response prepared"
    )

    return ChatResponse(
        answer=answer,
        request_id=request_id,
    )


@app.post("/chat/stream")
async def stream_chat_endpoint(
    request: ChatRequest,
):

    async def event_generator():

        async for chunk in stream_chat(
            request.message
        ):
            yield f"data: {chunk}\n\n"

    return StreamingResponse(
        event_generator(),
        media_type="text/event-stream",
    )