from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field

from app.models.enums import DocumentStatus, DocumentType


class DocumentUploadResponse(BaseModel):
    document_id: UUID
    status: DocumentStatus
    version_number: int
    storage_key: str


class DocumentRead(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: UUID
    document_type: DocumentType
    status: DocumentStatus
    version_number: int
    original_filename: str
    content_type: str
    size_bytes: int
    checksum_sha256: str
    extracted_metadata: dict | None = None
    processing_attempts: int
    error_message: str | None = None


class Chunk(BaseModel):
    index: int
    text: str
    token_estimate: int
    metadata: dict = Field(default_factory=dict)


class EmbeddingPreparationRecord(BaseModel):
    document_id: UUID
    chunk_index: int
    text: str
    metadata: dict
