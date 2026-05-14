import hashlib
import math
from datetime import UTC, datetime, timedelta

from sqlalchemy.ext.asyncio import AsyncSession

from app.config.settings import Settings
from app.models.rag import EmbeddingCacheEntry
from app.modules.rag.repositories.rag_repository import EmbeddingCacheRepository


class EmbeddingProvider:
    async def embed(self, text: str) -> list[float]:
        raise NotImplementedError


class DeterministicEmbeddingProvider(EmbeddingProvider):
    def __init__(self, dimension: int) -> None:
        self._dimension = dimension

    async def embed(self, text: str) -> list[float]:
        values: list[float] = []
        seed = text.encode("utf-8")
        counter = 0
        while len(values) < self._dimension:
            digest = hashlib.sha256(seed + counter.to_bytes(4, "big")).digest()
            values.extend(((byte / 255.0) * 2.0) - 1.0 for byte in digest)
            counter += 1
        vector = values[: self._dimension]
        norm = math.sqrt(sum(value * value for value in vector)) or 1.0
        return [value / norm for value in vector]


class EmbeddingService:
    def __init__(self, session: AsyncSession, settings: Settings) -> None:
        self._settings = settings
        self._cache = EmbeddingCacheRepository(session)
        self._provider = DeterministicEmbeddingProvider(settings.embedding_dimension)

    async def embed_with_cache(self, text: str) -> list[float]:
        cache_key = hashlib.sha256(text.encode("utf-8")).hexdigest()
        cached = await self._cache.get(cache_key, self._settings.embedding_model_name)
        if cached is not None:
            return cached.embedding

        embedding = await self._provider.embed(text)
        await self._cache.upsert(
            EmbeddingCacheEntry(
                cache_key=cache_key,
                embedding_model=self._settings.embedding_model_name,
                embedding=embedding,
                expires_at=datetime.now(UTC)
                + timedelta(seconds=self._settings.embedding_cache_ttl_seconds),
            )
        )
        return embedding
