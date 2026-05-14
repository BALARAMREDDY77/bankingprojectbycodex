from uuid import UUID

from sqlalchemy import func, select

from app.models.domain import (
    AIReport,
    AgentTrace,
    Alert,
    Bank,
    ChatHistory,
    FraudReport,
    LoanApplication,
    SystemMetric,
    Transaction,
    UploadedDocument,
)
from app.repositories.base import BaseRepository


class BankRepository(BaseRepository[Bank]):
    model = Bank

    async def get_by_routing_number(self, routing_number: str) -> Bank | None:
        result = await self._session.execute(
            self._base_select().where(Bank.routing_number == routing_number)
        )
        return result.scalar_one_or_none()


class LoanApplicationRepository(BaseRepository[LoanApplication]):
    model = LoanApplication

    async def list_for_user(self, user_id: UUID) -> list[LoanApplication]:
        result = await self._session.execute(
            self._base_select().where(LoanApplication.user_id == user_id)
        )
        return list(result.scalars().all())


class UploadedDocumentRepository(BaseRepository[UploadedDocument]):
    model = UploadedDocument

    async def next_version(self, parent_document_id: UUID | None, checksum_sha256: str) -> int:
        if parent_document_id is None:
            result = await self._session.execute(
                select(func.count()).select_from(UploadedDocument).where(
                    UploadedDocument.checksum_sha256 == checksum_sha256,
                    UploadedDocument.deleted_at.is_(None),
                )
            )
            return int(result.scalar_one()) + 1

        result = await self._session.execute(
            select(func.max(UploadedDocument.version_number)).where(
                UploadedDocument.parent_document_id == parent_document_id,
                UploadedDocument.deleted_at.is_(None),
            )
        )
        current = result.scalar_one_or_none() or 0
        return int(current) + 1


class FraudReportRepository(BaseRepository[FraudReport]):
    model = FraudReport


class AIReportRepository(BaseRepository[AIReport]):
    model = AIReport


class ChatHistoryRepository(BaseRepository[ChatHistory]):
    model = ChatHistory

    async def list_for_session(self, session_id: UUID, *, limit: int = 100) -> list[ChatHistory]:
        result = await self._session.execute(
            self._base_select()
            .where(ChatHistory.session_id == session_id)
            .order_by(ChatHistory.created_at.asc())
            .limit(limit)
        )
        return list(result.scalars().all())


class AlertRepository(BaseRepository[Alert]):
    model = Alert


class TransactionRepository(BaseRepository[Transaction]):
    model = Transaction

    async def get_by_external_reference(self, external_reference: str) -> Transaction | None:
        result = await self._session.execute(
            self._base_select().where(Transaction.external_reference == external_reference)
        )
        return result.scalar_one_or_none()


class AgentTraceRepository(BaseRepository[AgentTrace]):
    model = AgentTrace


class SystemMetricRepository(BaseRepository[SystemMetric]):
    model = SystemMetric
