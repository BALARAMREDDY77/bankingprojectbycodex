from uuid import UUID

from pydantic import BaseModel, Field

from app.models.enums import AlertStatus, EventType, NotificationChannel, Severity


class EventEnvelope(BaseModel):
    event_type: EventType
    payload: dict = Field(default_factory=dict)
    bank_id: UUID | None = None
    user_id: UUID | None = None
    correlation_id: str | None = None
    idempotency_key: str = Field(min_length=12, max_length=128)
    metadata: dict = Field(default_factory=dict)


class AlertCreate(BaseModel):
    alert_type: str
    severity: Severity
    message: str
    bank_id: UUID | None = None
    user_id: UUID | None = None
    fraud_report_id: UUID | None = None
    event_log_id: UUID | None = None
    priority_score: int = Field(default=0, ge=0, le=100)


class AlertRead(BaseModel):
    id: UUID
    alert_type: str
    severity: Severity
    status: AlertStatus
    message: str
    priority_score: int
    bank_id: UUID | None

    class Config:
        from_attributes = True


class NotificationRequest(BaseModel):
    alert_id: UUID | None = None
    event_log_id: UUID | None = None
    user_id: UUID | None = None
    channel: NotificationChannel
    recipient: str
    locale: str = "en"
    subject: str | None = None
    message: str


class QueueStatusRead(BaseModel):
    queue_name: str
    queued: int
    running: int
    failed: int
    retrying: int


class EscalationRequest(BaseModel):
    alert_id: UUID
    reason: str
    assigned_reviewer_id: UUID | None = None
