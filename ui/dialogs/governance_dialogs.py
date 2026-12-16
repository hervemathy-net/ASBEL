"""
Governance dialogs — convocation, voting rules and minutes of the general assemblies.
ASB€L
Copyright (C) 2026 Hervé Mathy - GNU GPLv3
"""

import datetime
import shutil
from pathlib import Path
from typing import Any

from core.managers.governance import ATTENDANCE_KEYS, MAJORITY_KEYS, POINT_KIND_KEYS, RESOLUTION_STATUS_KEYS, GovernanceManager
from core.managers.i18n import I18nManager
from core.managers.session import SessionManager
from core.models.governance import (
    ATTENDANCE_PRESENT,
    ATTENDANCE_REPRESENTED,
    CONVOCATION_NOTICE_DAYS,
    KIND_AGE,
    KIND_AGO,
    POINT_OTHER,
    REGISTRY_NOT_REQUIRED,
    REGISTRY_TO_FILE,
    AgendaItem,
    AssemblyResolution,
    Attendee,
    Convocation,
    GeneralAssembly,
    VotingRule,
)
from core.models.member import ROLE_CHAIR, ROLE_SECRETARY
from core.utils.filenames import DOCUMENTS_DIR, MEMBERS_FILE
from core.utils.mailto import build_mailto
from core.utils.organization import get_organization_metadata
from core.utils.session_files import read_session_json
from ui.components.material_table import MaterialTable
from ui.dialogs.detail_dialogs import GOVERNANCE_KIND_KEYS, GOVERNANCE_STATUS_KEYS, get_governance_kind_label
from ui.dialogs.fiscal_year_wizard import require_fiscal_year
from ui.dialogs.member_dialogs import get_role_label
from ui.dialogs.messages import ask_confirmation, ask_file_path, show_message
from ui.managers.dialog import DialogManager
from ui.managers.factory import create_button
from ui.managers.table import TableManager
from ui.qt_compat import (
    QComboBox,
    QDesktopServices,
    QDoubleSpinBox,
    QFormLayout,
    QFrame,
    QGroupBox,
    QHBoxLayout,
    QLabel,
    QLineEdit,
    QScrollArea,
    QSpinBox,
    QTextEdit,
    QUrl,
    QVBoxLayout,
    QWidget,
)


def _read_members() -> list[dict]:
    """Return the members of the active container."""
    members = read_session_json(MEMBERS_FILE, [])
    return members if isinstance(members, list) else []


def _find_member_name(members: list[dict], role: str) -> str:
    """Return the name of the first member holding the given role, or an empty string."""
    for member in members:
        if member.get("member_type") == role:
            return str(member.get("name", ""))
    return ""


def _is_valid_time(text: str) -> bool:
    """Tell whether a text is a time written as HH:MM."""
    try:
        datetime.time.fromisoformat(text)
    except ValueError:
        return False
    return True


def _make_title(layout: QVBoxLayout, text_key: str) -> None:
    """Add the title label of a dialog."""
    header = QLabel(I18nManager.tr(text_key))
    header.setObjectName("viewTitle")
    layout.addWidget(header)


def _create_member_combo(names: list[str], selected: str = "") -> QComboBox:
    """
    Build a combo box listing the members, with an empty first entry meaning "nobody chosen".

    Args:
        names: names of the members, in register order.
        selected: name to preselect, ignored when it is not in the list.
    """
    combo = QComboBox()
    combo.addItem("", "")
    for name in names:
        combo.addItem(name, name)
    index = combo.findData(selected)
    if index >= 0:
        combo.setCurrentIndex(index)
    return combo


