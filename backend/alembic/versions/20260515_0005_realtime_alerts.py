"""realtime event and alert infrastructure

Revision ID: 20260515_0005
Revises: 20260514_0004
Create Date: 2026-05-15
"""

from collections.abc import Sequence

import sqlalchemy as sa
from alembic import op
from sqlalchemy.dialects import postgresql

revision: str = "20260515_0005"
down_revision: str | None = "20260514_0004"
branch_labels: str | Sequence[str] | None = None
depends_on: str | Sequence[str] | None = None

event_type = postgresql.ENUM(
    "fraud_detection",
    "suspicious_transaction",
    "document_verification_failed",
    "ai_confidence_failed",
    "suspicious_login",
    "risk_threshold_violated",
    "escalation_triggered",
    "kyc_complete",
    "fraud_analysis_running",
    "eligibility_generated",
    name="event_type",
)
event_status = postgresql.ENUM("received", "processing", "completed", "failed", name="event_status")
notification_channel = postgresql.ENUM("email", "sms", "in_app", name="notification_channel")
notification_status = postgresql.ENUM("pending", "sent", "failed", "retrying", name="notification_status")
escalation_status = postgresql.ENUM("open", "assigned", "overridden", "closed", name="escalation_status")
queue_task_status_enum = postgresql.ENUM(
    "queued", "running", "succeeded", "failed", "retrying", name="queue_task_status_enum"
)


