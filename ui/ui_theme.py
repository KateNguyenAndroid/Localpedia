from __future__ import annotations

from PySide6.QtWidgets import QApplication, QMainWindow
from core.config import ASSETS_DIR


def load_app_theme(window: QMainWindow, theme: str = "light", custom_qss: str = ""):
    app = QApplication.instance()
    qss = ""
    try:
        if theme == "dark":
            qss = (ASSETS_DIR / "themes" / "dark.qss").read_text(encoding="utf-8")
        elif theme == "custom" and custom_qss:
            qss = open(custom_qss, "r", encoding="utf-8").read()
        else:
            qss = (ASSETS_DIR / "app.qss").read_text(encoding="utf-8")
    except Exception:
        qss = (ASSETS_DIR / "app.qss").read_text(encoding="utf-8")
    window.setStyleSheet(qss)