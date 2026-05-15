from datetime import datetime
from decimal import Decimal
from uuid import UUID as PyUUID

from sqlalchemy import DateTime, Enum, ForeignKey, Index, Numeric, String, Text
from sqlalchemy.dialects.postgresql import JSONB, UUID
from sqlalchemy.orm import Mapped, mapped_column, relationship

from app.db.base import Base
from app.db.mixins import AuditFieldsMixin, SoftDeleteMixin, TimestampMixin, UUIDPrimaryKeyMixin
from app.models.enums import (
    AgentTraceStatus,
    AlertStatus,
    ChatRole,
    DocumentStatus,
    DocumentType,
    EscalationStatus,
    EventStatus,
    EventType,
    FraudReportStatus,
    LoanApplicationStatus,
    NotificationChannel,
    NotificationStatus,
    QueueTaskStatus,
    Severity,
    TransactionDirection,
    TransactionStatus,
)


class Bank(UUIDPrimaryKeyMixin, TimestampMixin, SoftDeleteMixin, AuditFieldsMixin, Base):
    __tablename__ = "banks"
    __table_args__ = (
        Index("ix_banks_routing_number_active", "routing_number", "deleted_at"),
        Index("ix_banks_swift_code_active", "swift_code", "deleted_at"),
    )

    name: Mapped[str] = mapped_column(String(255), nullable=False)
    routing_number: Mapped[str] = mapped_column(String(32), unique=True, nullable=False)
    swift_code: Mapped[str | None] = mapped_column(String(32), unique=True)
    country_code: Mapped[str] = mapped_column(String(2), nullable=False)

    users = relationship("User", back_populates="bank")
    transactions = relationship("Transaction", back_populates="bank")
    loan_applications = relationship("LoanApplication", back_populates="bank")


class LoanApplication(UUIDPrimaryKeyMixin, TimestampMixin, SoftDeleteMixin, AuditFieldsMixin, Base):
    __tablename__ = "loan_applications"
    __table_args__ = (
        Index("ix_loan_applications_user_status", "user_id", "status"),
        Index("ix_loan_applications_bank_status", "bank_id", "status"),
    )

    user_id: Mapped[PyUUID] = mapped_column(ForeignKey("users.id"), nullable=False, index=True)
    bank_id: Mapped[PyUUID] = mapped_column(ForeignKey("banks.id"), nullable=False, index=True)
    application_number: Mapped[str] = mapped_column(String(64), unique=True, nullable=False)
    requested_amount: Mapped[Decimal] = mapped_column(Numeric(18, 2), nullable=False)
    currency: Mapped[str] = mapped_column(String(3), nullable=False)
    status: Mapped[LoanApplicationStatus] = mapped_column(
        Enum(LoanApplicationStatus, name="loan_application_status"),
        nullable=False,
        default=LoanApplicationStatus.DRAFT,
    )
    purpose: Mapped[str | None] = mapped_column(Text)
    risk_score: Mapped[Decimal | None] = mapped_column(Numeric(5, 2))
    submitted_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    decided_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))

    user = relationship("User", back_populates="loan_applications")
    bank = relationship("Bank", back_populates="loan_applications")
    uploaded_documents = relationship("UploadedDocument", back_populates="loan_application")
    ai_reports = relationship("AIReport", back_populates="loan_application")


class UploadedDocument(UUIDPrimaryKeyMixin, TimestampMixin, SoftDeleteMixin, AuditFieldsMixin, Base):
    __tablename__ = "uploaded_documents"
    __table_args__ = (
        Index("ix_uploaded_documents_user_status", "user_id", "status"),
        Index("ix_uploaded_documents_loan", "loan_application_id"),
        Index("ix_uploaded_documents_parent_version", "parent_document_id", "version_number"),
    )

    user_id: Mapped[PyUUID] = mapped_column(ForeignKey("users.id"), nullable=False, index=True)
    loan_application_id: Mapped[PyUUID | None] = mapped_column(ForeignKey("loan_applications.id"))
    parent_document_id: Mapped[PyUUID | None] = mapped_column(
        ForeignKey("uploaded_documents.id"), index=True
    )
    document_type: Mapped[DocumentType] = mapped_column(
        Enum(DocumentType, name="document_type"), nullable=False
    )
    version_number: Mapped[int] = mapped_column(nullable=False, default=1)
    storage_key: Mapped[str] = mapped_column(String(512), unique=True, nullable=False)
    original_filename: Mapped[str] = mapped_column(String(255), nullable=False)
    content_type: Mapped[str] = mapped_column(String(128), nullable=False)
    size_bytes: Mapped[int] = mapped_column(nullable=False)
    checksum_sha256: Mapped[str] = mapped_column(String(64), nullable=False, index=True)
    status: Mapped[DocumentStatus] = mapped_column(
        Enum(DocumentStatus, name="document_status"),
        nullable=False,
        default=DocumentStatus.PENDING_SCAN,
    )
    scan_metadata: Mapped[dict | None] = mapped_column(JSONB)
    extracted_metadata: Mapped[dict | None] = mapped_column(JSONB)
    extracted_text_storage_key: Mapped[str | None] = mapped_column(String(512))
    chunks_storage_key: Mapped[str | None] = mapped_column(String(512))
    embedding_payload_storage_key: Mapped[str | None] = mapped_column(String(512))
    processing_attempts: Mapped[int] = mapped_column(nullable=False, default=0)
    processed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    error_message: Mapped[str | None] = mapped_column(Text)

    user = relationship("User", back_populates="uploaded_documents")
    loan_application = relationship("LoanApplication", back_populates="uploaded_documents")
    parent_document = relationship("UploadedDocument", remote_side="UploadedDocument.id")


