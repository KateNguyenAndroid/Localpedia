from __future__ import annotations

import logging
import os
import unicodedata
from pathlib import Path

logger = logging.getLogger(__name__)


def open_in_default_app(path: Path) -> None:
    try:
        os.startfile(str(path))  # Windows
    except Exception as e:
        logger.error("Cannot open file: %s", e)


def normalize_text(s: str) -> str:
    # remove diacritics for accent-insensitive matching
    nfkd = unicodedata.normalize("NFD", s)
    stripped = "".join(ch for ch in nfkd if not unicodedata.combining(ch))
    return stripped


def human_dt(ts: float) -> str:
    import datetime
    return datetime.datetime.fromtimestamp(ts).strftime("%Y-%m-%d %H:%M:%S")