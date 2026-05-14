import re


class DocumentCleaningService:
    whitespace_pattern = re.compile(r"[ \t]+")
    newline_pattern = re.compile(r"\n{3,}")

    def clean(self, text: str) -> str:
        normalized = text.replace("\r\n", "\n").replace("\r", "\n")
        normalized = self.whitespace_pattern.sub(" ", normalized)
        normalized = self.newline_pattern.sub("\n\n", normalized)
        return normalized.strip()
