import os
from typing import Tuple, List, Optional
import fitz  # PyMuPDF
from app.config import get_settings

settings = get_settings()


class DocumentParser:
    @staticmethod
    def parse_pdf(file_path: str) -> Tuple[str, int, List[bytes]]:
        """
        Parses a PDF file.
        Returns:
            - extracted_text: text extracted from pages.
            - page_count: number of pages.
            - page_images: rendered page image bytes for multimodal fallback if text is sparse.
        """
        if not os.path.exists(file_path):
            raise FileNotFoundError(f"File not found: {file_path}")

        file_size_mb = os.path.getsize(file_path) / (1024 * 1024)
        if file_size_mb > settings.MAX_FILE_SIZE_MB:
            raise ValueError(f"File size {file_size_mb:.1f}MB exceeds limit of {settings.MAX_FILE_SIZE_MB}MB")

        doc = fitz.open(file_path)
        page_count = len(doc)
        if page_count > settings.MAX_PDF_PAGES:
            doc.close()
            raise ValueError(f"Page count {page_count} exceeds limit of {settings.MAX_PDF_PAGES}")

        extracted_text_pages = []
        page_images = []

        for page_idx in range(page_count):
            page = doc[page_idx]
            text = page.get_text()
            extracted_text_pages.append(f"--- Page {page_idx + 1} ---\n{text}")

            # If page text is sparse (e.g. < 50 chars), render image for OCR
            if len(text.strip()) < 50:
                pix = page.get_pixmap(dpi=150)
                page_images.append(pix.tobytes("png"))

        doc.close()
        full_text = "\n\n".join(extracted_text_pages)
        return full_text, page_count, page_images
