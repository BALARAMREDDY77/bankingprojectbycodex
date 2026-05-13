from secrets import compare_digest, token_urlsafe

from app.config.settings import get_settings
from app.exceptions.base import AuthenticationError
from starlette.middleware.base import BaseHTTPMiddleware
from starlette.requests import Request
from starlette.responses import Response

SAFE_METHODS = {"GET", "HEAD", "OPTIONS", "TRACE"}
CSRF_EXEMPT_PATHS = {"/api/v1/auth/login", "/api/v1/auth/refresh", "/api/v1/health/live", "/api/v1/health/ready"}


class CsrfProtectionMiddleware(BaseHTTPMiddleware):
    async def dispatch(self, request: Request, call_next) -> Response:
        settings = get_settings()
        if request.method not in SAFE_METHODS and request.url.path not in CSRF_EXEMPT_PATHS:
            cookie_token = request.cookies.get(settings.csrf_cookie_name)
            header_token = request.headers.get(settings.csrf_header_name)
            if not cookie_token or not header_token or not compare_digest(cookie_token, header_token):
                raise AuthenticationError("CSRF validation failed")

        response = await call_next(request)
        if settings.csrf_cookie_name not in request.cookies:
            response.set_cookie(
                settings.csrf_cookie_name,
                token_urlsafe(32),
                httponly=False,
                secure=settings.secure_cookie,
                samesite="strict",
            )
        return response
