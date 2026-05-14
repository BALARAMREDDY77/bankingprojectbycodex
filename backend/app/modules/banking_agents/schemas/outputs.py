from typing import Literal

from pydantic import BaseModel, Field

AgentName = Literal[
    "kyc_verification",
    "fraud_detection",
    "transaction_analysis",
    "risk_scoring",
    "customer_support",
    "report_generation",
]


class EvidenceItem(BaseModel):
    source: str
    summary: str
    confidence: float = Field(ge=0.0, le=1.0)


class Escalation(BaseModel):
    required: bool = False
    reason: str | None = None
    target_team: str | None = None


class Explainability(BaseModel):
    rationale: list[str] = Field(default_factory=list)
    limitations: list[str] = Field(default_factory=list)
    evidence: list[EvidenceItem] = Field(default_factory=list)


class BankingAgentOutput(BaseModel):
    agent_name: AgentName
    decision: str
    confidence_score: float = Field(ge=0.0, le=1.0)
    language_code: str = "en"
    bank_context: dict = Field(default_factory=dict)
    explainability: Explainability = Field(default_factory=Explainability)
    escalation: Escalation = Field(default_factory=Escalation)
    structured_data: dict = Field(default_factory=dict)
    guardrail_flags: list[str] = Field(default_factory=list)


class KycVerificationOutput(BankingAgentOutput):
    agent_name: Literal["kyc_verification"] = "kyc_verification"
    verification_status: Literal["verified", "needs_review", "rejected"]


class FraudDetectionOutput(BankingAgentOutput):
    agent_name: Literal["fraud_detection"] = "fraud_detection"
    fraud_risk: Literal["low", "medium", "high", "critical"]


class TransactionAnalysisOutput(BankingAgentOutput):
    agent_name: Literal["transaction_analysis"] = "transaction_analysis"
    transaction_pattern: Literal["normal", "unusual", "suspicious"]


class RiskScoringOutput(BankingAgentOutput):
    agent_name: Literal["risk_scoring"] = "risk_scoring"
    risk_score: float = Field(ge=0.0, le=100.0)
    risk_band: Literal["low", "medium", "high", "critical"]


class CustomerSupportOutput(BankingAgentOutput):
    agent_name: Literal["customer_support"] = "customer_support"
    response: str


class ReportGenerationOutput(BankingAgentOutput):
    agent_name: Literal["report_generation"] = "report_generation"
    report_sections: dict[str, str] = Field(default_factory=dict)
