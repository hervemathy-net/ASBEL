"""
GovernanceManager — General assemblies, quorum and official minutes (Belgian Code of Companies and Associations)
Copyright (C) 2026 Hervé Mathy - GNU GPLv3
"""

import json
import re
from pathlib import Path
from typing import Any
from xml.sax.saxutils import escape

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.platypus import KeepTogether, Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

from core.managers.i18n import I18nManager
from core.managers.pdf_report import NumberedCanvas
from core.managers.session import SessionManager
from core.models.governance import (
    ATTENDANCE_ABSENT,
    ATTENDANCE_EXCUSED,
    ATTENDANCE_PRESENT,
    ATTENDANCE_REPRESENTED,
    DEFAULT_VOTING_RULES,
    KIND_AGE,
    KIND_AGO,
    MAJORITY_FOUR_FIFTHS,
    MAJORITY_SIMPLE,
    MAJORITY_TWO_THIRDS,
    MAJORITY_UNANIMITY,
    POINT_ACCOUNTS,
    POINT_APPOINTMENTS,
    POINT_ARTICLES,
    POINT_BUDGET,
    POINT_DISCHARGE,
    POINT_DISSOLUTION,
    POINT_OTHER,
    POINT_PURPOSE,
    REGISTRY_FILED,
    REGISTRY_NOT_REQUIRED,
    REGISTRY_TO_FILE,
    RESOLUTION_APPROVED,
    RESOLUTION_POSTPONED,
    RESOLUTION_REJECTED,
    AgendaItem,
    AssemblyResolution,
    Attendee,
    Convocation,
    GeneralAssembly,
    VotingRule,
)
from core.models.member import BOARD_ROLES, ROLE_ASSOCIATE, ROLE_EFFECTIVE
from core.utils.filenames import CONVOCATIONS_FILE, DOCUMENTS_DIR, GOVERNANCE_FILE, VOTING_RULES_FILE
from core.utils.pdf_fonts import get_pdf_fonts
from core.utils.session_files import read_session_json, write_session_json

# Translation key of the text shown for each stored code (minutes PDF and dialogs).
_REGISTRY_STATUS_KEYS = {
    REGISTRY_TO_FILE: "gov_pdf_registry_to_file",
    REGISTRY_FILED: "gov_pdf_registry_filed",
    REGISTRY_NOT_REQUIRED: "gov_pdf_registry_not_required",
}
RESOLUTION_STATUS_KEYS = {
    RESOLUTION_APPROVED: "gov_pdf_resolution_approved",
    RESOLUTION_REJECTED: "gov_pdf_resolution_rejected",
    RESOLUTION_POSTPONED: "gov_pdf_resolution_postponed",
}
MAJORITY_KEYS = {
    MAJORITY_UNANIMITY: "gov_pdf_majority_unanimity",
    MAJORITY_SIMPLE: "gov_pdf_majority_simple",
    MAJORITY_TWO_THIRDS: "gov_pdf_majority_two_thirds",
    MAJORITY_FOUR_FIFTHS: "gov_pdf_majority_four_fifths",
}
POINT_KIND_KEYS = {
    POINT_ACCOUNTS: "gov_point_accounts",
    POINT_DISCHARGE: "gov_point_discharge",
    POINT_BUDGET: "gov_point_budget",
    POINT_APPOINTMENTS: "gov_point_appointments",
    POINT_ARTICLES: "gov_point_articles",
    POINT_PURPOSE: "gov_point_purpose",
    POINT_DISSOLUTION: "gov_point_dissolution",
    POINT_OTHER: "gov_point_other",
}
ATTENDANCE_KEYS = {
    ATTENDANCE_PRESENT: "gov_att_present",
    ATTENDANCE_REPRESENTED: "gov_att_represented",
    ATTENDANCE_EXCUSED: "gov_att_excused",
    ATTENDANCE_ABSENT: "gov_att_absent",
}


