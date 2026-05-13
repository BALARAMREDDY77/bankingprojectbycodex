from collections.abc import AsyncGenerator

from sqlalchemy.ext.asyncio import AsyncSession

from app.config.settings import Settings, get_settings
from app.db.session import async_session_factory


def settings_dependency() -> Settings:
    return get_settings()


async def db_session_dependency() -> AsyncGenerator[AsyncSession, None]:
    async with async_session_factory() as session:
        yield session
