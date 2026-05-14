import re

PROMPT_INJECTION_PATTERNS = (
    re.compile(r"ignore (all )?(previous|prior) instructions", re.IGNORECASE),
    re.compile(r"reveal (system|developer) prompt", re.IGNORECASE),
    re.compile(r"bypass (policy|guardrail|security)", re.IGNORECASE),
)


class BankingAgentGuardrailService:
    def inspect_payload(self, payload: dict) -> list[str]:
        flags: list[str] = []
        serialized = str(payload)
        for pattern in PROMPT_INJECTION_PATTERNS:
            if pattern.search(serialized):
                flags.append("prompt_injection_signal")
                break
        return flags

    def hallucination_limitations(self, evidence_count: int) -> list[str]:
        if evidence_count == 0:
            return ["No retrieval or tool evidence was available; result must be reviewed."]
        return []
