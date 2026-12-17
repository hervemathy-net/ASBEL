"""
Documents Archive View — ASB€L
Archiving of the documents of the fiscal year, with categories, filtering and drag and drop.
Copyright (C) 2026 Hervé Mathy - GNU GPLv3
"""

import contextlib
import datetime
import os
import shutil

from core.managers.bank_statements import BankStatementManager
from core.managers.container import AsbelContainerManager
from core.managers.i18n import I18nManager
from core.managers.session import SessionManager
from core.utils.filenames import DOCUMENTS_DIR, DOCUMENTS_META_FILE, JOURNAL_FILE
from core.utils.session_files import read_session_json, write_session_json
from core.utils.supporting_docs import get_doc_label
from ui.components.material_table import MaterialTable
from ui.components.responsive_grid import ResponsiveGrid
from ui.components.responsive_scroll import BaseResponsiveView
from ui.dialogs.detail_dialogs import show_supporting_document
from ui.dialogs.document_dialogs import (
    DEFAULT_CATEGORIES,
    FALLBACK_CATEGORY,
    assign_category,
    get_category_label,
    manage_categories,
)
from ui.dialogs.fiscal_year_wizard import require_fiscal_year
from ui.dialogs.messages import ask_confirmation, ask_file_path, show_message
from ui.dialogs.password_dialogs import ask_password
from ui.managers.factory import create_button
from ui.managers.table import TableManager
from ui.qt_compat import (
    QComboBox,
    QFrame,
    QHBoxLayout,
    QLabel,
    QMessageBox,
    QVBoxLayout,
)
from ui.utils.background import run_in_background


def _log_ignored(err):
    """Log an ignored incident without ever raising an exception."""
    with contextlib.suppress(Exception):
        SessionManager.get_logger().debug(f"Ignored incident in documents_archive_view.py: {err}")


def _get_linked_docs() -> set[str]:
    """
    Return the names of the supporting documents attached to a journal entry.

    Returns:
        The set of file names referenced by the ``supporting_doc`` key of the journal entries.
    """
    entries = read_session_json(JOURNAL_FILE, [])
    if not isinstance(entries, list):
        return set()
    return {entry["supporting_doc"] for entry in entries if isinstance(entry, dict) and entry.get("supporting_doc")}


