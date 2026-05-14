import logging
from uuid import UUID

from sqlalchemy.ext.asyncio import AsyncSession

from app.config.settings import Settings
from app.models.rag import VectorChunk
from app.modules.documents.schemas.documents import EmbeddingPreparationRecord
from app.modules.rag.repositories.rag_repository import VectorChunkRepository
from app.modules.rag.services.embedding import EmbeddingService

logger = logging.getLogger(__name__)


class VectorIndexingService:
    def __init__(self, session: AsyncSession, settings: Settings) -> None:
        self._settings = settings
        self._embeddings = EmbeddingService(session, settings)
        self._chunks = VectorChunkRepository(session)

    async def index_records(
        self,
        *,
        knowledge_base_id: UUID,
        records: list[EmbeddingPreparationRecord],
        bank_id: UUID | None,
        document_id: UUID | None,
        language_code: str,
        created_by_user_id: UUID | None = None,
    ) -> list[VectorChunk]:
        vector_chunks: list[VectorChunk] = []
        for record in records:
            vector_chunks.append(
                VectorChunk(
                    knowledge_base_id=knowledge_base_id,
                    document_id=document_id or record.document_id,
                    bank_id=bank_id,
                    chunk_index=record.chunk_index,
                    content=record.text,
                    language_code=language_code,
                    embedding_model=self._settings.embedding_model_name,
                    embedding=await self._embeddings.embed_with_cache(record.text),
                    metadata_json=record.metadata,
                    created_by_user_id=created_by_user_id,
                    updated_by_user_id=created_by_user_id,
                )
            )
        indexed = await self._chunks.add_many(vector_chunks)
        logger.info(
            "vector_chunks_indexed",
            extra={
                "knowledge_base_id": str(knowledge_base_id),
                "document_id": str(document_id) if document_id else None,
                "chunk_count": len(indexed),
            },
        )
        return indexed