def _fit_row_height(table: MaterialTable, row: int, widgets: list[QWidget], min_height: int = 0) -> int:
    """
    Give a table row the height needed by the editable widgets it contains.

    The height of a combo box or a spin box depends on the active theme, so it is measured
    instead of being hard-coded.

    Args:
        table: the table holding the row.
        row: index of the row.
        widgets: the widgets placed in the cells of the row.
        min_height: minimum height of the content, for cells holding a multi-line editor.

    Returns:
        The height applied to the row, in pixels.
    """
    height = min_height
    for widget in widgets:
        widget.ensurePolished()
        height = max(height, widget.sizeHint().height(), widget.minimumSizeHint().height())
    height += 12
    table.setRowHeight(row, height)
    return height


def _create_layout(dlg) -> tuple[QVBoxLayout, QHBoxLayout]:
    """
    Lay out a dialog as a scrollable content area above a fixed row of buttons.

    The content keeps its natural size and scrolls when the dialog is smaller,
    instead of squeezing its fields on top of each other.

    Args:
        dlg: the dialog to lay out.

    Returns:
        The layout of the content, and the layout of the buttons.
    """
    outer = QVBoxLayout(dlg)
    outer.setContentsMargins(18, 18, 18, 18)
    outer.setSpacing(12)

    scroll = QScrollArea()
    scroll.setWidgetResizable(True)
    scroll.setFrameShape(QFrame.NoFrame)
    scroll.viewport().setAutoFillBackground(False)

    content = QWidget()
    content_layout = QVBoxLayout(content)
    content_layout.setContentsMargins(0, 0, 6, 0)
    content_layout.setSpacing(12)
    scroll.setWidget(content)
    content.setAutoFillBackground(False)
    outer.addWidget(scroll, 1)

    buttons = QHBoxLayout()
    outer.addLayout(buttons)
    return content_layout, buttons


class _AgendaEditor(QWidget):
    """Editable list of agenda points, each with a title and a kind of point."""

    def __init__(self, items: list[AgendaItem], parent=None):
        super().__init__(parent)
        self._layout = QVBoxLayout(self)
        self._layout.setContentsMargins(0, 0, 0, 0)
        self._layout.setSpacing(6)
        self._rows: list[tuple[QWidget, QLineEdit, QComboBox]] = []
        self.set_items(items)

    def set_items(self, items: list[AgendaItem]) -> None:
        """Replace all the rows by the given agenda points."""
        for entry in list(self._rows):
            self._remove_row(entry[0])
        for item in items:
            self.add_row(item)

    def add_row(self, item: AgendaItem | None = None) -> None:
        """Add a row, empty or filled with the given agenda point."""
        row = QWidget()
        row_layout = QHBoxLayout(row)
        row_layout.setContentsMargins(0, 0, 0, 0)

        title = QLineEdit(item.title if item else "")
        title.setPlaceholderText(I18nManager.tr("gov_agenda_title_hint"))
        kind = QComboBox()
        for code, key in POINT_KIND_KEYS.items():
            kind.addItem(I18nManager.tr(key), code)
        if item:
            index = kind.findData(item.kind)
            if index >= 0:
                kind.setCurrentIndex(index)
        remove = create_button(
            I18nManager.tr("delete"), role="secondary", icon="delete", tooltip=I18nManager.tr("gov_agenda_remove_tooltip"), on_click=lambda: self._remove_row(row)
        )

        row_layout.addWidget(title, 3)
        row_layout.addWidget(kind, 2)
        row_layout.addWidget(remove, 1)
        self._layout.addWidget(row)
        self._rows.append((row, title, kind))

    def get_items(self) -> list[AgendaItem]:
        """Return the agenda points with a title."""
        items = []
        for _row, title, kind in self._rows:
            text = title.text().strip()
            if text:
                items.append(AgendaItem(text, str(kind.currentData())))
        return items

    def _remove_row(self, row: QWidget) -> None:
        self._rows = [entry for entry in self._rows if entry[0] is not row]
        self._layout.removeWidget(row)
        row.hide()
        row.deleteLater()


