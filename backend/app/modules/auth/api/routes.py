from fastapi import APIRouter, Depends, Request, Response, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.config.settings import Settings
from app.core.dependencies import db_session_dependency, settings_dependency
from app.core.redis import get_redis_client
from app.modules.auth.dependencies import current_user_dependency
from app.modules.auth.schemas.auth import (
    AuthenticatedUserResponse,
    LoginRequest,
    LogoutRequest,
    RefreshTokenRequest,
    TokenPairResponse,
    UserPrincipal,
)
from app.modules.auth.services.auth_service import AuthService
from app.modules.auth.services.login_protection import LoginProtectionService
from app.modules.auth.services.session_service import SessionService
from app.security.tokens import decode_access_token
from uuid import UUID

router = APIRouter()


def client_ip(request: Request) -> str | None:
    forwarded_for = request.headers.get("X-Forwarded-For")
    if forwarded_for:
        return forwarded_for.split(",")[0].strip()
    return request.client.host if request.client else None


def user_agent(request: Request) -> str | None:
    return request.headers.get("User-Agent")


def correlation_id(request: Request) -> str | None:
    return getattr(request.state, "correlation_id", None)


def auth_service(
    session: AsyncSession = Depends(db_session_dependency),
    settings: Settings = Depends(settings_dependency),
) -> AuthService:
    redis = get_redis_client()
    return AuthService(
        session=session,
        settings=settings,
        session_service=SessionService(redis, settings),
        login_protection=LoginProtectionService(redis, settings),
    )


@router.post("/login", response_model=TokenPairResponse)
async def login(
    payload: LoginRequest,
    request: Request,
    response: Response,
    service: AuthService = Depends(auth_service),
    settings: Settings = Depends(settings_dependency),
) -> TokenPairResponse:
    token_pair = await service.login(
        payload.email,
        payload.password.get_secret_value(),
        ip_address=client_ip(request),
        user_agent=user_agent(request),
        correlation_id=correlation_id(request),
    )
    response.set_cookie(
        "refresh_token",
        token_pair.refresh_token,
        httponly=True,
        secure=settings.secure_cookie,
        samesite="strict",
        max_age=settings.refresh_token_ttl_days * 24 * 60 * 60,
    )
    return token_pair


@router.post("/refresh", response_model=TokenPairResponse)
async def refresh(
    payload: RefreshTokenRequest,
    request: Request,
    response: Response,
    service: AuthService = Depends(auth_service),
    settings: Settings = Depends(settings_dependency),
) -> TokenPairResponse:
    token_pair = await service.refresh(
        payload.refresh_token,
        ip_address=client_ip(request),
        user_agent=user_agent(request),
        correlation_id=correlation_id(request),
    )
    response.set_cookie(
        "refresh_token",
        token_pair.refresh_token,
        httponly=True,
        secure=settings.secure_cookie,
        samesite="strict",
        max_age=settings.refresh_token_ttl_days * 24 * 60 * 60,
    )
    return token_pair


@router.post("/logout", status_code=status.HTTP_204_NO_CONTENT)
async def logout(
    payload: LogoutRequest,
    request: Request,
    response: Response,
    current_user: UserPrincipal = Depends(current_user_dependency),
    service: AuthService = Depends(auth_service),
    settings: Settings = Depends(settings_dependency),
) -> Response:
    authorization = request.headers.get("Authorization", "")
    raw_token = authorization.removeprefix("Bearer ").strip()
    decoded = decode_access_token(settings, raw_token)
    await service.logout(
        user_id=current_user.id,
        session_id=UUID(decoded["sid"]),
        refresh_token=payload.refresh_token,
        access_jti=decoded.get("jti"),
        access_expires_at=decoded.get("exp"),
        ip_address=client_ip(request),
        user_agent=user_agent(request),
        correlation_id=correlation_id(request),
    )
    response.delete_cookie("refresh_token")
    return response


@router.get("/me", response_model=AuthenticatedUserResponse)
async def me(current_user: UserPrincipal = Depends(current_user_dependency)) -> AuthenticatedUserResponse:
    return AuthenticatedUserResponse(user=current_user)