def upgrade() -> None:
    for enum in (
        event_type,
        event_status,
        notification_channel,
        notification_status,
        escalation_status,
        queue_task_status_enum,
    ):
        enum.create(op.get_bind(), checkfirst=True)

    op.execute("ALTER TYPE alert_status ADD VALUE IF NOT EXISTS 'dismissed'")

    op.create_table(
        "event_logs",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column("event_type", event_type, nullable=False),
        sa.Column("status", event_status, nullable=False),
        sa.Column("bank_id", postgresql.UUID(as_uuid=True), nullable=True),
        sa.Column("user_id", postgresql.UUID(as_uuid=True), nullable=True),
        sa.Column("correlation_id", sa.String(length=64), nullable=True),
        sa.Column("idempotency_key", sa.String(length=128), nullable=False),
        sa.Column("payload", postgresql.JSONB(), nullable=False),
        sa.Column("metadata_json", postgresql.JSONB(), nullable=True),
        sa.Column("processed_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("error_message", sa.Text(), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.ForeignKeyConstraint(["bank_id"], ["banks.id"]),
        sa.ForeignKeyConstraint(["user_id"], ["users.id"]),
    )
    op.create_index("ix_event_logs_type_status", "event_logs", ["event_type", "status"])
    op.create_index("ix_event_logs_bank_created", "event_logs", ["bank_id", "created_at"])
    op.create_index("ix_event_logs_correlation", "event_logs", ["correlation_id"])
    op.create_index("ix_event_logs_idempotency", "event_logs", ["idempotency_key"], unique=True)

    op.add_column("alerts", sa.Column("priority_score", sa.Integer(), nullable=False, server_default="0"))
    op.add_column("alerts", sa.Column("bank_id", postgresql.UUID(as_uuid=True), nullable=True))
    op.add_column("alerts", sa.Column("event_log_id", postgresql.UUID(as_uuid=True), nullable=True))
    op.create_foreign_key("fk_alerts_bank_id_banks", "alerts", "banks", ["bank_id"], ["id"])
    op.create_foreign_key("fk_alerts_event_log_id_event_logs", "alerts", "event_logs", ["event_log_id"], ["id"])
    op.create_index("ix_alerts_bank_id", "alerts", ["bank_id"])
    op.create_index("ix_alerts_event_log_id", "alerts", ["event_log_id"])

    op.create_table(
        "notification_deliveries",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column("alert_id", postgresql.UUID(as_uuid=True), nullable=True),
        sa.Column("event_log_id", postgresql.UUID(as_uuid=True), nullable=True),
        sa.Column("user_id", postgresql.UUID(as_uuid=True), nullable=True),
        sa.Column("channel", notification_channel, nullable=False),
        sa.Column("status", notification_status, nullable=False),
        sa.Column("recipient", sa.String(length=320), nullable=False),
        sa.Column("locale", sa.String(length=16), nullable=False),
        sa.Column("subject", sa.String(length=255), nullable=True),
        sa.Column("message", sa.Text(), nullable=False),
        sa.Column("provider_message_id", sa.String(length=128), nullable=True),
        sa.Column("attempt_count", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("sent_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("error_message", sa.Text(), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.ForeignKeyConstraint(["alert_id"], ["alerts.id"]),
        sa.ForeignKeyConstraint(["event_log_id"], ["event_logs.id"]),
        sa.ForeignKeyConstraint(["user_id"], ["users.id"]),
    )
    op.create_index("ix_notification_deliveries_alert_id", "notification_deliveries", ["alert_id"])
    op.create_index("ix_notification_deliveries_event_log_id", "notification_deliveries", ["event_log_id"])
    op.create_index("ix_notification_deliveries_user_id", "notification_deliveries", ["user_id"])
    op.create_index("ix_notification_deliveries_user_status", "notification_deliveries", ["user_id", "status"])
    op.create_index("ix_notification_deliveries_alert_channel", "notification_deliveries", ["alert_id", "channel"])

    op.create_table(
        "escalation_history",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column("alert_id", postgresql.UUID(as_uuid=True), nullable=False),
        sa.Column("event_log_id", postgresql.UUID(as_uuid=True), nullable=True),
        sa.Column("assigned_reviewer_id", postgresql.UUID(as_uuid=True), nullable=True),
        sa.Column("status", escalation_status, nullable=False),
        sa.Column("reason", sa.Text(), nullable=False),
        sa.Column("override_reason", sa.Text(), nullable=True),
        sa.Column("assigned_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("closed_at", sa.DateTime(timezone=True), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.ForeignKeyConstraint(["alert_id"], ["alerts.id"]),
        sa.ForeignKeyConstraint(["event_log_id"], ["event_logs.id"]),
        sa.ForeignKeyConstraint(["assigned_reviewer_id"], ["users.id"]),
    )
    op.create_index("ix_escalation_history_alert", "escalation_history", ["alert_id"])
    op.create_index("ix_escalation_history_assigned_reviewer_id", "escalation_history", ["assigned_reviewer_id"])
    op.create_index("ix_escalation_history_status_reviewer", "escalation_history", ["status", "assigned_reviewer_id"])

    op.create_table(
        "queue_task_status",
        sa.Column("id", postgresql.UUID(as_uuid=True), primary_key=True),
        sa.Column("queue_name", sa.String(length=128), nullable=False),
        sa.Column("task_name", sa.String(length=128), nullable=False),
        sa.Column("status", queue_task_status_enum, nullable=False),
        sa.Column("correlation_id", sa.String(length=64), nullable=True),
        sa.Column("payload", postgresql.JSONB(), nullable=True),
        sa.Column("attempt_count", sa.Integer(), nullable=False, server_default="0"),
        sa.Column("max_attempts", sa.Integer(), nullable=False, server_default="3"),
        sa.Column("latency_ms", sa.Integer(), nullable=True),
        sa.Column("locked_until", sa.DateTime(timezone=True), nullable=True),
        sa.Column("error_message", sa.Text(), nullable=True),
        sa.Column("created_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
        sa.Column("updated_at", sa.DateTime(timezone=True), server_default=sa.func.now(), nullable=False),
    )
    op.create_index("ix_queue_task_status_queue_status", "queue_task_status", ["queue_name", "status"])
    op.create_index("ix_queue_task_status_correlation", "queue_task_status", ["correlation_id"])


def downgrade() -> None:
    op.drop_table("queue_task_status")
    op.drop_table("escalation_history")
    op.drop_table("notification_deliveries")
    op.drop_index("ix_alerts_event_log_id", table_name="alerts")
    op.drop_index("ix_alerts_bank_id", table_name="alerts")
    op.drop_constraint("fk_alerts_event_log_id_event_logs", "alerts", type_="foreignkey")
    op.drop_constraint("fk_alerts_bank_id_banks", "alerts", type_="foreignkey")
    op.drop_column("alerts", "event_log_id")
    op.drop_column("alerts", "bank_id")
    op.drop_column("alerts", "priority_score")
    op.drop_table("event_logs")
    for enum in (
        queue_task_status_enum,
        escalation_status,
        notification_status,
        notification_channel,
        event_status,
        event_type,
    ):
        enum.drop(op.get_bind(), checkfirst=True)
