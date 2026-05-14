from sqlalchemy.ext.asyncio import AsyncSession

from app.config.settings import Settings
from app.modules.banking_agents.services.factory import build_banking_agents
from app.modules.orchestration.schemas.state import AgentOutput, OrchestrationState
from app.modules.orchestration.services.agent_registry import AgentRegistry


def register_banking_agents(
    registry: AgentRegistry,
    session: AsyncSession,
    settings: Settings,
) -> AgentRegistry:
    agents = build_banking_agents(session, settings)
    for name, agent in agents.items():
        async def handler(state: OrchestrationState, agent=agent) -> AgentOutput:
            output = await agent.run(state.get("payload", {}), state.get("context", {}))
            return AgentOutput(
                agent_name=output.agent_name,
                output=output.model_dump(mode="json"),
                confidence_score=output.confidence_score,
                guardrail_passed=not output.guardrail_flags,
                metadata={
                    "escalation_required": output.escalation.required,
                    "language_code": output.language_code,
                },
            )

        registry.register(name, handler, f"Banking AI agent: {name}")
    return registry