def edit_convocation(parent_widget) -> None:
    """
    Prepare the notice convening the members to a meeting, open it in the mail application and record it.

    The notice is recorded only once the mail application has been opened. The minutes of a meeting
    can only be drafted from a recorded notice.

    Args:
        parent_widget: widget the dialog is attached to.
    """
    if not require_fiscal_year(parent_widget, I18nManager.tr("gov_conv_title")):
        return

    emails = GovernanceManager.get_member_emails(_read_members())
    today = datetime.date.today()

    dlg = DialogManager.create_dialog(parent_widget, I18nManager.tr("gov_conv_dialog"), min_width=640, min_height=480)
    layout, buttons = _create_layout(dlg)
    dlg.resize(700, 660)

    _make_title(layout, "gov_conv_header")
    hint = QLabel(I18nManager.tr("gov_conv_hint"))
    hint.setObjectName("subText")
    hint.setWordWrap(True)
    layout.addWidget(hint)

    combo_kind = QComboBox()
    for code, key in GOVERNANCE_KIND_KEYS.items():
        combo_kind.addItem(I18nManager.tr(key), code)
    txt_date = QLineEdit((today + datetime.timedelta(days=CONVOCATION_NOTICE_DAYS)).isoformat())
    txt_time = QLineEdit()
    txt_time.setPlaceholderText(I18nManager.tr("gov_time_hint"))
    txt_location = QLineEdit(I18nManager.tr("gov_default_location"))

    form = QFormLayout()
    form.setVerticalSpacing(10)
    form.addRow(I18nManager.tr("gov_field_kind"), combo_kind)
    form.addRow(I18nManager.tr("gov_field_date"), txt_date)
    form.addRow(I18nManager.tr("gov_field_time"), txt_time)
    form.addRow(I18nManager.tr("gov_field_location"), txt_location)
    layout.addLayout(form)

    layout.addWidget(QLabel(I18nManager.tr("gov_field_agenda")))
    editor = _AgendaEditor(GovernanceManager.get_default_agenda(str(combo_kind.currentData())))
    layout.addWidget(editor)
    layout.addWidget(create_button(I18nManager.tr("gov_agenda_add"), role="secondary", icon="new", on_click=lambda: editor.add_row()))
    combo_kind.currentIndexChanged.connect(lambda _index: editor.set_items(GovernanceManager.get_default_agenda(str(combo_kind.currentData()))))

    layout.addWidget(QLabel(I18nManager.tr("gov_conv_recipients").format(count=len(emails))))

    def send_convocation():
        kind = str(combo_kind.currentData())
        try:
            meeting_date = datetime.date.fromisoformat(txt_date.text().strip())
        except ValueError:
            show_message(dlg, I18nManager.tr("gov_date_invalid_title"), I18nManager.tr("gov_date_invalid"), "error")
            return
        time_text = txt_time.text().strip()
        if not _is_valid_time(time_text):
            show_message(dlg, I18nManager.tr("gov_time_invalid_title"), I18nManager.tr("gov_time_invalid"), "error")
            return
        agenda = editor.get_items()
        if not agenda:
            show_message(dlg, I18nManager.tr("gov_required_title"), I18nManager.tr("gov_agenda_required"), "error")
            return
        if not emails:
            show_message(dlg, I18nManager.tr("gov_required_title"), I18nManager.tr("gov_no_recipient"), "error")
            return
        if kind in (KIND_AGO, KIND_AGE) and (meeting_date - today).days < CONVOCATION_NOTICE_DAYS:
            message = I18nManager.tr("gov_notice_short").format(days=CONVOCATION_NOTICE_DAYS)
            if not ask_confirmation(dlg, I18nManager.tr("gov_notice_short_title"), message):
                return

        convocation = Convocation(
            kind=kind,
            meeting_date=meeting_date.isoformat(),
            meeting_time=time_text,
            location=txt_location.text().strip(),
            agenda=agenda,
            sent_on=today.isoformat(),
        )
        org_name = str(get_organization_metadata().get("name", ""))
        kind_label = get_governance_kind_label(kind)
        agenda_text = "\n".join(f"{number}. {item.title}" for number, item in enumerate(agenda, 1))
        subject = I18nManager.tr("gov_mail_subject").format(kind=kind_label, date=convocation.meeting_date, org=org_name)
        body = I18nManager.tr("gov_mail_body").format(
            org=org_name, kind=kind_label, date=convocation.meeting_date, time=time_text, location=convocation.location, agenda=agenda_text
        )
        if not QDesktopServices.openUrl(QUrl(build_mailto(emails, subject, body))):
            show_message(dlg, I18nManager.tr("error"), I18nManager.tr("gov_mail_failed"), "error")
            return

        convocations = GovernanceManager.load_convocations()
        convocations.append(convocation)
        if not GovernanceManager.save_convocations(convocations):
            show_message(dlg, I18nManager.tr("error"), I18nManager.tr("gov_conv_failed"), "error")
            return
        show_message(
            dlg, I18nManager.tr("gov_conv_saved_title"), I18nManager.tr("gov_conv_saved").format(date=convocation.meeting_date), "success"
        )
        dlg.accept()

    buttons.addWidget(
        create_button(
            I18nManager.tr("gov_conv_send"), role="primary", icon="export", tooltip=I18nManager.tr("gov_conv_send_tooltip"), on_click=send_convocation
        ),
        2,
    )
    buttons.addWidget(create_button(I18nManager.tr("cancel"), role="cancel", icon="close", on_click=dlg.reject), 1)
    dlg.exec()


