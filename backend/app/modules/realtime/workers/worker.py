import asyncio
import logging

from app.db.session import async_session_factory
from app.models.enums import QueueTaskStatus
from app.modules.realtime.schemas.events import EventEnvelope
from app.modules.realtime.services.queue_service import RedisQueueService
from app.modules.realtime.services.workflow_service import EventWorkflowService
from app.core.redis import get_redis_client

logger = logging.getLogger(__name__)


class RealtimeWorker:
    def __init__(self, queue_name: str = "events") -> None:
        self._queue_name = queue_name
        self._running = False

    async def run_forever(self) -> None:
        self._running = True
        while self._running:
            async with async_session_factory() as session:
                queue = RedisQueueService(get_redis_client(), session)
                item = await queue.dequeue(self._queue_name, timeout_seconds=5)
                if item is None:
                    await asyncio.sleep(0.1)
                    continue
                try:
                    envelope = EventEnvelope.model_validate(item["payload"]["envelope"])
                    await EventWorkflowService(session).process(envelope)
                except Exception:
                    logger.exception("realtime_worker_task_failed")

    def stop(self) -> None:
        self._running = False