class Transaction(UUIDPrimaryKeyMixin, TimestampMixin, SoftDeleteMixin, AuditFieldsMixin, Base):
    __tablename__ = "transactions"
    __table_args__ = (
        Index("ix_transactions_user_posted_at", "user_id", "posted_at"),
        Index("ix_transactions_bank_status", "bank_id", "status"),
        Index("ix_transactions_external_reference", "external_reference"),
    )

    bank_id: Mapped[PyUUID] = mapped_column(ForeignKey("banks.id"), nullable=False, index=True)
    user_id: Mapped[PyUUID] = mapped_column(ForeignKey("users.id"), nullable=False, index=True)
    external_reference: Mapped[str] = mapped_column(String(128), nullable=False)
    amount: Mapped[Decimal] = mapped_column(Numeric(18, 2), nullable=False)
    currency: Mapped[str] = mapped_column(String(3), nullable=False)
    direction: Mapped[TransactionDirection] = mapped_column(
        Enum(TransactionDirection, name="transaction_direction"), nullable=False
    )
    status: Mapped[TransactionStatus] = mapped_column(
        Enum(TransactionStatus, name="transaction_status"),
        nullable=False,
        default=TransactionStatus.PENDING,
    )
    posted_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True), index=True)
    counterparty_name: Mapped[str | None] = mapped_column(String(255))
    counterparty_account_hash: Mapped[str | None] = mapped_column(String(128))
    metadata_json: Mapped[dict | None] = mapped_column(JSONB)

    bank = relationship("Bank", back_populates="transactions")
    user = relationship("User", back_populates="transactions")
    fraud_reports = relationship("FraudReport", back_populates="transaction")


class FraudReport(UUIDPrimaryKeyMixin, TimestampMixin, SoftDeleteMixin, AuditFieldsMixin, Base):
    __tablename__ = "fraud_reports"
    __table_args__ = (
        Index("ix_fraud_reports_status_severity", "status", "severity"),
        Index("ix_fraud_reports_reviewer_status", "reviewer_user_id", "status"),
    )

    transaction_id: Mapped[PyUUID | None] = mapped_column(ForeignKey("transactions.id"), index=True)
    user_id: Mapped[PyUUID | None] = mapped_column(ForeignKey("users.id"), index=True)
    reviewer_user_id: Mapped[PyUUID | None] = mapped_column(ForeignKey("users.id"), index=True)
    status: Mapped[FraudReportStatus] = mapped_column(
        Enum(FraudReportStatus, name="fraud_report_status"),
        nullable=False,
        default=FraudReportStatus.OPEN,
    )
    severity: Mapped[Severity] = mapped_column(Enum(Severity, name="severity"), nullable=False)
    summary: Mapped[str] = mapped_column(Text, nullable=False)
    evidence: Mapped[dict | None] = mapped_column(JSONB)
    resolved_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))

    transaction = relationship("Transaction", back_populates="fraud_reports")
    user = relationship("User", foreign_keys=[user_id], back_populates="fraud_reports")
    reviewer = relationship("User", foreign_keys=[reviewer_user_id])
    ai_reports = relationship("AIReport", back_populates="fraud_report")
    alerts = relationship("Alert", back_populates="fraud_report")


