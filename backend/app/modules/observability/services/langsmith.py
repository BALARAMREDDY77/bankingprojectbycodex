from app.config.settings import Settings


class LangSmithSettingsService:
    def __init__(self, settings: Settings) -> None:
        self._settings = settings

    def metadata(self) -> dict[str, object]:
        return {
            "enabled": self._settings.langsmith_tracing,
            "endpoint": self._settings.langsmith_endpoint,
            "project": self._settings.langsmith_project,
            "api_key_configured": bool(self._settings.langsmith_api_key),
        }
