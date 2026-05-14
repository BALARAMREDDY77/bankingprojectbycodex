import time
from uuid import UUID

from sqlalchemy.ext.asyncio import AsyncSession

from app.config.settings import Settings
from app.models.rag import RetrievalEvent
from app.modules.rag.repositories.rag_repository import RetrievalEventRepository, VectorChunkRepository
from app.modules.rag.schemas.retrieval import RetrievalContext, RetrievalResult
from app.modules.rag.services.embedding import EmbeddingService
from app.modules.rag.services.reranking import RerankingService


class RetrievalService:
    def __init__(self, session: AsyncSession, settings: Settings) -> None:
        self._session = session
        self._settings = settings
        self._chunks = VectorChunkRepository(session)
        self._events = RetrievalEventRepository(session)
        self._embeddings = EmbeddingService(session, settings)
        self._reranker = RerankingService()

    async def hybrid_retrieve(
        self,
        query: str,
        context: RetrievalContext,
        *,
        correlation_id: str | None = None,
    ) -> tuple[list[RetrievalResult], int]:
        started = time.perf_counter()
        top_k = context.top_k or self._settings.retrieval_default_top_k
        query_embedding = await self._embeddings.embed_with_cache(query)
        semantic_hits = await self._chunks.semantic_search(
            query_embedding=query_embedding,
            top_k=top_k * 2,
            bank_id=context.bank_id,
            knowledge_base_id=context.knowledge_base_id,
            language_code=context.language_code,
            metadata_filters=context.metadata_filters,
        )
        bm25_hits = await self._chunks.bm25_search(
            query=query,
            top_k=top_k * 2,
            bank_id=context.bank_id,
            knowledge_base_id=context.knowledge_base_id,
            language_code=context.language_code,
            metadata_filters=context.metadata_filters,
        )
        merged = self._merge_scores(semantic_hits, bm25_hits)
        reranked = self._reranker.rerank(query, merged, self._settings.retrieval_rerank_weight)[:top_k]
        latency_ms = int((time.perf_counter() - started) * 1000)
        await self._record_event(query, context, correlation_id, top_k, latency_ms, len(reranked))
        await self._session.commit()
        return reranked, latency_ms

    def _merge_scores(self, semantic_hits, bm25_hits) -> list[RetrievalResult]:
        by_id: dict[UUID, RetrievalResult] = {}
        for chunk, score in semantic_hits:
            by_id[chunk.id] = RetrievalResult(
                chunk_id=chunk.id,
                knowledge_base_id=chunk.knowledge_base_id,
                document_id=chunk.document_id,
                content=chunk.content,
                metadata=chunk.metadata_json or {},
                semantic_score=score,
                bm25_score=0.0,
                rerank_score=0.0,
                final_score=score * self._settings.retrieval_semantic_weight,
            )
        for chunk, score in bm25_hits:
            existing = by_id.get(chunk.id)
            weighted = score * self._settings.retrieval_bm25_weight
            if existing:
                by_id[chunk.id] = existing.model_copy(
                    update={
                        "bm25_score": score,
                        "final_score": existing.final_score + weighted,
                    }
                )
            else:
                by_id[chunk.id] = RetrievalResult(
                    chunk_id=chunk.id,
                    knowledge_base_id=chunk.knowledge_base_id,
                    document_id=chunk.document_id,
                    content=chunk.content,
                    metadata=chunk.metadata_json or {},
                    semantic_score=0.0,
                    bm25_score=score,
                    rerank_score=0.0,
                    final_score=weighted,
                )
        return sorted(by_id.values(), key=lambda item: item.final_score, reverse=True)

    async def _record_event(
        self,
        query: str,
        context: RetrievalContext,
        correlation_id: str | None,
        top_k: int,
        latency_ms: int,
        result_count: int,
    ) -> None:
        await self._events.record(
            RetrievalEvent(
                bank_id=context.bank_id,
                knowledge_base_id=context.knowledge_base_id,
                correlation_id=correlation_id,
                query=query,
                language_code=context.language_code,
                top_k=top_k,
                semantic_weight=self._settings.retrieval_semantic_weight,
                bm25_weight=self._settings.retrieval_bm25_weight,
                latency_ms=latency_ms,
                result_count=result_count,
                metadata_filters=context.metadata_filters or None,
            )
        )
