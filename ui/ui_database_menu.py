from __future__ import annotations

from PySide6.QtGui import QAction
from PySide6.QtWidgets import QMenu

from core.config import DatabaseMode
from .view_data_dialog import ViewDataDialog


class DatabaseMenu(QMenu):
    def __init__(self, parent, app_context):
        super().__init__("Database", parent)
        self.app_context = app_context

        self.action_save = QAction("Save", self)
        self.action_not_save = QAction("Not save", self)
        self.action_view = QAction("View data", self)
        self.action_clean = QAction("Clean", self)

        self.addAction(self.action_save)
        self.addAction(self.action_not_save)
        self.addSeparator()
        self.addAction(self.action_view)
        self.addSeparator()
        self.addAction(self.action_clean)

        self.action_save.triggered.connect(self.on_save)
        self.action_not_save.triggered.connect(self.on_not_save)
        self.action_view.triggered.connect(self.on_view_data)
        self.action_clean.triggered.connect(self.on_clean)

    def on_save(self):
        if self.app_context["db"].mode == DatabaseMode.SAVE:
            self.parent().statusBar().showMessage("Already in Save mode.", 3000)
            return
        mem_db = self.app_context["db"]
        mem_db.copy_to_file_db(self.app_context["db_path"])
        self.app_context["reopen_db"](DatabaseMode.SAVE)
        self.parent().statusBar().showMessage("Switched to Save mode.", 3000)

    def on_not_save(self):
        if self.app_context["db"].mode == DatabaseMode.NOT_SAVE:
            self.parent().statusBar().showMessage("Already in Not save mode.", 3000)
            return
        self.app_context["reopen_db"](DatabaseMode.NOT_SAVE)
        self.parent().statusBar().showMessage("Switched to Not save mode.", 3000)

    def on_view_data(self):
        dlg = ViewDataDialog(self.app_context["db"], self.parent())
        dlg.exec()

    def on_clean(self):
        from PySide6.QtWidgets import QMessageBox
        reply = QMessageBox.question(self, "Clean", "Are you sure to delete database and clear index?")
        if reply != QMessageBox.StandardButton.Yes:
            return
        if self.app_context["db"].mode == DatabaseMode.SAVE:
            self.app_context["db"].close()
            try:
                self.app_context["db_path"].unlink(missing_ok=True)
            except Exception:
                pass
            self.app_context["reopen_db"](DatabaseMode.SAVE)
        else:
            self.app_context["db"].clear_all()
        self.parent().statusBar().showMessage("Database cleaned. You can re-index now.", 5000)