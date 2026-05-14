from pydantic import BaseModel, Field


class RetryPolicy(BaseModel):
    max_attempts: int = Field(default=2, ge=0, le=10)
    backoff_seconds: float = Field(default=0.5, ge=0.0)
    retryable_errors: tuple[str, ...] = ("TimeoutError", "ConnectionError", "RuntimeError")


class FallbackPolicy(BaseModel):
    enabled: bool = True
    fallback_agent: str = "safe_fallback"
    confidence_threshold: float = Field(default=0.7, ge=0.0, le=1.0)


class WorkflowDefinition(BaseModel):
    name: str
    entry_agent: str
    agent_sequence: list[str]
    parallel_agents: list[str] = Field(default_factory=list)
    retry_policy: RetryPolicy
    fallback_policy: FallbackPolicy
    timeout_seconds: int = 120
