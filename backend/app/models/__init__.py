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
from app.models.rag import EmbeddingCacheEntry, KnowledgeBase, RetrievalEvent, VectorChunk

__all__ = [
    "AIReport",
    "AgentTrace",
    "Alert",
    "AuditLog",
    "Bank",
    "ChatHistory",
    "EmbeddingCacheEntry",
    "FraudReport",
    "KnowledgeBase",
    "LoanApplication",
    "RefreshToken",
    "RetrievalEvent",
    "SystemMetric",
    "Transaction",
    "UploadedDocument",
    "User",
    "VectorChunk",
]
