import uuid

from fastapi import Request
from starlette.middleware.base import BaseHTTPMiddleware

from logging_setup import get_logger, request_id_context


logger = get_logger(__name__)


class RequestIdMiddleware(BaseHTTPMiddleware):

    async def dispatch(self, request: Request, call_next):

        request_id = request.headers.get(
            "X-Request-ID"
        ) or str(uuid.uuid4())

        token = request_id_context.set(request_id)

        request.state.request_id = request_id

        logger.info(
            "Request received: %s %s",
            request.method,
            request.url.path,
        )

        try:
            response = await call_next(request)

            response.headers["X-Request-ID"] = request_id

            logger.info(
                "Request completed with status=%s",
                response.status_code,
            )

            return response

        except Exception:
            logger.exception("Request failed")
            raise

        finally:
            request_id_context.reset(token)