from __future__ import annotations

import logging
from pathlib import Path
from typing import Callable, List, Set

from watchdog.events import FileSystemEventHandler
from watchdog.observers import Observer

from .indexer import index_single_file
from .utils import normalize_text

logger = logging.getLogger(__name__)


class IndexEventHandler(FileSystemEventHandler):
    def __init__(self, db, settings_getter: Callable[[], dict], include_exts: Set[str], exclude_patterns: List[str], accent_insensitive: bool, progress_cb=None):
        super().__init__()
        self.db = db
        self.settings_getter = settings_getter
        self.include_exts = include_exts
        self.exclude_patterns = exclude_patterns
        self.accent_insensitive = accent_insensitive
        self.progress_cb = progress_cb

    def _excluded(self, fn: str) -> bool:
        for patt in self.exclude_patterns:
            patt = patt.strip()
            if not patt:
                continue
            if patt.startswith("*") and fn.endswith(patt[1:]):
                return True
            if patt.endswith("*") and fn.startswith(patt[:-1]):
                return True
            if patt in fn:
                return True
        return False

    def _handle_path(self, path: Path):
        try:
            if not path.exists() or not path.is_file():
                return
            ext = path.suffix.lower()
            if self.include_exts and ext not in self.include_exts:
                return
            if self._excluded(path.name):
                return
            n = index_single_file(self.db, path, settings=self.settings_getter(), accent_insensitive=self.accent_insensitive)
            if n > 0 and self.progress_cb:
                self.progress_cb(0, 0, 0)
        except Exception:
            logger.exception("Watcher failed to index %s", path)

    def on_created(self, event):
        if not event.is_directory:
            self._handle_path(Path(event.src_path))

    def on_modified(self, event):
        if not event.is_directory:
            self._handle_path(Path(event.src_path))

    def on_moved(self, event):
        if not event.is_directory:
            self._handle_path(Path(event.dest_path))


class Watcher:
    def __init__(self):
        self.observer = Observer()
        self.handlers: List[IndexEventHandler] = []

    def start(self, folders: List[Path], handler: IndexEventHandler):
        for folder in folders:
            if folder.exists():
                self.observer.schedule(handler, str(folder), recursive=True)
        self.handlers.append(handler)
        self.observer.start()
        logger.info("Watcher started on %d folders", len(folders))

    def stop(self):
        try:
            self.observer.stop()
            self.observer.join(timeout=5)
        except Exception:
            pass
        logger.info("Watcher stopped")