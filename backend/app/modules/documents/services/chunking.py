from app.modules.documents.schemas.documents import Chunk


class DocumentChunkingService:
    def __init__(self, chunk_size: int, chunk_overlap: int) -> None:
        self._chunk_size = chunk_size
        self._chunk_overlap = chunk_overlap

    def chunk(self, text: str, metadata: dict) -> list[Chunk]:
        if not text:
            return []

        chunks: list[Chunk] = []
        start = 0
        index = 0
        while start < len(text):
            end = min(start + self._chunk_size, len(text))
            chunk_text = text[start:end].strip()
            if chunk_text:
                chunks.append(
                    Chunk(
                        index=index,
                        text=chunk_text,
                        token_estimate=max(1, len(chunk_text) // 4),
                        metadata={**metadata, "chunk_index": index},
                    )
                )
                index += 1
            if end == len(text):
                break
            start = max(end - self._chunk_overlap, start + 1)

        return chunks
