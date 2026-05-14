"""Repository abstractions."""

from app.repositories.domain import (
    AIReportRepository,
    AgentTraceRepository,
    AlertRepository,
    BankRepository,
    ChatHistoryRepository,
    FraudReportRepository,
    LoanApplicationRepository,
    SystemMetricRepository,
    TransactionRepository,
    UploadedDocumentRepository,
)

__all__ = [
    "AIReportRepository",
    "AgentTraceRepository",
    "AlertRepository",
    "BankRepository",
    "ChatHistoryRepository",
    "FraudReportRepository",
    "LoanApplicationRepository",
    "SystemMetricRepository",
    "TransactionRepository",
    "UploadedDocumentRepository",
]
