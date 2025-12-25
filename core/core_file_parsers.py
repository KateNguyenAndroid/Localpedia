from __future__ import annotations

import io
import logging
import os
from pathlib import Path
from typing import Iterable, List, Optional

import chardet

logger = logging.getLogger(__name__)

# Optional parsers
try:
    import docx  # python-docx
except Exception:  # pragma: no cover - optional
    docx = None

try:
    import fitz  # PyMuPDF
except Exception:  # pragma: no cover - optional
    fitz = None

try:
    import openpyxl  # for .xlsx
except Exception:  # pragma: no cover - optional
    openpyxl = None

# pptx
try:
    from pptx import Presentation  # python-pptx
except Exception:  # pragma: no cover - optional
    Presentation = None

# OCR
try:
    import pytesseract
    from PIL import Image
except Exception:  # pragma: no cover - optional
    pytesseract = None
    Image = None

# DOC (legacy) experimental via textract if available
try:
    import textract
except Exception:  # pragma: no cover - optional
    textract = None


def detect_encoding(path: Path, default: str = "utf-8") -> str:
    with open(path, "rb") as f:
        raw = f.read(8192)
    det = chardet.detect(raw)
    enc = det.get("encoding") or default
    return enc


def read_text_file(path: Path) -> str:
    enc = detect_encoding(path)
    with io.open(path, "r", encoding=enc, errors="replace") as f:
        return f.read()


def read_docx_file(path: Path) -> Optional[str]:
    if docx is None:
        logger.warning("python-docx not installed")
        return None
    try:
        d = docx.Document(str(path))
        paras = [p.text for p in d.paragraphs]
        return "\n".join(paras)
    except Exception as e:  # pragma: no cover
        logger.exception("Failed to read DOCX %s: %s", path, e)
        return None


def read_pdf_file(path: Path) -> Optional[str]:
    if fitz is None:
        logger.warning("PyMuPDF not installed")
        return None
    try:
        txt_parts: List[str] = []
        with fitz.open(str(path)) as doc:
            for page in doc:
                txt_parts.append(page.get_text("text"))
        return "\n".join(txt_parts)
    except Exception as e:  # pragma: no cover
        logger.exception("Failed to read PDF %s: %s", path, e)
        return None


def read_csv_file(path: Path) -> Optional[str]:
    try:
        enc = detect_encoding(path)
        with io.open(path, "r", encoding=enc, errors="replace") as f:
            return f.read()
    except Exception as e:  # pragma: no cover
        logger.exception("Failed to read CSV %s: %s", path, e)
        return None


def read_xlsx_file(path: Path) -> Optional[str]:
    if openpyxl is None:
        logger.warning("openpyxl not installed")
        return None
    try:
        wb = openpyxl.load_workbook(str(path), read_only=True, data_only=True)
        parts: List[str] = []
        for ws in wb.worksheets:
            for row in ws.iter_rows(values_only=True):
                vals = [str(c) if c is not None else "" for c in row]
                parts.append("\t".join(vals))
        return "\n".join(parts)
    except Exception as e:  # pragma: no cover
        logger.exception("Failed to read XLSX %s: %s", path, e)
        return None


def read_pptx_file(path: Path) -> Optional[str]:
    if Presentation is None:
        logger.warning("python-pptx not installed")
        return None
    try:
        prs = Presentation(str(path))
        parts: List[str] = []
        for slide in prs.slides:
            for shape in slide.shapes:
                if hasattr(shape, "text"):
                    parts.append(shape.text)
        return "\n".join(parts)
    except Exception as e:  # pragma: no cover
        logger.exception("Failed to read PPTX %s: %s", path, e)
        return None


def read_doc_file_experimental(path: Path) -> Optional[str]:
    if textract is None:
        logger.warning(".doc reading requires 'textract' (experimental) and external dependencies")
        return None
    try:
        b = textract.process(str(path))
        return b.decode("utf-8", errors="replace")
    except Exception as e:  # pragma: no cover
        logger.exception("Failed to read DOC %s: %s", path, e)
        return None


def read_image_ocr(path: Path, langs: str) -> Optional[str]:
    if pytesseract is None or Image is None:
        logger.warning("OCR requires pytesseract and Pillow installed; also Tesseract-OCR engine on system")
        return None
    try:
        img = Image.open(str(path))
        # Users may need to set pytesseract.pytesseract.tesseract_cmd to tesseract.exe path
        txt = pytesseract.image_to_string(img, lang=langs.replace(" ", "").replace(",", "+"))
        return txt
    except Exception as e:  # pragma: no cover
        logger.exception("Failed OCR on %s: %s", path, e)
        return None


def split_into_lines(text: str) -> List[str]:
    text = text.replace("\r\n", "\n").replace("\r", "\n")
    return text.split("\n")