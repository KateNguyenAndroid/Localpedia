from __future__ import annotations

from core.db import Database
from core.config import DatabaseMode


def test_db_schema():
    db = Database(mode=DatabaseMode.NOT_SAVE)
    c = db.conn.cursor()
    # tables exist
    for t in ("files", "lines_meta", "lines_fts", "lines_fts_norm", "settings", "search_history"):
        c.execute(f"SELECT name FROM sqlite_master WHERE type='table' AND name='{t}'")
        assert c.fetchone() is not None

    # insert file and lines
    fid = db.insert_file(path="X:/a.txt", name="a.txt", ext=".txt", size=1, mtime=1.0, sha256="h")
    db.insert_lines(fid, ["hello world", "python"], ["hello world", "python"])
    stats = db.stats()
    assert stats["files"] == 1
    assert stats["lines"] == 2

    # search
    rows = db.search("lines_fts", query="hello", limit=10, use_snippet=False)
    assert len(list(rows)) == 1

    db.close()