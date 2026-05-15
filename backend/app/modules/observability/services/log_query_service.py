from sqlalchemy import String, cast, desc, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.auth import AuditLog
from app.models.domain import AgentTrace, Alert
from app.modules.observability.schemas.metrics import AgentTraceItem, AuditLogItem


class ObservabilityQueryService:
    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def audit_logs(self, *, search: str | None = None, limit: int = 100) -> list[AuditLogItem]:
        statement = select(AuditLog).order_by(desc(AuditLog.created_at)).limit(limit)
        if search:
            statement = statement.where(cast(AuditLog.action, String).ilike(f"%{search}%"))
        rows = await self._session.execute(statement)
        return [
            AuditLogItem(
                id=row.id,
                action=str(row.action),
                user_id=row.user_id,
                ip_address=str(row.ip_address) if row.ip_address else None,
                correlation_id=row.correlation_id,
                created_at=row.created_at,
                metadata=row.metadata_json,
            )
            for row in rows.scalars().all()
        ]

    async def traces(self, *, search: str | None = None, limit: int = 100) -> list[AgentTraceItem]:
        statement = select(AgentTrace).order_by(desc(AgentTrace.created_at)).limit(limit)
        if search:
            statement = statement.where(AgentTrace.agent_name.ilike(f"%{search}%"))
        rows = await self._session.execute(statement)
        return [
            AgentTraceItem(
                id=row.id,
                agent_name=row.agent_name,
                trace_type=row.trace_type,
                status=str(row.status),
                latency_ms=row.latency_ms,
                correlation_id=row.correlation_id,
                created_at=row.created_at,
                error_message=row.error_message,
            )
            for row in rows.scalars().all()
        ]

    async def alert_count(self) -> int:
        rows = await self._session.execute(select(Alert))
        return len(rows.scalars().all())
