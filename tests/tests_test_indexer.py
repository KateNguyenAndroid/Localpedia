from __future__ import annotations

from pathlib import Path

from core.db import Database
from core.indexer import index_folders
from core.config import DatabaseMode


def test_index_simple(tmp_path: Path):
    f = tmp_path / "a.txt"
    f.write_text("one\ntwo\nthree", encoding="utf-8")
    db = Database(mode=DatabaseMode.NOT_SAVE)
    # prepare settings
    db.set_setting("accent_insensitive", "1")

    stats = index_folders(
        db=db,
        folders=[tmp_path],
        include_exts={".txt"},
        exclude_patterns=[],
        accent_insensitive=True,
        progress_cb=None,
    )
    assert stats.files_indexed == 1
    assert stats.lines_indexed == 3

    rows = db.search("lines_fts", "two", limit=10, use_snippet=False)
    assert len(rows) == 1

    rows2 = db.search("lines_fts_norm", "two", limit=10, use_snippet=False)
    assert len(rows2) == 1