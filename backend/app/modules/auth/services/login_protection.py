from redis.asyncio import Redis

from app.config.settings import Settings


class LoginProtectionService:
    def __init__(self, redis: Redis, settings: Settings) -> None:
        self._redis = redis
        self._settings = settings

    async def is_locked(self, email: str, ip_address: str | None) -> bool:
        return bool(await self._redis.exists(self._lock_key(email, ip_address)))

    async def record_failure(self, email: str, ip_address: str | None) -> int:
        key = self._attempt_key(email, ip_address)
        attempts = await self._redis.incr(key)
        await self._redis.expire(key, self._settings.login_lockout_seconds)
        if attempts >= self._settings.max_login_attempts:
            await self._redis.setex(
                self._lock_key(email, ip_address),
                self._settings.login_lockout_seconds,
                "1",
            )
        return attempts

    async def clear_failures(self, email: str, ip_address: str | None) -> None:
        await self._redis.delete(self._attempt_key(email, ip_address))
        await self._redis.delete(self._lock_key(email, ip_address))

    async def is_suspicious_login(self, user_id: str, ip_address: str | None) -> bool:
        if ip_address is None:
            return False
        key = f"auth:last_ip:{user_id}"
        previous_ip = await self._redis.get(key)
        await self._redis.setex(key, 30 * 24 * 60 * 60, ip_address)
        return previous_ip is not None and previous_ip != ip_address

    @staticmethod
    def _attempt_key(email: str, ip_address: str | None) -> str:
        return f"auth:login_attempts:{email.lower()}:{ip_address or 'unknown'}"

    @staticmethod
    def _lock_key(email: str, ip_address: str | None) -> str:
        return f"auth:login_lock:{email.lower()}:{ip_address or 'unknown'}"
