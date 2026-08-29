from fastapi import FastAPI

from logging_setup import setup_logging
from middleware import log_requests
from routers.chat_router import router


setup_logging()

app = FastAPI(
    title="AI Training API",
)


app.middleware("http")(log_requests)


app.include_router(router)


@app.get("/")
def health_check():
    return {
        "message": "API is running"
    }