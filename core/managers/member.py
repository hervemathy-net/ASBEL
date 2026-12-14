"""
MemberManager — Member register, dues follow-up and the related legal documents
ASB€L v0.7.64
Copyright (C) 2026 Hervé Mathy - GNU GPLv3
"""

import datetime
import json
import logging
from decimal import Decimal
from pathlib import Path
from typing import Any

from core.managers.i18n import I18nManager
from core.managers.session import SessionManager
from core.models.member import BOARD_ROLES, DUES_DUE, DUES_PAID, DUES_PENDING, ROLE_EFFECTIVE, Member
from core.utils.filenames import MEMBERS_FILE
from core.utils.organization import get_organization_metadata
from core.utils.pdf_fonts import get_pdf_fonts

try:
    from reportlab.lib.colors import HexColor
    from reportlab.lib.pagesizes import A4
    from reportlab.lib.units import mm
    from reportlab.pdfgen import canvas

    REPORTLAB_AVAILABLE = True
except ImportError:
    REPORTLAB_AVAILABLE = False

logger = logging.getLogger("ASBEL.MemberManager")


def _role_label(role: str) -> str:
    """Return the French label of a stored role code (the PDF documents are written in French)."""
    label = I18nManager.tr(f"mb_role_{role}", "fr")
    return label if label != f"mb_role_{role}" else str(role)


