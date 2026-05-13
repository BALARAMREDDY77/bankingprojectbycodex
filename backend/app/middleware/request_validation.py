from app.config.settings import get_settings
from app.exceptions.base import ValidationApplicationError
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.requests import Request
from starlette.responses import Response

JSON_METHODS = {"POST", "PUT", "PATCH"}
EXEMPT_PREFIXES = ("/docs", "/redoc", "/openapi.json")


class RequestValidationMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next) -> Response:
        settings = get_settings()
        content_length = request.headers.get("content-length")
        if content_length and int(content_length) > settings.max_upload_size_bytes:
            raise ValidationApplicationError("Request body exceeds configured limit")

        content_type = request.headers.get("content-type", "")
        if (
            request.method in JSON_METHODS
            and not request.url.path.startswith(EXEMPT_PREFIXES)
            and content_type
            and "application/json" not in content_type
            and "multipart/form-data" not in content_type
        ):
            raise ValidationApplicationError("Unsupported request content type")

        return await call_next(request)