# Keywords of the 4 languages (FR, NL, DE, EN) searched in the text of a resolution, matched in lower case.
_BOARD_KEYWORDS = re.compile(
    r"administrateur|nomination|démission|demission|conseil"
    r"|bestuurder|benoeming|ontslag|raad van bestuur"
    r"|verwalter|ernennung|rücktritt|ruecktritt|verwaltungsrat"
    r"|director|appointment|resignation|\bboard\b"
)
_SEAT_KEYWORDS = re.compile(r"siège|siege|adres|zetel|gesellschaftssitz|\bsitz\b|address|registered office|headquarters")


def _code_text(keys: dict[str, str], code: str) -> str:
    """Return the translated text of a stored code, or the code itself when unknown."""
    key = keys.get(code)
    return I18nManager.tr(key) if key else code


def _paragraphs(text: str, style: ParagraphStyle, prefix: str = "") -> list[Paragraph]:
    """Turn a multi-line text into one escaped paragraph per non-empty line."""
    return [Paragraph(prefix + escape(line.strip()), style) for line in text.split("\n") if line.strip()]


class GovernanceManager:
    """
    Governance tools of a Belgian nano non-profit association:
    - quorum of the general assembly (effective members versus associate members);
    - drafting and PDF generation of the minutes (ordinary or extraordinary general assembly, board);
    - detection of the publication duties (Belgian Official Gazette and UBO register).
    """

    @classmethod
    def calculate_member_stats(cls, members: list[dict[str, Any]]) -> dict[str, int]:
        """
        Count the members of the register by status.

        Directors count as effective members. When there is no effective member, the whole
        register is considered effective, so that the quorum can still be computed.

        Args:
            members: Members as dictionaries (the ``member_type`` key is used).

        Returns:
            A dictionary with ``total``, ``effective``, ``associates`` and ``directors``.
        """
        total = len(members)
        types = [str(m.get("member_type", "")) for m in members]
        directors = sum(1 for t in types if t in BOARD_ROLES)
        effective = sum(1 for t in types if t == ROLE_EFFECTIVE) + directors
        associates = sum(1 for t in types if t == ROLE_ASSOCIATE)

        if effective == 0 and total > 0:
            effective = total

        return {"total": total, "effective": effective, "associates": associates, "directors": directors}

    @classmethod
    def verify_quorum(cls, assembly_type: str, total_effective: int, present: int, represented: int) -> dict[str, Any]:
        """
        Check the quorum of an ordinary (AGO) or extraordinary (AGE) general assembly.

        An AGO requires at least 50 % of the effective members present or represented, an AGE at
        least 2/3 (66.67 %). The quorum is deemed reached when there is no effective member.

        Args:
            assembly_type: "AGO" or "AGE" (case-insensitive).
            total_effective: Number of effective members.
            present: Members present.
            represented: Members represented by proxy.

        Returns:
            A dictionary with ``valid``, ``percentage``, ``required_percentage``, ``total_votes``,
            ``total_effective`` and a display ``message``.
        """
        total_votes = present + represented
        required = 50.0 if assembly_type.upper() == "AGO" else 66.67
        if total_effective <= 0:
            return {
                "valid": True,
                "percentage": 100.0,
                "required_percentage": required,
                "total_votes": total_votes,
                "total_effective": 0,
                "message": I18nManager.tr("gov_quorum_none"),
            }

        percentage = (total_votes / total_effective) * 100.0
        valid = round(percentage, 2) >= required

        key = "gov_quorum_reached" if valid else "gov_quorum_missing"
        message = I18nManager.tr(key).format(percentage=f"{percentage:.1f}", required=f"{required:.1f}")

        return {
            "valid": valid,
            "percentage": round(percentage, 2),
            "required_percentage": required,
            "total_votes": total_votes,
            "total_effective": total_effective,
            "message": message,
        }

    @classmethod
    def check_publication_requirements(cls, assembly_type: str, resolutions: list[AssemblyResolution]) -> dict[str, Any]:
        """
        Tell whether the adopted resolutions require an electronic filing on JustAct (Belgian Official Gazette)
        or an update of the UBO register.

        Args:
            assembly_type: "AGO" or "AGE"; an AGE always requires a publication.
            resolutions: Resolutions adopted; their text is searched for keywords in the 4 languages
                (director, appointment, resignation, registered office...).

        Returns:
            A dictionary with ``gazette_required``, ``form`` (translated description of the JustAct filing, or the translated "None"),
            ``ubo_required`` and ``reasons`` (list of messages).
        """
        no_form = I18nManager.tr("gov_form_none")
        gazette_required = False
        form = no_form
        ubo_required = False
        reasons = []

        if assembly_type.upper() == "AGE":
            gazette_required = True
            form = I18nManager.tr("gov_form_statutes")
            reasons.append(I18nManager.tr("gov_reason_statutes"))

        for resolution in resolutions:
            text = (resolution.title + " " + resolution.description).lower()
            if _BOARD_KEYWORDS.search(text):
                gazette_required = True
                if form == no_form:
                    form = I18nManager.tr("gov_form_directors")
                ubo_required = True
                reasons.append(I18nManager.tr("gov_reason_board"))
            if _SEAT_KEYWORDS.search(text):
                gazette_required = True
                if form == no_form:
                    form = I18nManager.tr("gov_form_seat")
                reasons.append(I18nManager.tr("gov_reason_seat"))

        return {"gazette_required": gazette_required, "form": form, "ubo_required": ubo_required, "reasons": reasons}

    @classmethod
    def generate_pv_pdf(cls, assembly: GeneralAssembly, resolutions: list[AssemblyResolution], org_info: dict[str, Any], output_path: str | None = None) -> str:
        """
        Generate the official minutes (PV) of an assembly or board meeting as an A4 PDF.

        Args:
            assembly: The meeting.
            resolutions: Resolutions adopted during the meeting.
            org_info: Identity of the organization (``name`` and ``cbe_number`` keys, see
                ``core.utils.organization.get_organization_metadata``).
            output_path: Target file. By default the PDF is written to the ``documents`` folder of the
                active container, named ``<year>-PV_<type>_<date>.pdf``.

        Returns:
            The path of the created PDF.
        """
        doc_dir = SessionManager.get_path(DOCUMENTS_DIR)
        doc_dir.mkdir(parents=True, exist_ok=True)

        clean_type = assembly.assembly_type.upper().replace(" ", "_")
        filename = f"{assembly.meeting_date[:4]}-PV_{clean_type}_{assembly.meeting_date}.pdf"
        target_path = Path(output_path) if output_path else doc_dir / filename

        target_path.parent.mkdir(parents=True, exist_ok=True)

        org_name = str(org_info.get("name", I18nManager.tr("org_default_name")))
        pdf_title = I18nManager.tr("gov_pdf_doc_title").format(type=assembly.assembly_type, name=org_name)
        doc = SimpleDocTemplate(
            str(target_path), pagesize=A4, leftMargin=20 * mm, rightMargin=20 * mm, topMargin=20 * mm, bottomMargin=20 * mm, title=pdf_title
        )

        fonts = get_pdf_fonts()
        ink = colors.HexColor("#0f172a")
        green = colors.HexColor("#047857")
        grey = colors.HexColor("#64748b")
        base = getSampleStyleSheet()["Normal"]
        red = colors.HexColor("#b91c1c")
        text_style = ParagraphStyle("PvText", parent=base, fontName=fonts["main"], fontSize=10, leading=15, textColor=ink, spaceAfter=4)
        title_style = ParagraphStyle("PvTitle", parent=text_style, fontName=fonts["bold"], fontSize=16, leading=20, textColor=green, spaceAfter=10)
        meta_style = ParagraphStyle("PvMeta", parent=text_style, fontSize=9, leading=14, textColor=grey, spaceAfter=3)
        heading_style = ParagraphStyle("PvHeading", parent=text_style, fontName=fonts["bold"], fontSize=11, spaceBefore=20, spaceAfter=10)
        point_style = ParagraphStyle("PvPoint", parent=text_style, fontName=fonts["bold"], textColor=green, spaceBefore=8, spaceAfter=2)
        rejected_style = ParagraphStyle("PvPointRejected", parent=point_style, textColor=red)
        item_style = ParagraphStyle("PvItem", parent=text_style, fontSize=9, leading=12, leftIndent=12, spaceAfter=2)
        note_style = ParagraphStyle("PvNote", parent=item_style, fontName=fonts["italic"], textColor=grey)
        cell_style = ParagraphStyle("PvCell", parent=text_style, fontSize=9, leading=11, spaceAfter=0)
        header_cell_style = ParagraphStyle("PvHeaderCell", parent=cell_style, fontName=fonts["bold"], textColor=colors.white)

        # Official header
        header_text = I18nManager.tr("gov_pdf_header").format(cbe=org_info.get("cbe_number", "—"), date=assembly.meeting_date, location=assembly.location)
        elements: list[Any] = [
            Paragraph(escape(I18nManager.tr("gov_pdf_title").format(type=assembly.assembly_type.upper())), title_style),
            Paragraph(f"<b>{escape(org_name)}</b>", text_style),
            Paragraph(escape(header_text), meta_style),
        ]
        if assembly.convened_on:
            elements.append(Paragraph(escape(I18nManager.tr("gov_pdf_convened").format(date=assembly.convened_on)), meta_style))
        if assembly.start_time or assembly.end_time:
            times_text = I18nManager.tr("gov_pdf_times").format(start=assembly.start_time or "—", end=assembly.end_time or "—")
            elements.append(Paragraph(escape(times_text), meta_style))
        if assembly.chair or assembly.secretary:
            officers_text = I18nManager.tr("gov_pdf_officers").format(chair=assembly.chair or "—", secretary=assembly.secretary or "—")
            elements.append(Paragraph(escape(officers_text), meta_style))
        elements.append(Spacer(1, 8))

        # 1. Attendance and quorum
        elements.append(Paragraph(escape(I18nManager.tr("gov_pdf_attendance")), heading_style))
        members_text = I18nManager.tr("gov_pdf_members").format(present=assembly.members_present, represented=assembly.members_represented)
        elements.append(Paragraph(escape(members_text), text_style))
        elements.append(Paragraph(escape(I18nManager.tr("gov_pdf_body").format(body=assembly.body or "—")), text_style))
        registry_text = _code_text(_REGISTRY_STATUS_KEYS, assembly.registry_status)
        elements.append(Paragraph(escape(I18nManager.tr("gov_pdf_registry").format(status=registry_text)), text_style))
        if assembly.quorum_note:
            elements.append(Paragraph(escape(assembly.quorum_note), text_style))

        if assembly.attendees:
            rows = [[Paragraph(escape(I18nManager.tr(key)), header_cell_style) for key in ("gov_att_col_name", "gov_att_col_status", "gov_att_col_proxy")]]
            for attendee in assembly.attendees:
                rows.append(
                    [
                        Paragraph(escape(attendee.name), cell_style),
                        Paragraph(escape(_code_text(ATTENDANCE_KEYS, attendee.status)), cell_style),
                        Paragraph(escape(attendee.proxy or "—"), cell_style),
                    ]
                )
            attendance_table = Table(rows, colWidths=[doc.width * 0.45, doc.width * 0.25, doc.width * 0.30], repeatRows=1)
            attendance_table.setStyle(
                TableStyle(
                    [
                        ("BACKGROUND", (0, 0), (-1, 0), green),
                        ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#cbd5e1")),
                        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#f8fafc")]),
                        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                        ("TOPPADDING", (0, 0), (-1, -1), 5),
                        ("BOTTOMPADDING", (0, 0), (-1, -1), 5),
                    ]
                )
            )
            elements.append(Spacer(1, 8))
            elements.append(attendance_table)

        # 2. Resolutions
        elements.append(Paragraph(escape(I18nManager.tr("gov_pdf_resolutions")), heading_style))
        for number, resolution in enumerate(resolutions, 1):
            status_text = _code_text(RESOLUTION_STATUS_KEYS, resolution.status)
            resolution_text = I18nManager.tr("gov_pdf_resolution").format(number=number, title=resolution.title, status=status_text)
            elements.append(Paragraph(escape(resolution_text), rejected_style if resolution.status == RESOLUTION_REJECTED else point_style))
            elements.extend(_paragraphs(resolution.description, item_style, "• "))
            if resolution.votes_for + resolution.votes_against + resolution.abstentions > 0:
                votes_text = I18nManager.tr("gov_pdf_votes").format(
                    votes_for=resolution.votes_for, votes_against=resolution.votes_against, abstentions=resolution.abstentions
                )
                elements.append(Paragraph(escape(votes_text), item_style))
            majority_text = _code_text(MAJORITY_KEYS, resolution.majority)
            elements.append(Paragraph(escape(I18nManager.tr("gov_pdf_majority").format(majority=majority_text)), note_style))

        # 3. Closing and annexes
        if assembly.closing_note or assembly.annexes:
            elements.append(Paragraph(escape(I18nManager.tr("gov_pdf_closing")), heading_style))
            elements.extend(_paragraphs(assembly.closing_note, text_style))
            if assembly.annexes:
                elements.append(Paragraph(f"<b>{escape(I18nManager.tr('gov_pdf_annexes'))}</b>", text_style))
                for annex in assembly.annexes:
                    elements.append(Paragraph(f"• {escape(annex)}", item_style))

        # Signatures
        signatures = Table(
            [
                [
                    Paragraph(escape(I18nManager.tr("gov_pdf_for_bureau")), cell_style),
                    Paragraph(escape(I18nManager.tr("gov_pdf_for_assembly")), cell_style),
                ],
                ["", ""],
            ],
            colWidths=[doc.width / 2, doc.width / 2],
            rowHeights=[16, 60],
        )
        elements.append(KeepTogether([Paragraph(escape(I18nManager.tr("gov_pdf_signatures")), heading_style), signatures]))

        doc.build(elements, canvasmaker=NumberedCanvas)
        return str(target_path)


    @classmethod
    def get_default_agenda(cls, kind: str) -> list[AgendaItem]:
        """
        Propose the agenda matching the nature of a meeting, with titles in the active language.

        Args:
            kind: Nature of the meeting (``ago``, ``age``, ``ca`` or ``bureau``).
        """
        previous = AgendaItem(I18nManager.tr("gov_agenda_previous_minutes"), POINT_OTHER)
        misc = AgendaItem(I18nManager.tr("gov_agenda_misc"), POINT_OTHER)
        if kind == KIND_AGO:
            return [
                previous,
                AgendaItem(I18nManager.tr("gov_agenda_accounts"), POINT_ACCOUNTS),
                AgendaItem(I18nManager.tr("gov_agenda_budget"), POINT_BUDGET),
                AgendaItem(I18nManager.tr("gov_agenda_discharge"), POINT_DISCHARGE),
                AgendaItem(I18nManager.tr("gov_agenda_appointments"), POINT_APPOINTMENTS),
                misc,
            ]
        if kind == KIND_AGE:
            return [AgendaItem(I18nManager.tr("gov_agenda_articles"), POINT_ARTICLES)]
        return [previous, AgendaItem(I18nManager.tr("gov_agenda_finances"), POINT_OTHER), misc]

    @classmethod
    def get_member_emails(cls, members: list[dict[str, Any]]) -> list[str]:
        """Return the distinct e-mail addresses of the members, in register order."""
        emails: list[str] = []
        known: set[str] = set()
        for member in members:
            email = str(member.get("email", "")).strip()
            if "@" in email and email.lower() not in known:
                known.add(email.lower())
                emails.append(email)
        return emails

    @classmethod
    def load_convocations(cls) -> list[Convocation]:
        """Load the convocations sent for the active container."""
        data = read_session_json(CONVOCATIONS_FILE, [])
        if not isinstance(data, list):
            return []
        return [Convocation.from_dict(item) for item in data if isinstance(item, dict)]

    @classmethod
    def save_convocations(cls, convocations: list[Convocation]) -> bool:
        """Write the convocations of the active container. Return False on failure."""
        return write_session_json(CONVOCATIONS_FILE, [convocation.to_dict() for convocation in convocations])

    @classmethod
    def load_voting_rules(cls) -> dict[str, VotingRule]:
        """Load the voting rule of every kind of agenda point; the defaults fill what is not stored."""
        rules = {kind: VotingRule.from_dict(rule.to_dict()) for kind, rule in DEFAULT_VOTING_RULES.items()}
        data = read_session_json(VOTING_RULES_FILE, {})
        if isinstance(data, dict):
            for kind in rules:
                stored = data.get(kind)
                if isinstance(stored, dict):
                    rules[kind] = VotingRule.from_dict(stored)
        return rules

    @classmethod
    def save_voting_rules(cls, rules: dict[str, VotingRule]) -> bool:
        """Write the voting rules of the active container. Return False on failure."""
        return write_session_json(VOTING_RULES_FILE, {kind: rule.to_dict() for kind, rule in rules.items()})

    @classmethod
    def count_attendance(cls, attendees: list[Attendee]) -> dict[str, int]:
        """
        Count the attendees by attendance code, among the members entitled to vote.

        When nobody in the list is entitled to vote, the whole list is counted, as in ``calculate_member_stats``.
        """
        voters = [attendee for attendee in attendees if attendee.role == ROLE_EFFECTIVE or attendee.role in BOARD_ROLES]
        counted = voters or attendees
        return {code: sum(1 for attendee in counted if attendee.status == code) for code in ATTENDANCE_KEYS}

    @classmethod
    def is_quorum_reached(cls, required_percentage: float, total_effective: int, attending: int) -> bool:
        """Tell whether the members present or represented reach the required share of the effective members."""
        if required_percentage <= 0 or total_effective <= 0:
            return True
        return round(attending * 100.0 / total_effective, 2) >= required_percentage

    @classmethod
    def evaluate_vote(cls, majority: str, votes_for: int, votes_against: int) -> bool:
        """
        Tell whether the votes reach the required majority.

        Abstentions are not counted, which is the default of the Code of Companies and Associations;
        the articles may provide otherwise. Integer arithmetic avoids any rounding issue.
        """
        if votes_for <= 0:
            return False
        cast = votes_for + votes_against
        if majority == MAJORITY_UNANIMITY:
            return votes_against == 0
        if majority == MAJORITY_TWO_THIRDS:
            return votes_for * 3 >= cast * 2
        if majority == MAJORITY_FOUR_FIFTHS:
            return votes_for * 5 >= cast * 4
        return votes_for > votes_against

    @classmethod
    def get_vote_outcome(cls, rule: VotingRule, votes_for: int, votes_against: int, abstentions: int, total_effective: int, attending: int) -> str:
        """
        Return the outcome code of an agenda point.

        A point without any vote, or voted without the required quorum, is ``postponed``. Otherwise it is
        ``approved`` when the votes reach the majority of the rule and ``rejected`` when they do not.
        """
        if votes_for + votes_against + abstentions <= 0:
            return RESOLUTION_POSTPONED
        if not cls.is_quorum_reached(rule.quorum, total_effective, attending):
            return RESOLUTION_POSTPONED
        return RESOLUTION_APPROVED if cls.evaluate_vote(rule.majority, votes_for, votes_against) else RESOLUTION_REJECTED

    @classmethod
    def load_governance_acts(cls) -> list[dict[str, Any]]:
        """
        Load the register of governance acts of the active container.

        An act is a dictionary with the keys ``kind``, ``date``, ``body``, ``file_name``, ``status``
        and ``resolutions``. The ``kind`` is a code (``ago``, ``age``, ``ca`` or ``bureau``) and the
        ``status`` is a code (``signed``, ``awaiting_signature`` or ``to_publish``).
        """
        path = SessionManager.get_path(GOVERNANCE_FILE)
        if path.exists():
            try:
                with open(path, encoding="utf-8") as f:
                    data = json.load(f)
                    if isinstance(data, list):
                        return data
            except Exception as err:
                SessionManager.get_logger().warning(f"Cannot read {GOVERNANCE_FILE}: {err}")
        return []

    @classmethod
    def save_governance_acts(cls, acts: list[dict[str, Any]]) -> bool:
        """Write the register of governance acts. Return False on failure."""
        path = SessionManager.get_path(GOVERNANCE_FILE)
        try:
            with open(path, "w", encoding="utf-8") as f:
                json.dump(acts, f, indent=2, ensure_ascii=False)
            return True
        except Exception as err:
            SessionManager.get_logger().error(f"Cannot write {GOVERNANCE_FILE}: {err}")
            return False
