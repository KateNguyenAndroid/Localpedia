from __future__ import annotations

import time
from typing import Optional

from PySide6.QtCore import Qt, Signal
from PySide6.QtWidgets import QComboBox, QHBoxLayout, QLineEdit, QPushButton, QWidget, QLabel

from core.db import Database


class SearchBar(QWidget):
    search_requested = Signal(str)

    def __init__(self, db: Database):
        super().__init__()
        self._db = db
        s = self._db.get_settings()

        self.input = QLineEdit()
        self.input.setPlaceholderText('Nhập từ khóa hoặc "cụm từ". Dùng OR; mặc định AND.')

        self.ext_combo = QComboBox()
        self.ext_combo.addItem("All")
        # populate from settings file_extensions
        for e in [x.strip() for x in s.get("file_extensions", ".txt,.md").split(",") if x.strip()]:
            self.ext_combo.addItem(e)
        self.ext_combo.setCurrentText(s.get("filter_ext", "All"))

        self.folder_combo = QComboBox()
        self.folder_combo.addItem("All")
        for p in [x.strip() for x in s.get("indexed_folders", "").split(";") if x.strip()]:
            self.folder_combo.addItem(p)
        self.folder_combo.setCurrentText(s.get("filter_folder", "All"))

        self.modified_combo = QComboBox()
        self.modified_combo.addItems(["Any", "1 day", "7 days", "30 days", "365 days"])
        self.modified_combo.setCurrentText(s.get("filter_modified", "Any"))

        self.btn = QPushButton("Tìm")
        self.btn_save_preset = QPushButton("Save preset")

        layout = QHBoxLayout()
        layout.addWidget(self.input, stretch=1)
        layout.addWidget(QLabel("Ext"))
        layout.addWidget(self.ext_combo)
        layout.addWidget(QLabel("Folder"))
        layout.addWidget(self.folder_combo)
        layout.addWidget(QLabel("Modified"))
        layout.addWidget(self.modified_combo)
        layout.addWidget(self.btn)
        layout.addWidget(self.btn_save_preset)
        layout.setContentsMargins(0, 0, 0, 0)
        self.setLayout(layout)

        self.btn.clicked.connect(self._emit_search)
        self.input.returnPressed.connect(self._emit_search)
        self.btn_save_preset.clicked.connect(self._save_preset)

    def set_db(self, db: Database):
        self._db = db

    def _emit_search(self):
        self.search_requested.emit(self.input.text())

    def _save_preset(self):
        self._db.set_setting("filter_ext", self.ext_combo.currentText())
        self._db.set_setting("filter_folder", self.folder_combo.currentText())
        self._db.set_setting("filter_modified", self.modified_combo.currentText())

    def get_ext_filter(self) -> str:
        return self.ext_combo.currentText()

    def get_folder_filter(self) -> str:
        return self.folder_combo.currentText()

    def get_modified_filter_seconds(self) -> int:
        txt = self.modified_combo.currentText()
        if txt == "Any":
            return 0
        if txt.endswith("day"):
            return 24 * 3600
        if txt.endswith("days"):
            n = int(txt.split()[0])
            return n * 24 * 3600
        return 0