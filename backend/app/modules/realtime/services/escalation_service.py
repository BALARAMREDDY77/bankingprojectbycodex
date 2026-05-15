from datetime import UTC, datetime
from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.auth import User
from app.models.domain import EscalationHistory
from app.models.enums import EscalationStatus, UserRole
from app.modules.realtime.schemas.events import EscalationRequest


class EscalationService:
    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def escalate(self, request: EscalationRequest) -> EscalationHistory:
        reviewer_id = request.assigned_reviewer_id or await self._select_reviewer()
        escalation = EscalationHistory(
            alert_id=request.alert_id,
            assigned_reviewer_id=reviewer_id,
            status=EscalationStatus.ASSIGNED if reviewer_id else EscalationStatus.OPEN,
            reason=request.reason,
            assigned_at=datetime.now(UTC) if reviewer_id else None,
        )
        self._session.add(escalation)
        await self._session.flush()
        return escalation

    async def override(self, escalation_id: UUID, reason: str) -> EscalationHistory | None:
        row = await self._session.execute(
            select(EscalationHistory).where(EscalationHistory.id == escalation_id)
        )
        escalation = row.scalar_one_or_none()
        if escalation:
            escalation.status = EscalationStatus.OVERRIDDEN
            escalation.override_reason = reason
            escalation.closed_at = datetime.now(UTC)
            await self._session.flush()
        return escalation

    async def _select_reviewer(self) -> UUID | None:
        row = await self._session.execute(
            select(User.id).where(User.role == UserRole.FRAUD_REVIEWER, User.is_active.is_(True)).limit(1)
        )
        return row.scalar_one_or_none()
