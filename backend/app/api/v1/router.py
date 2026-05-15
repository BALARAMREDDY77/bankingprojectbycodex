from fastapi import APIRouter

from app.api.v1.routes.health import router as health_router
from app.modules.auth.api.routes import router as auth_router
from app.modules.banking_agents.api.routes import router as banking_agents_router
from app.modules.documents.api.routes import router as documents_router
from app.modules.orchestration.api.routes import router as orchestration_router
from app.modules.observability.api.routes import router as observability_router
from app.modules.rag.api.routes import router as rag_router
from app.modules.realtime.api.routes import router as realtime_router

api_router = APIRouter()
api_router.include_router(auth_router, prefix="/auth", tags=["auth"])
api_router.include_router(banking_agents_router, prefix="/banking-agents", tags=["banking-agents"])
api_router.include_router(documents_router, prefix="/documents", tags=["documents"])
api_router.include_router(observability_router, prefix="/admin/observability", tags=["admin-observability"])
api_router.include_router(orchestration_router, prefix="/orchestration", tags=["orchestration"])
api_router.include_router(rag_router, prefix="/rag", tags=["rag"])
api_router.include_router(realtime_router, prefix="/realtime", tags=["realtime"])
api_router.include_router(health_router, prefix="/health", tags=["health"])
