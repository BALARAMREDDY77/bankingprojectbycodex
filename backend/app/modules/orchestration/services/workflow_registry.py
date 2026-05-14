from app.config.settings import Settings
from app.modules.orchestration.schemas.policies import (
    FallbackPolicy,
    RetryPolicy,
    WorkflowDefinition,
)


class WorkflowRegistry:
    def __init__(self, settings: Settings) -> None:
        self._workflows: dict[str, WorkflowDefinition] = {}
        self._settings = settings
        self._register_defaults()

    def get(self, name: str) -> WorkflowDefinition:
        try:
            return self._workflows[name]
        except KeyError as exc:
            raise ValueError(f"Workflow is not registered: {name}") from exc

    def register(self, definition: WorkflowDefinition) -> None:
        self._workflows[definition.name] = definition

    def list_workflows(self) -> list[WorkflowDefinition]:
        return list(self._workflows.values())

    def _register_defaults(self) -> None:
        self.register(
            WorkflowDefinition(
                name="deterministic_foundation",
                entry_agent="input_guardrail",
                agent_sequence=["input_guardrail", "route_workflow", "structured_output_agent"],
                parallel_agents=[],
                retry_policy=RetryPolicy(
                    max_attempts=self._settings.orchestration_max_retries,
                    backoff_seconds=self._settings.orchestration_retry_backoff_seconds,
                ),
                fallback_policy=FallbackPolicy(
                    confidence_threshold=self._settings.orchestration_confidence_threshold,
                ),
                timeout_seconds=self._settings.orchestration_default_timeout_seconds,
            )
        )
        self.register(
            WorkflowDefinition(
                name="banking_agent_review",
                entry_agent="kyc_verification",
                agent_sequence=[
                    "kyc_verification",
                    "fraud_detection",
                    "transaction_analysis",
                    "risk_scoring",
                    "customer_support",
                    "report_generation",
                ],
                parallel_agents=[],
                retry_policy=RetryPolicy(
                    max_attempts=self._settings.orchestration_max_retries,
                    backoff_seconds=self._settings.orchestration_retry_backoff_seconds,
                ),
                fallback_policy=FallbackPolicy(
                    confidence_threshold=self._settings.orchestration_confidence_threshold,
                ),
                timeout_seconds=self._settings.orchestration_default_timeout_seconds,
            )
        )
