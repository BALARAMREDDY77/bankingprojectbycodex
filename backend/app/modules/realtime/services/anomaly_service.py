from app.models.enums import EventType, Severity
from app.modules.realtime.schemas.events import AlertCreate, EventEnvelope


class AnomalyDetectionService:
    def evaluate(self, event: EventEnvelope, event_log_id) -> AlertCreate | None:
        risk_score = float(event.payload.get("risk_score", 0))
        confidence = float(event.payload.get("confidence_score", 1))
        event_type = event.event_type

        if event_type == EventType.SUSPICIOUS_TRANSACTION or risk_score >= 85:
            return AlertCreate(
                alert_type="suspicious_transaction",
                severity=Severity.CRITICAL if risk_score >= 90 else Severity.HIGH,
                message="Suspicious transaction risk threshold triggered.",
                bank_id=event.bank_id,
                user_id=event.user_id,
                event_log_id=event_log_id,
                priority_score=int(min(max(risk_score, 75), 100)),
            )
        if event_type == EventType.AI_CONFIDENCE_FAILED or confidence < 0.6:
            return AlertCreate(
                alert_type="low_ai_confidence",
                severity=Severity.HIGH,
                message="AI confidence dropped below review threshold.",
                bank_id=event.bank_id,
                user_id=event.user_id,
                event_log_id=event_log_id,
                priority_score=80,
            )
        if event_type in {EventType.DOCUMENT_VERIFICATION_FAILED, EventType.SUSPICIOUS_LOGIN}:
            return AlertCreate(
                alert_type=event_type.value,
                severity=Severity.MEDIUM,
                message=f"{event_type.value.replace('_', ' ').title()} detected.",
                bank_id=event.bank_id,
                user_id=event.user_id,
                event_log_id=event_log_id,
                priority_score=60,
            )
        return None
