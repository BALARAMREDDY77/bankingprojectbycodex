from abc import ABC, abstractmethod


class FileStorage(ABC):
    @abstractmethod
    async def save_bytes(self, key: str, content: bytes) -> str:
        raise NotImplementedError

    @abstractmethod
    async def read_bytes(self, key: str) -> bytes:
        raise NotImplementedError

    @abstractmethod
    async def exists(self, key: str) -> bool:
        raise NotImplementedError
