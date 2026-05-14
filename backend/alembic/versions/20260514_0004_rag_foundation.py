"""rag foundation

Revision ID: 20260514_0004
Revises: 20260514_0003
Create Date: 2026-05-14
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op
from pgvector.sqlalchemy import Vector
from sqlalchemy.dialects import postgresql

revision: str = "20260514_0004"
down_revision: str | None = "20260514_0003"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None


def audit_columns() -> list[sa.Column]:
    return [
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column("deleted_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("created_by_user_id", postgresql.UUID(as_uuid=True), nullable=True),
        sa.Column("updated_by_user_id", postgresql.UUID(as_uuid=True), nullable=True),
    ]


def upgrade() -> None:
    op.execute("CREATE EXTENSION IF NOT EXISTS vector")

    op.create_table(
        "knowledge_bases",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column("bank_id", postgresql.UUID(as_uuid=True), nullable=True),
        sa.Column("name", sa.String(length=255), nullable=False),
        sa.Column("scope", sa.String(length=64), nullable=False),
        sa.Column("language_code", sa.String(length=16), nullable=False),
        sa.Column("description", sa.Text(), nullable=True),
        sa.Column("is_active", sa.Boolean(), nullable=False, server_default=sa.true()),
        sa.Column("metadata_json", postgresql.JSONB(), nullable=True),
        *audit_columns(),
        sa.ForeignKeyConstraint(["bank_id"], ["banks.id"]),
    )
    op.create_index("ix_knowledge_bases_bank_id", "knowledge_bases", ["bank_id"])
    op.create_index("ix_knowledge_bases_deleted_at", "knowledge_bases", ["deleted_at"])
    op.create_index("ix_knowledge_bases_created_by_user_id", "knowledge_bases", ["created_by_user_id"])
    op.create_index("ix_knowledge_bases_updated_by_user_id", "knowledge_bases", ["updated_by_user_id"])
    op.create_index("ix_knowledge_bases_bank_active", "knowledge_bases", ["bank_id", "is_active"])
    op.create_index("ix_knowledge_bases_scope_language", "knowledge_bases", ["scope", "language_code"])

    op.create_table(
        "vector_chunks",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column("knowledge_base_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("document_id", postgresql.UUID(as_uuid=True), nullable=True),
        sa.Column("bank_id", postgresql.UUID(as_uuid=True), nullable=True),
        sa.Column("chunk_index", sa.Integer(), nullable=False),
        sa.Column("content", sa.Text(), nullable=False),
        sa.Column("content_tsv", postgresql.TSVECTOR(), nullable=True),
        sa.Column("language_code", sa.String(length=16), nullable=False),
        sa.Column("embedding_model", sa.String(length=128), nullable=False),
        sa.Column("embedding", Vector(384), nullable=False),
        sa.Column("metadata_json", postgresql.JSONB(), nullable=True),
        *audit_columns(),
        sa.ForeignKeyConstraint(["knowledge_base_id"], ["knowledge_bases.id"]),
        sa.ForeignKeyConstraint(["document_id"], ["uploaded_documents.id"]),
        sa.ForeignKeyConstraint(["bank_id"], ["banks.id"]),
    )
    op.execute(
        "CREATE INDEX ix_vector_chunks_embedding_hnsw ON vector_chunks "
        "USING hnsw (embedding vector_cosine_ops)"
    )
    op.execute(
        "CREATE INDEX ix_vector_chunks_content_tsv_gin ON vector_chunks USING gin (content_tsv)"
    )
    op.create_index("ix_vector_chunks_knowledge_base_id", "vector_chunks", ["knowledge_base_id"])
    op.create_index("ix_vector_chunks_document_id", "vector_chunks", ["document_id"])
    op.create_index("ix_vector_chunks_bank_id", "vector_chunks", ["bank_id"])
    op.create_index("ix_vector_chunks_deleted_at", "vector_chunks", ["deleted_at"])
    op.create_index("ix_vector_chunks_language", "vector_chunks", ["language_code"])
    op.create_index("ix_vector_chunks_kb_document", "vector_chunks", ["knowledge_base_id", "document_id"])
    op.create_index("ix_vector_chunks_metadata_gin", "vector_chunks", ["metadata_json"], postgresql_using="gin")
    op.execute(
        """
        CREATE OR REPLACE FUNCTION vector_chunks_tsvector_update()
        RETURNS trigger AS $$
        BEGIN
            NEW.content_tsv := to_tsvector('simple', coalesce(NEW.content, ''));
            RETURN NEW;
        END
        $$ LANGUAGE plpgsql
        """
    )
    op.execute(
        """
        CREATE TRIGGER trg_vector_chunks_tsvector_update
        BEFORE INSERT OR UPDATE OF content ON vector_chunks
        FOR EACH ROW EXECUTE FUNCTION vector_chunks_tsvector_update()
        """
    )

    op.create_table(
        "embedding_cache_entries",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column("cache_key", sa.String(length=128), nullable=False),
        sa.Column("embedding_model", sa.String(length=128), nullable=False),
        sa.Column("embedding", Vector(384), nullable=False),
        sa.Column("expires_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
    )
    op.create_index(
        "ix_embedding_cache_key_model",
        "embedding_cache_entries",
        ["cache_key", "embedding_model"],
        unique=True,
    )
    op.create_index("ix_embedding_cache_entries_expires_at", "embedding_cache_entries", ["expires_at"])

    op.create_table(
        "retrieval_events",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column("bank_id", postgresql.UUID(as_uuid=True), nullable=True),
        sa.Column("knowledge_base_id", postgresql.UUID(as_uuid=True), nullable=True),
        sa.Column("correlation_id", sa.String(length=64), nullable=True),
        sa.Column("query", sa.Text(), nullable=False),
        sa.Column("language_code", sa.String(length=16), nullable=True),
        sa.Column("top_k", sa.Integer(), nullable=False),
        sa.Column("semantic_weight", sa.Numeric(5, 4), nullable=False),
        sa.Column("bm25_weight", sa.Numeric(5, 4), nullable=False),
        sa.Column("latency_ms", sa.Integer(), nullable=True),
        sa.Column("result_count", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("metadata_filters", postgresql.JSONB(), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
    )
    op.create_index("ix_retrieval_events_bank_id", "retrieval_events", ["bank_id"])
    op.create_index("ix_retrieval_events_knowledge_base_id", "retrieval_events", ["knowledge_base_id"])
    op.create_index("ix_retrieval_events_bank_created", "retrieval_events", ["bank_id", "created_at"])
    op.create_index("ix_retrieval_events_correlation", "retrieval_events", ["correlation_id"])


def downgrade() -> None:
    op.drop_table("retrieval_events")
    op.drop_table("embedding_cache_entries")
    op.drop_index("ix_vector_chunks_metadata_gin", table_name="vector_chunks")
    op.execute("DROP TRIGGER IF EXISTS trg_vector_chunks_tsvector_update ON vector_chunks")
    op.execute("DROP FUNCTION IF EXISTS vector_chunks_tsvector_update")
    op.drop_index("ix_vector_chunks_kb_document", table_name="vector_chunks")
    op.drop_index("ix_vector_chunks_language", table_name="vector_chunks")
    op.drop_index("ix_vector_chunks_deleted_at", table_name="vector_chunks")
    op.drop_index("ix_vector_chunks_bank_id", table_name="vector_chunks")
    op.drop_index("ix_vector_chunks_document_id", table_name="vector_chunks")
    op.drop_index("ix_vector_chunks_knowledge_base_id", table_name="vector_chunks")
    op.execute("DROP INDEX IF EXISTS ix_vector_chunks_content_tsv_gin")
    op.execute("DROP INDEX IF EXISTS ix_vector_chunks_embedding_hnsw")
    op.drop_table("vector_chunks")
    op.drop_table("knowledge_bases")
