import logging

from sqlalchemy.ext.asyncio import AsyncSession

from app.core.redis import get_redis_client
from app.models.enums import EventType, NotificationChannel, Severity
from app.modules.realtime.schemas.events import EscalationRequest, EventEnvelope, NotificationRequest
from app.modules.realtime.services.alert_service import AlertService
from app.modules.realtime.services.anomaly_service import AnomalyDetectionService
from app.modules.realtime.services.broadcast_service import EventBroadcastService
from app.modules.realtime.services.escalation_service import EscalationService
from app.modules.realtime.services.event_log_service import EventLogService
from app.modules.realtime.services.notification_service import NotificationService
from app.modules.realtime.services.queue_service import RedisQueueService

logger = logging.getLogger(__name__)


class EventWorkflowService:
    def __init__(self, session: AsyncSession) -> None:
        self._session = session
        self._event_logs = EventLogService(session)
        self._alerts = AlertService(session)
        self._anomaly = AnomalyDetectionService()
        self._escalations = EscalationService(session)
        self._notifications = NotificationService(session)
        self._redis = get_redis_client()
        self._broadcast = EventBroadcastService(self._redis)
        self._queue = RedisQueueService(self._redis, session)

    async def ingest(self, envelope: EventEnvelope) -> dict:
        event_log = await self._event_logs.record_received(envelope)
        await self._queue.enqueue(
            "events",
            "process_event",
            {"event_log_id": str(event_log.id), "envelope": envelope.model_dump(mode="json")},
            correlation_id=envelope.correlation_id,
        )
        await self._broadcast.publish("admin", {"type": envelope.event_type, "status": "received"})
        await self._session.commit()
        return {"event_log_id": str(event_log.id), "queued": True}

    async def process(self, envelope: EventEnvelope) -> dict:
        event_log = await self._event_logs.record_received(envelope)
        alert_payload = self._anomaly.evaluate(envelope, event_log.id)
        alert = None
        if alert_payload:
            alert = await self._alerts.create(alert_payload)
            await self._notifications.create_delivery(
                NotificationRequest(
                    alert_id=alert.id,
                    event_log_id=event_log.id,
                    user_id=envelope.user_id,
                    channel=NotificationChannel.IN_APP,
                    recipient=str(envelope.user_id or "admin"),
                    subject="Banking alert",
                    message=alert.message,
                )
            )
            if alert.severity in {Severity.HIGH, Severity.CRITICAL} or envelope.event_type == EventType.ESCALATION_TRIGGERED:
                await self._escalations.escalate(
                    EscalationRequest(alert_id=alert.id, reason="High-priority alert requires human review")
                )
            await self._broadcast.publish(
                "fraud",
                {
                    "type": "alert_created",
                    "alert_id": str(alert.id),
                    "severity": alert.severity,
                    "message": alert.message,
                },
            )
        await self._event_logs.mark_completed(event_log)
        await self._broadcast.publish("admin", {"type": envelope.event_type, "status": "completed"})
        await self._session.commit()
        logger.info("event_workflow_completed", extra={"event_log_id": str(event_log.id)})
        return {"event_log_id": str(event_log.id), "alert_id": str(alert.id) if alert else None}
