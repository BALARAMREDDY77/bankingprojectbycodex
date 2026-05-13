import logging

from app.config.settings import get_settings
from app.core.redis import get_redis_client
from app.exceptions.base import RateLimitError
from redis.exceptions import RedisError
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.requests import Request
from starlette.responses import Response

logger = logging.getLogger(__name__)


class RateLimitMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next) -> Response:
        settings = get_settings()
        redis = get_redis_client()
        client = request.client.host if request.client else "unknown"
        route_key = request.url.path.replace("/", ":")
        key = f"rate_limit:{client}:{route_key}"

        try:
            current = await redis.incr(key)
            if current == 1:
                await redis.expire(key, settings.rate_limit_window_seconds)
            if current > settings.rate_limit_requests:
                raise RateLimitError("Too many requests")
        except RateLimitError:
            raise
        except RedisError:
            logger.warning("rate_limit_redis_unavailable")

        return await call_next(request)
