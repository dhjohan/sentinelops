"""Correlation ID middleware for request tracing."""

import re
import uuid
from collections.abc import Awaitable, Callable
from typing import Final

import structlog
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.requests import Request
from starlette.responses import Response

_CORRELATION_ID_HEADER: Final = "X-Correlation-ID"
_CORRELATION_ID_PATTERN: Final = re.compile(r"^[A-Za-z0-9._-]{1,64}$")


class CorrelationIdMiddleware(BaseHTTPMiddleware):
    """Validate incoming X-Correlation-ID, or generate a safe one.

    The value is bound to the structlog context and echoed back on the response.
    """

    async def dispatch(
        self,
        request: Request,
        call_next: Callable[[Request], Awaitable[Response]],
    ) -> Response:
        raw = request.headers.get(_CORRELATION_ID_HEADER)
        if raw is not None and _CORRELATION_ID_PATTERN.fullmatch(raw):
            correlation_id = raw
        else:
            correlation_id = uuid.uuid4().hex

        structlog.contextvars.clear_contextvars()
        structlog.contextvars.bind_contextvars(correlation_id=correlation_id)

        response = await call_next(request)
        response.headers[_CORRELATION_ID_HEADER] = correlation_id
        return response
