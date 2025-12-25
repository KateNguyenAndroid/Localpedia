from __future__ import annotations

import logging
from logging.handlers import RotatingFileHandler
import sys

from PySide6.QtWidgets import QApplication

from core.config import APP_NAME, DEFAULT_DB_PATH, DatabaseMode, ensure_dirs, LOG_FILE
from core.db import Database
from ui.main_window import MainWindow


def setup_logging():
    ensure_dirs()
    logger = logging.getLogger()
    logger.setLevel(logging.INFO)
    ch = logging.StreamHandler(sys.stdout)
    ch.setLevel(logging.INFO)
    fmt = logging.Formatter("%(asctime)s [%(levelname)s] %(name)s: %(message)s")
    ch.setFormatter(fmt)
    logger.addHandler(ch)

    fh = RotatingFileHandler(LOG_FILE, maxBytes=1_000_000, backupCount=3, encoding="utf-8")
    fh.setLevel(logging.INFO)
    fh.setFormatter(fmt)
    logger.addHandler(fh)


def main():
    setup_logging()
    ensure_dirs()
    app = QApplication(sys.argv)
    app.setApplicationName(APP_NAME)

    db = Database(db_path=DEFAULT_DB_PATH, mode=DatabaseMode.SAVE)
    win = MainWindow(db=db, db_path=DEFAULT_DB_PATH)
    win.show()
    sys.exit(app.exec())


if __name__ == "__main__":
    main()