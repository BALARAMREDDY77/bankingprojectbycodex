from uuid import UUID

from pydantic import BaseModel, Field


class RetrievalContext(BaseModel):
    bank_id: UUID | None = None
    knowledge_base_id: UUID | None = None
    language_code: str | None = None
    metadata_filters: dict = Field(default_factory=dict)
    top_k: int | None = None


class RetrievalRequest(BaseModel):
    query: str = Field(min_length=1, max_length=4000)
    context: RetrievalContext = Field(default_factory=RetrievalContext)


class RetrievalResult(BaseModel):
    chunk_id: UUID
    knowledge_base_id: UUID
    document_id: UUID | None
    content: str
    metadata: dict
    semantic_score: float
    bm25_score: float
    rerank_score: float
    final_score: float


class RetrievalResponse(BaseModel):
    query: str
    results: list[RetrievalResult]
    latency_ms: int
