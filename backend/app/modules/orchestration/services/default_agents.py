from app.modules.orchestration.schemas.state import AgentOutput, OrchestrationState
from app.modules.orchestration.services.agent_registry import AgentRegistry


async def structured_output_agent(state: OrchestrationState) -> AgentOutput:
    return AgentOutput(
        agent_name="structured_output",
        output={
            "workflow_name": state.get("workflow_name"),
            "payload_keys": sorted((state.get("payload") or {}).keys()),
        },
        confidence_score=0.95,
        metadata={"deterministic": True},
    )


def build_default_agent_registry() -> AgentRegistry:
    registry = AgentRegistry()
    registry.register(
        "structured_output_agent",
        structured_output_agent,
        "Deterministic structured output formatter.",
    )
    return registry
