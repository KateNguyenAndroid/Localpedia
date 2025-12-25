from __future__ import annotations

import json
import logging
import os
import sqlite3
import threading
from pathlib import Path
from typing import Dict, Generator, Iterable, List, Optional, Tuple

from .config import DEFAULT_DB_PATH, DatabaseMode, DEFAULT_SETTINGS

logger = logging.getLogger(__name__)


class Database:
    def __init__(self, db_path: Optional[Path] = None, mode: DatabaseMode = DatabaseMode.SAVE):
        self._lock = threading.RLock()
        self.mode = mode
        self.db_path = db_path if (mode == DatabaseMode.SAVE and db_path) else None
        self._conn = self._connect()

        with self._lock:
            self._init_schema()

    def _connect(self) -> sqlite3.Connection:
        if self.mode == DatabaseMode.SAVE:
            path = self.db_path or DEFAULT_DB_PATH
            os.makedirs(path.parent, exist_ok=True)
            conn = sqlite3.connect(str(path))
        else:
            conn = sqlite3.connect(":memory:")

        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA journal_mode=WAL;")
        conn.execute("PRAGMA synchronous=NORMAL;")
        conn.execute("PRAGMA temp_store=MEMORY;")
        conn.execute("PRAGMA foreign_keys=ON;")
        return conn

    @property
    def conn(self) -> sqlite3.Connection:
        return self._conn

    def close(self) -> None:
        with self._lock:
            self._conn.close()

    def _init_schema(self) -> None:
        c = self._conn.cursor()
        # settings first to get tokenizer choice
        c.execute(
            """
            CREATE TABLE IF NOT EXISTS settings (
                key TEXT PRIMARY KEY,
                value TEXT
            )
            """
        )
        # seed default settings (before other tables that use tokenizer)
        self._seed_default_settings()

        # files table
        c.execute(
            """
            CREATE TABLE IF NOT EXISTS files (
                id INTEGER PRIMARY KEY,
                path TEXT UNIQUE NOT NULL,
                name TEXT NOT NULL,
                ext TEXT,
                size INTEGER,
                mtime REAL,
                sha256 TEXT,
                included INTEGER DEFAULT 1,
                saved_flag INTEGER DEFAULT 1
            )
            """
        )
        # lines metadata
        c.execute(
            """
            CREATE TABLE IF NOT EXISTS lines_meta (
                rowid INTEGER PRIMARY KEY,
                file_id INTEGER NOT NULL REFERENCES files(id) ON DELETE CASCADE,
                line_no INTEGER NOT NULL
            )
            """
        )
        # determine fts tokenizer from settings
        tok = self.get_settings().get("fts_tokenizer", "unicode61")
        tok_clause = f", tokenize='{tok}'" if tok else ""
        # FTS tables
        c.execute(
            f"""
            CREATE VIRTUAL TABLE IF NOT EXISTS lines_fts USING fts5(
                content,
                content_rowid='rowid'{tok_clause}
            )
            """
        )
        c.execute(
            f"""
            CREATE VIRTUAL TABLE IF NOT EXISTS lines_fts_norm USING fts5(
                content,
                content_rowid='rowid'{tok_clause}
            )
            """
        )
        # search history
        c.execute(
            """
            CREATE TABLE IF NOT EXISTS search_history (
                id INTEGER PRIMARY KEY,
                query TEXT NOT NULL,
                ts DATETIME DEFAULT CURRENT_TIMESTAMP
            )
            """
        )
        self._conn.commit()

    def _seed_default_settings(self) -> None:
        c = self._conn.cursor()
        for k, v in DEFAULT_SETTINGS.items():
            c.execute("INSERT OR IGNORE INTO settings (key, value) VALUES (?, ?)", (k, v))
        self._conn.commit()

    def clear_all(self) -> None:
        with self._lock:
            logger.info("Cleaning database content")
            c = self._conn.cursor()
            c.execute("DELETE FROM lines_fts")
            c.execute("DELETE FROM lines_fts_norm")
            c.execute("DELETE FROM lines_meta")
            c.execute("DELETE FROM files")
            c.execute("DELETE FROM search_history")
            self._conn.commit()

    def insert_file(self, path: str, name: str, ext: str, size: int, mtime: float, sha256: str) -> int:
        with self._lock:
            c = self._conn.cursor()
            c.execute(
                """
                INSERT INTO files (path, name, ext, size, mtime, sha256, included, saved_flag)
                VALUES (?, ?, ?, ?, ?, ?, 1, ?)
                ON CONFLICT(path) DO UPDATE SET
                    size=excluded.size, mtime=excluded.mtime, sha256=excluded.sha256, ext=excluded.ext, name=excluded.name
                """,
                (path, name, ext, size, mtime, sha256, 1 if self.mode == DatabaseMode.SAVE else 0),
            )
            c.execute("SELECT id FROM files WHERE path=?", (path,))
            row = c.fetchone()
            fid = int(row["id"])
            self._conn.commit()
            return fid

    def remove_file_content(self, file_id: int) -> None:
        with self._lock:
            c = self._conn.cursor()
            c.execute("SELECT rowid FROM lines_meta WHERE file_id=?", (file_id,))
            rowids = [r["rowid"] for r in c.fetchall()]
            if rowids:
                qmarks = ",".join("?" * len(rowids))
                c.execute(f"DELETE FROM lines_fts WHERE rowid IN ({qmarks})", rowids)
                c.execute(f"DELETE FROM lines_fts_norm WHERE rowid IN ({qmarks})", rowids)
                c.execute(f"DELETE FROM lines_meta WHERE rowid IN ({qmarks})", rowids)
            self._conn.commit()

    def insert_lines(self, file_id: int, lines: List[str], norm_lines: Optional[List[str]] = None) -> None:
        with self._lock:
            c = self._conn.cursor()
            meta_rows = [(file_id, i + 1) for i in range(len(lines))]
            c.executemany("INSERT INTO lines_meta (file_id, line_no) VALUES (?, ?)", meta_rows)
            start_rowid = c.lastrowid - len(lines) + 1 if lines else None
            if lines:
                c.executemany("INSERT INTO lines_fts (rowid, content) VALUES (?, ?)", list(zip(range(start_rowid, start_rowid + len(lines)), lines)))
                if norm_lines:
                    c.executemany("INSERT INTO lines_fts_norm (rowid, content) VALUES (?, ?)", list(zip(range(start_rowid, start_rowid + len(norm_lines)), norm_lines)))
                else:
                    c.executemany("INSERT INTO lines_fts_norm (rowid, content) VALUES (?, ?)", list(zip(range(start_rowid, start_rowid + len(lines)), lines)))
            self._conn.commit()

    def get_file_by_path(self, path: str):
        c = self._conn.cursor()
        c.execute("SELECT * FROM files WHERE path=?", (path,))
        return c.fetchone()

    def get_file_by_id(self, file_id: int):
        c = self._conn.cursor()
        c.execute("SELECT * FROM files WHERE id=?", (file_id,))
        return c.fetchone()

    def get_settings(self) -> Dict[str, str]:
        c = self._conn.cursor()
        c.execute("SELECT key, value FROM settings")
        return {r["key"]: r["value"] for r in c.fetchall()}

    def set_setting(self, key: str, value: str) -> None:
        with self._lock:
            c = self._conn.cursor()
            c.execute(
                "INSERT INTO settings (key, value) VALUES (?, ?) "
                "ON CONFLICT(key) DO UPDATE SET value=excluded.value",
                (key, value),
            )
            self._conn.commit()

    def add_search_history(self, query: str) -> None:
        if self.mode != DatabaseMode.SAVE:
            return
        with self._lock:
            c = self._conn.cursor()
            c.execute("INSERT INTO search_history (query) VALUES (?)", (query,))
            self._conn.commit()

    def get_search_history(self, limit: int = 100):
        c = self._conn.cursor()
        c.execute("SELECT * FROM search_history ORDER BY ts DESC LIMIT ?", (limit,))
        return c.fetchall()

    def export_history_json(self) -> str:
        rows = self.get_search_history(10000)
        return json.dumps([{"id": r["id"], "query": r["query"], "ts": r["ts"]} for r in rows], ensure_ascii=False, indent=2)

    def export_settings_json(self) -> str:
        s = self.get_settings()
        return json.dumps(s, ensure_ascii=False, indent=2)

    def import_settings_json(self, json_str: str) -> None:
        try:
            data = json.loads(json_str)
            if isinstance(data, dict):
                for k, v in data.items():
                    self.set_setting(k, str(v))
        except Exception:
            logger.exception("Failed to import settings JSON")

    def stats(self) -> Dict[str, int]:
        c = self._conn.cursor()
        c.execute("SELECT COUNT(*) AS cnt FROM files")
        files = c.fetchone()["cnt"]
        c.execute("SELECT COUNT(*) AS cnt FROM lines_meta")
        lines = c.fetchone()["cnt"]
        size = 0
        if self.mode == DatabaseMode.SAVE and self.db_path and self.db_path.exists():
            size = self.db_path.stat().st_size
        return {"files": files, "lines": lines, "db_size": size}

    def search(
        self,
        fts_table: str,
        query: str,
        limit: int = 500,
        file_ext_filter: Optional[List[str]] = None,
        folder_prefixes: Optional[List[str]] = None,
        modified_since: Optional[float] = None,
        use_snippet: bool = False,
    ):
        params: List[object] = []
        wheres: List[str] = []

        snippet_col = f"snippet({fts_table}, -1, '<mark>', '</mark>', ' … ', 10)" if use_snippet else f"{fts_table}.content"

        sql = f"""
        SELECT lm.rowid AS rowid, lm.line_no, f.id AS file_id, f.path, f.name, f.ext, f.mtime
        , {snippet_col} AS snippet
        FROM {fts_table}
        JOIN lines_meta lm ON {fts_table}.rowid = lm.rowid
        JOIN files f ON lm.file_id = f.id
        WHERE {fts_table} MATCH ?
        """
        params.append(query)

        if file_ext_filter and [e for e in file_ext_filter if e and e.lower() != "all"]:
            placeholders = ",".join("?" * len(file_ext_filter))
            wheres.append(f"f.ext IN ({placeholders})")
            params.extend(file_ext_filter)
        if folder_prefixes and [p for p in folder_prefixes if p and p.lower() != "all"]:
            or_like = []
            for p in folder_prefixes:
                if not p or p.lower() == "all":
                    continue
                or_like.append("f.path LIKE ?")
                params.append(p + "%")
            if or_like:
                wheres.append("(" + " OR ".join(or_like) + ")")
        if modified_since is not None and modified_since > 0:
            wheres.append("f.mtime >= ?")
            params.append(modified_since)

        if wheres:
            sql += " AND " + " AND ".join(wheres)
        sql += " ORDER BY rank LIMIT ?"
        params.append(limit)

        c = self._conn.cursor()
        logger.debug("Search SQL: %s | params: %s", sql, params)
        c.execute(sql, params)
        return c.fetchall()

    def copy_to_file_db(self, dst_path: Path) -> None:
        if self.mode != DatabaseMode.NOT_SAVE:
            return
        os.makedirs(dst_path.parent, exist_ok=True)
        logger.info("Copying in-memory DB to %s", dst_path)
        dst = sqlite3.connect(str(dst_path))
        with dst:
            self._conn.backup(dst)
        dst.close()

    def vacuum(self) -> None:
        with self._lock:
            self._conn.execute("VACUUM")
            self._conn.commit()