class MemberManager:
    """
    Business logic of the member register: persistence, statistics on members and dues, and
    generation of the official register (PDF) and of the individual dues call (PDF).
    """

    @classmethod
    def get_members_file_path(cls) -> Path:
        """Return the path of the member register of the active container."""
        return SessionManager.get_path(MEMBERS_FILE)

    @classmethod
    def load_members(cls) -> list[Member]:
        """Load the member register (an empty list when the file is missing or unreadable)."""
        path = cls.get_members_file_path()
        members = []
        if path.exists():
            try:
                with open(path, encoding="utf-8") as f:
                    raw_data = json.load(f)
                    if isinstance(raw_data, list):
                        members.extend(Member.from_dict(item) for item in raw_data)
            except Exception as err:
                logger.warning(f"Cannot read {MEMBERS_FILE}: {err}")
        return members

    @classmethod
    def save_members(cls, members: list[Member]):
        """Write the member register (``Member`` objects or plain dictionaries)."""
        path = cls.get_members_file_path()
        try:
            data = [m.to_dict() if isinstance(m, Member) else m for m in members]
            with open(path, "w", encoding="utf-8") as f:
                json.dump(data, f, indent=2, ensure_ascii=False)
        except Exception as err:
            logger.error(f"Cannot write {MEMBERS_FILE}: {err}")

    @classmethod
    def add_member(cls, member: Member) -> Member:
        """Append a member to the register and return it."""
        members = cls.load_members()
        members.append(member)
        cls.save_members(members)
        logger.info(f"Member added: {member.name} ({member.member_type})")
        return member

    @classmethod
    def update_member(cls, index: int, member: Member) -> bool:
        """Replace the member at ``index``. Return False when the index is out of range."""
        members = cls.load_members()
        if 0 <= index < len(members):
            members[index] = member
            cls.save_members(members)
            logger.info(f"Member updated (index {index}): {member.name}")
            return True
        return False

    @classmethod
    def delete_member(cls, index: int) -> Member | None:
        """Remove and return the member at ``index``, or None when the index is out of range."""
        members = cls.load_members()
        if 0 <= index < len(members):
            removed = members.pop(index)
            cls.save_members(members)
            logger.info(f"Member deleted: {removed.name}")
            return removed
        return None

    @classmethod
    def calculate_stats(cls) -> dict[str, Any]:
        """
        Count the members by status and total the dues.

        A member is an effective member when its role is "effective", a director when its role is
        one of the board roles, and an associate member otherwise. Dues are collected when the
        status is "paid", and pending when it is "pending" or "due".

        Returns:
            A dictionary with ``total_members``, ``effective_count``, ``associate_count``,
            ``director_count``, ``dues_collected`` and ``dues_pending`` (``Decimal``).
        """
        members = cls.load_members()
        effective_count = 0
        associate_count = 0
        director_count = 0

        dues_collected = Decimal("0.00")
        dues_pending = Decimal("0.00")

        for member in members:
            member_type = str(member.member_type)
            if member_type == ROLE_EFFECTIVE:
                effective_count += 1
            elif member_type in BOARD_ROLES:
                director_count += 1
            else:
                associate_count += 1

            amount = member.dues_amount if isinstance(member.dues_amount, Decimal) else Decimal(str(member.dues_amount or 0))
            status = str(member.dues_status)
            if status == DUES_PAID:
                dues_collected += amount
            elif status in (DUES_PENDING, DUES_DUE):
                dues_pending += amount

        return {
            "total_members": len(members),
            "effective_count": effective_count,
            "associate_count": associate_count,
            "director_count": director_count,
            "dues_collected": dues_collected,
            "dues_pending": dues_pending,
        }

    @classmethod
    def generate_official_register_pdf(cls, output_path: str) -> str:
        """
        Generate the official member register (A4 portrait PDF) required by Belgian law.

        A plain text file is written instead when ReportLab is not installed.

        Args:
            output_path: Path of the file to create.

        Returns:
            The path of the created file.
        """
        members = cls.load_members()
        org = get_organization_metadata()
        out_path = Path(output_path).resolve()
        out_path.parent.mkdir(parents=True, exist_ok=True)

        if not REPORTLAB_AVAILABLE:
            content = f"Registre Officiel des Membres — ASBL {org['name']}\nTotal membres: {len(members)}\n"
            with open(out_path, "w", encoding="utf-8") as f:
                f.write(content)
            return str(out_path)

        pdf = canvas.Canvas(str(out_path), pagesize=A4)
        page_width, page_height = A4

        # Header
        pdf.setFillColor(HexColor("#047857"))
        pdf.rect(0, page_height - 35 * mm, page_width, 35 * mm, fill=1, stroke=0)
        pdf.setFillColor(HexColor("#ffffff"))
        fonts = get_pdf_fonts()
        pdf.setFont(fonts["bold"], 16)
        pdf.drawString(15 * mm, page_height - 16 * mm, f"REGISTRE OFFICIEL DES MEMBRES — {org['name'].upper()}")
        pdf.setFont(fonts["main"], 9)
        pdf.drawString(15 * mm, page_height - 24 * mm, f"N° BCE: {org['cbe_number']} | Conforme à la Loi sur les ASBL (AR/CSA)")

        # Meta information
        y = page_height - 45 * mm
        pdf.setFillColor(HexColor("#0f172a"))
        pdf.setFont(fonts["bold"], 11)
        pdf.drawString(15 * mm, y, f"Registre mis à jour le : {datetime.date.today().strftime('%d/%m/%Y')} | Total : {len(members)} membre(s)")

        # Table header
        y -= 10 * mm
        pdf.setFillColor(HexColor("#f1f5f9"))
        pdf.rect(15 * mm, y - 2 * mm, page_width - 30 * mm, 7 * mm, fill=1, stroke=0)
        pdf.setFillColor(HexColor("#334155"))
        pdf.setFont(fonts["bold"], 9)
        pdf.drawString(18 * mm, y, "Nom et Prénom")
        pdf.drawString(70 * mm, y, "Qualité")
        pdf.drawString(110 * mm, y, "E-mail / Contact")
        pdf.drawString(160 * mm, y, "Admission")

        y -= 8 * mm
        for member in members:
            if y < 20 * mm:
                pdf.showPage()
                y = page_height - 20 * mm

            pdf.setFillColor(HexColor("#0f172a"))
            pdf.setFont(fonts["main"], 8.5)
            pdf.drawString(18 * mm, y, str(member.name)[:25])
            pdf.drawString(70 * mm, y, _role_label(member.member_type)[:20])
            pdf.setFont(fonts["mono"], 8)
            pdf.drawString(110 * mm, y, str(member.email or member.phone or "—")[:25])
            pdf.drawString(160 * mm, y, str(member.admission_date))

            pdf.setStrokeColor(HexColor("#e2e8f0"))
            pdf.setLineWidth(0.5)
            pdf.line(15 * mm, y - 2 * mm, page_width - 15 * mm, y - 2 * mm)
            y -= 7 * mm

        pdf.save()
        logger.info(f"Official member register PDF generated: {out_path.name}")
        return str(out_path)

    @classmethod
    def generate_dues_call_pdf(cls, member: Member, output_path: str) -> str:
        """
        Generate the individual dues call letter of a member (A4 portrait PDF) with the bank details.

        A plain text file is written instead when ReportLab is not installed.

        Args:
            member: Member the letter is addressed to.
            output_path: Path of the file to create.

        Returns:
            The path of the created file.
        """
        org = get_organization_metadata()
        out_path = Path(output_path).resolve()
        out_path.parent.mkdir(parents=True, exist_ok=True)

        if not REPORTLAB_AVAILABLE:
            content = f"Appel de Cotisation — {member.name}\nMontant: {member.dues_amount} €\nIBAN: {org['iban']}\n"
            with open(out_path, "w", encoding="utf-8") as f:
                f.write(content)
            return str(out_path)

        pdf = canvas.Canvas(str(out_path), pagesize=A4)
        page_width, page_height = A4

        # Header
        pdf.setFillColor(HexColor("#047857"))
        pdf.rect(0, page_height - 30 * mm, page_width, 30 * mm, fill=1, stroke=0)
        pdf.setFillColor(HexColor("#ffffff"))
        fonts = get_pdf_fonts()
        pdf.setFont(fonts["bold"], 16)
        pdf.drawString(15 * mm, page_height - 15 * mm, f"APPEL DE COTISATION ANNUELLE {org['year']}")
        pdf.setFont(fonts["main"], 9)
        pdf.drawString(15 * mm, page_height - 22 * mm, f"{org['name']} — N° BCE : {org['cbe_number']}")

        # Addressee
        y = page_height - 50 * mm
        pdf.setFillColor(HexColor("#0f172a"))
        pdf.setFont(fonts["bold"], 12)
        pdf.drawString(15 * mm, y, f"À l'attention de : {member.name}")
        pdf.setFont(fonts["main"], 10)
        if member.address:
            y -= 5 * mm
            pdf.drawString(15 * mm, y, member.address)

        # Body of the letter
        y -= 15 * mm
        pdf.setFont(fonts["main"], 10)
        pdf.drawString(15 * mm, y, f"Madame, Monsieur, Cher Membre ({_role_label(member.member_type)}),")
        y -= 8 * mm
        pdf.drawString(15 * mm, y, f"Nous vous prions de bien vouloir trouver ci-dessous le détail de votre cotisation annuelle pour l'exercice {org['year']}.")

        y -= 12 * mm
        pdf.setFillColor(HexColor("#f8fafc"))
        pdf.rect(15 * mm, y - 10 * mm, page_width - 30 * mm, 15 * mm, fill=1, stroke=1)
        pdf.setFillColor(HexColor("#047857"))
        pdf.setFont(fonts["mono_bold"], 11)
        pdf.drawString(20 * mm, y, f"Montant de la Cotisation : {member.dues_amount:.2f} €")
        pdf.setFont(fonts["mono"], 9)
        pdf.setFillColor(HexColor("#334155"))
        pdf.drawString(20 * mm, y - 6 * mm, f"Compte Bancaire (IBAN) : {org['iban']}")

        pdf.save()
        logger.info(f"Dues call PDF generated for {member.name}: {out_path.name}")
        return str(out_path)
