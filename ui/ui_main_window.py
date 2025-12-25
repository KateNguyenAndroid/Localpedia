from __future__ import annotations

import logging
from pathlib import Path
from typing import Optional
import time

from PySide6.QtCore import Qt, QThread, Signal
from PySide6.QtGui import QAction, QCloseEvent
from PySide6.QtWidgets import (
    QLabel,
    QMainWindow,
    QMessageBox,
    QProgressBar,
    QSplitter,
    QStatusBar,
    QVBoxLayout,
    QWidget,
)

from core.config import DEFAULT_DB_PATH, DatabaseMode
from core.db import Database
from core.indexer import IndexStats, index_folders
from core.search import parse_query_to_fts
from core.utils import human_dt
from core.watcher import Watcher, IndexEventHandler
from .database_menu import DatabaseMenu
from .detail_panel import DetailPanel
from .results_view import ResultsView
from .search_bar import SearchBar
from .settings_dialog import SettingsDialog
from .theme import load_app_theme

logger = logging.getLogger(__name__)


class IndexWorker(QThread):
    progress = Signal(int, int, int)  # files_done, total_files, lines_indexed
    finished = Signal(object)  # IndexStats

    def __init__(self, db: Database):
        super().__init__()
        self.db = db

    def run(self):
        settings = self.db.get_settings()
        folders = [Path(p) for p in settings.get("indexed_folders", "").split(";") if p.strip()]
        include_exts = set([e.strip().lower() for e in settings.get("file_extensions", "").split(",") if e.strip()])
        exclude_patterns = [p.strip() for p in settings.get("exclude_patterns", "").split(";") if p.strip()]
        accent_insensitive = settings.get("accent_insensitive", "0") == "1"

        def cb(fd, tot, ln):
            self.progress.emit(fd, tot, ln)

        stats = index_folders(
            db=self.db,
            folders=folders,
            include_exts=include_exts,
            exclude_patterns=exclude_patterns,
            accent_insensitive=accent_insensitive,
            progress_cb=cb,
        )
        self.finished.emit(stats)


