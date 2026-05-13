import logging
from uuid import UUID

from sqlalchemy.ext.asyncio import AsyncSession

from app.models.auth import AuditLog
from app.modules.auth.enums import AuditAction

logger = logging.getLogger(__name__)


class AuditLogger:
    def __init__(self, session: AsyncSession) -> None:
        self._session = session

    async def record(
        self,
        action: AuditAction,
        *,
        user_id: UUID | None = None,
        ip_address: str | None = None,
        user_agent: str | None = None,
        correlation_id: str | None = None,
        metadata: dict | None = None,
    ) -> None:
        self._session.add(
            AuditLog(
                user_id=user_id,
                action=action,
                ip_address=ip_address,
                user_agent=user_agent,
                correlation_id=correlation_id,
                metadata_json=metadata,
            )
        )
        logger.info(
            "audit_event",
            extra={
                "audit_action": action,
                "user_id": str(user_id) if user_id else None,
                "correlation_id": correlation_id,
            },
        )
