from __future__ import annotations

import hashlib
import logging
import os
import time
from dataclasses import dataclass
from pathlib import Path
from typing import Callable, List, Optional, Set

from . import file_parsers
from .config import (
    OPTIONAL_CSV_EXTS,
    OPTIONAL_DOCX_EXTS,
    OPTIONAL_IMAGE_EXTS,
    OPTIONAL_PDF_EXTS,
    OPTIONAL_PPTX_EXTS,
    OPTIONAL_XLSX_EXTS,
    SUPPORTED_TEXT_EXTS,
)
from .db import Database
from .utils import normalize_text

logger = logging.getLogger(__name__)


@dataclass
class IndexStats:
    files_indexed: int = 0
    lines_indexed: int = 0
    files_skipped: int = 0
    start_ts: float = 0.0
    end_ts: float = 0.0

    @property
    def duration(self) -> float:
        return max(0.0, self.end_ts - self.start_ts)


def compute_sha256(content: str) -> str:
    return hashlib.sha256(content.encode("utf-8", errors="ignore")).hexdigest()


def collect_files(
    folders: List[Path], include_exts: Set[str], exclude_patterns: List[str]
) -> List[Path]:
    files: List[Path] = []
    for folder in folders:
        if not folder.exists():
            continue
        for root, _, filenames in os.walk(folder):
            for fn in filenames:
                ext = Path(fn).suffix.lower()
                p = Path(root) / fn
                if include_exts and ext not in include_exts:
                    continue
                # exclude patterns
                excluded = False
                for patt in exclude_patterns:
                    patt = patt.strip()
                    if not patt:
                        continue
                    if patt.startswith("*"):
                        if fn.endswith(patt[1:]):
                            excluded = True
                            break
                    elif patt.endswith("*"):
                        if fn.startswith(patt[:-1]):
                            excluded = True
                            break
                    elif patt in fn:
                        excluded = True
                        break
                if excluded:
                    continue
                files.append(p)
    return files


def parse_file(path: Path, settings: dict) -> Optional[str]:
    ext = path.suffix.lower()
    enable_docx = settings.get("enable_docx", "0") == "1"
    enable_pdf = settings.get("enable_pdf", "0") == "1"
    enable_xlsx = settings.get("enable_xlsx", "0") == "1"
    enable_csv = settings.get("enable_csv", "1") == "1"
    enable_pptx = settings.get("enable_pptx", "0") == "1"
    enable_doc_exp = settings.get("enable_doc_exp", "0") == "1"
    enable_ocr = settings.get("enable_ocr", "0") == "1"
    ocr_langs = settings.get("ocr_langs", "eng")

    try:
        if ext in SUPPORTED_TEXT_EXTS:
            return file_parsers.read_text_file(path)
        if enable_docx and ext in OPTIONAL_DOCX_EXTS:
            return file_parsers.read_docx_file(path)
        if enable_pdf and ext in OPTIONAL_PDF_EXTS:
            return file_parsers.read_pdf_file(path)
        if enable_xlsx and ext in OPTIONAL_XLSX_EXTS:
            return file_parsers.read_xlsx_file(path)
        if enable_csv and ext in OPTIONAL_CSV_EXTS:
            return file_parsers.read_csv_file(path)
        if enable_pptx and ext in OPTIONAL_PPTX_EXTS:
            return file_parsers.read_pptx_file(path)
        if enable_doc_exp and ext == ".doc":
            return file_parsers.read_doc_file_experimental(path)
        if enable_ocr and ext in OPTIONAL_IMAGE_EXTS:
            return file_parsers.read_image_ocr(path, langs=ocr_langs)
    except Exception:
        logger.exception("Parser error for %s", path)
        return None
    return None


def index_single_file(db: Database, path: Path, settings: dict, accent_insensitive: bool) -> int:
    """
    Index or reindex a single file. Returns number of lines indexed (0 if skipped).
    """
    content = parse_file(path, settings)
    if content is None:
        return 0
    st = path.stat()
    sha256 = compute_sha256(content)
    existing = db.get_file_by_path(str(path))
    if existing and existing["sha256"] == sha256 and float(existing["mtime"]) == st.st_mtime:
        return 0
    if existing:
        db.remove_file_content(int(existing["id"]))

    file_id = db.insert_file(
        path=str(path),
        name=path.name,
        ext=path.suffix.lower(),
        size=st.st_size,
        mtime=st.st_mtime,
        sha256=sha256,
    )
    lines = file_parsers.split_into_lines(content)
    norm_lines = [normalize_text(ln) for ln in lines] if accent_insensitive else None
    db.insert_lines(file_id=file_id, lines=lines, norm_lines=norm_lines)
    return len(lines)


def index_folders(
    db: Database,
    folders: List[Path],
    include_exts: Set[str],
    exclude_patterns: List[str],
    accent_insensitive: bool = False,
    progress_cb: Optional[Callable[[int, int, int], None]] = None,  # files_done, total_files, lines_indexed
) -> IndexStats:
    stats = IndexStats()
    stats.start_ts = time.time()

    file_paths = collect_files(folders, include_exts, exclude_patterns)
    total = len(file_paths)
    logger.info("Found %d files to index", total)
    files_done = 0
    lines_total = 0
    settings = db.get_settings()
    for path in file_paths:
        try:
            n = index_single_file(db, path, settings=settings, accent_insensitive=accent_insensitive)
            if n > 0:
                stats.files_indexed += 1
                lines_total += n
            else:
                stats.files_skipped += 1
        except Exception as e:
            logger.exception("Failed to index %s: %s", path, e)
            stats.files_skipped += 1
        finally:
            files_done += 1
            if progress_cb:
                progress_cb(min(files_done, total), total, lines_total)
    stats.lines_indexed = lines_total
    stats.end_ts = time.time()
    logger.info("Indexing completed: %s", stats)
    return stats