import json
import logging
from datetime import UTC, datetime
from uuid import UUID

from sqlalchemy.ext.asyncio import AsyncSession

from app.config.settings import Settings
from app.models.domain import UploadedDocument
from app.models.enums import DocumentStatus
from app.modules.documents.services.chunking import DocumentChunkingService
from app.modules.documents.services.cleaning import DocumentCleaningService
from app.modules.documents.services.embedding_preparation import EmbeddingPreparationService
from app.modules.documents.services.metadata import MetadataExtractionService
from app.modules.documents.services.ocr import OcrService
from app.repositories.domain import UploadedDocumentRepository
from app.storage.base import FileStorage

logger = logging.getLogger(__name__)


class DocumentIngestionPipeline:
    def __init__(self, session: AsyncSession, settings: Settings, storage: FileStorage) -> None:
        self._session = session
        self._settings = settings
        self._storage = storage
        self._documents = UploadedDocumentRepository(session)
        self._ocr = OcrService(settings.ocr_languages, settings.ocr_render_dpi)
        self._cleaning = DocumentCleaningService()
        self._metadata = MetadataExtractionService()
        self._chunking = DocumentChunkingService(
            settings.document_chunk_size,
            settings.document_chunk_overlap,
        )
        self._embedding_preparation = EmbeddingPreparationService()

    async def process(self, document_id: UUID) -> None:
        document = await self._documents.get_by_id(document_id)
        if document is None:
            logger.warning("document_processing_missing_record", extra={"document_id": str(document_id)})
            return

        document.status = DocumentStatus.PROCESSING
        document.processing_attempts += 1
        document.error_message = None
        await self._session.commit()

        try:
            await self._run_pipeline(document)
            document.status = DocumentStatus.ACCEPTED
            document.processed_at = datetime.now(UTC)
            await self._session.commit()
            logger.info("document_processing_completed", extra={"document_id": str(document.id)})
        except Exception as exc:
            await self._handle_failure(document, exc)

    async def _run_pipeline(self, document: UploadedDocument) -> None:
        raw_content = await self._storage.read_bytes(document.storage_key)
        ocr_result = await self._ocr.extract_text(raw_content, document.content_type)
        clean_text = self._cleaning.clean(ocr_result.text)
        base_metadata = {
            "ocr_strategy": ocr_result.strategy,
            "ocr_languages": ocr_result.languages,
            "page_count": ocr_result.page_count,
            "original_filename": document.original_filename,
            "checksum_sha256": document.checksum_sha256,
        }
        extracted_metadata = self._metadata.extract(
            clean_text,
            document.document_type,
            base_metadata,
        )
        chunks = self._chunking.chunk(clean_text, extracted_metadata)
        embedding_payload = self._embedding_preparation.prepare(document.id, chunks)

        text_key = f"processed/{document.id}/text.txt"
        chunks_key = f"processed/{document.id}/chunks.json"
        embedding_key = f"processed/{document.id}/embedding_payload.json"

        await self._storage.save_bytes(text_key, clean_text.encode("utf-8"))
        await self._storage.save_bytes(
            chunks_key,
            json.dumps([chunk.model_dump() for chunk in chunks], default=str).encode("utf-8"),
        )
        await self._storage.save_bytes(
            embedding_key,
            json.dumps([record.model_dump() for record in embedding_payload], default=str).encode("utf-8"),
        )

        document.scan_metadata = base_metadata
        document.extracted_metadata = {
            **extracted_metadata,
            "chunk_count": len(chunks),
            "embedding_records_prepared": len(embedding_payload),
        }
        document.extracted_text_storage_key = text_key
        document.chunks_storage_key = chunks_key
        document.embedding_payload_storage_key = embedding_key

    async def _handle_failure(self, document: UploadedDocument, exc: Exception) -> None:
        document.error_message = str(exc)
        if document.processing_attempts < self._settings.document_processing_max_retries:
            document.status = DocumentStatus.PENDING_SCAN
            logger.warning(
                "document_processing_retry_scheduled",
                extra={"document_id": str(document.id), "attempts": document.processing_attempts},
            )
        else:
            document.status = DocumentStatus.FAILED
            logger.exception(
                "document_processing_failed",
                extra={"document_id": str(document.id), "attempts": document.processing_attempts},
            )
        await self._session.commit()
