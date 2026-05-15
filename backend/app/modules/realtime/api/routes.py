import json
from uuid import UUID

from fastapi import APIRouter, Depends, Query
from fastapi.responses import StreamingResponse
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.dependencies import db_session_dependency
from app.core.redis import get_redis_client
from app.models.enums import AlertStatus, Severity, UserRole
from app.modules.auth.dependencies import current_user_dependency, require_roles
from app.modules.auth.schemas.auth import UserPrincipal
from app.modules.realtime.schemas.events import AlertRead, EscalationRequest, EventEnvelope, QueueStatusRead
from app.modules.realtime.services.alert_service import AlertService
from app.modules.realtime.services.broadcast_service import EventBroadcastService
from app.modules.realtime.services.escalation_service import EscalationService
from app.modules.realtime.services.queue_service import RedisQueueService
from app.modules.realtime.services.workflow_service import EventWorkflowService

router = APIRouter()


@router.post("/events", dependencies=[Depends(require_roles(UserRole.ADMIN, UserRole.EMPLOYEE, UserRole.FRAUD_REVIEWER))])
async def publish_event(
    envelope: EventEnvelope,
    session: AsyncSession = Depends(db_session_dependency),
) -> dict:
    return await EventWorkflowService(session).ingest(envelope)


@router.get(
    "/alerts",
    response_model=list[AlertRead],
    dependencies=[Depends(require_roles(UserRole.ADMIN, UserRole.EMPLOYEE, UserRole.FRAUD_REVIEWER))],
)
async def list_alerts(
    bank_id: UUID | None = Query(default=None),
    status: AlertStatus | None = Query(default=None),
    severity: Severity | None = Query(default=None),
    session: AsyncSession = Depends(db_session_dependency),
) -> list:
    return await AlertService(session).list_visible(bank_id=bank_id, status=status, severity=severity)


@router.post(
    "/alerts/{alert_id}/acknowledge",
    response_model=AlertRead,
    dependencies=[Depends(require_roles(UserRole.ADMIN, UserRole.EMPLOYEE, UserRole.FRAUD_REVIEWER))],
)
async def acknowledge_alert(alert_id: UUID, session: AsyncSession = Depends(db_session_dependency)):
    alert = await AlertService(session).acknowledge(alert_id)
    await session.commit()
    return alert


@router.post(
    "/alerts/{alert_id}/dismiss",
    response_model=AlertRead,
    dependencies=[Depends(require_roles(UserRole.ADMIN, UserRole.EMPLOYEE, UserRole.FRAUD_REVIEWER))],
)
async def dismiss_alert(alert_id: UUID, session: AsyncSession = Depends(db_session_dependency)):
    alert = await AlertService(session).dismiss(alert_id)
    await session.commit()
    return alert


@router.post(
    "/escalations",
    dependencies=[Depends(require_roles(UserRole.ADMIN, UserRole.FRAUD_REVIEWER))],
)
async def escalate(
    payload: EscalationRequest,
    session: AsyncSession = Depends(db_session_dependency),
) -> dict:
    escalation = await EscalationService(session).escalate(payload)
    await session.commit()
    return {"escalation_id": str(escalation.id), "status": escalation.status}


@router.post(
    "/escalations/{escalation_id}/override",
    dependencies=[Depends(require_roles(UserRole.ADMIN, UserRole.FRAUD_REVIEWER))],
)
async def override_escalation(
    escalation_id: UUID,
    reason: str,
    session: AsyncSession = Depends(db_session_dependency),
) -> dict:
    escalation = await EscalationService(session).override(escalation_id, reason)
    await session.commit()
    return {"escalation_id": str(escalation.id) if escalation else None, "status": escalation.status if escalation else None}


@router.get(
    "/queues/{queue_name}",
    response_model=QueueStatusRead,
    dependencies=[Depends(require_roles(UserRole.ADMIN, UserRole.EMPLOYEE, UserRole.FRAUD_REVIEWER))],
)
async def queue_status(queue_name: str, session: AsyncSession = Depends(db_session_dependency)) -> QueueStatusRead:
    return await RedisQueueService(get_redis_client(), session).stats(queue_name)


@router.get("/streams/{channel}")
async def stream_channel(
    channel: str,
    current_user: UserPrincipal = Depends(require_roles(UserRole.ADMIN, UserRole.EMPLOYEE, UserRole.FRAUD_REVIEWER)),
) -> StreamingResponse:
    async def events():
        pubsub = await EventBroadcastService(get_redis_client()).subscribe(channel)
        try:
            async for message in pubsub.listen():
                if message.get("type") != "message":
                    continue
                payload = message["data"]
                if isinstance(payload, bytes):
                    payload = payload.decode("utf-8")
                yield f"data: {payload}\n\n"
        finally:
            await pubsub.unsubscribe()
            await pubsub.close()

    return StreamingResponse(events(), media_type="text/event-stream")
