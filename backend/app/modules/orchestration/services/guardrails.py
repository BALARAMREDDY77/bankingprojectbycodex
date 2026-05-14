from app.config.settings import Settings
from app.modules.orchestration.schemas.state import AgentOutput, OrchestrationState


class GuardrailService:
    def __init__(self, settings: Settings) -> None:
        self._settings = settings

    async def validate_input(self, state: OrchestrationState) -> OrchestrationState:
        if not state.get("workflow_name"):
            state.setdefault("errors", []).append("workflow_name is required")
            state["status"] = "failed"
        return state

    async def validate_output(self, output: AgentOutput) -> AgentOutput:
        passed = output.confidence_score >= self._settings.orchestration_confidence_threshold
        return output.model_copy(update={"guardrail_passed": output.guardrail_passed and passed})
