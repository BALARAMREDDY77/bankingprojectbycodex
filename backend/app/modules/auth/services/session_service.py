from uuid import UUID

from redis.asyncio import Redis

from app.config.settings import Settings


class SessionService:
    def __init__(self, redis: Redis, settings: Settings) -> None:
        self._redis = redis
        self._settings = settings

    async def create_session(self, user_id: UUID, session_id: UUID) -> None:
        await self._redis.setex(
            self._session_key(session_id),
            self._settings.session_idle_timeout_minutes * 60,
            str(user_id),
        )

    async def touch_session(self, session_id: UUID) -> bool:
        key = self._session_key(session_id)
        if not await self._redis.exists(key):
            return False
        await self._redis.expire(key, self._settings.session_idle_timeout_minutes * 60)
        return True

    async def invalidate_session(self, session_id: UUID) -> None:
        await self._redis.delete(self._session_key(session_id))

    async def blacklist_access_jti(self, jti: str, ttl_seconds: int) -> None:
        await self._redis.setex(self._blacklist_key(jti), ttl_seconds, "1")

    async def is_access_jti_blacklisted(self, jti: str) -> bool:
        return bool(await self._redis.exists(self._blacklist_key(jti)))

    @staticmethod
    def _session_key(session_id: UUID) -> str:
        return f"auth:session:{session_id}"

    @staticmethod
    def _blacklist_key(jti: str) -> str:
        return f"auth:blacklist:{jti}"
