from uuid import UUID

from app.modules.documents.schemas.documents import Chunk, EmbeddingPreparationRecord


class EmbeddingPreparationService:
    def prepare(self, document_id: UUID, chunks: list[Chunk]) -> list[EmbeddingPreparationRecord]:
        return [
            EmbeddingPreparationRecord(
                document_id=document_id,
                chunk_index=chunk.index,
                text=chunk.text,
                metadata=chunk.metadata,
            )
            for chunk in chunks
        ]