class DocumentsArchiveView(BaseResponsiveView):
    """Archive of the documents of the fiscal year: filing by category, hashing and external backup."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self.files = []
        self.meta_data = {"categories": list(DEFAULT_CATEGORIES), "files": {}}
        self.shown_files = []
        self._build_contents()

    def _build_contents(self):
        self.title_label = QLabel()
        self.title_label.setObjectName("viewTitle")
        self.content_layout.addWidget(self.title_label)

        actions_frame = QFrame()
        actions_frame.setProperty("class", "card-frame")
        actions_layout = QVBoxLayout(actions_frame)

        self.subtitle_label = QLabel()
        actions_layout.addWidget(self.subtitle_label)

        self.attach_button = create_button(I18nManager.tr("attach_doc"), role="secondary", icon="add", on_click=self._attach_document_action)
        self.categories_button = create_button(I18nManager.tr("manage_categories"), role="secondary", icon="edit", on_click=self._manage_categories_action)
        self.save_button = create_button(I18nManager.tr("save_exercise"), role="secondary", icon="save", on_click=self._save_fiscal_year_action)
        self.backup_button = create_button(I18nManager.tr("cloud_backup"), role="secondary", icon="cloud", on_click=self._external_backup_action)
        self.replace_button = create_button(I18nManager.tr("da_replace"), role="secondary", icon="edit", on_click=self._replace_selected_action)
        self.delete_button = create_button(I18nManager.tr("delete"), role="secondary", icon="delete", on_click=self._delete_selected_action)

        buttons = [
            self.attach_button,
            self.replace_button,
            self.categories_button,
            self.save_button,
            self.backup_button,
            self.delete_button,
        ]
        actions_layout.addWidget(ResponsiveGrid(buttons, parent=actions_frame))
        self.content_layout.addWidget(actions_frame)
        self.actions_frame = actions_frame

        # Reminder about the monthly bank statements (hidden when everything is confirmed)
        self.statements_frame = QFrame()
        self.statements_frame.setProperty("class", "card-frame")
        statements_layout = QHBoxLayout(self.statements_frame)
        self.statements_label = QLabel()
        self.statements_label.setWordWrap(True)
        self.statements_button = create_button(
            I18nManager.tr("da_st_confirm"), role="secondary", icon="calendar", on_click=self._confirm_statements_action
        )
        statements_layout.addWidget(self.statements_label, 1)
        statements_layout.addWidget(self.statements_button)
        self.content_layout.addWidget(self.statements_frame)

        # Filter bar on the category
        filter_frame = QFrame()
        filter_layout = QHBoxLayout(filter_frame)
        filter_layout.setContentsMargins(4, 2, 4, 2)
        filter_layout.setSpacing(8)

        self.filter_label = QLabel()
        self.combo_filter = QComboBox()
        self.combo_filter.currentIndexChanged.connect(self._apply_category_filter)

        filter_layout.addWidget(self.filter_label)
        filter_layout.addWidget(self.combo_filter, 1)
        self.content_layout.addWidget(filter_frame)

        self.material_table = MaterialTable(self._get_headers())
        self.material_table.set_file_drop_callback(self._on_files_dropped)
        table_widget = self.material_table.get_widget(self.container)
        table_widget.cellDoubleClicked.connect(self._on_cell_double_clicked)
        self.content_layout.addWidget(table_widget)
        self.refresh_data()

    def _get_headers(self) -> list[str]:
        """Return the translated column headers of the documents table."""
        keys = ("da_col_file", "da_col_added", "da_col_category", "da_col_note", "da_col_size", "da_col_status")
        return [I18nManager.tr(key) for key in keys]

    def retranslate_ui(self):
        """Apply the active language to the static texts of the view."""
        self.title_label.setText(I18nManager.tr("documents"))
        self.subtitle_label.setText(I18nManager.tr("da_subtitle"))
        self.filter_label.setText(I18nManager.tr("da_filter_label"))

        buttons = (
            (self.attach_button, "attach_doc", "da_attach_tooltip"),
            (self.replace_button, "da_replace", "da_replace_tooltip"),
            (self.categories_button, "manage_categories", "da_categories_tooltip"),
            (self.save_button, "save_exercise", "da_save_tooltip"),
            (self.backup_button, "cloud_backup", "da_backup_tooltip"),
            (self.delete_button, "delete", "da_delete_tooltip"),
        )
        for button, label_key, tooltip_key in buttons:
            button.setText(I18nManager.tr(label_key))
            button.setToolTip(I18nManager.tr(tooltip_key))

        self.statements_button.setText(I18nManager.tr("da_st_confirm"))

        # The first entry of the filter always stands for "all the categories".
        if self.combo_filter.count() > 0:
            self.combo_filter.setItemText(0, I18nManager.tr("da_filter_all"))
        for index in range(1, self.combo_filter.count()):
            self.combo_filter.setItemText(index, get_category_label(self.combo_filter.itemData(index)))

        self.material_table.setHorizontalHeaderLabels(self._get_headers())

    def _load_meta(self):
        """Load the filing information (categories and per-file data) of the session, if any."""
        data = read_session_json(DOCUMENTS_META_FILE)
        if isinstance(data, dict):
            categories = data.get("categories", [])
            for default_category in DEFAULT_CATEGORIES:
                if default_category not in categories:
                    categories.append(default_category)
            data["categories"] = categories
            self.meta_data = data

    def _save_meta(self):
        write_session_json(DOCUMENTS_META_FILE, self.meta_data)

    def _refresh_statements_alert(self):
        """Show the reminder when the bank statements of past months are not confirmed yet."""
        status = BankStatementManager.get_status()
        is_pending = status is not None and not status["is_complete"]
        self.statements_frame.setVisible(is_pending)
        if not is_pending:
            return

        period = BankStatementManager.format_period(status)
        self.statements_label.setText(
            I18nManager.tr("da_st_alert").format(
                period=period,
                archived=status["archived_count"],
                category=I18nManager.tr("da_cat_bank_statements"),
            )
        )
        self.statements_button.setToolTip(I18nManager.tr("da_st_confirm_tooltip").format(period=period))

    def _confirm_statements_action(self):
        """Record that the bank statements are in order up to the previous month."""
        if not require_fiscal_year(self, I18nManager.tr("da_st_action")):
            return

        status = BankStatementManager.get_status()
        if status is None or status["is_complete"]:
            return

        period = BankStatementManager.format_period(status)
        if not ask_confirmation(self, I18nManager.tr("da_st_title"), I18nManager.tr("da_st_confirm_ask").format(period=period)):
            return
        if not BankStatementManager.confirm_due_months():
            show_message(self, I18nManager.tr("error"), I18nManager.tr("da_st_failed"), "error")
            return

        self.refresh_data()
        show_message(self, I18nManager.tr("da_st_title"), I18nManager.tr("da_st_confirmed").format(period=period), "success")

    def _on_cell_double_clicked(self, row, col):
        if row < 0 or row >= len(self.shown_files):
            return
        file_path = self.shown_files[row]

        # Double click on the category column (2) opens the category editor
        if col == 2:
            self._assign_category_dialog(file_path)
            return

        show_supporting_document(self, file_path.name)

        if hasattr(self, "material_table") and self.material_table:
            self.material_table.clear_cell_focus()

    def _on_files_dropped(self, file_paths):
        if not require_fiscal_year(self, I18nManager.tr("da_drop_title")):
            return

        docs_dir = SessionManager.get_path(DOCUMENTS_DIR)
        docs_dir.mkdir(parents=True, exist_ok=True)
        added_count = 0

        for source in file_paths:
            if os.path.exists(source) and os.path.isfile(source):
                target = docs_dir / os.path.basename(source)
                try:
                    shutil.copy(source, target)
                    today = datetime.date.today().strftime("%Y-%m-%d")
                    files_dict = self.meta_data.get("files", {})
                    files_dict[target.name] = {
                        "category": FALLBACK_CATEGORY,
                        "date": today,
                        "note": I18nManager.tr("da_dropped_note"),
                    }
                    self.meta_data["files"] = files_dict
                    added_count += 1
                except Exception as err:
                    _log_ignored(err)

        if added_count > 0:
            self._save_meta()
            self.refresh_data()
            show_message(
                self,
                I18nManager.tr("da_drop_done_title"),
                I18nManager.tr("da_drop_done").format(count=added_count),
                "success",
            )

    def _attach_document_action(self):
        if not require_fiscal_year(self, I18nManager.tr("da_attach_title")):
            return

        source = ask_file_path(self, I18nManager.tr("attach_doc"), I18nManager.tr("da_all_files_filter"), mode="open")
        if source and os.path.exists(source):
            docs_dir = SessionManager.get_path(DOCUMENTS_DIR)
            docs_dir.mkdir(parents=True, exist_ok=True)
            target = docs_dir / os.path.basename(source)
            try:
                shutil.copy(source, target)
                self._assign_category_dialog(target, is_new=True)
            except Exception as err:
                show_message(self, I18nManager.tr("error"), I18nManager.tr("da_archive_failed").format(error=err), "error")

    def _categories(self) -> list:
        """Return the (mutable) list of the filing categories of the fiscal year."""
        categories = self.meta_data.get("categories")
        if not isinstance(categories, list) or not categories:
            categories = list(DEFAULT_CATEGORIES)
            self.meta_data["categories"] = categories
        return categories

    def _assign_category_dialog(self, file_path, is_new=False):
        if not require_fiscal_year(self, I18nManager.tr("da_classify_title")):
            return
        assign_category(self, file_path, self._categories(), is_new=is_new, on_updated=lambda: (self._save_meta(), self.refresh_data()))

    def _manage_categories_action(self):
        if not require_fiscal_year(self, I18nManager.tr("da_categories_title")):
            return
        manage_categories(self, self._categories(), on_updated=lambda: (self._save_meta(), self.refresh_data()))

    def _save_fiscal_year_action(self):
        main_window = self.window()
        if main_window and hasattr(main_window, "save_fiscal_year"):
            main_window.save_fiscal_year()

    def _external_backup_action(self):
        year = getattr(self.window(), "active_year", 2026)
        password = ask_password(
            self,
            I18nManager.tr("da_backup_title"),
            I18nManager.tr("pw_backup_prompt"),
            confirm=True,
        )
        if not password:
            return
        target_path = ask_file_path(
            self,
            I18nManager.tr("da_backup_dialog"),
            I18nManager.tr("da_container_filter"),
            mode="save",
            default_name=f"sauvegarde_exercice_{year}.asbel",
        )
        if not target_path:
            return

        if not target_path.lower().endswith(".asbel") and not target_path.lower().endswith(".zip"):
            target_path += ".asbel"

        session_dir = SessionManager.get_session_dir()
        self.actions_frame.setEnabled(False)
        run_in_background(
            lambda: AsbelContainerManager.pack_asbel(target_path, str(session_dir), year=year, password=password),
            lambda _path: self._finish_backup(target_path),
            self._fail_task,
        )

    def _finish_backup(self, target_path):
        """Re-enable the actions and confirm that the external backup was written."""
        self.actions_frame.setEnabled(True)
        show_message(
            self,
            I18nManager.tr("da_backup_title"),
            I18nManager.tr("da_backup_done").format(path=target_path),
            "success",
        )

    def _fail_task(self, err):
        """Re-enable the actions and report the failure of a background operation."""
        self.actions_frame.setEnabled(True)
        show_message(self, I18nManager.tr("error"), I18nManager.tr("da_task_failed").format(error=err), "error")

    def _delete_selected_action(self):
        if not self.files:
            show_message(self, I18nManager.tr("jr_delete_title"), I18nManager.tr("da_none_to_delete"), "info")
            return

        table_widget = self.material_table.get_widget(self.container)
        current_row = table_widget.currentRow() if table_widget else -1

        if 0 <= current_row < len(self.shown_files):
            file_path = self.shown_files[current_row]
            if file_path.name in _get_linked_docs():
                show_message(
                    self,
                    I18nManager.tr("jr_delete_title"),
                    I18nManager.tr("da_delete_linked").format(name=file_path.name),
                    "warning",
                )
                return
            answer = QMessageBox.question(
                self,
                I18nManager.tr("mb_delete_confirm_title"),
                I18nManager.tr("da_delete_confirm").format(name=file_path.name),
                QMessageBox.Yes | QMessageBox.No,
                QMessageBox.No,
            )
            if answer == QMessageBox.Yes:
                try:
                    if file_path.exists():
                        file_path.unlink()
                    files_dict = self.meta_data.get("files", {})
                    if file_path.name in files_dict:
                        del files_dict[file_path.name]
                        self.meta_data["files"] = files_dict
                        self._save_meta()
                    self.refresh_data()
                    show_message(self, I18nManager.tr("jr_delete_title"), I18nManager.tr("da_deleted"), "success")
                except Exception as err:
                    show_message(self, I18nManager.tr("error"), I18nManager.tr("da_delete_failed").format(error=err), "error")
        else:
            show_message(self, I18nManager.tr("jr_select_title"), I18nManager.tr("da_select_to_delete"), "info")

    def _replace_selected_action(self):
        """Replace the content of the selected archived document, keeping its name and its links."""
        if not require_fiscal_year(self, I18nManager.tr("da_replace_action")):
            return

        table_widget = self.material_table.get_widget(self.container)
        current_row = table_widget.currentRow() if table_widget else -1
        if not 0 <= current_row < len(self.shown_files):
            show_message(self, I18nManager.tr("jr_select_title"), I18nManager.tr("da_select_to_replace"), "info")
            return

        file_path = self.shown_files[current_row]
        source = ask_file_path(self, I18nManager.tr("da_replace_dialog"), I18nManager.tr("da_all_files_filter"), mode="open")
        if not source or not os.path.isfile(source):
            return

        # A different extension would change the file name and break the links with the journal.
        extension = file_path.suffix.lower()
        if os.path.splitext(source)[1].lower() != extension:
            show_message(
                self,
                I18nManager.tr("da_replace"),
                I18nManager.tr("da_replace_extension").format(extension=extension),
                "warning",
            )
            return

        try:
            shutil.copy(source, file_path)
        except Exception as err:
            show_message(self, I18nManager.tr("error"), I18nManager.tr("da_archive_failed").format(error=err), "error")
            return

        self.refresh_data()
        show_message(
            self,
            I18nManager.tr("da_replace"),
            I18nManager.tr("da_replaced").format(name=file_path.name),
            "success",
        )

    def _apply_category_filter(self):
        # The first entry of the filter stands for "all the categories".
        if self.combo_filter.currentIndex() <= 0:
            self._fill_table(self.files)
            return

        selected_category = self.combo_filter.currentData()

        files_dict = self.meta_data.get("files", {})
        filtered = []
        for file_path in self.files:
            file_meta = files_dict.get(file_path.name, {})
            if file_meta.get("category", FALLBACK_CATEGORY) == selected_category:
                filtered.append(file_path)

        self._fill_table(filtered)

    def _fill_table(self, files_list):
        """Fill the table with the given files and their filing information."""
        self.shown_files = list(files_list)
        files_dict = self.meta_data.get("files", {})
        if files_list:
            rows = []
            for file_path in files_list:
                size_kb = file_path.stat().st_size / 1024.0
                file_meta = files_dict.get(file_path.name, {})
                rows.append(
                    [
                        TableManager.format_cell_item(get_doc_label(file_path.name), tooltip=file_path.name),
                        TableManager.format_cell_item(file_meta.get("date", "2026-01-01"), align="center"),
                        TableManager.format_cell_item(get_category_label(file_meta.get("category", FALLBACK_CATEGORY))),
                        TableManager.format_cell_item(file_meta.get("note", I18nManager.tr("da_default_note"))),
                        TableManager.format_cell_item(f"{size_kb:.1f} {I18nManager.tr('da_size_unit')}", align="right"),
                        TableManager.format_status_item(I18nManager.tr("da_status_archived"), align="center"),
                    ]
                )
            TableManager.populate_table(self.material_table, rows)
        else:
            TableManager.populate_table(self.material_table, [], empty_message=I18nManager.tr("da_empty_table"))

    def refresh_data(self):
        """Reload the metadata and the list of archived documents, then refill the table."""
        self.retranslate_ui()
        self._load_meta()

        categories = self.meta_data.get("categories", DEFAULT_CATEGORIES)
        # Index 0 is the "all the categories" entry, so only the other entries name a category.
        current_filter = self.combo_filter.currentData() if self.combo_filter.currentIndex() > 0 else ""
        self.combo_filter.blockSignals(True)
        self.combo_filter.clear()
        self.combo_filter.addItem(I18nManager.tr("da_filter_all"))
        for category in categories:
            self.combo_filter.addItem(get_category_label(category), category)
        if current_filter in categories:
            self.combo_filter.setCurrentIndex(self.combo_filter.findData(current_filter))
        self.combo_filter.blockSignals(False)

        docs_dir = SessionManager.get_path(DOCUMENTS_DIR)
        self.files = list(docs_dir.glob("*")) if docs_dir.exists() else []

        if current_filter in categories:
            self._apply_category_filter()
        else:
            self._fill_table(self.files)

        self._refresh_statements_alert()
