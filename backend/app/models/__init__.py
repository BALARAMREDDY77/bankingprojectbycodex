"""SQLAlchemy models are registered here."""

from app.models.auth import AuditLog, RefreshToken, User
from app.models.domain import (
    AIReport,
    AgentTrace,
    Alert,
    Bank,
    ChatHistory,
    FraudReport,
    LoanApplication,
    SystemMetric,
    Transaction,
    UploadedDocument,
)

__all__ = [
    "AIReport",
    "AgentTrace",
    "Alert",
    "AuditLog",
    "Bank",
    "ChatHistory",
    "FraudReport",
    "LoanApplication",
    "RefreshToken",
    "SystemMetric",
    "Transaction",
    "UploadedDocument",
    "User",
]
