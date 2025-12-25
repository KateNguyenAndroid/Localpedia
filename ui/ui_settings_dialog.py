from __future__ import annotations

from PySide6.QtWidgets import (
    QCheckBox,
    QDialog,
    QFileDialog,
    QGridLayout,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QListWidget,
    QListWidgetItem,
    QPushButton,
    QVBoxLayout,
    QComboBox,
)

from core.db import Database


class SettingsDialog(QDialog):
    def __init__(self, db: Database, parent=None):
        super().__init__(parent)
        self.db = db
        self.setWindowTitle("Settings")
        self.resize(800, 560)

        s = self.db.get_settings()

        # Folders
        self.folder_list = QListWidget()
        for p in s.get("indexed_folders", "").split(";"):
            p = p.strip()
            if p:
                QListWidgetItem(p, self.folder_list)
        self.btn_add_folder = QPushButton("Thêm thư mục")
        self.btn_remove_folder = QPushButton("Xóa thư mục")
        self.btn_add_folder.clicked.connect(self.add_folder)
        self.btn_remove_folder.clicked.connect(self.remove_folder)

        # Extensions and exclude patterns
        self.ext_edit = QLineEdit(s.get("file_extensions", ".txt,.md"))
        self.exclude_edit = QLineEdit(s.get("exclude_patterns", ""))

        # Optional format toggles
        self.chk_docx = QCheckBox("Bật .docx")
        self.chk_docx.setChecked(s.get("enable_docx", "0") == "1")
        self.chk_pdf = QCheckBox("Bật .pdf")
        self.chk_pdf.setChecked(s.get("enable_pdf", "0") == "1")
        self.chk_xlsx = QCheckBox("Bật .xlsx")
        self.chk_xlsx.setChecked(s.get("enable_xlsx", "0") == "1")
        self.chk_csv = QCheckBox("Bật .csv")
        self.chk_csv.setChecked(s.get("enable_csv", "1") == "1")
        self.chk_pptx = QCheckBox("Bật .pptx")
        self.chk_pptx.setChecked(s.get("enable_pptx", "0") == "1")
        self.chk_doc_exp = QCheckBox("Bật .doc (experimental)")
        self.chk_doc_exp.setChecked(s.get("enable_doc_exp", "0") == "1")

        # OCR
        self.chk_ocr = QCheckBox("Bật OCR (ảnh: png/jpg/tiff...)")
        self.chk_ocr.setChecked(s.get("enable_ocr", "0") == "1")
        self.ocr_langs = QLineEdit(s.get("ocr_langs", "vie,eng"))

        # Accent + snippet + tokenizer
        self.chk_accent = QCheckBox("Tìm kiếm không dấu (thử nghiệm)")
        self.chk_accent.setChecked(s.get("accent_insensitive", "0") == "1")
        self.chk_snippet = QCheckBox("Dùng FTS snippet để highlight chính xác")
        self.chk_snippet.setChecked(s.get("use_fts_snippet", "0") == "1")
        self.tokenizer_combo = QComboBox()
        self.tokenizer_combo.addItems(["unicode61", "simple"])
        self.tokenizer_combo.setCurrentText(s.get("fts_tokenizer", "unicode61"))

        # Watcher
        self.chk_watcher = QCheckBox("Bật watcher (theo dõi thay đổi thời gian thực)")
        self.chk_watcher.setChecked(s.get("enable_watcher", "0") == "1")

        # Theme
        self.theme_combo = QComboBox()
        self.theme_combo.addItems(["light", "dark", "custom"])
        self.theme_combo.setCurrentText(s.get("theme", "light"))
        self.custom_qss = QLineEdit(s.get("custom_qss", ""))
        self.btn_browse_qss = QPushButton("Browse QSS")
        self.btn_browse_qss.clicked.connect(self._browse_qss)

        # Buttons
        self.btn_ok = QPushButton("OK")
        self.btn_cancel = QPushButton("Hủy")
        self.btn_ok.clicked.connect(self.accept)
        self.btn_cancel.clicked.connect(self.reject)

        # Layout
        grid = QGridLayout()
        row = 0
        grid.addWidget(QLabel("Thư mục index:"), row, 0); row += 1
        grid.addWidget(self.folder_list, row, 0, 1, 4); row += 1
        grid.addWidget(self.btn_add_folder, row, 2)
        grid.addWidget(self.btn_remove_folder, row, 3); row += 1

        grid.addWidget(QLabel("Loại file (vd: .txt,.md,.docx):"), row, 0)
        grid.addWidget(self.ext_edit, row, 1, 1, 3); row += 1

        grid.addWidget(QLabel("Exclude patterns (vd: *.log;temp*):"), row, 0)
        grid.addWidget(self.exclude_edit, row, 1, 1, 3); row += 1

        grid.addWidget(self.chk_docx, row, 0)
        grid.addWidget(self.chk_pdf, row, 1)
        grid.addWidget(self.chk_xlsx, row, 2)
        grid.addWidget(self.chk_csv, row, 3); row += 1
        grid.addWidget(self.chk_pptx, row, 0)
        grid.addWidget(self.chk_doc_exp, row, 1); row += 1

        grid.addWidget(self.chk_ocr, row, 0)
        grid.addWidget(QLabel("OCR langs:"), row, 1)
        grid.addWidget(self.ocr_langs, row, 2, 1, 2); row += 1

        grid.addWidget(self.chk_accent, row, 0)
        grid.addWidget(self.chk_snippet, row, 1)
        grid.addWidget(QLabel("Tokenizer:"), row, 2)
        grid.addWidget(self.tokenizer_combo, row, 3); row += 1

        grid.addWidget(self.chk_watcher, row, 0); row += 1

        grid.addWidget(QLabel("Theme:"), row, 0)
        grid.addWidget(self.theme_combo, row, 1)
        grid.addWidget(QLabel("Custom QSS:"), row, 2)
        grid.addWidget(self.custom_qss, row, 3); row += 1
        grid.addWidget(self.btn_browse_qss, row, 3); row += 1

        btns = QHBoxLayout()
        btns.addStretch(1)
        btns.addWidget(self.btn_ok)
        btns.addWidget(self.btn_cancel)

        layout = QVBoxLayout()
        layout.addLayout(grid)
        layout.addLayout(btns)
        self.setLayout(layout)

    def _browse_qss(self):
        path, _ = QFileDialog.getOpenFileName(self, "Chọn QSS", "", "QSS Files (*.qss);;All Files (*)")
        if path:
            self.custom_qss.setText(path)
            self.theme_combo.setCurrentText("custom")

    def add_folder(self):
        d = QFileDialog.getExistingDirectory(self, "Chọn thư mục")
        if d:
            QListWidgetItem(d, self.folder_list)

    def remove_folder(self):
        for item in self.folder_list.selectedItems():
            self.folder_list.takeItem(self.folder_list.row(item))

    def accept(self):
        folders = [self.folder_list.item(i).text() for i in range(self.folder_list.count())]
        self.db.set_setting("indexed_folders", ";".join(folders))
        self.db.set_setting("file_extensions", self.ext_edit.text().strip())
        self.db.set_setting("exclude_patterns", self.exclude_edit.text().strip())
        self.db.set_setting("enable_docx", "1" if self.chk_docx.isChecked() else "0")
        self.db.set_setting("enable_pdf", "1" if self.chk_pdf.isChecked() else "0")
        self.db.set_setting("enable_xlsx", "1" if self.chk_xlsx.isChecked() else "0")
        self.db.set_setting("enable_csv", "1" if self.chk_csv.isChecked() else "0")
        self.db.set_setting("enable_pptx", "1" if self.chk_pptx.isChecked() else "0")
        self.db.set_setting("enable_doc_exp", "1" if self.chk_doc_exp.isChecked() else "0")
        self.db.set_setting("enable_ocr", "1" if self.chk_ocr.isChecked() else "0")
        self.db.set_setting("ocr_langs", self.ocr_langs.text().strip() or "eng")
        self.db.set_setting("accent_insensitive", "1" if self.chk_accent.isChecked() else "0")
        self.db.set_setting("use_fts_snippet", "1" if self.chk_snippet.isChecked() else "0")
        self.db.set_setting("fts_tokenizer", self.tokenizer_combo.currentText())
        self.db.set_setting("enable_watcher", "1" if self.chk_watcher.isChecked() else "0")
        self.db.set_setting("theme", self.theme_combo.currentText())
        self.db.set_setting("custom_qss", self.custom_qss.text().strip())
        super().accept()