class AIReport(UUIDPrimaryKeyMixin, TimestampMixin, SoftDeleteMixin, AuditFieldsMixin, Base):
    __tablename__ = "ai_reports"
    __table_args__ = (
        Index("ix_ai_reports_loan_type", "loan_application_id", "report_type"),
        Index("ix_ai_reports_fraud_type", "fraud_report_id", "report_type"),
    )

    loan_application_id: Mapped[PyUUID | None] = mapped_column(ForeignKey("loan_applications.id"))
    fraud_report_id: Mapped[PyUUID | None] = mapped_column(ForeignKey("fraud_reports.id"))
    report_type: Mapped[str] = mapped_column(String(64), nullable=False)
    model_name: Mapped[str] = mapped_column(String(128), nullable=False)
    model_version: Mapped[str | None] = mapped_column(String(64))
    confidence_score: Mapped[Decimal | None] = mapped_column(Numeric(5, 2))
    report_payload: Mapped[dict] = mapped_column(JSONB, nullable=False)

    loan_application = relationship("LoanApplication", back_populates="ai_reports")
    fraud_report = relationship("FraudReport", back_populates="ai_reports")


class ChatHistory(UUIDPrimaryKeyMixin, TimestampMixin, SoftDeleteMixin, AuditFieldsMixin, Base):
    __tablename__ = "chat_history"
    __table_args__ = (
        Index("ix_chat_history_session_created", "session_id", "created_at"),
        Index("ix_chat_history_user_created", "user_id", "created_at"),
    )

    user_id: Mapped[PyUUID | None] = mapped_column(ForeignKey("users.id"), index=True)
    session_id: Mapped[PyUUID] = mapped_column(UUID(as_uuid=True), index=True, nullable=False)
    role: Mapped[ChatRole] = mapped_column(Enum(ChatRole, name="chat_role"), nullable=False)
    content: Mapped[str] = mapped_column(Text, nullable=False)
    metadata_json: Mapped[dict | None] = mapped_column(JSONB)

    user = relationship("User", back_populates="chat_history")


class Alert(UUIDPrimaryKeyMixin, TimestampMixin, SoftDeleteMixin, AuditFieldsMixin, Base):
    __tablename__ = "alerts"
    __table_args__ = (
        Index("ix_alerts_user_status", "user_id", "status"),
        Index("ix_alerts_severity_status", "severity", "status"),
    )

    user_id: Mapped[PyUUID | None] = mapped_column(ForeignKey("users.id"), index=True)
    fraud_report_id: Mapped[PyUUID | None] = mapped_column(ForeignKey("fraud_reports.id"), index=True)
    alert_type: Mapped[str] = mapped_column(String(64), nullable=False)
    severity: Mapped[Severity] = mapped_column(Enum(Severity, name="alert_severity"), nullable=False)
    status: Mapped[AlertStatus] = mapped_column(
        Enum(AlertStatus, name="alert_status"), nullable=False, default=AlertStatus.OPEN
    )
    message: Mapped[str] = mapped_column(Text, nullable=False)
    priority_score: Mapped[int] = mapped_column(nullable=False, default=0)
    bank_id: Mapped[PyUUID | None] = mapped_column(ForeignKey("banks.id"), index=True)
    event_log_id: Mapped[PyUUID | None] = mapped_column(ForeignKey("event_logs.id"), index=True)
    acknowledged_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    resolved_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))

    user = relationship("User", back_populates="alerts")
    fraud_report = relationship("FraudReport", back_populates="alerts")
    bank = relationship("Bank")


class AgentTrace(UUIDPrimaryKeyMixin, TimestampMixin, SoftDeleteMixin, AuditFieldsMixin, Base):
    __tablename__ = "agent_traces"
    __table_args__ = (
        Index("ix_agent_traces_correlation", "correlation_id"),
        Index("ix_agent_traces_status_created", "status", "created_at"),
    )

    correlation_id: Mapped[str | None] = mapped_column(String(64), index=True)
    agent_name: Mapped[str] = mapped_column(String(128), nullable=False)
    trace_type: Mapped[str] = mapped_column(String(64), nullable=False)
    status: Mapped[AgentTraceStatus] = mapped_column(
        Enum(AgentTraceStatus, name="agent_trace_status"), nullable=False
    )
    input_payload: Mapped[dict | None] = mapped_column(JSONB)
    output_payload: Mapped[dict | None] = mapped_column(JSONB)
    error_message: Mapped[str | None] = mapped_column(Text)
    latency_ms: Mapped[int | None] = mapped_column()


class SystemMetric(UUIDPrimaryKeyMixin, TimestampMixin, SoftDeleteMixin, AuditFieldsMixin, Base):
    __tablename__ = "system_metrics"
    __table_args__ = (
        Index("ix_system_metrics_name_recorded", "metric_name", "recorded_at"),
        Index("ix_system_metrics_source_recorded", "source", "recorded_at"),
    )

    metric_name: Mapped[str] = mapped_column(String(128), nullable=False)
    metric_value: Mapped[Decimal] = mapped_column(Numeric(18, 6), nullable=False)
    unit: Mapped[str | None] = mapped_column(String(32))
    source: Mapped[str] = mapped_column(String(128), nullable=False)
    dimensions: Mapped[dict | None] = mapped_column(JSONB)
    recorded_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False, index=True)


