from __future__ import annotations

from pathlib import Path
from typing import Optional

from PySide6.QtWidgets import (
    QHBoxLayout,
    QLabel,
    QPushButton,
    QTextBrowser,
    QVBoxLayout,
    QWidget,
    QApplication,
)

from core.db import Database
from core.utils import open_in_default_app, human_dt


class DetailPanel(QWidget):
    def __init__(self, db: Database, parent=None):
        super().__init__(parent)
        self.db = db
        self._rowid: Optional[int] = None

        self.title = QLabel("Chi tiết")
        self.title.setStyleSheet("font-weight: bold;")
        self.info = QLabel("")
        self.text = QTextBrowser()
        self.text.setOpenExternalLinks(False)
        self.text.setReadOnly(True)

        self.btn_open = QPushButton("Mở file")
        self.btn_copy_line = QPushButton("Copy dòng")
        self.btn_copy_path = QPushButton("Copy đường dẫn")

        self.btn_open.clicked.connect(self._on_open)
        self.btn_copy_line.clicked.connect(self._on_copy_line)
        self.btn_copy_path.clicked.connect(self._on_copy_path)

        top = QHBoxLayout()
        top.addWidget(self.title)
        top.addStretch(1)

        actions = QHBoxLayout()
        actions.addWidget(self.btn_open)
        actions.addWidget(self.btn_copy_line)
        actions.addWidget(self.btn_copy_path)
        actions.addStretch(1)

        layout = QVBoxLayout()
        layout.addLayout(top)
        layout.addWidget(self.info)
        layout.addWidget(self.text)
        layout.addLayout(actions)
        self.setLayout(layout)

        self._current_line_text = ""
        self._current_path = ""

    def show_context(self, rowid: int, terms_html: str, path: str, file_name: str, mtime: float, context_fetcher):
        self._rowid = rowid
        self._current_path = path
        self.title.setText(file_name)
        self.info.setText(f"{path}\nSửa đổi: {human_dt(mtime)}")
        before, line, after = context_fetcher(rowid, 3, 3)
        body = []
        for l in before:
            body.append(f'<div style="color:#888;">{l}</div>')
        body.append(f'<div>{line}</div>')
        for l in after:
            body.append(f'<div style="color:#888;">{l}</div>')
        html = "<br/>".join(body)
        self.text.setHtml(html)
        self._current_line_text = line

    def _on_open(self):
        if self._current_path:
            open_in_default_app(Path(self._current_path))

    def _on_copy_line(self):
        if self._current_line_text:
            QApplication.clipboard().setText(self._current_line_text)

    def _on_copy_path(self):
        if self._current_path:
            QApplication.clipboard().setText(self._current_path)