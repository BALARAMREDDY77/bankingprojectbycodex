from uuid import UUID

from app.config.settings import get_settings
from app.db.session import async_session_factory
from app.modules.documents.services.pipeline import DocumentIngestionPipeline
from app.storage.factory import get_file_storage


async def process_document(document_id: UUID) -> None:
    settings = get_settings()
    storage = get_file_storage()
    async with async_session_factory() as session:
        pipeline = DocumentIngestionPipeline(session, settings, storage)
        await pipeline.process(document_id)
