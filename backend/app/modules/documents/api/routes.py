from uuid import UUID

from fastapi import APIRouter, BackgroundTasks, Depends, File, Form, UploadFile, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.config.settings import Settings
from app.core.dependencies import db_session_dependency, settings_dependency
from app.models.domain import UploadedDocument
from app.models.enums import DocumentStatus, DocumentType
from app.modules.auth.dependencies import current_user_dependency
from app.modules.auth.schemas.auth import UserPrincipal
from app.modules.documents.schemas.documents import DocumentRead, DocumentUploadResponse
from app.modules.documents.services.checksum import sha256_bytes
from app.modules.documents.workers.ingestion_worker import process_document
from app.repositories.domain import UploadedDocumentRepository
from app.security.uploads import malware_scan_placeholder, validate_upload
from app.storage.factory import get_file_storage

router = APIRouter()


@router.post(
    "/upload",
    response_model=DocumentUploadResponse,
    status_code=status.HTTP_202_ACCEPTED,
)
async def upload_document(
    background_tasks: BackgroundTasks,
    document_type: DocumentType = Form(...),
    loan_application_id: UUID | None = Form(default=None),
    parent_document_id: UUID | None = Form(default=None),
    file: UploadFile = File(...),
    current_user: UserPrincipal = Depends(current_user_dependency),
    session: AsyncSession = Depends(db_session_dependency),
    settings: Settings = Depends(settings_dependency),
) -> DocumentUploadResponse:
    await validate_upload(file, settings)
    await malware_scan_placeholder(file)
    content = await file.read()
    checksum = sha256_bytes(content)
    repository = UploadedDocumentRepository(session)
    version_number = await repository.next_version(parent_document_id, checksum)
    storage_key = (
        f"raw/{current_user.id}/{document_type.value}/{checksum}/v{version_number}/"
        f"{file.filename or 'document'}"
    )
    await get_file_storage().save_bytes(storage_key, content)

    document = UploadedDocument(
        user_id=current_user.id,
        loan_application_id=loan_application_id,
        parent_document_id=parent_document_id,
        document_type=document_type,
        version_number=version_number,
        storage_key=storage_key,
        original_filename=file.filename or "document",
        content_type=file.content_type or "application/octet-stream",
        size_bytes=len(content),
        checksum_sha256=checksum,
        status=DocumentStatus.PENDING_SCAN,
        created_by_user_id=current_user.id,
        updated_by_user_id=current_user.id,
    )
    await repository.add(document)
    await session.commit()

    background_tasks.add_task(process_document, document.id)
    return DocumentUploadResponse(
        document_id=document.id,
        status=document.status,
        version_number=document.version_number,
        storage_key=document.storage_key,
    )


@router.get("/{document_id}", response_model=DocumentRead)
async def get_document(
    document_id: UUID,
    current_user: UserPrincipal = Depends(current_user_dependency),
    session: AsyncSession = Depends(db_session_dependency),
) -> UploadedDocument:
    document = await UploadedDocumentRepository(session).get_by_id(document_id)
    if document is None or document.user_id != current_user.id:
        from app.exceptions.base import AuthorizationError

        raise AuthorizationError("Document is not available")
    return document
