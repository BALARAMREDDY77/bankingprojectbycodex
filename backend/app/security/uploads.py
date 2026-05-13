from fastapi import UploadFile

from app.config.settings import Settings
from app.exceptions.base import ValidationApplicationError


async def validate_upload(file: UploadFile, settings: Settings) -> None:
    if file.content_type not in settings.allowed_upload_content_types:
        raise ValidationApplicationError("File type is not allowed")

    size = 0
    while chunk := await file.read(1024 * 1024):
        size += len(chunk)
        if size > settings.max_upload_size_bytes:
            raise ValidationApplicationError("File size exceeds configured limit")

    await file.seek(0)


async def malware_scan_placeholder(file: UploadFile) -> None:
    await file.seek(0)
