from collections.abc import Awaitable, Callable
from dataclasses import dataclass

from app.modules.orchestration.schemas.state import AgentOutput, OrchestrationState

AgentHandler = Callable[[OrchestrationState], Awaitable[AgentOutput]]


@dataclass(frozen=True, slots=True)
class RegisteredAgent:
    name: str
    handler: AgentHandler
    description: str


class AgentRegistry:
    def __init__(self) -> None:
        self._agents: dict[str, RegisteredAgent] = {}

    def register(self, name: str, handler: AgentHandler, description: str = "") -> None:
        self._agents[name] = RegisteredAgent(name=name, handler=handler, description=description)

    def get(self, name: str) -> RegisteredAgent:
        try:
            return self._agents[name]
        except KeyError as exc:
            raise ValueError(f"Agent is not registered: {name}") from exc

    def list_agents(self) -> list[RegisteredAgent]:
        return list(self._agents.values())
