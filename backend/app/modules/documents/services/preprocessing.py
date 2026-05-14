from app.models.enums import DocumentType


class DocumentPreprocessingService:
    def build_base_metadata(
        self,
        *,
        document_type: DocumentType,
        filename: str,
        content_type: str,
        size_bytes: int,
        checksum_sha256: str,
    ) -> dict:
        return {
            "document_type": document_type.value,
            "filename": filename,
            "content_type": content_type,
            "size_bytes": size_bytes,
            "checksum_sha256": checksum_sha256,
        }
