from abc import ABC, abstractmethod
from uuid import UUID

from sqlalchemy.ext.asyncio import AsyncSession

from app.config.settings import Settings
from app.modules.banking_agents.schemas.outputs import (
    BankingAgentOutput,
    EvidenceItem,
    Explainability,
)
from app.modules.banking_agents.services.guardrails import BankingAgentGuardrailService
from app.modules.banking_agents.tools.simulated_banking import SimulatedBankingToolset
from app.modules.rag.schemas.retrieval import RetrievalContext
from app.modules.rag.services.retrieval import RetrievalService


class BaseBankingAgent(ABC):
    agent_name: str

    def __init__(self, session: AsyncSession, settings: Settings) -> None:
        self._session = session
        self._settings = settings
        self._tools = SimulatedBankingToolset()
        self._guardrails = BankingAgentGuardrailService()
        self._retrieval = RetrievalService(session, settings)

    @abstractmethod
    async def run(self, payload: dict, context: dict) -> BankingAgentOutput:
        raise NotImplementedError

    async def retrieve_context(self, query: str, context: dict) -> list[EvidenceItem]:
        bank_id = self._optional_uuid(context.get("bank_id"))
        retrieval_context = RetrievalContext(
            bank_id=bank_id,
            language_code=context.get("language_code"),
            metadata_filters=context.get("metadata_filters", {}),
            top_k=context.get("top_k", 3),
        )
        results, _latency_ms = await self._retrieval.hybrid_retrieve(query, retrieval_context)
        return [
            EvidenceItem(
                source=f"vector_chunk:{result.chunk_id}",
                summary=result.content[:500],
                confidence=max(result.final_score, 0.0),
            )
            for result in results
        ]

    def explain(self, rationale: list[str], evidence: list[EvidenceItem]) -> Explainability:
        return Explainability(
            rationale=rationale,
            limitations=self._guardrails.hallucination_limitations(len(evidence)),
            evidence=evidence,
        )

    @staticmethod
    def _optional_uuid(value: object) -> UUID | None:
        if value is None or isinstance(value, UUID):
            return value
        return UUID(str(value))
