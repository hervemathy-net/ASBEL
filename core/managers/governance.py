"""
GovernanceManager — Gestionnaire de Gouvernance, AG, Quorum et PV Officiels (Loi CSA Belge)
Copyright (C) 2026 Hervé Mathy - GNU GPLv3
"""

import os, json, datetime
from pathlib import Path
from typing import Dict, Any, List, Optional
from core.models.gouvernance import AssembleeGenerale, ResolutionAG
from core.managers.session import SessionManager

class GovernanceManager:
    """
    Gestionnaire centralisé de la gouvernance pour Nano-ASBL belges :
    - Calcul du quorum d'AG (Membres effectifs vs adhérents)
    - Rédaction et génération PDF des Procès-Verbaux (PV d'AGO / AGE / CA)
    - Détection des obligations de publication (Moniteur Belge et Registre UBO)
    """

    @classmethod
    def calculate_member_stats(cls, members: List[Dict[str, Any]]) -> Dict[str, int]:
        """
        Analyse le registre des membres et retourne le décompte par qualité.
        """
        total = len(members)
        effectifs = sum(
            1 for m in members
            if "effectif" in str(m.get("qualite", "")).lower() or "administrateur" in str(m.get("qualite", "")).lower()
        )
        adherents = sum(
            1 for m in members
            if "adhérent" in str(m.get("qualite", "")).lower() or "adherent" in str(m.get("qualite", "")).lower()
        )
        administrateurs = sum(
            1 for m in members
            if "administrateur" in str(m.get("qualite", "")).lower()
        )

        if effectifs == 0 and total > 0:
            effectifs = total

        return {
            "total": total,
            "effectifs": effectifs,
            "adherents": adherents,
            "administrateurs": administrateurs
        }

    @classmethod
    def verify_quorum(cls, type_ag: str, total_effectifs: int, presents: int, representes: int) -> Dict[str, Any]:
        """
        Vérifie la validité du quorum pour une AGO ou une AGE selon le droit belge des ASBL (CSA).
        - AGO : Majorité simple des membres effectifs présent/représentés (>= 50%).
        - AGE : Minimum 2/3 des membres effectifs présents ou représentés (>= 66.67%).
        """
        total_votes = presents + representes
        if total_effectifs <= 0:
            return {
                "valid": True,
                "percentage": 100.0,
                "required_percentage": 50.0 if type_ag.upper() == "AGO" else 66.67,
                "total_votes": total_votes,
                "total_effectifs": 0,
                "message": "Aucun membre effectif enregistré (Quorum réputé atteint)."
            }

        pct = (total_votes / total_effectifs) * 100.0
        req_pct = 50.0 if type_ag.upper() == "AGO" else 66.67
        valid = pct >= req_pct

        msg = (
            f"Quorum atteint ({pct:.1f}% des membres effectifs présents ou représentés)."
            if valid else
            f"Quorum insuffisant ({pct:.1f}% présents/représentés sur {req_pct:.1f}% requis)."
        )

        return {
            "valid": valid,
            "percentage": round(pct, 2),
            "required_percentage": req_pct,
            "total_votes": total_votes,
            "total_effectifs": total_effectifs,
            "message": msg
        }

    @classmethod
    def check_publication_requirements(cls, type_ag: str, resolutions: List[ResolutionAG]) -> Dict[str, Any]:
        """
        Détermine si les résolutions adoptées nécessitent un dépôt au Greffe / Moniteur Belge
        ou une mise à jour du Registre UBO.
        """
        moniteur_required = False
        formulaire = "Aucun"
        ubo_required = False
        reasons = []

        if type_ag.upper() == "AGE":
            moniteur_required = True
            formulaire = "Formulaire I (Statuts / Siège / Dissolution)"
            reasons.append("Modification des statuts ou objet de l'ASBL")

        for res in resolutions:
            txt = (res.titre + " " + res.description).lower()
            if any(k in txt for k in ["administrateur", "nomination", "démission", "demission", "conseil"]):
                moniteur_required = True
                if formulaire == "Aucun":
                    formulaire = "Formulaire II (Administrateurs / Représentation)"
                ubo_required = True
                reasons.append("Changement dans la composition du Conseil d'Administration")
            if any(k in txt for k in ["siège", "siege", "adresse"]):
                moniteur_required = True
                if formulaire == "Aucun":
                    formulaire = "Formulaire I (Modification de siège)"
                reasons.append("Modification de l'adresse du siège social")

        return {
            "moniteur_required": moniteur_required,
            "formulaire": formulaire,
            "ubo_required": ubo_required,
            "reasons": reasons
        }

    @classmethod
    def generate_pv_pdf(
        cls,
        ag: AssembleeGenerale,
        resolutions: List[ResolutionAG],
        asbl_info: Dict[str, Any],
        output_path: Optional[str] = None
    ) -> str:
        """
        Génère un Procès-Verbal officiel d'Assemblée Générale ou de CA en PDF (ReportLab).
        """
        doc_dir = SessionManager.get_path("documents")
        doc_dir.mkdir(parents=True, exist_ok=True)

        clean_type = ag.type_ag.upper().replace(" ", "_")
        filename = f"{ag.date_reunion[:4]}-PV_{clean_type}_{ag.date_reunion}.pdf"
        target_path = Path(output_path) if output_path else doc_dir / filename

        from reportlab.lib.pagesizes import A4
        from reportlab.lib.units import mm
        from reportlab.pdfgen import canvas
        from reportlab.lib.colors import HexColor

        c = canvas.Canvas(str(target_path), pagesize=A4)
        c.setTitle(f"PV {ag.type_ag} - {asbl_info.get('nom', 'ASBL')}")

        # En-tête officiel
        c.setFont("Helvetica-Bold", 16)
        c.setFillColor(HexColor("#047857"))
        c.drawString(20 * mm, 275 * mm, f"PROCÈS-VERBAL — {ag.type_ag.upper()}")

        c.setFont("Helvetica-Bold", 11)
        c.setFillColor(HexColor("#0f172a"))
        c.drawString(20 * mm, 265 * mm, str(asbl_info.get("nom", "Votre ASBL")))

        c.setFont("Helvetica", 9)
        c.setFillColor(HexColor("#64748b"))
        c.drawString(20 * mm, 259 * mm, f"BCE : {asbl_info.get('bce', '—')} | Date séance : {ag.date_reunion} | Lieu : {ag.lieu}")

        c.setStrokeColor(HexColor("#e2e8f0"))
        c.setLineWidth(1)
        c.line(20 * mm, 254 * mm, 190 * mm, 254 * mm)

        # 1. Constatation
        y = 244 * mm
        c.setFont("Helvetica-Bold", 11)
        c.setFillColor(HexColor("#0f172a"))
        c.drawString(20 * mm, y, "1. Présences et Constatation du Quorum")
        y -= 6 * mm

        c.setFont("Helvetica", 10)
        c.drawString(20 * mm, y, f"Membres présents : {ag.membres_presents}  |  Membres représentés : {ag.membres_representes}")
        y -= 6 * mm
        c.drawString(20 * mm, y, f"Statut publication Greffe / Moniteur : {ag.statut_greffe}")
        y -= 12 * mm

        # 2. Résolutions
        c.setFont("Helvetica-Bold", 11)
        c.drawString(20 * mm, y, "2. Résolutions Adoptées")
        y -= 8 * mm

        for i, res in enumerate(resolutions, 1):
            if y < 40 * mm:
                c.showPage()
                y = 270 * mm

            c.setFont("Helvetica-Bold", 10)
            c.setFillColor(HexColor("#047857"))
            c.drawString(20 * mm, y, f"Résolution N°{i} : {res.titre} ({res.statut})")
            y -= 5 * mm

            c.setFont("Helvetica", 9)
            c.setFillColor(HexColor("#0f172a"))
            lines = res.description.split("\n")
            for line in lines:
                if line.strip():
                    c.drawString(24 * mm, y, f"• {line.strip()}")
                    y -= 4.5 * mm

            c.setFont("Helvetica-Oblique", 9)
            c.setFillColor(HexColor("#64748b"))
            c.drawString(24 * mm, y, f"Majorité : {res.majorite}")
            y -= 7 * mm

        # Signatures
        if y < 50 * mm:
            c.showPage()
            y = 270 * mm

        y -= 10 * mm
        c.setFont("Helvetica-Bold", 10)
        c.setFillColor(HexColor("#0f172a"))
        c.drawString(20 * mm, y, "Signatures des Administrateurs / Scrutateurs :")
        y -= 20 * mm

        c.setFont("Helvetica", 9)
        c.drawString(25 * mm, y, "Pour le Bureau :")
        c.drawString(120 * mm, y, "Pour l'Assemblée :")

        c.save()
        return str(target_path)

    @classmethod
    def load_governance_acts(cls) -> List[Dict[str, Any]]:
        """
        Charge la liste des actes enregistrés dans gouvernance.json.
        """
        p = SessionManager.get_path("gouvernance.json")
        if p.exists():
            try:
                with open(p, "r", encoding="utf-8") as f:
                    data = json.load(f)
                    if isinstance(data, list):
                        return data
            except Exception as err:
                SessionManager.get_logger().warning(f"Erreur de lecture gouvernance.json : {err}")
        return []

    @classmethod
    def save_governance_acts(cls, acts: List[Dict[str, Any]]) -> bool:
        """
        Enregistre les actes de gouvernance dans gouvernance.json.
        """
        p = SessionManager.get_path("gouvernance.json")
        try:
            with open(p, "w", encoding="utf-8") as f:
                json.dump(acts, f, indent=2, ensure_ascii=False)
            return True
        except Exception as err:
            SessionManager.get_logger().error(f"Erreur d'écriture gouvernance.json : {err}")
            return False
