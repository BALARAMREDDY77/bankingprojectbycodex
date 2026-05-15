from functools import lru_cache
from typing import Literal

from pydantic import Field, computed_field
from pydantic_settings import BaseSettings, SettingsConfigDict

Environment = Literal["development", "staging", "production", "test"]


class Settings(BaseSettings):
    model_config = SettingsConfigDict(
        env_file=".env",
        env_prefix="APP_",
        case_sensitive=False,
        extra="ignore",
    )

    environment: Environment = Field(default="development", alias="APP_ENV")
    app_name: str = Field(default="Enterprise AI Banking Platform", alias="APP_NAME")
    app_version: str = Field(default="0.1.0", alias="APP_VERSION")
    api_v1_prefix: str = Field(default="/api/v1", alias="APP_API_V1_PREFIX")
    debug: bool = False
    log_level: str = "INFO"
    open_api_enabled: bool = True
    cors_origins_raw: str = Field(
        default="http://localhost:3000,http://localhost:8080",
        alias="APP_CORS_ORIGINS",
    )

    postgres_db: str = Field(default="banking_platform", alias="POSTGRES_DB")
    postgres_user: str = Field(default="banking_app", alias="POSTGRES_USER")
    postgres_password: str = Field(default="change-me", alias="POSTGRES_PASSWORD")
    postgres_host: str = Field(default="localhost", alias="POSTGRES_HOST")
    postgres_port: int = Field(default=5432, alias="POSTGRES_PORT")
    postgres_pool_size: int = Field(default=10, alias="POSTGRES_POOL_SIZE")
    postgres_max_overflow: int = Field(default=20, alias="POSTGRES_MAX_OVERFLOW")
    postgres_pool_timeout_seconds: int = Field(default=30, alias="POSTGRES_POOL_TIMEOUT_SECONDS")
    postgres_pool_recycle_seconds: int = Field(default=1800, alias="POSTGRES_POOL_RECYCLE_SECONDS")

    redis_host: str = Field(default="localhost", alias="REDIS_HOST")
    redis_port: int = Field(default=6379, alias="REDIS_PORT")
    redis_db: int = Field(default=0, alias="REDIS_DB")

    jwt_secret_key: str = Field(default="change-me-in-production", alias="JWT_SECRET_KEY")
    jwt_algorithm: str = Field(default="HS256", alias="JWT_ALGORITHM")
    access_token_ttl_minutes: int = Field(default=15, alias="ACCESS_TOKEN_TTL_MINUTES")
    refresh_token_ttl_days: int = Field(default=7, alias="REFRESH_TOKEN_TTL_DAYS")
    session_idle_timeout_minutes: int = Field(default=30, alias="SESSION_IDLE_TIMEOUT_MINUTES")
    csrf_cookie_name: str = Field(default="csrf_token", alias="CSRF_COOKIE_NAME")
    csrf_header_name: str = Field(default="X-CSRF-Token", alias="CSRF_HEADER_NAME")
    secure_cookie: bool = Field(default=False, alias="SECURE_COOKIE")
    rate_limit_requests: int = Field(default=120, alias="RATE_LIMIT_REQUESTS")
    rate_limit_window_seconds: int = Field(default=60, alias="RATE_LIMIT_WINDOW_SECONDS")
    max_login_attempts: int = Field(default=5, alias="MAX_LOGIN_ATTEMPTS")
    login_lockout_seconds: int = Field(default=900, alias="LOGIN_LOCKOUT_SECONDS")
    max_upload_size_bytes: int = Field(default=10_485_760, alias="MAX_UPLOAD_SIZE_BYTES")
    allowed_upload_content_types_raw: str = Field(
        default="application/pdf,image/jpeg,image/png",
        alias="ALLOWED_UPLOAD_CONTENT_TYPES",
    )
    document_storage_root: str = Field(default="./var/documents", alias="DOCUMENT_STORAGE_ROOT")
    ocr_languages: str = Field(default="eng+hin", alias="OCR_LANGUAGES")
    ocr_render_dpi: int = Field(default=300, alias="OCR_RENDER_DPI")
    document_chunk_size: int = Field(default=1200, alias="DOCUMENT_CHUNK_SIZE")
    document_chunk_overlap: int = Field(default=150, alias="DOCUMENT_CHUNK_OVERLAP")
    document_processing_max_retries: int = Field(default=3, alias="DOCUMENT_PROCESSING_MAX_RETRIES")
    embedding_model_name: str = Field(default="local-deterministic-embedding", alias="EMBEDDING_MODEL_NAME")
    embedding_dimension: int = Field(default=384, alias="EMBEDDING_DIMENSION")
    embedding_cache_ttl_seconds: int = Field(default=2_592_000, alias="EMBEDDING_CACHE_TTL_SECONDS")
    retrieval_default_top_k: int = Field(default=10, alias="RETRIEVAL_DEFAULT_TOP_K")
    retrieval_semantic_weight: float = Field(default=0.65, alias="RETRIEVAL_SEMANTIC_WEIGHT")
    retrieval_bm25_weight: float = Field(default=0.35, alias="RETRIEVAL_BM25_WEIGHT")
    retrieval_rerank_weight: float = Field(default=0.15, alias="RETRIEVAL_RERANK_WEIGHT")
    orchestration_default_timeout_seconds: int = Field(
        default=120, alias="ORCHESTRATION_DEFAULT_TIMEOUT_SECONDS"
    )
    orchestration_max_retries: int = Field(default=2, alias="ORCHESTRATION_MAX_RETRIES")
    orchestration_retry_backoff_seconds: float = Field(
        default=0.5, alias="ORCHESTRATION_RETRY_BACKOFF_SECONDS"
    )
    orchestration_confidence_threshold: float = Field(
        default=0.7, alias="ORCHESTRATION_CONFIDENCE_THRESHOLD"
    )
    langsmith_tracing: bool = Field(default=False, alias="LANGSMITH_TRACING")
    langsmith_endpoint: str = Field(default="https://api.smith.langchain.com", alias="LANGSMITH_ENDPOINT")
    langsmith_project: str = Field(default="enterprise-ai-banking", alias="LANGSMITH_PROJECT")
    langsmith_api_key: str | None = Field(default=None, alias="LANGSMITH_API_KEY")
    observability_refresh_seconds: int = Field(default=15, alias="OBSERVABILITY_REFRESH_SECONDS")
    realtime_queue_max_attempts: int = Field(default=3, alias="REALTIME_QUEUE_MAX_ATTEMPTS")
    realtime_worker_timeout_seconds: int = Field(default=120, alias="REALTIME_WORKER_TIMEOUT_SECONDS")
    realtime_stream_rate_limit_per_minute: int = Field(default=120, alias="REALTIME_STREAM_RATE_LIMIT_PER_MINUTE")
    notification_default_locale: str = Field(default="en", alias="NOTIFICATION_DEFAULT_LOCALE")

    @computed_field
    @property
    def cors_origins(self) -> list[str]:
        return [origin.strip() for origin in self.cors_origins_raw.split(",") if origin.strip()]

    @computed_field
    @property
    def postgres_dsn(self) -> str:
        return (
            "postgresql+asyncpg://"
            f"{self.postgres_user}:{self.postgres_password}"
            f"@{self.postgres_host}:{self.postgres_port}/{self.postgres_db}"
        )

    @computed_field
    @property
    def redis_url(self) -> str:
        return f"redis://{self.redis_host}:{self.redis_port}/{self.redis_db}"

    @computed_field
    @property
    def allowed_upload_content_types(self) -> list[str]:
        return [
            content_type.strip()
            for content_type in self.allowed_upload_content_types_raw.split(",")
            if content_type.strip()
        ]


@lru_cache
def get_settings() -> Settings:
    return Settings()
