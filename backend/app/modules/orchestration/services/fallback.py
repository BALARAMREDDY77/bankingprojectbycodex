from app.modules.orchestration.schemas.state import AgentOutput, OrchestrationState


class FallbackService:
    async def safe_fallback(self, state: OrchestrationState) -> AgentOutput:
        return AgentOutput(
            agent_name="safe_fallback",
            output={
                "message": "Workflow fallback executed",
                "workflow_name": state.get("workflow_name"),
            },
            confidence_score=0.5,
            guardrail_passed=True,
            metadata={"fallback": True},
        )