def edit_voting_rules(parent_widget) -> None:
    """
    Edit the majority and the quorum required for each kind of agenda point.

    Args:
        parent_widget: widget the dialog is attached to.
    """
    if not require_fiscal_year(parent_widget, I18nManager.tr("gov_rules_title")):
        return

    rules = GovernanceManager.load_voting_rules()

    dlg = DialogManager.create_dialog(parent_widget, I18nManager.tr("gov_rules_dialog"), min_width=620, min_height=420)
    layout, buttons = _create_layout(dlg)
    dlg.resize(700, 620)

    _make_title(layout, "gov_rules_header")
    hint = QLabel(I18nManager.tr("gov_rules_hint"))
    hint.setObjectName("subText")
    hint.setWordWrap(True)
    layout.addWidget(hint)

    form = QFormLayout()
    form.setVerticalSpacing(10)
    editors: dict[str, tuple[QComboBox, QDoubleSpinBox]] = {}
    for kind, key in POINT_KIND_KEYS.items():
        rule = rules[kind]
        combo_majority = QComboBox()
        for code, majority_key in MAJORITY_KEYS.items():
            combo_majority.addItem(I18nManager.tr(majority_key), code)
        index = combo_majority.findData(rule.majority)
        if index >= 0:
            combo_majority.setCurrentIndex(index)
        spin_quorum = QDoubleSpinBox()
        spin_quorum.setRange(0.0, 100.0)
        spin_quorum.setDecimals(2)
        spin_quorum.setSuffix(" %")
        spin_quorum.setSpecialValueText(I18nManager.tr("gov_rules_no_quorum"))
        spin_quorum.setValue(rule.quorum)

        row = QHBoxLayout()
        row.addWidget(combo_majority, 2)
        row.addWidget(QLabel(I18nManager.tr("gov_rules_quorum")))
        row.addWidget(spin_quorum, 1)
        form.addRow(I18nManager.tr(key), row)
        editors[kind] = (combo_majority, spin_quorum)
    layout.addLayout(form)

    def save_rules():
        new_rules = {kind: VotingRule(str(combo.currentData()), spin.value()) for kind, (combo, spin) in editors.items()}
        if not GovernanceManager.save_voting_rules(new_rules):
            show_message(dlg, I18nManager.tr("error"), I18nManager.tr("gov_rules_failed"), "error")
            return
        show_message(dlg, I18nManager.tr("gov_rules_title"), I18nManager.tr("gov_rules_saved"), "success")
        dlg.accept()

    buttons.addWidget(create_button(I18nManager.tr("save"), role="primary", icon="save", on_click=save_rules), 2)
    buttons.addWidget(create_button(I18nManager.tr("cancel"), role="cancel", icon="close", on_click=dlg.reject), 1)
    dlg.exec()


