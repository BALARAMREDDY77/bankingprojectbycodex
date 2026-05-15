from datetime import datetime
from uuid import UUID

from pydantic import BaseModel, Field


class MetricPoint(BaseModel):
    label: str
    value: float


class AdminSummary(BaseModel):
    open_fraud_reports: int
    critical_alerts: int
    suspicious_users: int
    avg_agent_latency_ms: float
    failed_agent_runs: int
    security_events: int


class FraudAnalytics(BaseModel):
    by_status: list[MetricPoint]
    by_severity: list[MetricPoint]
    trend: list[MetricPoint]


class AIMetrics(BaseModel):
    latency_by_agent: list[MetricPoint]
    status_distribution: list[MetricPoint]
    confidence_trend: list[MetricPoint]
    langsmith_enabled: bool
    langsmith_project: str


class AuditLogItem(BaseModel):
    id: UUID
    action: str
    user_id: UUID | None
    ip_address: str | None
    correlation_id: str | None
    created_at: datetime
    metadata: dict | None = None


class AgentTraceItem(BaseModel):
    id: UUID
    agent_name: str
    trace_type: str
    status: str
    latency_ms: int | None
    correlation_id: str | None
    created_at: datetime
    error_message: str | None = None


class BankAnalytics(BaseModel):
    bank_id: UUID | None
    bank_name: str
    transactions: int
    fraud_reports: int
    loan_applications: int
    alerts: int


class ObservabilityDashboard(BaseModel):
    summary: AdminSummary
    fraud: FraudAnalytics
    ai: AIMetrics
    bank_analytics: list[BankAnalytics]
    risk_trend: list[MetricPoint]
    generated_at: datetime


class RealtimeMetricEvent(BaseModel):
    event: str = "observability_update"
    payload: ObservabilityDashboard
    refresh_seconds: int = Field(default=15, ge=1)
