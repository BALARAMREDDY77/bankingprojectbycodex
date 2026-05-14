from abc import ABC
from datetime import UTC, datetime
from typing import Any, Generic, TypeVar
from uuid import UUID

from sqlalchemy import Select, select
from sqlalchemy.ext.asyncio import AsyncSession

EntityT = TypeVar("EntityT")


class BaseRepository(ABC, Generic[EntityT]):
    model: type[EntityT]

    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def get_by_id(self, entity_id: UUID) -> EntityT | None:
        result = await self._session.execute(self._base_select().where(self.model.id == entity_id))
        return result.scalar_one_or_none()

    async def list(self, *, limit: int = 50, offset: int = 0) -> list[EntityT]:
        result = await self._session.execute(
            self._base_select().order_by(self.model.created_at.desc()).limit(limit).offset(offset)
        )
        return list(result.scalars().all())

    async def add(self, entity: EntityT) -> EntityT:
        self._session.add(entity)
        await self._session.flush()
        return entity

    async def soft_delete(self, entity: EntityT) -> None:
        if hasattr(entity, "deleted_at"):
            setattr(entity, "deleted_at", datetime.now(UTC))
            await self._session.flush()

    def _base_select(self) -> Select[tuple[EntityT]]:
        statement = select(self.model)
        if hasattr(self.model, "deleted_at"):
            statement = statement.where(self.model.deleted_at.is_(None))
        return statement

    async def exists_by(self, **filters: Any) -> bool:
        statement = self._base_select()
        for field_name, value in filters.items():
            statement = statement.where(getattr(self.model, field_name) == value)
        result = await self._session.execute(statement.limit(1))
        return result.scalar_one_or_none() is not None
