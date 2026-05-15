import asyncio
import json

from fastapi import APIRouter, Depends, Query
from fastapi.responses import StreamingResponse
from sqlalchemy.ext.asyncio import AsyncSession

from app.config.settings import Settings
from app.core.dependencies import db_session_dependency, settings_dependency
from app.db.session import async_session_factory
from app.modules.auth.dependencies import require_roles
from app.modules.auth.enums import UserRole
from app.modules.auth.schemas.auth import UserPrincipal
from app.modules.observability.schemas.metrics import (
    AIMetrics,
    AgentTraceItem,
    AuditLogItem,
    FraudAnalytics,
    ObservabilityDashboard,
    RealtimeMetricEvent,
)
from app.modules.observability.services.langsmith import LangSmithSettingsService
from app.modules.observability.services.log_query_service import ObservabilityQueryService
from app.modules.observability.services.metrics_service import ObservabilityMetricsService

router = APIRouter(
    dependencies=[Depends(require_roles(UserRole.ADMIN, UserRole.FRAUD_REVIEWER, UserRole.EMPLOYEE))]
)


@router.get("/dashboard", response_model=ObservabilityDashboard)
async def dashboard(
    session: AsyncSession = Depends(db_session_dependency),
    settings: Settings = Depends(settings_dependency),
) -> ObservabilityDashboard:
    return await ObservabilityMetricsService(session, settings).dashboard()


@router.get("/fraud", response_model=FraudAnalytics)
async def fraud_metrics(
    session: AsyncSession = Depends(db_session_dependency),
    settings: Settings = Depends(settings_dependency),
) -> FraudAnalytics:
    return await ObservabilityMetricsService(session, settings).fraud_analytics()


@router.get("/ai", response_model=AIMetrics)
async def ai_metrics(
    session: AsyncSession = Depends(db_session_dependency),
    settings: Settings = Depends(settings_dependency),
) -> AIMetrics:
    return await ObservabilityMetricsService(session, settings).ai_metrics()


@router.get("/audit-logs", response_model=list[AuditLogItem])
async def audit_logs(
    search: str | None = Query(default=None),
    limit: int = Query(default=100, ge=1, le=500),
    session: AsyncSession = Depends(db_session_dependency),
) -> list[AuditLogItem]:
    return await ObservabilityQueryService(session).audit_logs(search=search, limit=limit)


@router.get("/traces", response_model=list[AgentTraceItem])
async def traces(
    search: str | None = Query(default=None),
    limit: int = Query(default=100, ge=1, le=500),
    session: AsyncSession = Depends(db_session_dependency),
) -> list[AgentTraceItem]:
    return await ObservabilityQueryService(session).traces(search=search, limit=limit)


@router.get("/langsmith")
async def langsmith(settings: Settings = Depends(settings_dependency)) -> dict[str, object]:
    return LangSmithSettingsService(settings).metadata()


@router.get("/stream")
async def stream_metrics(
    settings: Settings = Depends(settings_dependency),
    current_user: UserPrincipal = Depends(require_roles(UserRole.ADMIN, UserRole.FRAUD_REVIEWER, UserRole.EMPLOYEE)),
) -> StreamingResponse:
    async def events():
        while True:
            async with async_session_factory() as session:
                dashboard_payload = await ObservabilityMetricsService(session, settings).dashboard()
                event = RealtimeMetricEvent(
                    payload=dashboard_payload,
                    refresh_seconds=settings.observability_refresh_seconds,
                )
                yield json.dumps(event.model_dump(mode="json"), default=str) + "\n"
            await asyncio.sleep(settings.observability_refresh_seconds)

    return StreamingResponse(events(), media_type="application/x-ndjson")
