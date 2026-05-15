from datetime import UTC, datetime

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.domain import EventLog
from app.models.enums import EventStatus
from app.modules.realtime.schemas.events import EventEnvelope


class EventLogService:
    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def record_received(self, envelope: EventEnvelope) -> EventLog:
        existing = await self.get_by_idempotency_key(envelope.idempotency_key)
        if existing is not None:
            return existing
        event = EventLog(
            event_type=envelope.event_type,
            status=EventStatus.RECEIVED,
            bank_id=envelope.bank_id,
            user_id=envelope.user_id,
            correlation_id=envelope.correlation_id,
            idempotency_key=envelope.idempotency_key,
            payload=envelope.payload,
            metadata_json=envelope.metadata,
        )
        self._session.add(event)
        await self._session.flush()
        return event

    async def get_by_idempotency_key(self, idempotency_key: str) -> EventLog | None:
        result = await self._session.execute(
            select(EventLog).where(EventLog.idempotency_key == idempotency_key)
        )
        return result.scalar_one_or_none()

    async def mark_completed(self, event: EventLog) -> None:
        event.status = EventStatus.COMPLETED
        event.processed_at = datetime.now(UTC)
        await self._session.flush()

    async def mark_failed(self, event: EventLog, error: str) -> None:
        event.status = EventStatus.FAILED
        event.error_message = error
        await self._session.flush()
