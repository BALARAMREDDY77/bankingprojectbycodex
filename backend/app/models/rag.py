from datetime import datetime
from uuid import UUID as PyUUID

from pgvector.sqlalchemy import Vector
from sqlalchemy import DateTime, ForeignKey, Index, Numeric, String, Text
from sqlalchemy.dialects.postgresql import JSONB, TSVECTOR
from sqlalchemy.dialects.postgresql import UUID as PGUUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base
from app.db.mixins import AuditFieldsMixin, SoftDeleteMixin, TimestampMixin, UUIDPrimaryKeyMixin


class KnowledgeBase(UUIDPrimaryKeyMixin, TimestampMixin, SoftDeleteMixin, AuditFieldsMixin, Base):
    __tablename__ = "knowledge_bases"
    __table_args__ = (
        Index("ix_knowledge_bases_bank_active", "bank_id", "is_active"),
        Index("ix_knowledge_bases_scope_language", "scope", "language_code"),
    )

    bank_id: Mapped[PyUUID | None] = mapped_column(ForeignKey("banks.id"), index=True)
    name: Mapped[str] = mapped_column(String(255), nullable=False)
    scope: Mapped[str] = mapped_column(String(64), nullable=False)
    language_code: Mapped[str] = mapped_column(String(16), nullable=False)
    description: Mapped[str | None] = mapped_column(Text)
    is_active: Mapped[bool] = mapped_column(default=True, nullable=False)
    metadata_json: Mapped[dict | None] = mapped_column(JSONB)

    bank = relationship("Bank")
    chunks = relationship("VectorChunk", back_populates="knowledge_base")


class VectorChunk(UUIDPrimaryKeyMixin, TimestampMixin, SoftDeleteMixin, AuditFieldsMixin, Base):
    __tablename__ = "vector_chunks"
    __table_args__ = (
        Index("ix_vector_chunks_kb_document", "knowledge_base_id", "document_id"),
        Index("ix_vector_chunks_language", "language_code"),
        Index("ix_vector_chunks_metadata_gin", "metadata_json", postgresql_using="gin"),
    )

    knowledge_base_id: Mapped[PyUUID] = mapped_column(
        ForeignKey("knowledge_bases.id"), nullable=False, index=True
    )
    document_id: Mapped[PyUUID | None] = mapped_column(ForeignKey("uploaded_documents.id"), index=True)
    bank_id: Mapped[PyUUID | None] = mapped_column(ForeignKey("banks.id"), index=True)
    chunk_index: Mapped[int] = mapped_column(nullable=False)
    content: Mapped[str] = mapped_column(Text, nullable=False)
    content_tsv: Mapped[str | None] = mapped_column(TSVECTOR)
    language_code: Mapped[str] = mapped_column(String(16), nullable=False)
    embedding_model: Mapped[str] = mapped_column(String(128), nullable=False)
    embedding: Mapped[list[float]] = mapped_column(Vector(384), nullable=False)
    metadata_json: Mapped[dict | None] = mapped_column(JSONB)

    knowledge_base = relationship("KnowledgeBase", back_populates="chunks")
    document = relationship("UploadedDocument")
    bank = relationship("Bank")


class EmbeddingCacheEntry(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    __tablename__ = "embedding_cache_entries"
    __table_args__ = (
        Index("ix_embedding_cache_key_model", "cache_key", "embedding_model", unique=True),
    )

    cache_key: Mapped[str] = mapped_column(String(128), nullable=False)
    embedding_model: Mapped[str] = mapped_column(String(128), nullable=False)
    embedding: Mapped[list[float]] = mapped_column(Vector(384), nullable=False)
    expires_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), index=True)


class RetrievalEvent(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    __tablename__ = "retrieval_events"
    __table_args__ = (
        Index("ix_retrieval_events_bank_created", "bank_id", "created_at"),
        Index("ix_retrieval_events_correlation", "correlation_id"),
    )

    bank_id: Mapped[PyUUID | None] = mapped_column(PGUUID(as_uuid=True), index=True)
    knowledge_base_id: Mapped[PyUUID | None] = mapped_column(PGUUID(as_uuid=True), index=True)
    correlation_id: Mapped[str | None] = mapped_column(String(64))
    query: Mapped[str] = mapped_column(Text, nullable=False)
    language_code: Mapped[str | None] = mapped_column(String(16))
    top_k: Mapped[int] = mapped_column(nullable=False)
    semantic_weight: Mapped[float] = mapped_column(Numeric(5, 4), nullable=False)
    bm25_weight: Mapped[float] = mapped_column(Numeric(5, 4), nullable=False)
    latency_ms: Mapped[int | None] = mapped_column()
    result_count: Mapped[int] = mapped_column(nullable=False, default=0)
    metadata_filters: Mapped[dict | None] = mapped_column(JSONB)
