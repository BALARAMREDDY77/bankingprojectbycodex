from enum import StrEnum


class LoanApplicationStatus(StrEnum):
    DRAFT = "draft"
    SUBMITTED = "submitted"
    UNDER_REVIEW = "under_review"
    APPROVED = "approved"
    REJECTED = "rejected"
    WITHDRAWN = "withdrawn"


class DocumentStatus(StrEnum):
    PENDING_SCAN = "pending_scan"
    PROCESSING = "processing"
    ACCEPTED = "accepted"
    REJECTED = "rejected"
    QUARANTINED = "quarantined"
    FAILED = "failed"


class DocumentType(StrEnum):
    AADHAAR = "aadhaar"
    PAN = "pan"
    SALARY_SLIP = "salary_slip"
    BANK_STATEMENT = "bank_statement"
    LOAN_APPLICATION_PDF = "loan_application_pdf"


class FraudReportStatus(StrEnum):
    OPEN = "open"
    UNDER_REVIEW = "under_review"
    CONFIRMED = "confirmed"
    DISMISSED = "dismissed"
    CLOSED = "closed"


class Severity(StrEnum):
    LOW = "low"
    MEDIUM = "medium"
    HIGH = "high"
    CRITICAL = "critical"


class TransactionDirection(StrEnum):
    DEBIT = "debit"
    CREDIT = "credit"


class TransactionStatus(StrEnum):
    PENDING = "pending"
    POSTED = "posted"
    FAILED = "failed"
    REVERSED = "reversed"


class AlertStatus(StrEnum):
    OPEN = "open"
    ACKNOWLEDGED = "acknowledged"
    RESOLVED = "resolved"
    DISMISSED = "dismissed"


class ChatRole(StrEnum):
    USER = "user"
    ASSISTANT = "assistant"
    SYSTEM = "system"


class AgentTraceStatus(StrEnum):
    STARTED = "started"
    SUCCEEDED = "succeeded"
    FAILED = "failed"


class EventType(StrEnum):
    FRAUD_DETECTION = "fraud_detection"
    SUSPICIOUS_TRANSACTION = "suspicious_transaction"
    DOCUMENT_VERIFICATION_FAILED = "document_verification_failed"
    AI_CONFIDENCE_FAILED = "ai_confidence_failed"
    SUSPICIOUS_LOGIN = "suspicious_login"
    RISK_THRESHOLD_VIOLATED = "risk_threshold_violated"
    ESCALATION_TRIGGERED = "escalation_triggered"
    KYC_COMPLETE = "kyc_complete"
    FRAUD_ANALYSIS_RUNNING = "fraud_analysis_running"
    ELIGIBILITY_GENERATED = "eligibility_generated"


class EventStatus(StrEnum):
    RECEIVED = "received"
    PROCESSING = "processing"
    COMPLETED = "completed"
    FAILED = "failed"


class NotificationChannel(StrEnum):
    EMAIL = "email"
    SMS = "sms"
    IN_APP = "in_app"


class NotificationStatus(StrEnum):
    PENDING = "pending"
    SENT = "sent"
    FAILED = "failed"
    RETRYING = "retrying"


class EscalationStatus(StrEnum):
    OPEN = "open"
    ASSIGNED = "assigned"
    OVERRIDDEN = "overridden"
    CLOSED = "closed"


class QueueTaskStatus(StrEnum):
    QUEUED = "queued"
    RUNNING = "running"
    SUCCEEDED = "succeeded"
    FAILED = "failed"
    RETRYING = "retrying"