def draft_minutes(parent_widget) -> dict[str, Any] | None:
    """
    Draft the minutes of a meeting from one of the recorded convocations, and generate the PDF.

    The date, the place, the opening time and the agenda come from the convocation. The attendance is
    filled from the member register, and each agenda point receives its votes, whose outcome follows the
    voting rules.

    Args:
        parent_widget: widget the dialog is attached to.

    Returns:
        The act to add to the register of governance acts, or None when nothing was saved.
    """
    if not require_fiscal_year(parent_widget, I18nManager.tr("gov_draft_title")):
        return None

    convocations = sorted(GovernanceManager.load_convocations(), key=lambda convocation: convocation.meeting_date, reverse=True)
    if not convocations:
        message = I18nManager.tr("gov_no_convocation").format(button=I18nManager.tr("gov_convocation_button"))
        show_message(parent_widget, I18nManager.tr("gov_draft_title"), message, "info")
        return None

    members = _read_members()
    rules = GovernanceManager.load_voting_rules()
    effective_total = GovernanceManager.calculate_member_stats(members)["effective"]
    saved_acts: list[dict[str, Any]] = []

    dlg = DialogManager.create_dialog(parent_widget, I18nManager.tr("gov_minutes_dialog"), min_width=860, min_height=520)
    layout, buttons = _create_layout(dlg)
    dlg.resize(920, 780)
    _make_title(layout, "gov_minutes_header")

    # Session
    combo_convocation = QComboBox()
    for index, convocation in enumerate(convocations):
        combo_convocation.addItem(f"{convocation.meeting_date} — {get_governance_kind_label(convocation.kind)}", index)
    txt_date = QLineEdit()
    txt_location = QLineEdit()
    txt_start = QLineEdit()
    txt_end = QLineEdit()
    for field in (txt_start, txt_end):
        field.setPlaceholderText(I18nManager.tr("gov_time_hint"))
    member_names = [str(member.get("name", "")) for member in members if str(member.get("name", "")).strip()]
    combo_chair = _create_member_combo(member_names, _find_member_name(members, ROLE_CHAIR))
    combo_secretary = _create_member_combo(member_names, _find_member_name(members, ROLE_SECRETARY))
    combo_status = QComboBox()
    for status_code, status_key in GOVERNANCE_STATUS_KEYS.items():
        combo_status.addItem(I18nManager.tr(status_key), status_code)

    session_box = QGroupBox(I18nManager.tr("gov_group_header"))
    session_form = QFormLayout(session_box)
    session_form.setVerticalSpacing(8)
    session_form.addRow(I18nManager.tr("gov_field_convocation"), combo_convocation)
    session_form.addRow(I18nManager.tr("gov_field_date"), txt_date)
    session_form.addRow(I18nManager.tr("gov_field_location"), txt_location)
    session_form.addRow(I18nManager.tr("gov_field_start"), txt_start)
    session_form.addRow(I18nManager.tr("gov_field_end"), txt_end)
    session_form.addRow(I18nManager.tr("gov_field_chair"), combo_chair)
    session_form.addRow(I18nManager.tr("gov_field_secretary"), combo_secretary)
    session_form.addRow(I18nManager.tr("gov_field_status"), combo_status)
    layout.addWidget(session_box)

    # Attendance
    attendance_table = MaterialTable([I18nManager.tr(key) for key in ("gov_att_col_name", "gov_att_col_status", "gov_att_col_proxy")])
    attendance_table.setMinimumHeight(180)
    attendance_rows: list[tuple[dict, QComboBox, QComboBox]] = []
    summary_label = QLabel()
    summary_label.setWordWrap(True)

    # Points and votes
    votes_table = MaterialTable(
        [I18nManager.tr(key) for key in ("gov_vote_col_point", "gov_vote_col_kind", "gov_vote_col_for", "gov_vote_col_against", "gov_vote_col_abstain", "gov_vote_col_result", "gov_vote_col_decision")]
    )
    votes_table.setMinimumHeight(200)
    vote_rows: list[dict[str, Any]] = []

    def get_attendees() -> list[Attendee]:
        attendees = []
        for member, status_combo, proxy_combo in attendance_rows:
            status = str(status_combo.currentData())
            proxy = str(proxy_combo.currentData() or "") if status == ATTENDANCE_REPRESENTED else ""
            attendees.append(Attendee(name=str(member.get("name", "")), role=str(member.get("member_type", "")), status=status, proxy=proxy))
        return attendees

    def current_kind() -> str:
        return convocations[int(combo_convocation.currentData())].kind

    def get_quorum_note(counts: dict[str, int]) -> str:
        if current_kind() not in (KIND_AGO, KIND_AGE):
            return ""
        quorum = GovernanceManager.verify_quorum(current_kind().upper(), effective_total, counts[ATTENDANCE_PRESENT], counts[ATTENDANCE_REPRESENTED])
        return str(quorum["message"])

    def refresh_results():
        counts = GovernanceManager.count_attendance(get_attendees())
        attending = counts[ATTENDANCE_PRESENT] + counts[ATTENDANCE_REPRESENTED]
        for entry in vote_rows:
            rule = rules.get(entry["item"].kind, rules[POINT_OTHER])
            outcome = GovernanceManager.get_vote_outcome(
                rule, entry["for"].value(), entry["against"].value(), entry["abstain"].value(), effective_total, attending
            )
            entry["result"].setText(I18nManager.tr(RESOLUTION_STATUS_KEYS[outcome]))
        counts_text = I18nManager.tr("gov_att_counts").format(
            present=counts[ATTENDANCE_PRESENT],
            represented=counts[ATTENDANCE_REPRESENTED],
            excused=counts["excused"],
            absent=counts["absent"],
        )
        quorum_note = get_quorum_note(counts)
        summary_label.setText(f"{counts_text} — {quorum_note}" if quorum_note else counts_text)

    def rebuild_votes(agenda: list[AgendaItem]):
        votes_table.setRowCount(0)
        vote_rows.clear()
        votes_table.setRowCount(len(agenda))
        row_height = 44
        for row, item in enumerate(agenda):
            kind_key = POINT_KIND_KEYS.get(item.kind, POINT_KIND_KEYS[POINT_OTHER])
            votes_table.setItem(row, 0, TableManager.format_cell_item(item.title))
            votes_table.setItem(row, 1, TableManager.format_cell_item(I18nManager.tr(kind_key)))
            spins = []
            for column in (2, 3, 4):
                spin = QSpinBox()
                spin.setRange(0, 9999)
                spin.valueChanged.connect(lambda _value: refresh_results())
                votes_table.setCellWidget(row, column, spin)
                spins.append(spin)
            result_item = TableManager.format_cell_item("—", align="center")
            votes_table.setItem(row, 5, result_item)
            decision = QTextEdit()
            decision.setAcceptRichText(False)
            decision.setMinimumHeight(64)
            votes_table.setCellWidget(row, 6, decision)
            row_height = _fit_row_height(votes_table, row, spins, min_height=64)
            vote_rows.append({"item": item, "for": spins[0], "against": spins[1], "abstain": spins[2], "result": result_item, "decision": decision})
        votes_table.setMinimumHeight(min(440, max(200, 50 + row_height * len(agenda))))
        refresh_results()

    def load_convocation(_index: int = 0):
        convocation = convocations[int(combo_convocation.currentData())]
        txt_date.setText(convocation.meeting_date)
        txt_location.setText(convocation.location)
        txt_start.setText(convocation.meeting_time)
        rebuild_votes(convocation.agenda)

    def bind_row(status_combo: QComboBox, proxy_combo: QComboBox):
        def on_status_changed(_index: int = 0):
            proxy_combo.setEnabled(status_combo.currentData() == ATTENDANCE_REPRESENTED)
            refresh_results()

        proxy_combo.setEnabled(False)
        status_combo.currentIndexChanged.connect(on_status_changed)

    names = [str(member.get("name", "")) for member in members]
    attendance_table.setRowCount(len(members))
    attendance_row_height = 44
    for row, member in enumerate(members):
        name = str(member.get("name", ""))
        label = f"{name} ({get_role_label(str(member.get('member_type', '')))})"
        attendance_table.setItem(row, 0, TableManager.format_cell_item(label))
        status_combo = QComboBox()
        for code, key in ATTENDANCE_KEYS.items():
            status_combo.addItem(I18nManager.tr(key), code)
        status_combo.setCurrentIndex(status_combo.findData("absent"))
        proxy_combo = QComboBox()
        proxy_combo.addItem("", "")
        for other in names:
            if other != name:
                proxy_combo.addItem(other, other)
        attendance_table.setCellWidget(row, 1, status_combo)
        attendance_table.setCellWidget(row, 2, proxy_combo)
        attendance_row_height = _fit_row_height(attendance_table, row, [status_combo, proxy_combo])
        attendance_rows.append((member, status_combo, proxy_combo))
        bind_row(status_combo, proxy_combo)

    attendance_table.setMinimumHeight(min(400, max(180, 50 + attendance_row_height * len(members))))
    attendance_box = QGroupBox(I18nManager.tr("gov_group_attendance"))
    attendance_layout = QVBoxLayout(attendance_box)
    attendance_layout.addWidget(attendance_table)
    attendance_layout.addWidget(summary_label)
    layout.addWidget(attendance_box)

    votes_box = QGroupBox(I18nManager.tr("gov_group_votes"))
    votes_layout = QVBoxLayout(votes_box)
    votes_hint = QLabel(I18nManager.tr("gov_votes_hint"))
    votes_hint.setObjectName("subText")
    votes_hint.setWordWrap(True)
    votes_layout.addWidget(votes_hint)
    votes_layout.addWidget(votes_table)
    layout.addWidget(votes_box)

    # Closing
    txt_closing = QTextEdit()
    txt_closing.setPlaceholderText(I18nManager.tr("gov_closing_hint"))
    txt_closing.setMaximumHeight(90)
    txt_annexes = QTextEdit()
    txt_annexes.setPlaceholderText(I18nManager.tr("gov_annexes_hint"))
    txt_annexes.setMaximumHeight(90)
    closing_box = QGroupBox(I18nManager.tr("gov_group_closing"))
    closing_form = QFormLayout(closing_box)
    closing_form.addRow(I18nManager.tr("gov_field_closing"), txt_closing)
    closing_form.addRow(I18nManager.tr("gov_field_annexes"), txt_annexes)
    layout.addWidget(closing_box)

    combo_convocation.currentIndexChanged.connect(load_convocation)
    load_convocation()

    def save_minutes():
        convocation = convocations[int(combo_convocation.currentData())]
        try:
            date_text = datetime.date.fromisoformat(txt_date.text().strip()).isoformat()
        except ValueError:
            show_message(dlg, I18nManager.tr("gov_date_invalid_title"), I18nManager.tr("gov_date_invalid"), "error")
            return
        start_text, end_text = txt_start.text().strip(), txt_end.text().strip()
        if any(text and not _is_valid_time(text) for text in (start_text, end_text)):
            show_message(dlg, I18nManager.tr("gov_time_invalid_title"), I18nManager.tr("gov_time_invalid"), "error")
            return
        chair, secretary = str(combo_chair.currentData() or ""), str(combo_secretary.currentData() or "")
        if not chair or not secretary:
            show_message(dlg, I18nManager.tr("gov_required_title"), I18nManager.tr("gov_officers_required"), "error")
            return

        attendees = get_attendees()
        counts = GovernanceManager.count_attendance(attendees)
        attending = counts[ATTENDANCE_PRESENT] + counts[ATTENDANCE_REPRESENTED]
        if counts[ATTENDANCE_PRESENT] < 1:
            show_message(dlg, I18nManager.tr("gov_count_invalid_title"), I18nManager.tr("gov_no_attendance"), "error")
            return

        resolutions = []
        for entry in vote_rows:
            item = entry["item"]
            rule = rules.get(item.kind, rules[POINT_OTHER])
            votes = (entry["for"].value(), entry["against"].value(), entry["abstain"].value())
            outcome = GovernanceManager.get_vote_outcome(rule, *votes, effective_total, attending)
            resolutions.append(
                AssemblyResolution(
                    title=item.title,
                    description=entry["decision"].toPlainText().strip(),
                    status=outcome,
                    majority=rule.majority,
                    kind=item.kind,
                    votes_for=votes[0],
                    votes_against=votes[1],
                    abstentions=votes[2],
                )
            )

        status = str(combo_status.currentData())
        assembly = GeneralAssembly(
            assembly_type=convocation.kind.upper(),
            meeting_date=date_text,
            location=txt_location.text().strip(),
            members_present=counts[ATTENDANCE_PRESENT],
            members_represented=counts[ATTENDANCE_REPRESENTED],
            registry_status=REGISTRY_TO_FILE if status == "to_publish" else REGISTRY_NOT_REQUIRED,
            body=get_governance_kind_label(convocation.kind),
            chair=chair,
            secretary=secretary,
            start_time=start_text,
            end_time=end_text,
            convened_on=convocation.sent_on,
            quorum_note=get_quorum_note(counts),
            closing_note=txt_closing.toPlainText().strip(),
            annexes=[line.strip() for line in txt_annexes.toPlainText().splitlines() if line.strip()],
            attendees=attendees,
        )

        default_name = f"{date_text[:4]}-PV_{assembly.assembly_type}_{date_text}.pdf"
        path = ask_file_path(dlg, I18nManager.tr("gov_save_dialog"), I18nManager.tr("pdf_files_filter"), mode="save", default_name=default_name)
        if not path:
            return
        if not path.lower().endswith(".pdf"):
            path += ".pdf"

        try:
            pdf_path = GovernanceManager.generate_pv_pdf(assembly, resolutions, get_organization_metadata(), output_path=path)
            # Copy kept in the .asbel container, because the table of acts refers to this file
            docs_dir = SessionManager.get_path(DOCUMENTS_DIR)
            docs_dir.mkdir(parents=True, exist_ok=True)
            archive_path = docs_dir / Path(pdf_path).name
            if archive_path.resolve() != Path(pdf_path).resolve():
                shutil.copy(pdf_path, archive_path)
        except Exception as err:
            show_message(dlg, I18nManager.tr("error"), I18nManager.tr("gov_pv_failed").format(error=err), "error")
            return

        summary = "\n".join(
            f"{number}. {resolution.title} — {I18nManager.tr(RESOLUTION_STATUS_KEYS[resolution.status])}" for number, resolution in enumerate(resolutions, 1)
        )
        saved_acts.append(
            {
                "kind": convocation.kind,
                "date": date_text,
                "convocation_date": convocation.meeting_date,
                "body": assembly.body,
                "file_name": Path(pdf_path).name,
                "status": status,
                "resolutions": summary,
            }
        )
        show_message(dlg, I18nManager.tr("gov_pv_saved_title"), I18nManager.tr("gov_pv_saved").format(path=pdf_path), "success")
        dlg.accept()

    buttons.addWidget(
        create_button(I18nManager.tr("gov_save_pv"), role="primary", icon="save", tooltip=I18nManager.tr("gov_save_pv_tooltip"), on_click=save_minutes),
        2,
    )
    buttons.addWidget(create_button(I18nManager.tr("cancel"), role="cancel", icon="close", on_click=dlg.reject), 1)
    dlg.exec()
    return saved_acts[0] if saved_acts else None
