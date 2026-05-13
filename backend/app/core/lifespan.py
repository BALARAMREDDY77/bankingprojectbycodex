import logging
from contextlib import asynccontextmanager
from collections.abc import AsyncIterator

from fastapi import FastAPI

from app.config.settings import get_settings
from app.core.redis import close_redis_client
from app.db.session import dispose_engine

logger = logging.getLogger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI) -> AsyncIterator[None]:
    settings = get_settings()
    logger.info("application_starting", extra={"environment": settings.environment})
    app.state.settings = settings
    yield
    logger.info("application_stopping")
    await close_redis_client()
    await dispose_engine()
