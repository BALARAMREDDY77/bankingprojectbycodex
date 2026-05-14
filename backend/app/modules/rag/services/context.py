from uuid import UUID

from sqlalchemy.ext.asyncio import AsyncSession

from app.modules.rag.repositories.rag_repository import KnowledgeBaseRepository
from app.modules.rag.schemas.retrieval import RetrievalContext


class RetrievalContextService:
    def __init__(self, session: AsyncSession) -> None:
        self._knowledge_bases = KnowledgeBaseRepository(session)

    async def bank_context(
        self,
        *,
        bank_id: UUID | None,
        language_code: str | None,
        metadata_filters: dict | None = None,
        top_k: int | None = None,
    ) -> RetrievalContext:
        knowledge_bases = await self._knowledge_bases.list_active(
            bank_id=bank_id,
            language_code=language_code,
        )
        selected = knowledge_bases[0] if len(knowledge_bases) == 1 else None
        return RetrievalContext(
            bank_id=bank_id,
            knowledge_base_id=selected.id if selected else None,
            language_code=language_code,
            metadata_filters=metadata_filters or {},
            top_k=top_k,
        )
