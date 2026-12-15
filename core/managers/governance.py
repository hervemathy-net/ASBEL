"""
GovernanceManager — General assemblies, quorum and official minutes (Belgian Code of Companies and Associations)
Copyright (C) 2026 Hervé Mathy - GNU GPLv3
"""

import json
import re
from pathlib import Path
from typing import Any

from core.managers.i18n import I18nManager
from core.managers.session import SessionManager
from core.models.governance import (
    MAJORITY_SIMPLE,
    MAJORITY_TWO_THIRDS,
    MAJORITY_UNANIMITY,
    REGISTRY_FILED,
    REGISTRY_NOT_REQUIRED,
    REGISTRY_TO_FILE,
    RESOLUTION_APPROVED,
    RESOLUTION_POSTPONED,
    RESOLUTION_REJECTED,
    AssemblyResolution,
    GeneralAssembly,
)
from core.models.member import BOARD_ROLES, ROLE_ASSOCIATE, ROLE_EFFECTIVE
from core.utils.filenames import DOCUMENTS_DIR, GOVERNANCE_FILE
from core.utils.pdf_fonts import get_pdf_fonts

# Translation key of the text printed in the minutes PDF for each stored code.
_REGISTRY_STATUS_KEYS = {
    REGISTRY_TO_FILE: "gov_pdf_registry_to_file",
    REGISTRY_FILED: "gov_pdf_registry_filed",
    REGISTRY_NOT_REQUIRED: "gov_pdf_registry_not_required",
}
_RESOLUTION_STATUS_KEYS = {
    RESOLUTION_APPROVED: "gov_pdf_resolution_approved",
    RESOLUTION_REJECTED: "gov_pdf_resolution_rejected",
    RESOLUTION_POSTPONED: "gov_pdf_resolution_postponed",
}
_MAJORITY_KEYS = {
    MAJORITY_UNANIMITY: "gov_pdf_majority_unanimity",
    MAJORITY_SIMPLE: "gov_pdf_majority_simple",
    MAJORITY_TWO_THIRDS: "gov_pdf_majority_two_thirds",
}


# Keywords of the 4 languages (FR, NL, DE, EN) searched in the text of a resolution, matched in lower case.
_BOARD_KEYWORDS = re.compile(
    r"administrateur|nomination|démission|demission|conseil"
    r"|bestuurder|benoeming|ontslag|raad van bestuur"
    r"|verwalter|ernennung|rücktritt|ruecktritt|verwaltungsrat"
    r"|director|appointment|resignation|\bboard\b"
)
_SEAT_KEYWORDS = re.compile(
    r"siège|siege|adres|zetel|gesellschaftssitz|\bsitz\b|address|registered office|headquarters"
)


def _code_text(keys: dict[str, str], code: str) -> str:
    """Return the translated text of a stored code, or the code itself when unknown."""
    key = keys.get(code)
    return I18nManager.tr(key) if key else code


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
        valid = percentage >= required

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

        from reportlab.lib.colors import HexColor
        from reportlab.lib.pagesizes import A4
        from reportlab.lib.units import mm
        from reportlab.pdfgen import canvas

        pdf = canvas.Canvas(str(target_path), pagesize=A4)
        org_name = str(org_info.get("name", I18nManager.tr("org_default_name")))
        pdf.setTitle(I18nManager.tr("gov_pdf_doc_title").format(type=assembly.assembly_type, name=org_name))

        # Official header
        fonts = get_pdf_fonts()
        pdf.setFont(fonts["bold"], 16)
        pdf.setFillColor(HexColor("#047857"))
        pdf.drawString(20 * mm, 275 * mm, I18nManager.tr("gov_pdf_title").format(type=assembly.assembly_type.upper()))

        pdf.setFont(fonts["bold"], 11)
        pdf.setFillColor(HexColor("#0f172a"))
        pdf.drawString(20 * mm, 265 * mm, org_name)

        pdf.setFont(fonts["main"], 9)
        pdf.setFillColor(HexColor("#64748b"))
        header_text = I18nManager.tr("gov_pdf_header").format(
            cbe=org_info.get("cbe_number", "—"), date=assembly.meeting_date, location=assembly.location
        )
        pdf.drawString(20 * mm, 259 * mm, header_text)

        pdf.setStrokeColor(HexColor("#e2e8f0"))
        pdf.setLineWidth(1)
        pdf.line(20 * mm, 254 * mm, 190 * mm, 254 * mm)

        # 1. Attendance and quorum
        y = 244 * mm
        pdf.setFont(fonts["bold"], 11)
        pdf.setFillColor(HexColor("#0f172a"))
        pdf.drawString(20 * mm, y, I18nManager.tr("gov_pdf_attendance"))
        y -= 6 * mm

        pdf.setFont(fonts["main"], 10)
        members_text = I18nManager.tr("gov_pdf_members").format(
            present=assembly.members_present, represented=assembly.members_represented
        )
        pdf.drawString(20 * mm, y, members_text)
        y -= 6 * mm
        pdf.drawString(20 * mm, y, I18nManager.tr("gov_pdf_body").format(body=assembly.body or "—"))
        y -= 6 * mm
        registry_text = _code_text(_REGISTRY_STATUS_KEYS, assembly.registry_status)
        pdf.drawString(20 * mm, y, I18nManager.tr("gov_pdf_registry").format(status=registry_text))
        y -= 12 * mm

        # 2. Resolutions
        pdf.setFont(fonts["bold"], 11)
        pdf.drawString(20 * mm, y, I18nManager.tr("gov_pdf_resolutions"))
        y -= 8 * mm

        for number, resolution in enumerate(resolutions, 1):
            if y < 40 * mm:
                pdf.showPage()
                y = 270 * mm

            pdf.setFont(fonts["bold"], 10)
            pdf.setFillColor(HexColor("#047857"))
            status_text = _code_text(_RESOLUTION_STATUS_KEYS, resolution.status)
            resolution_text = I18nManager.tr("gov_pdf_resolution").format(number=number, title=resolution.title, status=status_text)
            pdf.drawString(20 * mm, y, resolution_text)
            y -= 5 * mm

            pdf.setFont(fonts["main"], 9)
            pdf.setFillColor(HexColor("#0f172a"))
            for line in resolution.description.split("\n"):
                if line.strip():
                    pdf.drawString(24 * mm, y, f"• {line.strip()}")
                    y -= 4.5 * mm

            pdf.setFont(fonts["italic"], 9)
            pdf.setFillColor(HexColor("#64748b"))
            majority_text = _code_text(_MAJORITY_KEYS, resolution.majority)
            pdf.drawString(24 * mm, y, I18nManager.tr("gov_pdf_majority").format(majority=majority_text))
            y -= 7 * mm

        # Signatures
        if y < 50 * mm:
            pdf.showPage()
            y = 270 * mm

        y -= 10 * mm
        pdf.setFont(fonts["bold"], 10)
        pdf.setFillColor(HexColor("#0f172a"))
        pdf.drawString(20 * mm, y, I18nManager.tr("gov_pdf_signatures"))
        y -= 20 * mm

        pdf.setFont(fonts["main"], 9)
        pdf.drawString(25 * mm, y, I18nManager.tr("gov_pdf_for_bureau"))
        pdf.drawString(120 * mm, y, I18nManager.tr("gov_pdf_for_assembly"))

        pdf.save()
        return str(target_path)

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
