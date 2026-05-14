import asyncio
import io
from dataclasses import dataclass

import fitz
import pdfplumber
import pytesseract
from PIL import Image


@dataclass(frozen=True, slots=True)
class OcrResult:
    text: str
    page_count: int
    strategy: str
    languages: str


class OcrService:
    def __init__(self, languages: str, render_dpi: int) -> None:
        self._languages = languages
        self._render_dpi = render_dpi

    async def extract_text(self, content: bytes, content_type: str) -> OcrResult:
        if content_type == "application/pdf":
            return await asyncio.to_thread(self._extract_pdf_text, content)
        if content_type.startswith("image/"):
            return await asyncio.to_thread(self._extract_image_text, content)
        return OcrResult(text="", page_count=0, strategy="unsupported", languages=self._languages)

    def _extract_pdf_text(self, content: bytes) -> OcrResult:
        native_text, page_count = self._extract_native_pdf_text(content)
        if native_text.strip():
            return OcrResult(
                text=native_text,
                page_count=page_count,
                strategy="pdfplumber_native_text",
                languages=self._languages,
            )

        scanned_text = self._extract_scanned_pdf_text(content)
        return OcrResult(
            text=scanned_text,
            page_count=page_count,
            strategy="pymupdf_render_tesseract",
            languages=self._languages,
        )

    def _extract_native_pdf_text(self, content: bytes) -> tuple[str, int]:
        parts: list[str] = []
        with pdfplumber.open(io.BytesIO(content)) as pdf:
            for page in pdf.pages:
                parts.append(page.extract_text() or "")
            return "\n\n".join(parts), len(pdf.pages)

    def _extract_scanned_pdf_text(self, content: bytes) -> str:
        parts: list[str] = []
        document = fitz.open(stream=content, filetype="pdf")
        zoom = self._render_dpi / 72
        matrix = fitz.Matrix(zoom, zoom)
        for page in document:
            pixmap = page.get_pixmap(matrix=matrix, alpha=False)
            image = Image.open(io.BytesIO(pixmap.tobytes("png")))
            parts.append(pytesseract.image_to_string(image, lang=self._languages))
        return "\n\n".join(parts)

    def _extract_image_text(self, content: bytes) -> OcrResult:
        image = Image.open(io.BytesIO(content))
        text = pytesseract.image_to_string(image, lang=self._languages)
        return OcrResult(text=text, page_count=1, strategy="image_tesseract", languages=self._languages)
