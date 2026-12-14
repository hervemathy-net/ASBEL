"""
GovernanceManager — General assemblies, quorum and official minutes (Belgian Code of Companies and Associations)
Copyright (C) 2026 Hervé Mathy - GNU GPLv3
"""

import json
from pathlib import Path
from typing import Any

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

# Text printed in the minutes PDF (still in French) for each stored status code.
_REGISTRY_STATUS_TEXTS = {
    REGISTRY_TO_FILE: "À déposer",
    REGISTRY_FILED: "Déposé",
    REGISTRY_NOT_REQUIRED: "Non requis",
}
_RESOLUTION_STATUS_TEXTS = {
    RESOLUTION_APPROVED: "Approuvée",
    RESOLUTION_REJECTED: "Rejetée",
    RESOLUTION_POSTPONED: "Reportée",
}
_MAJORITY_TEXTS = {
    MAJORITY_UNANIMITY: "Unanimité",
    MAJORITY_SIMPLE: "Majorité simple",
    MAJORITY_TWO_THIRDS: "Deux tiers",
}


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
                "message": "Aucun membre effectif enregistré (Quorum réputé atteint).",
            }

        percentage = (total_votes / total_effective) * 100.0
        valid = percentage >= required

        message = (
            f"Quorum atteint ({percentage:.1f}% des membres effectifs présents ou représentés)."
            if valid
            else f"Quorum insuffisant ({percentage:.1f}% présents/représentés sur {required:.1f}% requis)."
        )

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
        Tell whether the adopted resolutions require a filing at the registry (Belgian Official Gazette)
        or an update of the UBO register.

        Args:
            assembly_type: "AGO" or "AGE"; an AGE always requires a publication.
            resolutions: Resolutions adopted; their text is searched for keywords (director, appointment,
                resignation, registered office...).

        Returns:
            A dictionary with ``gazette_required``, ``form`` (name of the form to file, "Aucun" if none),
            ``ubo_required`` and ``reasons`` (list of messages).
        """
        gazette_required = False
        form = "Aucun"
        ubo_required = False
        reasons = []

        if assembly_type.upper() == "AGE":
            gazette_required = True
            form = "Formulaire I (Statuts / Siège / Dissolution)"
            reasons.append("Modification des statuts ou objet de l'ASBL")

        for resolution in resolutions:
            text = (resolution.title + " " + resolution.description).lower()
            if any(keyword in text for keyword in ["administrateur", "nomination", "démission", "demission", "conseil"]):
                gazette_required = True
                if form == "Aucun":
                    form = "Formulaire II (Administrateurs / Représentation)"
                ubo_required = True
                reasons.append("Changement dans la composition du Conseil d'Administration")
            if any(keyword in text for keyword in ["siège", "siege", "adresse"]):
                gazette_required = True
                if form == "Aucun":
                    form = "Formulaire I (Modification de siège)"
                reasons.append("Modification de l'adresse du siège social")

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
        pdf.setTitle(f"PV {assembly.assembly_type} - {org_info.get('name', 'ASBL')}")

        # Official header
        fonts = get_pdf_fonts()
        pdf.setFont(fonts["bold"], 16)
        pdf.setFillColor(HexColor("#047857"))
        pdf.drawString(20 * mm, 275 * mm, f"PROCÈS-VERBAL — {assembly.assembly_type.upper()}")

        pdf.setFont(fonts["bold"], 11)
        pdf.setFillColor(HexColor("#0f172a"))
        pdf.drawString(20 * mm, 265 * mm, str(org_info.get("name", "Votre ASBL")))

        pdf.setFont(fonts["main"], 9)
        pdf.setFillColor(HexColor("#64748b"))
        pdf.drawString(20 * mm, 259 * mm, f"BCE : {org_info.get('cbe_number', '—')} | Date séance : {assembly.meeting_date} | Lieu : {assembly.location}")

        pdf.setStrokeColor(HexColor("#e2e8f0"))
        pdf.setLineWidth(1)
        pdf.line(20 * mm, 254 * mm, 190 * mm, 254 * mm)

        # 1. Attendance and quorum
        y = 244 * mm
        pdf.setFont(fonts["bold"], 11)
        pdf.setFillColor(HexColor("#0f172a"))
        pdf.drawString(20 * mm, y, "1. Présences et Constatation du Quorum")
        y -= 6 * mm

        pdf.setFont(fonts["main"], 10)
        pdf.drawString(20 * mm, y, f"Membres présents : {assembly.members_present}  |  Membres représentés : {assembly.members_represented}")
        y -= 6 * mm
        pdf.drawString(20 * mm, y, f"Organe / Participants : {assembly.body or '—'}")
        y -= 6 * mm
        registry_text = _REGISTRY_STATUS_TEXTS.get(assembly.registry_status, assembly.registry_status)
        pdf.drawString(20 * mm, y, f"Statut publication Greffe / Moniteur : {registry_text}")
        y -= 12 * mm

        # 2. Resolutions
        pdf.setFont(fonts["bold"], 11)
        pdf.drawString(20 * mm, y, "2. Résolutions Adoptées")
        y -= 8 * mm

        for number, resolution in enumerate(resolutions, 1):
            if y < 40 * mm:
                pdf.showPage()
                y = 270 * mm

            pdf.setFont(fonts["bold"], 10)
            pdf.setFillColor(HexColor("#047857"))
            status_text = _RESOLUTION_STATUS_TEXTS.get(resolution.status, resolution.status)
            pdf.drawString(20 * mm, y, f"Résolution N°{number} : {resolution.title} ({status_text})")
            y -= 5 * mm

            pdf.setFont(fonts["main"], 9)
            pdf.setFillColor(HexColor("#0f172a"))
            for line in resolution.description.split("\n"):
                if line.strip():
                    pdf.drawString(24 * mm, y, f"• {line.strip()}")
                    y -= 4.5 * mm

            pdf.setFont(fonts["italic"], 9)
            pdf.setFillColor(HexColor("#64748b"))
            majority_text = _MAJORITY_TEXTS.get(resolution.majority, resolution.majority)
            pdf.drawString(24 * mm, y, f"Majorité : {majority_text}")
            y -= 7 * mm

        # Signatures
        if y < 50 * mm:
            pdf.showPage()
            y = 270 * mm

        y -= 10 * mm
        pdf.setFont(fonts["bold"], 10)
        pdf.setFillColor(HexColor("#0f172a"))
        pdf.drawString(20 * mm, y, "Signatures des Administrateurs / Scrutateurs :")
        y -= 20 * mm

        pdf.setFont(fonts["main"], 9)
        pdf.drawString(25 * mm, y, "Pour le Bureau :")
        pdf.drawString(120 * mm, y, "Pour l'Assemblée :")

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
