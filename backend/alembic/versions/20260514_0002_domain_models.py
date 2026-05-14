"""domain database architecture

Revision ID: 20260514_0002
Revises: 20260514_0001
Create Date: 2026-05-14
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql

revision: str = "20260514_0002"
down_revision: str | None = "20260514_0001"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None

loan_application_status = postgresql.ENUM(
    "draft", "submitted", "under_review", "approved", "rejected", "withdrawn",
    name="loan_application_status",
)
document_status = postgresql.ENUM(
    "pending_scan", "accepted", "rejected", "quarantined", name="document_status"
)
fraud_report_status = postgresql.ENUM(
    "open", "under_review", "confirmed", "dismissed", "closed", name="fraud_report_status"
)
severity = postgresql.ENUM("low", "medium", "high", "critical", name="severity")
alert_severity = postgresql.ENUM("low", "medium", "high", "critical", name="alert_severity")
transaction_direction = postgresql.ENUM("debit", "credit", name="transaction_direction")
transaction_status = postgresql.ENUM(
    "pending", "posted", "failed", "reversed", name="transaction_status"
)
alert_status = postgresql.ENUM("open", "acknowledged", "resolved", name="alert_status")
chat_role = postgresql.ENUM("user", "assistant", "system", name="chat_role")
agent_trace_status = postgresql.ENUM(
    "started", "succeeded", "failed", name="agent_trace_status"
)


def create_audit_columns() -> list[sa.Column]:
    return [
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column("deleted_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("created_by_user_id", postgresql.UUID(as_uuid=True), nullable=True),
        sa.Column("updated_by_user_id", postgresql.UUID(as_uuid=True), nullable=True),
    ]


def create_common_indexes(table_name: str) -> None:
    op.create_index(f"ix_{table_name}_deleted_at", table_name, ["deleted_at"])
    op.create_index(f"ix_{table_name}_created_by_user_id", table_name, ["created_by_user_id"])
    op.create_index(f"ix_{table_name}_updated_by_user_id", table_name, ["updated_by_user_id"])


def drop_common_indexes(table_name: str) -> None:
    op.drop_index(f"ix_{table_name}_updated_by_user_id", table_name=table_name)
    op.drop_index(f"ix_{table_name}_created_by_user_id", table_name=table_name)
    op.drop_index(f"ix_{table_name}_deleted_at", table_name=table_name)


def upgrade() -> None:
    for enum in (
        loan_application_status,
        document_status,
        fraud_report_status,
        severity,
        alert_severity,
        transaction_direction,
        transaction_status,
        alert_status,
        chat_role,
        agent_trace_status,
    ):
        enum.create(op.get_bind(), checkfirst=True)

    op.create_table(
        "banks",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column("name", sa.String(length=255), nullable=False),
        sa.Column("routing_number", sa.String(length=32), nullable=False),
        sa.Column("swift_code", sa.String(length=32), nullable=True),
        sa.Column("country_code", sa.String(length=2), nullable=False),
        *create_audit_columns(),
        sa.UniqueConstraint("routing_number", name="uq_banks_routing_number"),
        sa.UniqueConstraint("swift_code", name="uq_banks_swift_code"),
    )
    create_common_indexes("banks")
    op.create_index("ix_banks_routing_number_active", "banks", ["routing_number", "deleted_at"])
    op.create_index("ix_banks_swift_code_active", "banks", ["swift_code", "deleted_at"])

    op.add_column("users", sa.Column("bank_id", postgresql.UUID(as_uuid=True), nullable=True))
    op.add_column("users", sa.Column("deleted_at", sa.DateTime(timezone=True), nullable=True))
    op.add_column("users", sa.Column("created_by_user_id", postgresql.UUID(as_uuid=True), nullable=True))
    op.add_column("users", sa.Column("updated_by_user_id", postgresql.UUID(as_uuid=True), nullable=True))
    op.create_foreign_key("fk_users_bank_id_banks", "users", "banks", ["bank_id"], ["id"])
    op.create_index("ix_users_bank_id", "users", ["bank_id"])
    op.create_index("ix_users_deleted_at", "users", ["deleted_at"])
    op.create_index("ix_users_created_by_user_id", "users", ["created_by_user_id"])
    op.create_index("ix_users_updated_by_user_id", "users", ["updated_by_user_id"])

    op.create_table(
        "loan_applications",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column("user_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("bank_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("application_number", sa.String(length=64), nullable=False),
        sa.Column("requested_amount", sa.Numeric(18, 2), nullable=False),
        sa.Column("currency", sa.String(length=3), nullable=False),
        sa.Column("status", loan_application_status, nullable=False),
        sa.Column("purpose", sa.Text(), nullable=True),
        sa.Column("risk_score", sa.Numeric(5, 2), nullable=True),
        sa.Column("submitted_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("decided_at", sa.DateTime(timezone=True), nullable=True),
        *create_audit_columns(),
        sa.ForeignKeyConstraint(["user_id"], ["users.id"]),
        sa.ForeignKeyConstraint(["bank_id"], ["banks.id"]),
        sa.UniqueConstraint("application_number", name="uq_loan_applications_application_number"),
    )
    create_common_indexes("loan_applications")
    op.create_index("ix_loan_applications_user_id", "loan_applications", ["user_id"])
    op.create_index("ix_loan_applications_bank_id", "loan_applications", ["bank_id"])
    op.create_index("ix_loan_applications_user_status", "loan_applications", ["user_id", "status"])
    op.create_index("ix_loan_applications_bank_status", "loan_applications", ["bank_id", "status"])

    op.create_table(
        "uploaded_documents",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column("user_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("loan_application_id", postgresql.UUID(as_uuid=True), nullable=True),
        sa.Column("storage_key", sa.String(length=512), nullable=False),
        sa.Column("original_filename", sa.String(length=255), nullable=False),
        sa.Column("content_type", sa.String(length=128), nullable=False),
        sa.Column("size_bytes", sa.Integer(), nullable=False),
        sa.Column("checksum_sha256", sa.String(length=64), nullable=False),
        sa.Column("status", document_status, nullable=False),
        sa.Column("scan_metadata", postgresql.JSONB(), nullable=True),
        *create_audit_columns(),
        sa.ForeignKeyConstraint(["user_id"], ["users.id"]),
        sa.ForeignKeyConstraint(["loan_application_id"], ["loan_applications.id"]),
        sa.UniqueConstraint("storage_key", name="uq_uploaded_documents_storage_key"),
    )
    create_common_indexes("uploaded_documents")
    op.create_index("ix_uploaded_documents_user_id", "uploaded_documents", ["user_id"])
    op.create_index("ix_uploaded_documents_checksum_sha256", "uploaded_documents", ["checksum_sha256"])
    op.create_index("ix_uploaded_documents_user_status", "uploaded_documents", ["user_id", "status"])
    op.create_index("ix_uploaded_documents_loan", "uploaded_documents", ["loan_application_id"])

    op.create_table(
        "transactions",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column("bank_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("user_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("external_reference", sa.String(length=128), nullable=False),
        sa.Column("amount", sa.Numeric(18, 2), nullable=False),
        sa.Column("currency", sa.String(length=3), nullable=False),
        sa.Column("direction", transaction_direction, nullable=False),
        sa.Column("status", transaction_status, nullable=False),
        sa.Column("posted_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("counterparty_name", sa.String(length=255), nullable=True),
        sa.Column("counterparty_account_hash", sa.String(length=128), nullable=True),
        sa.Column("metadata_json", postgresql.JSONB(), nullable=True),
        *create_audit_columns(),
        sa.ForeignKeyConstraint(["bank_id"], ["banks.id"]),
        sa.ForeignKeyConstraint(["user_id"], ["users.id"]),
    )
    create_common_indexes("transactions")
    op.create_index("ix_transactions_bank_id", "transactions", ["bank_id"])
    op.create_index("ix_transactions_user_id", "transactions", ["user_id"])
    op.create_index("ix_transactions_posted_at", "transactions", ["posted_at"])
    op.create_index("ix_transactions_user_posted_at", "transactions", ["user_id", "posted_at"])
    op.create_index("ix_transactions_bank_status", "transactions", ["bank_id", "status"])
    op.create_index("ix_transactions_external_reference", "transactions", ["external_reference"])

    op.create_table(
        "fraud_reports",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column("transaction_id", postgresql.UUID(as_uuid=True), nullable=True),
        sa.Column("user_id", postgresql.UUID(as_uuid=True), nullable=True),
        sa.Column("reviewer_user_id", postgresql.UUID(as_uuid=True), nullable=True),
        sa.Column("status", fraud_report_status, nullable=False),
        sa.Column("severity", severity, nullable=False),
        sa.Column("summary", sa.Text(), nullable=False),
        sa.Column("evidence", postgresql.JSONB(), nullable=True),
        sa.Column("resolved_at", sa.DateTime(timezone=True), nullable=True),
        *create_audit_columns(),
        sa.ForeignKeyConstraint(["transaction_id"], ["transactions.id"]),
        sa.ForeignKeyConstraint(["user_id"], ["users.id"]),
        sa.ForeignKeyConstraint(["reviewer_user_id"], ["users.id"]),
    )
    create_common_indexes("fraud_reports")
    op.create_index("ix_fraud_reports_transaction_id", "fraud_reports", ["transaction_id"])
    op.create_index("ix_fraud_reports_user_id", "fraud_reports", ["user_id"])
    op.create_index("ix_fraud_reports_reviewer_user_id", "fraud_reports", ["reviewer_user_id"])
    op.create_index("ix_fraud_reports_status_severity", "fraud_reports", ["status", "severity"])
    op.create_index("ix_fraud_reports_reviewer_status", "fraud_reports", ["reviewer_user_id", "status"])

    op.create_table(
        "ai_reports",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column("loan_application_id", postgresql.UUID(as_uuid=True), nullable=True),
        sa.Column("fraud_report_id", postgresql.UUID(as_uuid=True), nullable=True),
        sa.Column("report_type", sa.String(length=64), nullable=False),
        sa.Column("model_name", sa.String(length=128), nullable=False),
        sa.Column("model_version", sa.String(length=64), nullable=True),
        sa.Column("confidence_score", sa.Numeric(5, 2), nullable=True),
        sa.Column("report_payload", postgresql.JSONB(), nullable=False),
        *create_audit_columns(),
        sa.ForeignKeyConstraint(["loan_application_id"], ["loan_applications.id"]),
        sa.ForeignKeyConstraint(["fraud_report_id"], ["fraud_reports.id"]),
    )
    create_common_indexes("ai_reports")
    op.create_index("ix_ai_reports_loan_type", "ai_reports", ["loan_application_id", "report_type"])
    op.create_index("ix_ai_reports_fraud_type", "ai_reports", ["fraud_report_id", "report_type"])

    op.create_table(
        "chat_history",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column("user_id", postgresql.UUID(as_uuid=True), nullable=True),
        sa.Column("session_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("role", chat_role, nullable=False),
        sa.Column("content", sa.Text(), nullable=False),
        sa.Column("metadata_json", postgresql.JSONB(), nullable=True),
        *create_audit_columns(),
        sa.ForeignKeyConstraint(["user_id"], ["users.id"]),
    )
    create_common_indexes("chat_history")
    op.create_index("ix_chat_history_user_id", "chat_history", ["user_id"])
    op.create_index("ix_chat_history_session_id", "chat_history", ["session_id"])
    op.create_index("ix_chat_history_session_created", "chat_history", ["session_id", "created_at"])
    op.create_index("ix_chat_history_user_created", "chat_history", ["user_id", "created_at"])

    op.create_table(
        "alerts",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column("user_id", postgresql.UUID(as_uuid=True), nullable=True),
        sa.Column("fraud_report_id", postgresql.UUID(as_uuid=True), nullable=True),
        sa.Column("alert_type", sa.String(length=64), nullable=False),
        sa.Column("severity", alert_severity, nullable=False),
        sa.Column("status", alert_status, nullable=False),
        sa.Column("message", sa.Text(), nullable=False),
        sa.Column("acknowledged_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("resolved_at", sa.DateTime(timezone=True), nullable=True),
        *create_audit_columns(),
        sa.ForeignKeyConstraint(["user_id"], ["users.id"]),
        sa.ForeignKeyConstraint(["fraud_report_id"], ["fraud_reports.id"]),
    )
    create_common_indexes("alerts")
    op.create_index("ix_alerts_user_id", "alerts", ["user_id"])
    op.create_index("ix_alerts_fraud_report_id", "alerts", ["fraud_report_id"])
    op.create_index("ix_alerts_user_status", "alerts", ["user_id", "status"])
    op.create_index("ix_alerts_severity_status", "alerts", ["severity", "status"])

    op.create_table(
        "agent_traces",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column("correlation_id", sa.String(length=64), nullable=True),
        sa.Column("agent_name", sa.String(length=128), nullable=False),
        sa.Column("trace_type", sa.String(length=64), nullable=False),
        sa.Column("status", agent_trace_status, nullable=False),
        sa.Column("input_payload", postgresql.JSONB(), nullable=True),
        sa.Column("output_payload", postgresql.JSONB(), nullable=True),
        sa.Column("error_message", sa.Text(), nullable=True),
        sa.Column("latency_ms", sa.Integer(), nullable=True),
        *create_audit_columns(),
    )
    create_common_indexes("agent_traces")
    op.create_index("ix_agent_traces_correlation", "agent_traces", ["correlation_id"])
    op.create_index("ix_agent_traces_status_created", "agent_traces", ["status", "created_at"])

    op.create_table(
        "system_metrics",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column("metric_name", sa.String(length=128), nullable=False),
        sa.Column("metric_value", sa.Numeric(18, 6), nullable=False),
        sa.Column("unit", sa.String(length=32), nullable=True),
        sa.Column("source", sa.String(length=128), nullable=False),
        sa.Column("dimensions", postgresql.JSONB(), nullable=True),
        sa.Column("recorded_at", sa.DateTime(timezone=True), nullable=False),
        *create_audit_columns(),
    )
    create_common_indexes("system_metrics")
    op.create_index("ix_system_metrics_recorded_at", "system_metrics", ["recorded_at"])
    op.create_index("ix_system_metrics_name_recorded", "system_metrics", ["metric_name", "recorded_at"])
    op.create_index("ix_system_metrics_source_recorded", "system_metrics", ["source", "recorded_at"])


def downgrade() -> None:
    for table_name in (
        "system_metrics",
        "agent_traces",
        "alerts",
        "chat_history",
        "ai_reports",
        "fraud_reports",
        "transactions",
        "uploaded_documents",
        "loan_applications",
    ):
        op.drop_table(table_name)

    op.drop_index("ix_users_updated_by_user_id", table_name="users")
    op.drop_index("ix_users_created_by_user_id", table_name="users")
    op.drop_index("ix_users_deleted_at", table_name="users")
    op.drop_index("ix_users_bank_id", table_name="users")
    op.drop_constraint("fk_users_bank_id_banks", "users", type_="foreignkey")
    op.drop_column("users", "updated_by_user_id")
    op.drop_column("users", "created_by_user_id")
    op.drop_column("users", "deleted_at")
    op.drop_column("users", "bank_id")

    op.drop_index("ix_banks_swift_code_active", table_name="banks")
    op.drop_index("ix_banks_routing_number_active", table_name="banks")
    drop_common_indexes("banks")
    op.drop_table("banks")

    for enum in (
        agent_trace_status,
        chat_role,
        alert_status,
        transaction_status,
        transaction_direction,
        alert_severity,
        severity,
        fraud_report_status,
        document_status,
        loan_application_status,
    ):
        enum.drop(op.get_bind(), checkfirst=True)
