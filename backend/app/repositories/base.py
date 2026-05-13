from abc import ABC
from typing import Generic, TypeVar

from sqlalchemy.ext.asyncio import AsyncSession

EntityT = TypeVar("EntityT")


class BaseRepository(ABC, Generic[EntityT]):
    def __init__(self, session: AsyncSession) -> None:
        self._session = session
