import asyncio
from pathlib import Path

from app.storage.base import FileStorage


class LocalFileStorage(FileStorage):
    def __init__(self, root: str) -> None:
        self._root = Path(root).resolve()
        self._root.mkdir(parents=True, exist_ok=True)

    async def save_bytes(self, key: str, content: bytes) -> str:
        path = self._safe_path(key)
        path.parent.mkdir(parents=True, exist_ok=True)
        await asyncio.to_thread(path.write_bytes, content)
        return key

    async def read_bytes(self, key: str) -> bytes:
        return await asyncio.to_thread(self._safe_path(key).read_bytes)

    async def exists(self, key: str) -> bool:
        return await asyncio.to_thread(self._safe_path(key).exists)

    def _safe_path(self, key: str) -> Path:
        path = (self._root / key).resolve()
        if not path.is_relative_to(self._root):
            raise ValueError("Storage key escapes configured root")
        return path
