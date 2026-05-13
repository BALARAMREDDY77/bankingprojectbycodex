from datetime import timedelta
from uuid import UUID, uuid4

from sqlalchemy.ext.asyncio import AsyncSession

from app.audit.service import AuditLogger
from app.config.settings import Settings
from app.exceptions.base import AuthenticationError
from app.models.auth import User
from app.modules.auth.enums import AuditAction
from app.modules.auth.repositories.token_repository import RefreshTokenRepository
from app.modules.auth.repositories.user_repository import UserRepository
from app.modules.auth.schemas.auth import TokenPairResponse
from app.modules.auth.services.login_protection import LoginProtectionService
from app.modules.auth.services.session_service import SessionService
from app.security.passwords import verify_password
from app.security.tokens import create_access_token, create_refresh_token, hash_token, utc_now


class AuthService:
    def __init__(
        self,
        session: AsyncSession,
        settings: Settings,
        session_service: SessionService,
        login_protection: LoginProtectionService,
    ) -> None:
        self._session = session
        self._settings = settings
        self._users = UserRepository(session)
        self._tokens = RefreshTokenRepository(session)
        self._audit = AuditLogger(session)
        self._session_service = session_service
        self._login_protection = login_protection

    async def login(
        self,
        email: str,
        password: str,
        *,
        ip_address: str | None,
        user_agent: str | None,
        correlation_id: str | None,
    ) -> TokenPairResponse:
        normalized_email = email.lower()
        if await self._login_protection.is_locked(normalized_email, ip_address):
            await self._audit.record(
                AuditAction.LOGIN_FAILURE,
                ip_address=ip_address,
                user_agent=user_agent,
                correlation_id=correlation_id,
                metadata={"reason": "locked"},
            )
            await self._session.commit()
            raise AuthenticationError("Too many failed login attempts")

        user = await self._users.get_by_email(normalized_email)
        if user is None or not verify_password(password, user.password_hash):
            attempts = await self._login_protection.record_failure(normalized_email, ip_address)
            await self._audit.record(
                AuditAction.LOGIN_FAILURE,
                ip_address=ip_address,
                user_agent=user_agent,
                correlation_id=correlation_id,
                metadata={"attempts": attempts},
            )
            await self._session.commit()
            raise AuthenticationError("Invalid credentials")

        self._ensure_user_can_authenticate(user)
        await self._login_protection.clear_failures(normalized_email, ip_address)
        suspicious = await self._login_protection.is_suspicious_login(str(user.id), ip_address)
        action = AuditAction.SUSPICIOUS_LOGIN if suspicious else AuditAction.LOGIN_SUCCESS

        token_pair = await self._issue_token_pair(user)
        user.last_login_at = utc_now()
        await self._audit.record(
            action,
            user_id=user.id,
            ip_address=ip_address,
            user_agent=user_agent,
            correlation_id=correlation_id,
        )
        await self._session.commit()
        return token_pair

    async def refresh(
        self,
        refresh_token: str,
        *,
        ip_address: str | None,
        user_agent: str | None,
        correlation_id: str | None,
    ) -> TokenPairResponse:
        token_hash = hash_token(refresh_token)
        stored_token = await self._tokens.get_by_hash(token_hash)
        now = utc_now()

        if stored_token is None:
            raise AuthenticationError("Invalid refresh token")

        if stored_token.revoked_at is not None:
            await self._tokens.revoke_family(stored_token.family_id, now)
            await self._audit.record(
                AuditAction.TOKEN_REUSE_DETECTED,
                user_id=stored_token.user_id,
                ip_address=ip_address,
                user_agent=user_agent,
                correlation_id=correlation_id,
            )
            await self._session.commit()
            raise AuthenticationError("Refresh token reuse detected")

        if stored_token.expires_at <= now:
            await self._tokens.revoke(stored_token, now)
            await self._session.commit()
            raise AuthenticationError("Refresh token expired")

        user = await self._users.get_by_id(stored_token.user_id)
        if user is None:
            raise AuthenticationError("Invalid refresh token")
        self._ensure_user_can_authenticate(user)

        replacement_raw = create_refresh_token()
        replacement = await self._tokens.create(
            user_id=user.id,
            token_hash=hash_token(replacement_raw),
            family_id=stored_token.family_id,
            expires_at=now + timedelta(days=self._settings.refresh_token_ttl_days),
        )
        await self._tokens.replace(stored_token, replacement.id, now)

        session_id = uuid4()
        await self._session_service.create_session(user.id, session_id)
        access_token = create_access_token(self._settings, user.id, user.role, session_id)
        await self._audit.record(
            AuditAction.TOKEN_REFRESH,
            user_id=user.id,
            ip_address=ip_address,
            user_agent=user_agent,
            correlation_id=correlation_id,
        )
        await self._session.commit()
        return TokenPairResponse(
            access_token=access_token,
            refresh_token=replacement_raw,
            expires_in=self._settings.access_token_ttl_minutes * 60,
        )

    async def logout(
        self,
        *,
        user_id: UUID,
        session_id: UUID,
        refresh_token: str | None,
        access_jti: str | None,
        access_expires_at: int | None,
        ip_address: str | None,
        user_agent: str | None,
        correlation_id: str | None,
    ) -> None:
        await self._session_service.invalidate_session(session_id)
        if access_jti and access_expires_at:
            ttl = max(0, access_expires_at - int(utc_now().timestamp()))
            if ttl > 0:
                await self._session_service.blacklist_access_jti(access_jti, ttl)

        if refresh_token:
            stored_token = await self._tokens.get_by_hash(hash_token(refresh_token))
            if stored_token and stored_token.revoked_at is None:
                await self._tokens.revoke(stored_token, utc_now())

        await self._audit.record(
            AuditAction.LOGOUT,
            user_id=user_id,
            ip_address=ip_address,
            user_agent=user_agent,
            correlation_id=correlation_id,
        )
        await self._session.commit()

    async def _issue_token_pair(self, user: User) -> TokenPairResponse:
        now = utc_now()
        session_id = uuid4()
        family_id = uuid4()
        refresh_token = create_refresh_token()
        await self._session_service.create_session(user.id, session_id)
        await self._tokens.create(
            user_id=user.id,
            token_hash=hash_token(refresh_token),
            family_id=family_id,
            expires_at=now + timedelta(days=self._settings.refresh_token_ttl_days),
        )
        return TokenPairResponse(
            access_token=create_access_token(self._settings, user.id, user.role, session_id),
            refresh_token=refresh_token,
            expires_in=self._settings.access_token_ttl_minutes * 60,
        )

    @staticmethod
    def _ensure_user_can_authenticate(user: User) -> None:
        if not user.is_active or user.is_locked:
            raise AuthenticationError("User account is not available")
