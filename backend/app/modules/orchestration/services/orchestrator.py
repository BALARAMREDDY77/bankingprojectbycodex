import json
from collections.abc import AsyncIterator
from uuid import UUID

from sqlalchemy.ext.asyncio import AsyncSession

from app.config.settings import Settings
from app.modules.orchestration.schemas.state import (
    AgentOutput,
    OrchestrationInput,
    OrchestrationResult,
    OrchestrationState,
)
from app.modules.banking_agents.services.orchestration_adapter import register_banking_agents
from app.modules.orchestration.services.lifecycle import GraphLifecycleManager
from app.modules.orchestration.services.default_agents import build_default_agent_registry
from app.modules.orchestration.services.tracing import OrchestrationTracingService


class OrchestratorEngine:
    def __init__(self, session: AsyncSession, settings: Settings) -> None:
        self._session = session
        self._settings = settings
        registry = register_banking_agents(build_default_agent_registry(), session, settings)
        self._lifecycle = GraphLifecycleManager(settings, registry)
        self._tracing = OrchestrationTracingService(session)

    async def run(
        self,
        orchestration_input: OrchestrationInput,
        *,
        correlation_id: str | None = None,
        user_id: UUID | None = None,
    ) -> OrchestrationResult:
        graph = self._lifecycle.get_graph(orchestration_input.workflow_name)
        initial_state = self._initial_state(orchestration_input, correlation_id)

        async with self._tracing.trace_step(
            correlation_id=correlation_id,
            agent_name="central_orchestrator",
            trace_type=orchestration_input.workflow_name,
            input_payload=orchestration_input.model_dump(),
            created_by_user_id=user_id,
        ) as trace:
            final_state = await graph.ainvoke(initial_state)
            result = self._to_result(final_state, trace.id)
            trace.output_payload = result.model_dump(mode="json")
            await self._session.commit()
            return result

    async def stream(
        self,
        orchestration_input: OrchestrationInput,
        *,
        correlation_id: str | None = None,
        user_id: UUID | None = None,
    ) -> AsyncIterator[str]:
        graph = self._lifecycle.get_graph(orchestration_input.workflow_name)
        initial_state = self._initial_state(orchestration_input, correlation_id)
        async with self._tracing.trace_step(
            correlation_id=correlation_id,
            agent_name="central_orchestrator_stream",
            trace_type=orchestration_input.workflow_name,
            input_payload=orchestration_input.model_dump(),
            created_by_user_id=user_id,
        ) as trace:
            async for event in graph.astream(initial_state):
                yield json.dumps({"event": "graph_update", "data": event}, default=str) + "\n"
            trace.output_payload = {"streamed": True}
            await self._session.commit()

    @staticmethod
    def _initial_state(
        orchestration_input: OrchestrationInput,
        correlation_id: str | None,
    ) -> OrchestrationState:
        return {
            "workflow_name": orchestration_input.workflow_name,
            "payload": orchestration_input.payload,
            "context": orchestration_input.context,
            "status": "pending",
            "outputs": [],
            "errors": [],
            "retries": {},
            "metadata": {"correlation_id": correlation_id},
        }

    @staticmethod
    def _to_result(state: OrchestrationState, trace_id: UUID | None) -> OrchestrationResult:
        outputs = [AgentOutput.model_validate(output) for output in state.get("outputs", [])]
        return OrchestrationResult(
            workflow_name=state.get("workflow_name", "unknown"),
            status=state.get("status", "failed"),
            trace_id=trace_id,
            outputs=outputs,
            confidence_score=state.get("confidence_score", 0.0),
            errors=state.get("errors", []),
            metadata=state.get("metadata", {}),
        )
