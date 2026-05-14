from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from app.config.settings import Settings
from app.core.dependencies import db_session_dependency, settings_dependency
from app.modules.auth.dependencies import current_user_dependency
from app.modules.auth.schemas.auth import UserPrincipal
from app.modules.banking_agents.schemas.outputs import (
    AgentName,
    BankingAgentOutput,
    CustomerSupportOutput,
    FraudDetectionOutput,
    KycVerificationOutput,
    ReportGenerationOutput,
    RiskScoringOutput,
    TransactionAnalysisOutput,
)
from app.modules.banking_agents.services.factory import build_banking_agents

router = APIRouter()


AgentResponse = (
    KycVerificationOutput
    | FraudDetectionOutput
    | TransactionAnalysisOutput
    | RiskScoringOutput
    | CustomerSupportOutput
    | ReportGenerationOutput
)


@router.post("/{agent_name}/run", response_model=AgentResponse)
async def run_banking_agent(
    agent_name: AgentName,
    payload: dict,
    current_user: UserPrincipal = Depends(current_user_dependency),
    session: AsyncSession = Depends(db_session_dependency),
    settings: Settings = Depends(settings_dependency),
) -> AgentResponse:
    agents = build_banking_agents(session, settings)
    context = payload.pop("context", {})
    context.setdefault("language_code", "en")
    context.setdefault("user_id", str(current_user.id))
    return await agents[agent_name].run(payload, context)
