from dataclasses import dataclass
from datetime import UTC, datetime
from uuid import UUID, uuid4


@dataclass(frozen=True, slots=True)
class DomainEvent:
    event_id: UUID
    occurred_at: datetime
    event_type: str

    @classmethod
    def create(cls, event_type: str) -> "DomainEvent":
        return cls(event_id=uuid4(), occurred_at=datetime.now(UTC), event_type=event_type)


class AggregateRoot:
    def __init__(self) -> None:
        self._events: list[DomainEvent] = []

    @property
    def events(self) -> tuple[DomainEvent, ...]:
        return tuple(self._events)

    def record_event(self, event: DomainEvent) -> None:
        self._events.append(event)

    def clear_events(self) -> None:
        self._events.clear()
