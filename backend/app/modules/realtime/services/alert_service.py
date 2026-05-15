from datetime import UTC, datetime
from uuid import UUID

from sqlalchemy import desc, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.domain import Alert
from app.models.enums import AlertStatus, Severity
from app.modules.realtime.schemas.events import AlertCreate

SEVERITY_PRIORITY = {
    Severity.LOW: 20,
    Severity.MEDIUM: 45,
    Severity.HIGH: 75,
    Severity.CRITICAL: 95,
}


class AlertService:
    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def create(self, payload: AlertCreate) -> Alert:
        priority_score = max(payload.priority_score, SEVERITY_PRIORITY[payload.severity])
        alert = Alert(
            user_id=payload.user_id,
            bank_id=payload.bank_id,
            fraud_report_id=payload.fraud_report_id,
            event_log_id=payload.event_log_id,
            alert_type=payload.alert_type,
            severity=payload.severity,
            status=AlertStatus.OPEN,
            message=payload.message,
            priority_score=priority_score,
        )
        self._session.add(alert)
        await self._session.flush()
        return alert

    async def list_visible(
        self,
        *,
        bank_id: UUID | None = None,
        status: AlertStatus | None = None,
        severity: Severity | None = None,
        limit: int = 100,
    ) -> list[Alert]:
        statement = select(Alert).where(Alert.deleted_at.is_(None)).order_by(
            desc(Alert.priority_score), desc(Alert.created_at)
        )
        if bank_id:
            statement = statement.where(Alert.bank_id == bank_id)
        if status:
            statement = statement.where(Alert.status == status)
        if severity:
            statement = statement.where(Alert.severity == severity)
        rows = await self._session.execute(statement.limit(limit))
        return list(rows.scalars().all())

    async def acknowledge(self, alert_id: UUID) -> Alert | None:
        alert = await self._get(alert_id)
        if alert:
            alert.status = AlertStatus.ACKNOWLEDGED
            alert.acknowledged_at = datetime.now(UTC)
            await self._session.flush()
        return alert

    async def dismiss(self, alert_id: UUID) -> Alert | None:
        alert = await self._get(alert_id)
        if alert:
            alert.status = AlertStatus.DISMISSED
            alert.resolved_at = datetime.now(UTC)
            await self._session.flush()
        return alert

    async def _get(self, alert_id: UUID) -> Alert | None:
        rows = await self._session.execute(select(Alert).where(Alert.id == alert_id))
        return rows.scalar_one_or_none()
