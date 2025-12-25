from __future__ import annotations

from PySide6.QtWidgets import (
    QDialog,
    QVBoxLayout,
    QLabel,
    QTableWidget,
    QTableWidgetItem,
    QHBoxLayout,
    QPushButton,
    QFileDialog,
    QMessageBox,
)

from core.db import Database


class ViewDataDialog(QDialog):
    def __init__(self, db: Database, parent=None):
        super().__init__(parent)
        self.db = db
        self.setWindowTitle("View data")
        self.resize(700, 500)

        stats = self.db.stats()
        lbl = QLabel(f"Files: {stats['files']} | Lines: {stats['lines']} | DB size: {stats['db_size']} bytes")

        # history table
        table = QTableWidget()
        hist = self.db.get_search_history(200)
        table.setColumnCount(3)
        table.setHorizontalHeaderLabels(["ID", "Query", "Timestamp"])
        table.setRowCount(len(hist))
        for i, r in enumerate(hist):
            table.setItem(i, 0, QTableWidgetItem(str(r["id"])))
            table.setItem(i, 1, QTableWidgetItem(r["query"]))
            table.setItem(i, 2, QTableWidgetItem(r["ts"]))
        table.resizeColumnsToContents()

        # buttons: export history, export settings, import settings
        btns = QHBoxLayout()
        btn_export_hist = QPushButton("Export history JSON")
        btn_export_settings = QPushButton("Export settings JSON")
        btn_import_settings = QPushButton("Import settings JSON")
        btns.addWidget(btn_export_hist)
        btns.addWidget(btn_export_settings)
        btns.addWidget(btn_import_settings)
        btns.addStretch(1)

        btn_export_hist.clicked.connect(self._export_hist)
        btn_export_settings.clicked.connect(self._export_settings)
        btn_import_settings.clicked.connect(self._import_settings)

        layout = QVBoxLayout()
        layout.addWidget(lbl)
        layout.addWidget(table)
        layout.addLayout(btns)
        self.setLayout(layout)

    def _export_hist(self):
        path, _ = QFileDialog.getSaveFileName(self, "Save history JSON", "history.json", "JSON (*.json)")
        if not path:
            return
        data = self.db.export_history_json()
        with open(path, "w", encoding="utf-8") as f:
            f.write(data)
        QMessageBox.information(self, "Export", "History exported.")

    def _export_settings(self):
        path, _ = QFileDialog.getSaveFileName(self, "Save settings JSON", "settings.json", "JSON (*.json)")
        if not path:
            return
        data = self.db.export_settings_json()
        with open(path, "w", encoding="utf-8") as f:
            f.write(data)
        QMessageBox.information(self, "Export", "Settings exported.")

    def _import_settings(self):
        path, _ = QFileDialog.getOpenFileName(self, "Open settings JSON", "", "JSON (*.json)")
        if not path:
            return
        with open(path, "r", encoding="utf-8") as f:
            data = f.read()
        self.db.import_settings_json(data)
        QMessageBox.information(self, "Import", "Settings imported. Please reopen Settings or restart to apply tokenizer/theme changes.")