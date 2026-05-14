from app.modules.orchestration.schemas.state import AgentOutput


class ConfidenceScoringService:
    def aggregate(self, outputs: list[AgentOutput]) -> float:
        if not outputs:
            return 0.0
        return sum(output.confidence_score for output in outputs) / len(outputs)
