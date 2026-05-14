from datetime import UTC, datetime
from uuid import UUID

from sqlalchemy import Select, func, select, text
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.rag import EmbeddingCacheEntry, KnowledgeBase, RetrievalEvent, VectorChunk


class KnowledgeBaseRepository:
    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def list_active(
        self,
        *,
        bank_id: UUID | None = None,
        language_code: str | None = None,
    ) -> list[KnowledgeBase]:
        statement = select(KnowledgeBase).where(
            KnowledgeBase.is_active.is_(True),
            KnowledgeBase.deleted_at.is_(None),
        )
        if bank_id:
            statement = statement.where(
                (KnowledgeBase.bank_id == bank_id) | (KnowledgeBase.bank_id.is_(None))
            )
        if language_code:
            statement = statement.where(KnowledgeBase.language_code == language_code)
        result = await self._session.execute(statement)
        return list(result.scalars().all())


class VectorChunkRepository:
    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def add_many(self, chunks: list[VectorChunk]) -> list[VectorChunk]:
        self._session.add_all(chunks)
        await self._session.flush()
        return chunks

    async def semantic_search(
        self,
        *,
        query_embedding: list[float],
        top_k: int,
        bank_id: UUID | None,
        knowledge_base_id: UUID | None,
        language_code: str | None,
        metadata_filters: dict,
    ) -> list[tuple[VectorChunk, float]]:
        distance = VectorChunk.embedding.cosine_distance(query_embedding)
        statement = self._filtered_select(bank_id, knowledge_base_id, language_code, metadata_filters)
        statement = statement.add_columns((1 - distance).label("semantic_score")).order_by(distance).limit(top_k)
        result = await self._session.execute(statement)
        return [(row[0], float(row.semantic_score)) for row in result.all()]

    async def bm25_search(
        self,
        *,
        query: str,
        top_k: int,
        bank_id: UUID | None,
        knowledge_base_id: UUID | None,
        language_code: str | None,
        metadata_filters: dict,
    ) -> list[tuple[VectorChunk, float]]:
        ts_query = func.websearch_to_tsquery("simple", query)
        rank = func.ts_rank_cd(VectorChunk.content_tsv, ts_query)
        statement = self._filtered_select(bank_id, knowledge_base_id, language_code, metadata_filters)
        statement = (
            statement.where(VectorChunk.content_tsv.op("@@")(ts_query))
            .add_columns(rank.label("bm25_score"))
            .order_by(rank.desc())
            .limit(top_k)
        )
        result = await self._session.execute(statement)
        return [(row[0], float(row.bm25_score)) for row in result.all()]

    def _filtered_select(
        self,
        bank_id: UUID | None,
        knowledge_base_id: UUID | None,
        language_code: str | None,
        metadata_filters: dict,
    ) -> Select:
        statement = select(VectorChunk).where(VectorChunk.deleted_at.is_(None))
        if bank_id:
            statement = statement.where((VectorChunk.bank_id == bank_id) | (VectorChunk.bank_id.is_(None)))
        if knowledge_base_id:
            statement = statement.where(VectorChunk.knowledge_base_id == knowledge_base_id)
        if language_code:
            statement = statement.where(VectorChunk.language_code == language_code)
        if metadata_filters:
            statement = statement.where(VectorChunk.metadata_json.contains(metadata_filters))
        return statement


class EmbeddingCacheRepository:
    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def get(self, cache_key: str, embedding_model: str) -> EmbeddingCacheEntry | None:
        result = await self._session.execute(
            select(EmbeddingCacheEntry).where(
                EmbeddingCacheEntry.cache_key == cache_key,
                EmbeddingCacheEntry.embedding_model == embedding_model,
                (EmbeddingCacheEntry.expires_at.is_(None))
                | (EmbeddingCacheEntry.expires_at > datetime.now(UTC)),
            )
        )
        return result.scalar_one_or_none()

    async def upsert(self, entry: EmbeddingCacheEntry) -> EmbeddingCacheEntry:
        await self._session.execute(
            text(
                """
                INSERT INTO embedding_cache_entries
                    (id, cache_key, embedding_model, embedding, expires_at, created_at, updated_at)
                VALUES
                    (:id, :cache_key, :embedding_model, :embedding, :expires_at, now(), now())
                ON CONFLICT (cache_key, embedding_model)
                DO UPDATE SET embedding = EXCLUDED.embedding,
                              expires_at = EXCLUDED.expires_at,
                              updated_at = now()
                """
            ),
            {
                "id": entry.id,
                "cache_key": entry.cache_key,
                "embedding_model": entry.embedding_model,
                "embedding": entry.embedding,
                "expires_at": entry.expires_at,
            },
        )
        await self._session.flush()
        return entry


class RetrievalEventRepository:
    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def record(self, event: RetrievalEvent) -> RetrievalEvent:
        self._session.add(event)
        await self._session.flush()
        return event
