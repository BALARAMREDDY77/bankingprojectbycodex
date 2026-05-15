from datetime import UTC, datetime

from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.config.settings import Settings
from app.models.auth import AuditLog, User
from app.models.domain import AgentTrace, Alert, Bank, FraudReport, LoanApplication, SystemMetric, Transaction
from app.models.enums import AgentTraceStatus, AlertStatus, FraudReportStatus, Severity
from app.modules.observability.schemas.metrics import (
    AIMetrics,
    AdminSummary,
    BankAnalytics,
    FraudAnalytics,
    MetricPoint,
    ObservabilityDashboard,
)


class ObservabilityMetricsService:
    def __init__(self, session: AsyncSession, settings: Settings) -> None:
        self._session = session
        self._settings = settings

    async def dashboard(self) -> ObservabilityDashboard:
        return ObservabilityDashboard(
            summary=await self.summary(),
            fraud=await self.fraud_analytics(),
            ai=await self.ai_metrics(),
            bank_analytics=await self.bank_analytics(),
            risk_trend=await self.risk_trend(),
            generated_at=datetime.now(UTC),
        )

    async def summary(self) -> AdminSummary:
        open_fraud = await self._count(FraudReport, FraudReport.status != FraudReportStatus.CLOSED)
        critical_alerts = await self._count(
            Alert,
            Alert.status == AlertStatus.OPEN,
            Alert.severity == Severity.CRITICAL,
        )
        suspicious_users = await self._count(User, User.is_locked.is_(True))
        security_events = await self._count(AuditLog)
        failed_agent_runs = await self._count(AgentTrace, AgentTrace.status == AgentTraceStatus.FAILED)
        avg_latency = await self._scalar(
            select(func.coalesce(func.avg(AgentTrace.latency_ms), 0)).where(
                AgentTrace.latency_ms.is_not(None)
            )
        )
        return AdminSummary(
            open_fraud_reports=open_fraud,
            critical_alerts=critical_alerts,
            suspicious_users=suspicious_users,
            avg_agent_latency_ms=float(avg_latency or 0),
            failed_agent_runs=failed_agent_runs,
            security_events=security_events,
        )

    async def fraud_analytics(self) -> FraudAnalytics:
        by_status = await self._group_count(FraudReport.status)
        by_severity = await self._group_count(FraudReport.severity)
        trend = await self._daily_count(FraudReport.created_at)
        return FraudAnalytics(by_status=by_status, by_severity=by_severity, trend=trend)

    async def ai_metrics(self) -> AIMetrics:
        latency_rows = await self._session.execute(
            select(AgentTrace.agent_name, func.coalesce(func.avg(AgentTrace.latency_ms), 0))
            .group_by(AgentTrace.agent_name)
            .order_by(AgentTrace.agent_name)
        )
        status_distribution = await self._group_count(AgentTrace.status)
        confidence_rows = await self._session.execute(
            select(SystemMetric.metric_name, func.coalesce(func.avg(SystemMetric.metric_value), 0))
            .where(SystemMetric.metric_name.ilike("%confidence%"))
            .group_by(SystemMetric.metric_name)
        )
        return AIMetrics(
            latency_by_agent=[
                MetricPoint(label=str(agent), value=float(value)) for agent, value in latency_rows.all()
            ],
            status_distribution=status_distribution,
            confidence_trend=[
                MetricPoint(label=str(name), value=float(value)) for name, value in confidence_rows.all()
            ],
            langsmith_enabled=self._settings.langsmith_tracing,
            langsmith_project=self._settings.langsmith_project,
        )

    async def bank_analytics(self) -> list[BankAnalytics]:
        rows = await self._session.execute(
            select(
                Bank.id,
                Bank.name,
                func.count(func.distinct(Transaction.id)),
                func.count(func.distinct(FraudReport.id)),
                func.count(func.distinct(LoanApplication.id)),
                func.count(func.distinct(Alert.id)),
            )
            .outerjoin(Transaction, Transaction.bank_id == Bank.id)
            .outerjoin(FraudReport, FraudReport.transaction_id == Transaction.id)
            .outerjoin(LoanApplication, LoanApplication.bank_id == Bank.id)
            .outerjoin(Alert, Alert.user_id == Transaction.user_id)
            .group_by(Bank.id, Bank.name)
            .order_by(Bank.name)
        )
        return [
            BankAnalytics(
                bank_id=bank_id,
                bank_name=name,
                transactions=int(transactions),
                fraud_reports=int(fraud_reports),
                loan_applications=int(applications),
                alerts=int(alerts),
            )
            for bank_id, name, transactions, fraud_reports, applications, alerts in rows.all()
        ]

    async def risk_trend(self) -> list[MetricPoint]:
        return await self._daily_count(FraudReport.created_at)

    async def _count(self, model, *criteria) -> int:
        statement = select(func.count()).select_from(model)
        for criterion in criteria:
            statement = statement.where(criterion)
        return int(await self._scalar(statement) or 0)

    async def _scalar(self, statement):
        result = await self._session.execute(statement)
        return result.scalar_one()

    async def _group_count(self, column) -> list[MetricPoint]:
        rows = await self._session.execute(
            select(column, func.count()).group_by(column).order_by(column)
        )
        return [MetricPoint(label=str(label), value=float(count)) for label, count in rows.all()]

    async def _daily_count(self, column) -> list[MetricPoint]:
        rows = await self._session.execute(
            select(func.date_trunc("day", column).label("day"), func.count())
            .group_by("day")
            .order_by("day")
            .limit(30)
        )
        return [MetricPoint(label=str(day.date()), value=float(count)) for day, count in rows.all()]
