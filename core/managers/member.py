"""
MemberManager — Gestionnaire Métier du Registre des Membres et Cotisations
ASB€L v0.7.64
Copyright (C) 2026 Hervé Mathy - GNU GPLv3
"""

import os, json, datetime, logging
from pathlib import Path
from decimal import Decimal, ROUND_HALF_UP
from typing import List, Dict, Any, Optional

from core.storage.session import SessionManager
from core.models.membre import MembreASBL

try:
    from reportlab.lib.pagesizes import A4
    from reportlab.lib.units import mm
    from reportlab.pdfgen import canvas
    from reportlab.lib.colors import HexColor
    REPORTLAB_AVAILABLE = True
except ImportError:
    REPORTLAB_AVAILABLE = False

logger = logging.getLogger("ASBEL.MemberManager")

class MemberManager:
    """
    Gestionnaire centralisé du Registre Officiel des Membres, du suivi des cotisations,
    de l'exportation des contacts et de la génération des documents légaux (Registre PDF et Appel de cotisations).
    """

    @classmethod
    def get_members_file_path(cls) -> Path:
        return SessionManager.get_path("membres.json")

    @classmethod
    def load_members(cls) -> List[MembreASBL]:
        p = cls.get_members_file_path()
        members = []
        if p.exists():
            try:
                with open(p, "r", encoding="utf-8") as f:
                    raw_data = json.load(f)
                    if isinstance(raw_data, list):
                        for item in raw_data:
                            members.append(MembreASBL.from_dict(item))
            except Exception as err:
                logger.warning(f"Impossible de lire membres.json : {err}")
        return members

    @classmethod
    def save_members(cls, members: List[MembreASBL]):
        p = cls.get_members_file_path()
        try:
            data = [m.to_dict() if isinstance(m, MembreASBL) else m for m in members]
            with open(p, "w", encoding="utf-8") as f:
                json.dump(data, f, indent=2, ensure_ascii=False)
        except Exception as err:
            logger.error(f"Erreur d'écriture membres.json : {err}")

    @classmethod
    def add_member(cls, member: MembreASBL) -> MembreASBL:
        members = cls.load_members()
        members.append(member)
        cls.save_members(members)
        logger.info(f"Nouveau membre ajouté : {member.nom} ({member.qualite})")
        return member

    @classmethod
    def update_member(cls, index: int, member: MembreASBL) -> bool:
        members = cls.load_members()
        if 0 <= index < len(members):
            members[index] = member
            cls.save_members(members)
            logger.info(f"Membre mis à jour (index {index}) : {member.nom}")
            return True
        return False

    @classmethod
    def delete_member(cls, index: int) -> Optional[MembreASBL]:
        members = cls.load_members()
        if 0 <= index < len(members):
            removed = members.pop(index)
            cls.save_members(members)
            logger.info(f"Membre supprimé : {removed.nom}")
            return removed
        return None

    @classmethod
    def calculate_stats(cls) -> Dict[str, Any]:
        members = cls.load_members()
        tot_members = len(members)
        nb_effectifs = 0
        nb_adherents = 0
        nb_admins = 0

        tot_paye = Decimal("0.00")
        tot_a_payer = Decimal("0.00")

        for m in members:
            q_str = str(m.qualite).lower()
            if "effectif" in q_str:
                nb_effectifs += 1
            elif "admin" in q_str or "bureau" in q_str:
                nb_admins += 1
            else:
                nb_adherents += 1

            amt = m.cotisation_montant if isinstance(m.cotisation_montant, Decimal) else Decimal(str(m.cotisation_montant or 0))
            st_str = str(m.statut_cotisation).lower()
            if "payé" in st_str or "conforme" in st_str:
                tot_paye += amt
            elif "attente" in st_str or "payer" in st_str:
                tot_a_payer += amt

        return {
            "total_membres": tot_members,
            "nb_effectifs": nb_effectifs,
            "nb_adherents": nb_adherents,
            "nb_administrateurs": nb_admins,
            "total_cotisations_encaissees": tot_paye,
            "total_cotisations_en_attente": tot_a_payer
        }

    @classmethod
    def generate_official_register_pdf(cls, output_path: str) -> str:
        """
        Génère le Registre Officiel des Membres (PDF A4 Portrait) conforme aux obligations légales belges.
        """
        from core.utils.helpers import get_asbl_metadata
        members = cls.load_members()
        asbl_info = get_asbl_metadata()
        out_p = Path(output_path).resolve()
        out_p.parent.mkdir(parents=True, exist_ok=True)

        if not REPORTLAB_AVAILABLE:
            content = f"Registre Officiel des Membres — ASBL {asbl_info['nom']}\nTotal membres: {len(members)}\n"
            with open(out_p, "w", encoding="utf-8") as f:
                f.write(content)
            return str(out_p)

        c = canvas.Canvas(str(out_p), pagesize=A4)
        W, H = A4
        
        # Header
        c.setFillColor(HexColor("#047857"))
        c.rect(0, H - 35 * mm, W, 35 * mm, fill=1, stroke=0)
        c.setFillColor(HexColor("#ffffff"))
        c.setFont("Helvetica-Bold", 16)
        c.drawString(15 * mm, H - 16 * mm, f"REGISTRE OFFICIEL DES MEMBRES — {asbl_info['nom'].upper()}")
        c.setFont("Helvetica", 9)
        c.drawString(15 * mm, H - 24 * mm, f"N° BCE: {asbl_info['bce']} | Conforme à la Loi sur les ASBL (AR/CSA)")

        # Meta info
        y = H - 45 * mm
        c.setFillColor(HexColor("#0f172a"))
        c.setFont("Helvetica-Bold", 11)
        c.drawString(15 * mm, y, f"Registre mis à jour le : {datetime.date.today().strftime('%d/%m/%Y')} | Total : {len(members)} membre(s)")
        
        # Table Header
        y -= 10 * mm
        c.setFillColor(HexColor("#f1f5f9"))
        c.rect(15 * mm, y - 2 * mm, W - 30 * mm, 7 * mm, fill=1, stroke=0)
        c.setFillColor(HexColor("#334155"))
        c.setFont("Helvetica-Bold", 9)
        c.drawString(18 * mm, y, "Nom et Prénom")
        c.drawString(70 * mm, y, "Qualité")
        c.drawString(110 * mm, y, "E-mail / Contact")
        c.drawString(160 * mm, y, "Admission")

        y -= 8 * mm
        c.setFont("Helvetica", 8.5)
        for m in members:
            if y < 20 * mm:
                c.showPage()
                y = H - 20 * mm

            c.setFillColor(HexColor("#0f172a"))
            c.drawString(18 * mm, y, str(m.nom)[:25])
            c.drawString(70 * mm, y, str(m.qualite)[:20])
            c.drawString(110 * mm, y, str(m.email or m.telephone or "—")[:25])
            c.drawString(160 * mm, y, str(m.date_admission))
            
            c.setStrokeColor(HexColor("#e2e8f0"))
            c.setLineWidth(0.5)
            c.line(15 * mm, y - 2 * mm, W - 15 * mm, y - 2 * mm)
            y -= 7 * mm

        c.save()
        logger.info(f"Registre officiel des membres PDF généré : {out_p.name}")
        return str(out_p)

    @classmethod
    def generate_dues_call_pdf(cls, member: MembreASBL, output_path: str) -> str:
        """
        Génère une lettre d'appel de cotisation individuelle avec bulletin SEPA.
        """
        from core.utils.helpers import get_asbl_metadata
        asbl_info = get_asbl_metadata()
        out_p = Path(output_path).resolve()
        out_p.parent.mkdir(parents=True, exist_ok=True)

        if not REPORTLAB_AVAILABLE:
            content = f"Appel de Cotisation — {member.nom}\nMontant: {member.cotisation_montant} €\nIBAN: {asbl_info['iban']}\n"
            with open(out_p, "w", encoding="utf-8") as f:
                f.write(content)
            return str(out_p)

        c = canvas.Canvas(str(out_p), pagesize=A4)
        W, H = A4

        # Header
        c.setFillColor(HexColor("#047857"))
        c.rect(0, H - 30 * mm, W, 30 * mm, fill=1, stroke=0)
        c.setFillColor(HexColor("#ffffff"))
        c.setFont("Helvetica-Bold", 16)
        c.drawString(15 * mm, H - 15 * mm, f"APPEL DE COTISATION ANNUELLE 2026")
        c.setFont("Helvetica", 9)
        c.drawString(15 * mm, H - 22 * mm, f"{asbl_info['nom']} — N° BCE : {asbl_info['bce']}")

        # Destinataire
        y = H - 50 * mm
        c.setFillColor(HexColor("#0f172a"))
        c.setFont("Helvetica-Bold", 12)
        c.drawString(15 * mm, y, f"À l'attention de : {member.nom}")
        c.setFont("Helvetica", 10)
        if member.adresse:
            y -= 5 * mm
            c.drawString(15 * mm, y, member.adresse)

        # Corps de la lettre
        y -= 15 * mm
        c.setFont("Helvetica", 10)
        c.drawString(15 * mm, y, f"Madame, Monsieur, Cher Membre ({member.qualite}),")
        y -= 8 * mm
        c.drawString(15 * mm, y, "Nous vous prions de bien vouloir trouver ci-dessous le détail de votre cotisation annuelle pour l'exercice 2026.")
        
        y -= 12 * mm
        c.setFillColor(HexColor("#f8fafc"))
        c.rect(15 * mm, y - 10 * mm, W - 30 * mm, 15 * mm, fill=1, stroke=1)
        c.setFillColor(HexColor("#047857"))
        c.setFont("Helvetica-Bold", 11)
        c.drawString(20 * mm, y, f"Montant de la Cotisation : {member.cotisation_montant:.2f} €")
        c.setFont("Helvetica", 9)
        c.setFillColor(HexColor("#334155"))
        c.drawString(20 * mm, y - 6 * mm, f"Compte Bancaire (IBAN) : {asbl_info['iban']}")

        c.save()
        logger.info(f"Appel de cotisation PDF généré pour {member.nom} : {out_p.name}")
        return str(out_p)
