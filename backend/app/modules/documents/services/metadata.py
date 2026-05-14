import re

from app.models.enums import DocumentType


class MetadataExtractionService:
    aadhaar_pattern = re.compile(r"\b\d{4}\s?\d{4}\s?\d{4}\b")
    pan_pattern = re.compile(r"\b[A-Z]{5}\d{4}[A-Z]\b")
    amount_pattern = re.compile(r"(?:INR|Rs\.?|₹)\s?[\d,]+(?:\.\d{1,2})?")

    def extract(self, text: str, document_type: DocumentType, base_metadata: dict) -> dict:
        metadata = dict(base_metadata)
        metadata["document_type"] = document_type.value
        metadata["character_count"] = len(text)
        metadata["line_count"] = len([line for line in text.splitlines() if line.strip()])

        if document_type == DocumentType.AADHAAR:
            metadata["aadhaar_number_detected"] = bool(self.aadhaar_pattern.search(text))
        if document_type == DocumentType.PAN:
            metadata["pan_detected"] = bool(self.pan_pattern.search(text.upper()))
        if document_type in {DocumentType.SALARY_SLIP, DocumentType.BANK_STATEMENT}:
            metadata["amount_like_values_count"] = len(self.amount_pattern.findall(text))

        return metadata
