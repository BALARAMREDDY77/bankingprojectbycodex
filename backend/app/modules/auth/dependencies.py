from collections.abc import Callable
from uuid import UUID

from fastapi import Depends
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.ext.asyncio import AsyncSession

from app.audit.service import AuditLogger
from app.config.settings import Settings
from app.core.dependencies import db_session_dependency, settings_dependency
from app.core.redis import get_redis_client
from app.exceptions.base import AuthenticationError, AuthorizationError
from app.modules.auth.enums import AuditAction, UserRole
from app.modules.auth.repositories.user_repository import UserRepository
from app.modules.auth.schemas.auth import UserPrincipal
from app.modules.auth.services.login_protection import LoginProtectionService
from app.modules.auth.services.session_service import SessionService
from app.security.tokens import TokenError, decode_access_token

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/api/v1/auth/login")


async def auth_service_dependencies(
    settings: Settings = Depends(settings_dependency),
) -> tuple[Settings, SessionService, LoginProtectionService]:
    redis = get_redis_client()
    return (
        settings,
        SessionService(redis, settings),
        LoginProtectionService(redis, settings),
    )


async def current_user_dependency(
    token: str = Depends(oauth2_scheme),
    session: AsyncSession = Depends(db_session_dependency),
    settings: Settings = Depends(settings_dependency),
) -> UserPrincipal:
    try:
        payload = decode_access_token(settings, token)
        user_id = UUID(payload["sub"])
        session_id = UUID(payload["sid"])
        jti = payload["jti"]
    except (KeyError, ValueError, TokenError) as exc:
        raise AuthenticationError("Invalid authentication token") from exc

    session_service = SessionService(get_redis_client(), settings)
    if await session_service.is_access_jti_blacklisted(jti):
        raise AuthenticationError("Authentication token has been revoked")
    if not await session_service.touch_session(session_id):
        raise AuthenticationError("Session expired")

    user = await UserRepository(session).get_by_id(user_id)
    if user is None or not user.is_active or user.is_locked:
        raise AuthenticationError("User account is not available")

    return UserPrincipal(id=user.id, email=user.email, role=user.role)


def require_roles(*roles: UserRole) -> Callable:
    async def dependency(
        current_user: UserPrincipal = Depends(current_user_dependency),
        session: AsyncSession = Depends(db_session_dependency),
    ) -> UserPrincipal:
        if current_user.role not in roles:
            await AuditLogger(session).record(
                AuditAction.ACCESS_DENIED,
                user_id=current_user.id,
                metadata={"required_roles": [role.value for role in roles]},
            )
            await session.commit()
            raise AuthorizationError("Insufficient permissions")
        return current_user

    return dependency