class EventLog(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    __tablename__ = "event_logs"
    __table_args__ = (
        Index("ix_event_logs_type_status", "event_type", "status"),
        Index("ix_event_logs_bank_created", "bank_id", "created_at"),
        Index("ix_event_logs_correlation", "correlation_id"),
        Index("ix_event_logs_idempotency", "idempotency_key", unique=True),
    )

    event_type: Mapped[EventType] = mapped_column(Enum(EventType, name="event_type"), nullable=False)
    status: Mapped[EventStatus] = mapped_column(
        Enum(EventStatus, name="event_status"), nullable=False, default=EventStatus.RECEIVED
    )
    bank_id: Mapped[PyUUID | None] = mapped_column(ForeignKey("banks.id"), index=True)
    user_id: Mapped[PyUUID | None] = mapped_column(ForeignKey("users.id"), index=True)
    correlation_id: Mapped[str | None] = mapped_column(String(64), index=True)
    idempotency_key: Mapped[str] = mapped_column(String(128), nullable=False)
    payload: Mapped[dict] = mapped_column(JSONB, nullable=False)
    metadata_json: Mapped[dict | None] = mapped_column(JSONB)
    processed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    error_message: Mapped[str | None] = mapped_column(Text)


class NotificationDelivery(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    __tablename__ = "notification_deliveries"
    __table_args__ = (
        Index("ix_notification_deliveries_user_status", "user_id", "status"),
        Index("ix_notification_deliveries_alert_channel", "alert_id", "channel"),
    )

    alert_id: Mapped[PyUUID | None] = mapped_column(ForeignKey("alerts.id"), index=True)
    event_log_id: Mapped[PyUUID | None] = mapped_column(ForeignKey("event_logs.id"), index=True)
    user_id: Mapped[PyUUID | None] = mapped_column(ForeignKey("users.id"), index=True)
    channel: Mapped[NotificationChannel] = mapped_column(
        Enum(NotificationChannel, name="notification_channel"), nullable=False
    )
    status: Mapped[NotificationStatus] = mapped_column(
        Enum(NotificationStatus, name="notification_status"), nullable=False, default=NotificationStatus.PENDING
    )
    recipient: Mapped[str] = mapped_column(String(320), nullable=False)
    locale: Mapped[str] = mapped_column(String(16), nullable=False, default="en")
    subject: Mapped[str | None] = mapped_column(String(255))
    message: Mapped[str] = mapped_column(Text, nullable=False)
    provider_message_id: Mapped[str | None] = mapped_column(String(128))
    attempt_count: Mapped[int] = mapped_column(nullable=False, default=0)
    sent_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    error_message: Mapped[str | None] = mapped_column(Text)


class EscalationHistory(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    __tablename__ = "escalation_history"
    __table_args__ = (
        Index("ix_escalation_history_status_reviewer", "status", "assigned_reviewer_id"),
        Index("ix_escalation_history_alert", "alert_id"),
    )

    alert_id: Mapped[PyUUID] = mapped_column(ForeignKey("alerts.id"), nullable=False)
    event_log_id: Mapped[PyUUID | None] = mapped_column(ForeignKey("event_logs.id"))
    assigned_reviewer_id: Mapped[PyUUID | None] = mapped_column(ForeignKey("users.id"), index=True)
    status: Mapped[EscalationStatus] = mapped_column(
        Enum(EscalationStatus, name="escalation_status"), nullable=False, default=EscalationStatus.OPEN
    )
    reason: Mapped[str] = mapped_column(Text, nullable=False)
    override_reason: Mapped[str | None] = mapped_column(Text)
    assigned_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    closed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))


class QueueTaskStatusRecord(UUIDPrimaryKeyMixin, TimestampMixin, Base):
    __tablename__ = "queue_task_status"
    __table_args__ = (
        Index("ix_queue_task_status_queue_status", "queue_name", "status"),
        Index("ix_queue_task_status_correlation", "correlation_id"),
    )

    queue_name: Mapped[str] = mapped_column(String(128), nullable=False)
    task_name: Mapped[str] = mapped_column(String(128), nullable=False)
    status: Mapped[QueueTaskStatus] = mapped_column(
        Enum(QueueTaskStatus, name="queue_task_status_enum"), nullable=False
    )
    correlation_id: Mapped[str | None] = mapped_column(String(64))
    payload: Mapped[dict | None] = mapped_column(JSONB)
    attempt_count: Mapped[int] = mapped_column(nullable=False, default=0)
    max_attempts: Mapped[int] = mapped_column(nullable=False, default=3)
    latency_ms: Mapped[int | None] = mapped_column()
    locked_until: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    error_message: Mapped[str | None] = mapped_column(Text)
