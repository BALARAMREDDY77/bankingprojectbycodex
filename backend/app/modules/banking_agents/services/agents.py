from app.modules.banking_agents.schemas.outputs import (
    CustomerSupportOutput,
    Escalation,
    FraudDetectionOutput,
    KycVerificationOutput,
    ReportGenerationOutput,
    RiskScoringOutput,
    TransactionAnalysisOutput,
)
from app.modules.banking_agents.services.base import BaseBankingAgent


class KycVerificationAgent(BaseBankingAgent):
    agent_name = "kyc_verification"

    async def run(self, payload: dict, context: dict) -> KycVerificationOutput:
        flags = self._guardrails.inspect_payload(payload)
        signals = await self._tools.evaluate_kyc_signals(payload)
        evidence = await self.retrieve_context("KYC verification policy", context)
        status = "verified" if signals["completeness"] >= 1 and not flags else "needs_review"
        confidence = 0.9 if status == "verified" else 0.62
        return KycVerificationOutput(
            decision=status,
            verification_status=status,
            confidence_score=confidence,
            language_code=context.get("language_code", "en"),
            bank_context={"bank_id": context.get("bank_id")},
            explainability=self.explain(["Checked KYC completeness and name presence."], evidence),
            escalation=Escalation(required=status != "verified", reason="Manual KYC review required"),
            structured_data=signals,
            guardrail_flags=flags,
        )


class FraudDetectionAgent(BaseBankingAgent):
    agent_name = "fraud_detection"

    async def run(self, payload: dict, context: dict) -> FraudDetectionOutput:
        flags = self._guardrails.inspect_payload(payload)
        summary = await self._tools.summarize_transactions(payload)
        evidence = await self.retrieve_context("fraud detection red flags", context)
        risk = "critical" if summary["large_transaction_count"] >= 3 else "high" if summary["large_transaction_count"] else "low"
        confidence = 0.82 if risk in {"high", "critical"} else 0.74
        return FraudDetectionOutput(
            decision=f"fraud_risk_{risk}",
            fraud_risk=risk,
            confidence_score=confidence,
            language_code=context.get("language_code", "en"),
            bank_context={"bank_id": context.get("bank_id")},
            explainability=self.explain(["Evaluated transaction size and frequency indicators."], evidence),
            escalation=Escalation(required=risk in {"high", "critical"}, target_team="fraud_reviewer"),
            structured_data=summary,
            guardrail_flags=flags,
        )


class TransactionAnalysisAgent(BaseBankingAgent):
    agent_name = "transaction_analysis"

    async def run(self, payload: dict, context: dict) -> TransactionAnalysisOutput:
        flags = self._guardrails.inspect_payload(payload)
        summary = await self._tools.summarize_transactions(payload)
        evidence = await self.retrieve_context("transaction analysis policy", context)
        pattern = "suspicious" if summary["large_transaction_count"] > 1 else "unusual" if summary["max_amount"] > 50000 else "normal"
        return TransactionAnalysisOutput(
            decision=f"transaction_pattern_{pattern}",
            transaction_pattern=pattern,
            confidence_score=0.78,
            language_code=context.get("language_code", "en"),
            bank_context={"bank_id": context.get("bank_id")},
            explainability=self.explain(["Compared transaction amount distribution against simulated thresholds."], evidence),
            escalation=Escalation(required=pattern == "suspicious", target_team="fraud_reviewer"),
            structured_data=summary,
            guardrail_flags=flags,
        )


class RiskScoringAgent(BaseBankingAgent):
    agent_name = "risk_scoring"

    async def run(self, payload: dict, context: dict) -> RiskScoringOutput:
        flags = self._guardrails.inspect_payload(payload)
        risk = await self._tools.calculate_risk_indicators(payload)
        evidence = await self.retrieve_context("credit risk scoring guidelines", context)
        score = risk["risk_score"]
        band = "critical" if score >= 85 else "high" if score >= 65 else "medium" if score >= 40 else "low"
        return RiskScoringOutput(
            decision=f"risk_band_{band}",
            risk_score=score,
            risk_band=band,
            confidence_score=0.8,
            language_code=context.get("language_code", "en"),
            bank_context={"bank_id": context.get("bank_id")},
            explainability=self.explain(["Aggregated KYC, transaction, and fraud-count indicators."], evidence),
            escalation=Escalation(required=band in {"high", "critical"}, target_team="employee"),
            structured_data=risk,
            guardrail_flags=flags,
        )


class CustomerSupportAgent(BaseBankingAgent):
    agent_name = "customer_support"

    async def run(self, payload: dict, context: dict) -> CustomerSupportOutput:
        flags = self._guardrails.inspect_payload(payload)
        evidence = await self.retrieve_context(str(payload.get("question", "customer support policy")), context)
        response = "I can help with account, loan, document, and security questions. A bank employee will review sensitive requests."
        return CustomerSupportOutput(
            decision="support_response_prepared",
            response=response,
            confidence_score=0.76,
            language_code=context.get("language_code", "en"),
            bank_context={"bank_id": context.get("bank_id")},
            explainability=self.explain(["Prepared conservative support response from approved context."], evidence),
            escalation=Escalation(required=bool(flags), reason="Potential prompt injection or sensitive request"),
            structured_data={"question": payload.get("question")},
            guardrail_flags=flags,
        )


class ReportGenerationAgent(BaseBankingAgent):
    agent_name = "report_generation"

    async def run(self, payload: dict, context: dict) -> ReportGenerationOutput:
        flags = self._guardrails.inspect_payload(payload)
        evidence = await self.retrieve_context("banking report generation standards", context)
        sections = {
            "summary": "Simulated banking analysis completed.",
            "key_findings": str(payload.get("findings", [])),
            "review_notes": "Review required before customer or regulatory use.",
        }
        return ReportGenerationOutput(
            decision="report_generated",
            report_sections=sections,
            confidence_score=0.79,
            language_code=context.get("language_code", "en"),
            bank_context={"bank_id": context.get("bank_id")},
            explainability=self.explain(["Compiled supplied findings into a structured report."], evidence),
            escalation=Escalation(required=True, target_team="employee"),
            structured_data={"section_count": len(sections)},
            guardrail_flags=flags,
        )
