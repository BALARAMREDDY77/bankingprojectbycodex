from app.config.settings import Settings
from app.modules.orchestration.graphs.foundation import FoundationGraphBuilder
from app.modules.orchestration.services.agent_registry import AgentRegistry
from app.modules.orchestration.services.confidence import ConfidenceScoringService
from app.modules.orchestration.services.default_agents import build_default_agent_registry
from app.modules.orchestration.services.guardrails import GuardrailService
from app.modules.orchestration.services.retry import RetryExecutor
from app.modules.orchestration.services.workflow_registry import WorkflowRegistry


class GraphLifecycleManager:
    def __init__(self, settings: Settings, agent_registry: AgentRegistry | None = None) -> None:
        self._settings = settings
        self._workflow_registry = WorkflowRegistry(settings)
        self._agent_registry = agent_registry or build_default_agent_registry()
        self._compiled_graphs: dict[str, object] = {}

    def get_graph(self, workflow_name: str):
        if workflow_name not in self._compiled_graphs:
            definition = self._workflow_registry.get(workflow_name)
            builder = FoundationGraphBuilder(
                agent_registry=self._agent_registry,
                guardrails=GuardrailService(self._settings),
                retry_executor=RetryExecutor(),
                confidence=ConfidenceScoringService(),
            )
            self._compiled_graphs[workflow_name] = builder.build(definition)
        return self._compiled_graphs[workflow_name]

    @property
    def workflows(self) -> WorkflowRegistry:
        return self._workflow_registry

    @property
    def agents(self) -> AgentRegistry:
        return self._agent_registry
