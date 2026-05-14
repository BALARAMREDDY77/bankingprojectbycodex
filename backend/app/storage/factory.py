from app.config.settings import get_settings
from app.storage.local import LocalFileStorage


def get_file_storage() -> LocalFileStorage:
    settings = get_settings()
    return LocalFileStorage(settings.document_storage_root)
