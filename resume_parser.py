"""
resume_parser.py — Extract plain text from PDF, DOCX, and TXT files.

Each public function returns (text: str, error: str | None).
An empty string is returned when extraction fails, along with an error message.
"""

from pathlib import Path
from typing import Tuple, Optional
import traceback

from utils import clean_text


# ---------------------------------------------------------------------------
# PDF
# ---------------------------------------------------------------------------

def parse_pdf(path: Path) -> Tuple[str, Optional[str]]:
    try:
        import pdfplumber

        text_parts: list[str] = []
        with pdfplumber.open(str(path)) as pdf:
            for page in pdf.pages:
                page_text = page.extract_text()
                if page_text:
                    text_parts.append(page_text)

        if not text_parts:
            return "", "PDF appears to contain no extractable text (may be image-based)."
        return clean_text("\n".join(text_parts)), None

    except Exception as exc:
        return "", f"PDF parse error: {exc}"


# ---------------------------------------------------------------------------
# DOCX
# ---------------------------------------------------------------------------

def parse_docx(path: Path) -> Tuple[str, Optional[str]]:
    try:
        from docx import Document

        doc = Document(str(path))
        paragraphs = [p.text for p in doc.paragraphs if p.text.strip()]
        # Also pull text from tables
        for table in doc.tables:
            for row in table.rows:
                for cell in row.cells:
                    cell_text = cell.text.strip()
                    if cell_text:
                        paragraphs.append(cell_text)

        if not paragraphs:
            return "", "DOCX file appears to be empty."
        return clean_text("\n".join(paragraphs)), None

    except Exception as exc:
        return "", f"DOCX parse error: {exc}"


# ---------------------------------------------------------------------------
# TXT
# ---------------------------------------------------------------------------

def parse_txt(path: Path) -> Tuple[str, Optional[str]]:
    for encoding in ("utf-8", "latin-1", "cp1252"):
        try:
            text = path.read_text(encoding=encoding)
            if text.strip():
                return clean_text(text), None
        except UnicodeDecodeError:
            continue
        except Exception as exc:
            return "", f"TXT read error: {exc}"
    return "", "Could not decode TXT file with any supported encoding."


# ---------------------------------------------------------------------------
# Dispatcher
# ---------------------------------------------------------------------------

def extract_text(path: Path) -> Tuple[str, Optional[str]]:
    """
    Route *path* to the correct parser based on file extension.
    Returns (text, error_message_or_None).
    """
    ext = path.suffix.lower()
    if ext == ".pdf":
        return parse_pdf(path)
    if ext == ".docx":
        return parse_docx(path)
    if ext == ".txt":
        return parse_txt(path)
    return "", f"Unsupported file type: '{ext}'"


def extract_jd_text(uploaded_file) -> Tuple[str, Optional[str]]:
    """
    Extract text from a Streamlit UploadedFile object (PDF or DOCX).
    Falls back to utf-8 decoding for plain text uploads.
    """
    import tempfile, os

    suffix = Path(uploaded_file.name).suffix.lower()
    try:
        with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as tmp:
            tmp.write(uploaded_file.getvalue())
            tmp_path = Path(tmp.name)

        text, err = extract_text(tmp_path)
        return text, err
    except Exception as exc:
        return "", f"JD extraction error: {exc}"
    finally:
        try:
            os.unlink(tmp_path)
        except Exception:
            pass
