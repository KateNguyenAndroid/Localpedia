from __future__ import annotations

from dataclasses import dataclass
from typing import Optional


@dataclass
class SearchResult:
    rowid: int
    file_id: int
    line_no: int
    path: str
    name: str
    ext: str
    mtime: float
    snippet_html: str  # provided by SQLite snippet() or our highlighter
    raw_line: Optional[str] = None