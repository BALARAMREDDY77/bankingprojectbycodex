import json
from uuid import uuid4

from redis.asyncio import Redis
from sqlalchemy import func, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.domain import QueueTaskStatusRecord
from app.models.enums import QueueTaskStatus
from app.modules.realtime.schemas.events import QueueStatusRead


class RedisQueueService:
    def __init__(self, redis: Redis, session: AsyncSession) -> None:
        self._redis = redis
        self._session = session

    async def enqueue(
        self,
        queue_name: str,
        task_name: str,
        payload: dict,
        *,
        correlation_id: str | None = None,
        max_attempts: int = 3,
    ) -> QueueTaskStatusRecord:
        record = QueueTaskStatusRecord(
            queue_name=queue_name,
            task_name=task_name,
            status=QueueTaskStatus.QUEUED,
            correlation_id=correlation_id,
            payload=payload,
            max_attempts=max_attempts,
        )
        self._session.add(record)
        await self._session.flush()
        await self._redis.lpush(
            self._queue_key(queue_name),
            json.dumps({"task_id": str(record.id), "task_name": task_name, "payload": payload}),
        )
        return record

    async def dequeue(self, queue_name: str, timeout_seconds: int = 5) -> dict | None:
        item = await self._redis.brpop(self._queue_key(queue_name), timeout=timeout_seconds)
        if item is None:
            return None
        return json.loads(item[1])

    async def stats(self, queue_name: str) -> QueueStatusRead:
        rows = await self._session.execute(
            select(QueueTaskStatusRecord.status, func.count())
            .where(QueueTaskStatusRecord.queue_name == queue_name)
            .group_by(QueueTaskStatusRecord.status)
        )
        counts = {str(status): int(count) for status, count in rows.all()}
        return QueueStatusRead(
            queue_name=queue_name,
            queued=counts.get(QueueTaskStatus.QUEUED, 0),
            running=counts.get(QueueTaskStatus.RUNNING, 0),
            failed=counts.get(QueueTaskStatus.FAILED, 0),
            retrying=counts.get(QueueTaskStatus.RETRYING, 0),
        )

    @staticmethod
    def _queue_key(queue_name: str) -> str:
        return f"queue:{queue_name}"
