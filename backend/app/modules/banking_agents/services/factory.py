from sqlalchemy.ext.asyncio import AsyncSession

from app.config.settings import Settings
from app.modules.banking_agents.services.agents import (
    CustomerSupportAgent,
    FraudDetectionAgent,
    KycVerificationAgent,
    ReportGenerationAgent,
    RiskScoringAgent,
    TransactionAnalysisAgent,
)
from app.modules.banking_agents.services.base import BaseBankingAgent


def build_banking_agents(session: AsyncSession, settings: Settings) -> dict[str, BaseBankingAgent]:
    agents: list[BaseBankingAgent] = [
        KycVerificationAgent(session, settings),
        FraudDetectionAgent(session, settings),
        TransactionAnalysisAgent(session, settings),
        RiskScoringAgent(session, settings),
        CustomerSupportAgent(session, settings),
        ReportGenerationAgent(session, settings),
    ]
    return {agent.agent_name: agent for agent in agents}
