from datetime import UTC, datetime
from uuid import uuid4

from sqlalchemy.ext.asyncio import AsyncSession

from app.models.domain import NotificationDelivery
from app.models.enums import NotificationStatus
from app.modules.realtime.schemas.events import NotificationRequest


class MockNotificationProvider:
    async def send(self, recipient: str, subject: str | None, message: str) -> str:
        return f"mock-{uuid4()}"


class NotificationService:
    def __init__(self, session: AsyncSession) -> None:
        self._session = session
        self._provider = MockNotificationProvider()

    async def create_delivery(self, request: NotificationRequest) -> NotificationDelivery:
        delivery = NotificationDelivery(
            alert_id=request.alert_id,
            event_log_id=request.event_log_id,
            user_id=request.user_id,
            channel=request.channel,
            status=NotificationStatus.PENDING,
            recipient=request.recipient,
            locale=request.locale,
            subject=request.subject,
            message=request.message,
        )
        self._session.add(delivery)
        await self._session.flush()
        return delivery

    async def send(self, delivery: NotificationDelivery) -> NotificationDelivery:
        delivery.attempt_count += 1
        try:
            provider_id = await self._provider.send(delivery.recipient, delivery.subject, delivery.message)
            delivery.status = NotificationStatus.SENT
            delivery.provider_message_id = provider_id
            delivery.sent_at = datetime.now(UTC)
        except Exception as exc:
            delivery.status = NotificationStatus.FAILED
            delivery.error_message = str(exc)
        await self._session.flush()
        return delivery
