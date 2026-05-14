from redis.asyncio import Redis


class RetrievalCacheService:
    def __init__(self, redis: Redis, ttl_seconds: int = 300) -> None:
        self._redis = redis
        self._ttl_seconds = ttl_seconds

    async def get(self, cache_key: str) -> str | None:
        return await self._redis.get(self._key(cache_key))

    async def set(self, cache_key: str, payload: str) -> None:
        await self._redis.setex(self._key(cache_key), self._ttl_seconds, payload)

    @staticmethod
    def _key(cache_key: str) -> str:
        return f"rag:retrieval:{cache_key}"
