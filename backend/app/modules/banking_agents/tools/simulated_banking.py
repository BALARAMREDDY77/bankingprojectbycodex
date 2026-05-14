from decimal import Decimal


class SimulatedBankingToolset:
    """Deterministic tool facade. No external banking systems are called."""

    async def evaluate_kyc_signals(self, payload: dict) -> dict:
        provided = payload.get("kyc", {})
        required = {"name", "date_of_birth", "document_number"}
        completeness = len(required & set(provided.keys())) / len(required)
        return {"completeness": completeness, "name_match": bool(provided.get("name"))}

    async def summarize_transactions(self, payload: dict) -> dict:
        transactions = payload.get("transactions", [])
        amounts = [Decimal(str(item.get("amount", 0))) for item in transactions]
        total = sum(amounts, Decimal("0"))
        max_amount = max(amounts, default=Decimal("0"))
        return {
            "count": len(transactions),
            "total_amount": float(total),
            "max_amount": float(max_amount),
            "large_transaction_count": sum(1 for amount in amounts if amount >= Decimal("100000")),
        }

    async def calculate_risk_indicators(self, payload: dict) -> dict:
        transaction_summary = await self.summarize_transactions(payload)
        kyc = await self.evaluate_kyc_signals(payload)
        score = 25
        score += 30 if kyc["completeness"] < 1 else 0
        score += min(transaction_summary["large_transaction_count"] * 15, 30)
        score += 15 if payload.get("fraud_report_count", 0) else 0
        return {"risk_score": min(float(score), 100.0), "signals": {**transaction_summary, **kyc}}
