from __future__ import annotations

import os
from enum import Enum
from pathlib import Path


APP_NAME = "Localpedia"

class DatabaseMode(str, Enum):
    SAVE = "save"
    NOT_SAVE = "not_save"


DEFAULT_DB_DIR = Path("database")
DEFAULT_DB_PATH = DEFAULT_DB_DIR / "localpedia.db"

LOG_DIR = Path("logs")
LOG_FILE = LOG_DIR / "app.log"

# Default settings (string values for simplicity)
DEFAULT_SETTINGS = {
    "accent_insensitive": "0",
    "enable_docx": "0",
    "enable_pdf": "0",
    "enable_xlsx": "0",
    "enable_csv": "1",
    "enable_pptx": "0",
    "enable_doc_exp": "0",
    "enable_ocr": "0",
    "ocr_langs": "vie,eng,chi_sim,chi_tra",  # requires Tesseract language packs
    "enable_watcher": "0",
    "theme": "light",  # light/dark/custom
    "custom_qss": "",  # optional path to user QSS
    "file_extensions": ".txt,.md",  # comma-separated (overrides toggles if custom)
    "exclude_patterns": "",  # glob-like patterns separated by semicolon
    "indexed_folders": "",  # semicolon-separated absolute paths
    "fts_table": "lines_fts",
    "use_fts_snippet": "0",
    "fts_tokenizer": "unicode61",  # unicode61 or simple
    # search/filter presets
    "filter_ext": "All",
    "filter_folder": "All",
    "filter_modified": "Any",
}

SUPPORTED_TEXT_EXTS = {".txt", ".md"}
OPTIONAL_DOCX_EXTS = {".docx"}
OPTIONAL_PDF_EXTS = {".pdf"}
OPTIONAL_XLSX_EXTS = {".xlsx"}
OPTIONAL_CSV_EXTS = {".csv"}
OPTIONAL_PPTX_EXTS = {".pptx"}
OPTIONAL_IMAGE_EXTS = {".png", ".jpg", ".jpeg", ".tif", ".tiff", ".bmp"}

ASSETS_DIR = Path("assets")
SAMPLE_DATA_DIR = Path("sample_data")

# UI constants
HIGHLIGHT_COLOR = "#fff2a8"
HIGHLIGHT_COLOR_SECONDARY = "#d2ecff"

def ensure_dirs() -> None:
    for d in (DEFAULT_DB_DIR, LOG_DIR):
        os.makedirs(d, exist_ok=True)