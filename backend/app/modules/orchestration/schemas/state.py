from typing import Any, Literal, TypedDict
from uuid import UUID

from pydantic import BaseModel, Field

WorkflowStatus = Literal["pending", "running", "completed", "failed", "fallback"]


class OrchestrationInput(BaseModel):
    workflow_name: str = Field(min_length=1, max_length=128)
    payload: dict[str, Any] = Field(default_factory=dict)
    context: dict[str, Any] = Field(default_factory=dict)
    stream: bool = False


class AgentOutput(BaseModel):
    agent_name: str
    output: dict[str, Any] = Field(default_factory=dict)
    confidence_score: float = Field(ge=0.0, le=1.0)
    guardrail_passed: bool = True
    metadata: dict[str, Any] = Field(default_factory=dict)


class OrchestrationResult(BaseModel):
    workflow_name: str
    status: WorkflowStatus
    trace_id: UUID | None = None
    outputs: list[AgentOutput] = Field(default_factory=list)
    confidence_score: float = Field(default=0.0, ge=0.0, le=1.0)
    errors: list[str] = Field(default_factory=list)
    metadata: dict[str, Any] = Field(default_factory=dict)


class OrchestrationState(TypedDict, total=False):
    workflow_name: str
    payload: dict[str, Any]
    context: dict[str, Any]
    status: WorkflowStatus
    current_step: str
    route: str
    outputs: list[dict[str, Any]]
    confidence_score: float
    errors: list[str]
    retries: dict[str, int]
    trace_id: str
    metadata: dict[str, Any]
