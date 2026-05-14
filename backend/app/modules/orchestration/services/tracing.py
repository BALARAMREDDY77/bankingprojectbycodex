import time
from contextlib import asynccontextmanager
from typing import AsyncIterator
from uuid import UUID

from sqlalchemy.ext.asyncio import AsyncSession

from app.models.domain import AgentTrace
from app.models.enums import AgentTraceStatus


class OrchestrationTracingService:
    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    @asynccontextmanager
    async def trace_step(
        self,
        *,
        correlation_id: str | None,
        agent_name: str,
        trace_type: str,
        input_payload: dict | None,
        created_by_user_id: UUID | None = None,
    ) -> AsyncIterator[AgentTrace]:
        started = time.perf_counter()
        trace = AgentTrace(
            correlation_id=correlation_id,
            agent_name=agent_name,
            trace_type=trace_type,
            status=AgentTraceStatus.STARTED,
            input_payload=input_payload,
            created_by_user_id=created_by_user_id,
            updated_by_user_id=created_by_user_id,
        )
        self._session.add(trace)
        await self._session.flush()
        try:
            yield trace
            trace.status = AgentTraceStatus.SUCCEEDED
        except Exception as exc:
            trace.status = AgentTraceStatus.FAILED
            trace.error_message = str(exc)
            raise
        finally:
            trace.latency_ms = int((time.perf_counter() - started) * 1000)
            await self._session.flush()
