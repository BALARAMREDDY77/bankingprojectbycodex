import asyncio

from langgraph.graph import END, StateGraph

from app.modules.orchestration.schemas.policies import WorkflowDefinition
from app.modules.orchestration.schemas.state import AgentOutput, OrchestrationState
from app.modules.orchestration.services.agent_registry import AgentRegistry
from app.modules.orchestration.services.confidence import ConfidenceScoringService
from app.modules.orchestration.services.guardrails import GuardrailService
from app.modules.orchestration.services.retry import RetryExecutor


class FoundationGraphBuilder:
    def __init__(
        self,
        *,
        agent_registry: AgentRegistry,
        guardrails: GuardrailService,
        retry_executor: RetryExecutor,
        confidence: ConfidenceScoringService,
    ) -> None:
        self._agents = agent_registry
        self._guardrails = guardrails
        self._retry = retry_executor
        self._confidence = confidence

    def build(self, definition: WorkflowDefinition):
        graph = StateGraph(OrchestrationState)
        graph.add_node("input_guardrail", self._input_guardrail)
        graph.add_node("route_workflow", self._route_workflow)
        graph.add_node("execute_agents", self._execute_agents(definition))
        graph.add_node("structured_output", self._structured_output)
        graph.add_node("fallback", self._fallback)

        graph.set_entry_point("input_guardrail")
        graph.add_conditional_edges(
            "input_guardrail",
            self._guardrail_route,
            {"continue": "route_workflow", "fallback": "fallback"},
        )
        graph.add_edge("route_workflow", "execute_agents")
        graph.add_edge("execute_agents", "structured_output")
        graph.add_edge("structured_output", END)
        graph.add_edge("fallback", END)
        return graph.compile()

    async def _input_guardrail(self, state: OrchestrationState) -> OrchestrationState:
        state["status"] = "running"
        state.setdefault("outputs", [])
        state.setdefault("errors", [])
        return await self._guardrails.validate_input(state)

    async def _route_workflow(self, state: OrchestrationState) -> OrchestrationState:
        state["route"] = state.get("workflow_name", "deterministic_foundation")
        state["current_step"] = "route_workflow"
        return state

    def _execute_agents(self, definition: WorkflowDefinition):
        async def node(state: OrchestrationState) -> OrchestrationState:
            state["current_step"] = "execute_agents"
            outputs: list[AgentOutput] = []

            for agent_name in definition.agent_sequence:
                if agent_name in {"input_guardrail", "route_workflow", "structured_output"}:
                    continue
                registered = self._agents.get(agent_name)
                output = await self._retry.run(lambda: registered.handler(state), definition.retry_policy)
                output = await self._guardrails.validate_output(output)
                outputs.append(output)

            if definition.parallel_agents:
                parallel_outputs = await asyncio.gather(
                    *[
                        self._retry.run(lambda name=name: self._agents.get(name).handler(state), definition.retry_policy)
                        for name in definition.parallel_agents
                    ]
                )
                for output in parallel_outputs:
                    outputs.append(await self._guardrails.validate_output(output))

            state["outputs"] = [output.model_dump() for output in outputs]
            state["confidence_score"] = self._confidence.aggregate(outputs)
            return state

        return node

    async def _structured_output(self, state: OrchestrationState) -> OrchestrationState:
        state["current_step"] = "structured_output"
        failed_guardrail = any(not output.get("guardrail_passed", True) for output in state.get("outputs", []))
        state["status"] = "fallback" if failed_guardrail else "completed"
        return state

    async def _fallback(self, state: OrchestrationState) -> OrchestrationState:
        state["status"] = "fallback"
        state.setdefault("errors", []).append("Fallback route selected")
        return state

    @staticmethod
    def _guardrail_route(state: OrchestrationState) -> str:
        return "fallback" if state.get("status") == "failed" else "continue"
