from fastapi import APIRouter, Depends, Request
from fastapi.responses import StreamingResponse
from sqlalchemy.ext.asyncio import AsyncSession

from app.config.settings import Settings
from app.core.dependencies import db_session_dependency, settings_dependency
from app.modules.auth.dependencies import current_user_dependency
from app.modules.auth.schemas.auth import UserPrincipal
from app.modules.orchestration.schemas.state import OrchestrationInput, OrchestrationResult
from app.modules.orchestration.services.orchestrator import OrchestratorEngine

router = APIRouter()


@router.post("/run", response_model=OrchestrationResult)
async def run_workflow(
    payload: OrchestrationInput,
    request: Request,
    current_user: UserPrincipal = Depends(current_user_dependency),
    session: AsyncSession = Depends(db_session_dependency),
    settings: Settings = Depends(settings_dependency),
) -> OrchestrationResult:
    return await OrchestratorEngine(session, settings).run(
        payload,
        correlation_id=getattr(request.state, "correlation_id", None),
        user_id=current_user.id,
    )


@router.post("/stream")
async def stream_workflow(
    payload: OrchestrationInput,
    request: Request,
    current_user: UserPrincipal = Depends(current_user_dependency),
    session: AsyncSession = Depends(db_session_dependency),
    settings: Settings = Depends(settings_dependency),
) -> StreamingResponse:
    engine = OrchestratorEngine(session, settings)
    return StreamingResponse(
        engine.stream(
            payload,
            correlation_id=getattr(request.state, "correlation_id", None),
            user_id=current_user.id,
        ),
        media_type="application/x-ndjson",
    )
