from starlette.middleware.base import BaseHTTPMiddleware
from starlette.requests import Request
from starlette.responses import Response


class RateLimitMiddleware(BaseHTTPMiddleware):
    """Placeholder for Redis-backed rate limiting policy wiring."""

    async def dispatch(self, request: Request, call_next) -> Response:
        return await call_next(request)