class MainWindow(QMainWindow):
    def __init__(self, db: Database, db_path: Path):
        super().__init__()
        self.db = db
        self.db_path = db_path
        self.setWindowTitle("Localpedia")
        self.resize(1200, 760)

        # UI components
        self.search_bar = SearchBar(self.db)
        self.results_view = ResultsView()
        self.detail_panel = DetailPanel(db=self.db)

        splitter = QSplitter(Qt.Orientation.Horizontal)
        left = QWidget()
        lv = QVBoxLayout(left)
        lv.addWidget(self.search_bar)
        lv.addWidget(self.results_view)
        splitter.addWidget(left)
        splitter.addWidget(self.detail_panel)
        splitter.setStretchFactor(0, 2)
        splitter.setStretchFactor(1, 1)

        central = QWidget()
        layout = QVBoxLayout(central)
        layout.addWidget(splitter)
        self.setCentralWidget(central)

        # status bar
        self.status = QStatusBar()
        self.setStatusBar(self.status)
        self.progress = QProgressBar()
        self.progress.setMaximum(100)
        self.status.addPermanentWidget(QLabel("Tiến trình index:"))
        self.status.addPermanentWidget(self.progress)

        # menu
        menubar = self.menuBar()
        self.db_menu = DatabaseMenu(self, app_context={
            "db": self.db,
            "db_path": self.db_path,
            "reopen_db": self._reopen_db,
        })
        menubar.addMenu(self.db_menu)

        self.settings_action = QAction("Settings", self)
        menubar.addAction(self.settings_action)
        self.settings_action.triggered.connect(self.open_settings)

        # signals
        self.search_bar.search_requested.connect(self.on_search)
        self.results_view.result_selected.connect(self.on_result_selected)

        # theme
        load_app_theme(self, theme=self.db.get_settings().get("theme", "light"), custom_qss=self.db.get_settings().get("custom_qss", ""))

        # state
        self._index_thread: Optional[IndexWorker] = None
        self._watcher: Optional[Watcher] = None

        # hint
        if not self.db.get_settings().get("indexed_folders", ""):
            self.status.showMessage("Chưa chọn thư mục để index. Mở Settings để cấu hình.", 10000)

        # maybe start watcher
        self._update_watcher(start=True)

    def _reopen_db(self, mode: DatabaseMode):
        self.db.close()
        self.db = Database(db_path=self.db_path, mode=mode)
        self.detail_panel.db = self.db
        self.search_bar.set_db(self.db)
        self._update_watcher(start=True)

    def open_settings(self):
        dlg = SettingsDialog(self.db, self)
        if dlg.exec():
            self._apply_theme()
            self.start_indexing()
            self._update_watcher(start=True)

    def _apply_theme(self):
        s = self.db.get_settings()
        load_app_theme(self, theme=s.get("theme", "light"), custom_qss=s.get("custom_qss", ""))

    def start_indexing(self):
        if self._index_thread and self._index_thread.isRunning():
            QMessageBox.warning(self, "Indexing", "Indexing is already running.")
            return
        self._index_thread = IndexWorker(self.db)
        self._index_thread.progress.connect(self.on_index_progress)
        self._index_thread.finished.connect(self.on_index_finished)
        self.progress.setValue(0)
        self.status.showMessage("Đang index...")
        self._index_thread.start()

    def on_index_progress(self, files_done: int, total_files: int, lines_indexed: int):
        val = 0
        if total_files > 0:
            val = int(files_done * 100 / total_files)
        self.progress.setValue(val)
        self.status.showMessage(f"Index: {files_done}/{total_files} files, {lines_indexed} lines")

    def on_index_finished(self, stats: IndexStats):
        self.status.showMessage(f"Index xong: {stats.files_indexed} files, {stats.lines_indexed} lines in {stats.duration:.1f}s", 10000)
        self.progress.setValue(100)

    def _filter_params(self):
        # Compute search filters from search bar preset values
        ext = self.search_bar.get_ext_filter()
        folder = self.search_bar.get_folder_filter()
        modified = self.search_bar.get_modified_filter_seconds()
        file_ext_filter = None if (not ext or ext == "All") else [ext]
        folder_prefixes = None if (not folder or folder == "All") else [folder]
        modified_since = None if modified <= 0 else time.time() - modified
        return file_ext_filter, folder_prefixes, modified_since

    def on_search(self, query: str):
        if not query.strip():
            return
        s = self.db.get_settings()
        use_norm = s.get("accent_insensitive", "0") == "1"
        fts_table = "lines_fts_norm" if use_norm else "lines_fts"
        file_ext_filter, folder_prefixes, modified_since = self._filter_params()
        use_snippet = s.get("use_fts_snippet", "0") == "1"
        rows = self.db.search(
            fts_table=fts_table,
            query=query if '"' in query or ' ' in query or 'OR' in query else query,
            limit=500,
            file_ext_filter=file_ext_filter,
            folder_prefixes=folder_prefixes,
            modified_since=modified_since,
            use_snippet=use_snippet,
        )
        if self.db.mode == DatabaseMode.SAVE:
            self.db.add_search_history(query)
        self.results_view.show_results(rows, query, use_norm, use_snippet, self._fetch_line_by_rowid)

    def _fetch_line_by_rowid(self, rowid: int):
        c = self.db.conn.cursor()
        c.execute("SELECT content FROM lines_fts WHERE rowid=?", (rowid,))
        r = c.fetchone()
        line = r["content"] if r else ""
        s = self.db.get_settings()
        use_norm = s.get("accent_insensitive", "0") == "1"
        norm_line = None
        if use_norm:
            c.execute("SELECT content FROM lines_fts_norm WHERE rowid=?", (rowid,))
            rn = c.fetchone()
            norm_line = rn["content"] if rn else None
        return line, norm_line

    def on_result_selected(self, row: dict):
        rowid = row["rowid"]
        c = self.db.conn.cursor()
        c.execute("SELECT file_id, line_no FROM lines_meta WHERE rowid=?", (rowid,))
        meta = c.fetchone()
        if not meta:
            return
        file_id, line_no = int(meta["file_id"]), int(meta["line_no"])
        c.execute("SELECT path, name, mtime FROM files WHERE id=?", (file_id,))
        f = c.fetchone()
        if not f:
            return
        path, name, mtime = f["path"], f["name"], f["mtime"]

        def context_fetcher(rid: int, before: int, after: int):
            start = max(1, line_no - before)
            end = line_no + after
            c2 = self.db.conn.cursor()
            c2.execute(
                "SELECT rowid, line_no FROM lines_meta WHERE file_id=? AND line_no BETWEEN ? AND ? ORDER BY line_no",
                (file_id, start, end),
            )
            rows = c2.fetchall()
            before_lines = []
            after_lines = []
            mid_line = ""
            for rr in rows:
                c2.execute("SELECT content FROM lines_fts WHERE rowid=?", (rr["rowid"],))
                row2 = c2.fetchone()
                content = row2["content"] if row2 else ""
                if int(rr["line_no"]) < line_no:
                    before_lines.append(content)
                elif int(rr["line_no"]) > line_no:
                    after_lines.append(content)
                else:
                    mid_line = content
            return before_lines, mid_line, after_lines

        self.detail_panel.show_context(rowid=rowid, terms_html="", path=path, file_name=name, mtime=mtime, context_fetcher=context_fetcher)

    def _update_watcher(self, start: bool):
        s = self.db.get_settings()
        enable = s.get("enable_watcher", "0") == "1"
        if not enable:
            if self._watcher:
                self._watcher.stop()
                self._watcher = None
            return
        folders = [Path(p) for p in s.get("indexed_folders", "").split(";") if p.strip()]
        include_exts = set([e.strip().lower() for e in s.get("file_extensions", "").split(",") if e.strip()])
        exclude_patterns = [p.strip() for p in s.get("exclude_patterns", "").split(";") if p.strip()]
        accent_insensitive = s.get("accent_insensitive", "0") == "1"
        if start:
            if self._watcher:
                self._watcher.stop()
            handler = IndexEventHandler(self.db, self.db.get_settings, include_exts, exclude_patterns, accent_insensitive, progress_cb=lambda a,b,c: None)
            w = Watcher()
            w.start(folders, handler)
            self._watcher = w

    def closeEvent(self, event: QCloseEvent) -> None:
        try:
            if self._watcher:
                self._watcher.stop()
            self.db.close()
        except Exception:
            pass
        super().closeEvent(event)