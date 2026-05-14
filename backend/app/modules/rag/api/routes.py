from fastapi import APIRouter, Depends, Request
from sqlalchemy.ext.asyncio import AsyncSession

from app.config.settings import Settings
from app.core.dependencies import db_session_dependency, settings_dependency
from app.modules.auth.dependencies import current_user_dependency
from app.modules.auth.schemas.auth import UserPrincipal
from app.modules.rag.schemas.retrieval import RetrievalRequest, RetrievalResponse
from app.modules.rag.services.retrieval import RetrievalService

router = APIRouter()


@router.post("/retrieve", response_model=RetrievalResponse)
async def retrieve(
    payload: RetrievalRequest,
    request: Request,
    current_user: UserPrincipal = Depends(current_user_dependency),
    session: AsyncSession = Depends(db_session_dependency),
    settings: Settings = Depends(settings_dependency),
) -> RetrievalResponse:
    context = payload.context
    if context.bank_id is None:
        context = context.model_copy(update={"bank_id": None})

    results, latency_ms = await RetrievalService(session, settings).hybrid_retrieve(
        payload.query,
        context,
        correlation_id=getattr(request.state, "correlation_id", None),
    )
    return RetrievalResponse(query=payload.query, results=results, latency_ms=latency_ms)
