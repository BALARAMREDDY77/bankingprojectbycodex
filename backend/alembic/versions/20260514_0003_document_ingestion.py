"""document ingestion architecture

Revision ID: 20260514_0003
Revises: 20260514_0002
Create Date: 2026-05-14
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql

revision: str = "20260514_0003"
down_revision: str | None = "20260514_0002"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None

document_type = postgresql.ENUM(
    "aadhaar",
    "pan",
    "salary_slip",
    "bank_statement",
    "loan_application_pdf",
    name="document_type",
)


def upgrade() -> None:
    document_type.create(op.get_bind(), checkfirst=True)
    op.execute("ALTER TYPE document_status ADD VALUE IF NOT EXISTS 'processing'")
    op.execute("ALTER TYPE document_status ADD VALUE IF NOT EXISTS 'failed'")

    op.add_column("uploaded_documents", sa.Column("parent_document_id", postgresql.UUID(as_uuid=True)))
    op.add_column("uploaded_documents", sa.Column("document_type", document_type))
    op.add_column(
        "uploaded_documents",
        sa.Column("version_number", sa.Integer(), nullable=False, server_default="1"),
    )
    op.add_column("uploaded_documents", sa.Column("extracted_metadata", postgresql.JSONB()))
    op.add_column("uploaded_documents", sa.Column("extracted_text_storage_key", sa.String(length=512)))
    op.add_column("uploaded_documents", sa.Column("chunks_storage_key", sa.String(length=512)))
    op.add_column(
        "uploaded_documents", sa.Column("embedding_payload_storage_key", sa.String(length=512))
    )
    op.add_column(
        "uploaded_documents",
        sa.Column("processing_attempts", sa.Integer(), nullable=False, server_default="0"),
    )
    op.add_column("uploaded_documents", sa.Column("processed_at", sa.DateTime(timezone=True)))
    op.add_column("uploaded_documents", sa.Column("error_message", sa.Text()))
    op.create_foreign_key(
        "fk_uploaded_documents_parent_document_id",
        "uploaded_documents",
        "uploaded_documents",
        ["parent_document_id"],
        ["id"],
    )
    op.create_index("ix_uploaded_documents_parent_document_id", "uploaded_documents", ["parent_document_id"])
    op.create_index(
        "ix_uploaded_documents_parent_version",
        "uploaded_documents",
        ["parent_document_id", "version_number"],
    )


def downgrade() -> None:
    op.drop_index("ix_uploaded_documents_parent_version", table_name="uploaded_documents")
    op.drop_index("ix_uploaded_documents_parent_document_id", table_name="uploaded_documents")
    op.drop_constraint(
        "fk_uploaded_documents_parent_document_id", "uploaded_documents", type_="foreignkey"
    )
    op.drop_column("uploaded_documents", "error_message")
    op.drop_column("uploaded_documents", "processed_at")
    op.drop_column("uploaded_documents", "processing_attempts")
    op.drop_column("uploaded_documents", "embedding_payload_storage_key")
    op.drop_column("uploaded_documents", "chunks_storage_key")
    op.drop_column("uploaded_documents", "extracted_text_storage_key")
    op.drop_column("uploaded_documents", "extracted_metadata")
    op.drop_column("uploaded_documents", "version_number")
    op.drop_column("uploaded_documents", "document_type")
    op.drop_column("uploaded_documents", "parent_document_id")
    document_type.drop(op.get_bind(), checkfirst=True)
