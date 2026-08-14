import io
from typing import Optional
import fitz  # PyMuPDF
import docx

class ResumeParser:
    """
    Parses resume binary content (PDF, DOCX, TXT) and returns plain text.
    """

    @staticmethod
    def extract_text_from_bytes(file_bytes: bytes, filename: str) -> str:
        filename_lower = filename.lower()
        if filename_lower.endswith(".pdf"):
            return ResumeParser.extract_from_pdf(file_bytes)
        elif filename_lower.endswith(".docx") or filename_lower.endswith(".doc"):
            return ResumeParser.extract_from_docx(file_bytes)
        elif filename_lower.endswith(".txt") or filename_lower.endswith(".md"):
            return file_bytes.decode("utf-8", errors="ignore")
        else:
            # Fallback attempt to decode as UTF-8 or try PDF
            try:
                return ResumeParser.extract_from_pdf(file_bytes)
            except Exception:
                return file_bytes.decode("utf-8", errors="ignore")

    @staticmethod
    def extract_from_pdf(file_bytes: bytes) -> str:
        text_parts = []
        doc = fitz.open(stream=file_bytes, filetype="pdf")
        for page in doc:
            text_parts.append(page.get_text("text"))
        doc.close()
        return "\n".join(text_parts).strip()

    @staticmethod
    def extract_from_docx(file_bytes: bytes) -> str:
        stream = io.BytesIO(file_bytes)
        doc = docx.Document(stream)
        text_parts = [para.text for para in doc.paragraphs if para.text]
        for table in doc.tables:
            for row in table.rows:
                row_text = " | ".join(cell.text.strip() for cell in row.cells if cell.text.strip())
                if row_text:
                    text_parts.append(row_text)
        return "\n".join(text_parts).strip()
