from __future__ import annotations

from typing import Callable

from PySide6.QtCore import Qt, Signal
from PySide6.QtWidgets import (
    QListWidget,
    QListWidgetItem,
    QVBoxLayout,
    QWidget,
    QLabel,
)

from core.highlight import build_highlighted_html
from core.search import parse_query_to_fts
from core.utils import human_dt


class ResultItemWidget(QWidget):
    def __init__(self, line_html: str, file_name: str, path: str, line_no: int, mtime: float):
        super().__init__()
        self.line_label = QLabel()
        self.line_label.setTextFormat(Qt.TextFormat.RichText)
        self.line_label.setTextInteractionFlags(Qt.TextInteractionFlag.TextBrowserInteraction)
        self.line_label.setOpenExternalLinks(False)
        self.line_label.setWordWrap(True)
        self.line_label.setText(line_html)

        self.meta_label = QLabel(f"Line {line_no} • {file_name} • {path} • {human_dt(mtime)}")
        self.meta_label.setStyleSheet("color:#666; font-size:11px;")

        layout = QVBoxLayout()
        layout.addWidget(self.line_label)
        layout.addWidget(self.meta_label)
        self.setLayout(layout)


class ResultsView(QListWidget):
    result_selected = Signal(dict)

    def __init__(self):
        super().__init__()
        self._rows = []
        self.itemClicked.connect(self._on_clicked)

    def show_results(self, rows, user_query: str, accent_insensitive: bool, use_snippet: bool, fetch_line_by_rowid: Callable):
        self.clear()
        self._rows = rows
        _, terms = parse_query_to_fts(user_query)
        for r in rows:
            rowid = r["rowid"]
            file_name = r["name"]
            path = r["path"]
            line_no = r["line_no"]
            mtime = r["mtime"]
            snippet = r["snippet"]

            line_raw, norm_line = fetch_line_by_rowid(rowid)
            line_html = build_highlighted_html(
                line_raw,
                terms=terms,
                accent_insensitive=accent_insensitive,
                normalized_line=norm_line,
                snippet_html=snippet if use_snippet else None,
            )

            w = ResultItemWidget(line_html=line_html, file_name=file_name, path=path, line_no=line_no, mtime=mtime)
            item = QListWidgetItem(self)
            item.setSizeHint(w.sizeHint())
            self.addItem(item)
            self.setItemWidget(item, w)

    def _on_clicked(self, item: QListWidgetItem):
        idx = self.row(item)
        if 0 <= idx < len(self._rows):
            r = self._rows[idx]
            self.result_selected.emit(dict(r))