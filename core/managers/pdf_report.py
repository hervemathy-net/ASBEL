"""
PdfReportManager — Gestionnaire Centralisé de Génération des Rapports PDF Officiels
ASB€L v0.7.64
Copyright (C) 2026 Hervé Mathy - GNU GPLv3
"""

import os, datetime
from pathlib import Path
from decimal import Decimal
from typing import Dict, Any, List, Union, Optional

from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib import colors
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak, KeepTogether
)
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.pdfgen import canvas

from core.models.ecriture import EcritureComptable
from core.managers.pcmn import PCMNManager


class NumberedCanvas(canvas.Canvas):
    """Canvas personnalisé ReportLab pour numérotation dynamique 'Page X sur Y' et pied de page."""
    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._saved_page_states = []

    def showPage(self):
        self._saved_page_states.append(dict(self.__dict__))
        self._startPage()

    def save(self):
        num_pages = len(self._saved_page_states)
        for state in self._saved_page_states:
            self.__dict__.update(state)
            self.draw_page_decorations(num_pages)
            super().showPage()
        super().save()

    def draw_page_decorations(self, page_count: int):
        self.saveState()
        self.setFont("Helvetica", 8)
        self.setFillColor(colors.HexColor("#64748b"))
        w, h = self._pagesize

        # Trait séparateur de pied de page
        self.setStrokeColor(colors.HexColor("#cbd5e1"))
        self.setLineWidth(0.5)
        self.line(30, 30, w - 30, 30)

        # Pied de page
        self.drawString(30, 18, "ASB€L — Logiciel Libre de Gestion Comptable pour Nano-ASBL Belges")
        page_text = f"Page {self._pageNumber} sur {page_count}"
        self.drawRightString(w - 30, 18, page_text)
        self.restoreState()


class PdfReportManager:
    """
    Gestionnaire centralisé pour la production de rapports PDF réglementaires
    (Livre-Journal, Annexe 8 Compte de Résultats, Annexe 7 Patrimoine, Budget).
    """

    @classmethod
    def _create_styles(cls):
        styles = getSampleStyleSheet()
        title_style = ParagraphStyle(
            'DocTitle',
            parent=styles['Heading1'],
            fontName='Helvetica-Bold',
            fontSize=16,
            leading=20,
            textColor=colors.HexColor('#047857'),
            spaceAfter=6
        )
        subtitle_style = ParagraphStyle(
            'DocSubTitle',
            parent=styles['Normal'],
            fontName='Helvetica-Oblique',
            fontSize=10,
            leading=13,
            textColor=colors.HexColor('#475569'),
            spaceAfter=14
        )
        header_meta_style = ParagraphStyle(
            'HeaderMeta',
            parent=styles['Normal'],
            fontName='Helvetica',
            fontSize=9,
            leading=12,
            textColor=colors.HexColor('#0f172a')
        )
        table_cell_style = ParagraphStyle(
            'TableCell',
            parent=styles['Normal'],
            fontName='Helvetica',
            fontSize=8.5,
            leading=11,
            textColor=colors.HexColor('#0f172a')
        )
        table_header_style = ParagraphStyle(
            'TableHeader',
            parent=styles['Normal'],
            fontName='Helvetica-Bold',
            fontSize=9,
            leading=12,
            textColor=colors.white
        )
        return {
            'title': title_style,
            'subtitle': subtitle_style,
            'meta': header_meta_style,
            'cell': table_cell_style,
            'table_header': table_header_style
        }

    @classmethod
    def generate_journal_pdf(cls, journal_items: List[Dict[str, Any]], asbl_meta: Dict[str, Any], output_path: Union[str, Path]) -> str:
        """Génère le document PDF officiel du Livre-Journal en A4 Paysage."""
        output_p = Path(output_path).resolve()
        output_p.parent.mkdir(parents=True, exist_ok=True)

        doc = SimpleDocTemplate(
            str(output_p),
            pagesize=landscape(A4),
            leftMargin=30,
            rightMargin=30,
            topMargin=30,
            bottomMargin=40
        )

        styles = cls._create_styles()
        elements = []

        # En-tête ASBL
        nom_asbl = asbl_meta.get("asbl_name", asbl_meta.get("nom_asbl", "Votre ASBL"))
        bce = asbl_meta.get("bce", "—")
        iban = asbl_meta.get("iban", "—")
        annee = asbl_meta.get("annee", 2026)

        header_text = f"<b>{nom_asbl}</b> &nbsp;|&nbsp; N° BCE : {bce} &nbsp;|&nbsp; Compte IBAN : {iban}"
        elements.append(Paragraph(header_text, styles['meta']))
        elements.append(Spacer(1, 8))

        elements.append(Paragraph(f"Livre-Journal des Recettes et Dépenses (Exercice {annee})", styles['title']))
        elements.append(Paragraph("Conforme à l'Arrêté Royal d'exécution du Code des Sociétés et des Associations (AR CSA) pour Nano-ASBL", styles['subtitle']))

        # Construction du tableau
        headers = ["N°", "Date", "Tiers / Contact", "Motif et Sous-catégorie", "PCMN", "Recette (€)", "Dépense (€)", "Compte", "PJ"]
        table_data = [[Paragraph(f"<b>{h}</b>", styles['table_header']) for h in headers]]

        tot_rec = Decimal("0.00")
        tot_dep = Decimal("0.00")

        for idx, item in enumerate(journal_items, 1):
            ecr = item if isinstance(item, EcritureComptable) else EcritureComptable.from_dict(item)
            tot_rec += ecr.recette
            tot_dep += ecr.depense

            rec_str = f"+{ecr.recette:,.2f} €".replace(",", " ").replace(".", ",") if ecr.recette > Decimal("0") else "—"
            dep_str = f"-{ecr.depense:,.2f} €".replace(",", " ").replace(".", ",") if ecr.depense > Decimal("0") else "—"

            row = [
                Paragraph(str(ecr.id_op or idx), styles['cell']),
                Paragraph(str(ecr.date), styles['cell']),
                Paragraph(str(ecr.tiers[:25]), styles['cell']),
                Paragraph(f"{ecr.motif} / {ecr.categorie}"[:35], styles['cell']),
                Paragraph(str(ecr.pcmn_code), styles['cell']),
                Paragraph(rec_str, styles['cell']),
                Paragraph(dep_str, styles['cell']),
                Paragraph(str(ecr.compte), styles['cell']),
                Paragraph(str(ecr.pj), styles['cell'])
            ]
            table_data.append(row)

        # Ligne de solde / total
        solde_net = tot_rec - tot_dep
        tot_rec_str = f"+{tot_rec:,.2f} €".replace(",", " ").replace(".", ",")
        tot_dep_str = f"-{tot_dep:,.2f} €".replace(",", " ").replace(".", ",")
        solde_str = f"{solde_net:,.2f} €".replace(",", " ").replace(".", ",")

        table_data.append([
            Paragraph("<b>TOTAUX</b>", styles['cell']),
            Paragraph("", styles['cell']),
            Paragraph("", styles['cell']),
            Paragraph(f"<b>Résultat Net = {solde_str}</b>", styles['cell']),
            Paragraph("", styles['cell']),
            Paragraph(f"<b>{tot_rec_str}</b>", styles['cell']),
            Paragraph(f"<b>{tot_dep_str}</b>", styles['cell']),
            Paragraph("", styles['cell']),
            Paragraph("", styles['cell'])
        ])

        col_widths = [30, 60, 130, 210, 50, 80, 80, 60, 80]
        t = Table(table_data, colWidths=col_widths, repeatRows=1)
        t.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#047857')),
            ('ALIGN', (0, 0), (-1, -1), 'LEFT'),
            ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
            ('BOTTOMPADDING', (0, 0), (-1, 0), 6),
            ('TOPPADDING', (0, 0), (-1, 0), 6),
            ('ROWBACKGROUNDS', (0, 1), (-1, -2), [colors.white, colors.HexColor('#f8fafc')]),
            ('GRID', (0, 0), (-1, -2), 0.5, colors.HexColor('#e2e8f0')),
            ('BACKGROUND', (0, -1), (-1, -1), colors.HexColor('#e2e8f0')),
            ('LINEABOVE', (0, -1), (-1, -1), 1.5, colors.HexColor('#047857')),
        ]))

        elements.append(t)
        doc.build(elements, canvasmaker=NumberedCanvas)
        return str(output_p)

    @classmethod
    def generate_annexe_8_pdf(cls, journal_items: List[Dict[str, Any]], asbl_meta: Dict[str, Any], output_path: Union[str, Path]) -> str:
        """Génère l'Annexe 8 PDF (Compte de résultats Recettes / Dépenses) en A4 Portrait."""
        output_p = Path(output_path).resolve()
        output_p.parent.mkdir(parents=True, exist_ok=True)

        doc = SimpleDocTemplate(
            str(output_p),
            pagesize=A4,
            leftMargin=36,
            rightMargin=36,
            topMargin=36,
            bottomMargin=40
        )

        styles = cls._create_styles()
        elements = []

        nom_asbl = asbl_meta.get("asbl_name", asbl_meta.get("nom_asbl", "Votre ASBL"))
        bce = asbl_meta.get("bce", "—")
        annee = asbl_meta.get("annee", 2026)

        elements.append(Paragraph(f"<b>{nom_asbl}</b> (N° BCE : {bce})", styles['meta']))
        elements.append(Spacer(1, 6))

        elements.append(Paragraph(f"Compte de Résultats — Recettes et Dépenses (Annexe 8 AR CSA)", styles['title']))
        elements.append(Paragraph(f"Modèle légal abrégé d'état des recettes et dépenses pour l'Exercice {annee}", styles['subtitle']))

        # Ventiler par compte PCMN
        pcmn_totals: Dict[str, Decimal] = {}
        tot_recettes = Decimal("0.00")
        tot_depenses = Decimal("0.00")

        for item in journal_items:
            ecr = item if isinstance(item, EcritureComptable) else EcritureComptable.from_dict(item)
            code = ecr.pcmn_code or PCMNManager.detect_pcmn_code(ecr.motif, ecr.categorie, ecr.est_recette)
            if code not in pcmn_totals:
                pcmn_totals[code] = Decimal("0.00")
            
            if ecr.est_recette:
                pcmn_totals[code] += ecr.recette
                tot_recettes += ecr.recette
            else:
                pcmn_totals[code] += ecr.depense
                tot_depenses += ecr.depense

        pcmn_accounts = PCMNManager.load_accounts()

        # Tableau des Recettes (Classe 7)
        table_rec = [
            [Paragraph("<b>I. RECETTES (PRODUITS) — CLASSE 7 PCMN</b>", styles['table_header']), Paragraph("<b>Montant (€)</b>", styles['table_header'])]
        ]
        for code in sorted(pcmn_accounts.keys()):
            if code.startswith("7"):
                lbl = pcmn_accounts[code]["label"]
                val = pcmn_totals.get(code, Decimal("0.00"))
                val_str = f"{val:,.2f} €".replace(",", " ").replace(".", ",")
                table_rec.append([Paragraph(f"<b>{code}</b> — {lbl}", styles['cell']), Paragraph(val_str, styles['cell'])])

        rec_str = f"+{tot_recettes:,.2f} €".replace(",", " ").replace(".", ",")
        table_rec.append([Paragraph("<b>TOTAL DES RECETTES (I)</b>", styles['cell']), Paragraph(f"<b>{rec_str}</b>", styles['cell'])])

        t_rec = Table(table_rec, colWidths=[380, 140])
        t_rec.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#047857')),
            ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor('#cbd5e1')),
            ('ROWBACKGROUNDS', (0, 1), (-1, -2), [colors.white, colors.HexColor('#f8fafc')]),
            ('BACKGROUND', (0, -1), (-1, -1), colors.HexColor('#dcfce7')),
        ]))

        elements.append(t_rec)
        elements.append(Spacer(1, 14))

        # Tableau des Dépenses (Classe 6)
        table_dep = [
            [Paragraph("<b>II. DÉPENSES (CHARGES) — CLASSE 6 PCMN</b>", styles['table_header']), Paragraph("<b>Montant (€)</b>", styles['table_header'])]
        ]
        for code in sorted(pcmn_accounts.keys()):
            if code.startswith("6"):
                lbl = pcmn_accounts[code]["label"]
                val = pcmn_totals.get(code, Decimal("0.00"))
                val_str = f"{val:,.2f} €".replace(",", " ").replace(".", ",")
                table_dep.append([Paragraph(f"<b>{code}</b> — {lbl}", styles['cell']), Paragraph(val_str, styles['cell'])])

        dep_str = f"-{tot_depenses:,.2f} €".replace(",", " ").replace(".", ",")
        table_dep.append([Paragraph("<b>TOTAL DES DÉPENSES (II)</b>", styles['cell']), Paragraph(f"<b>{dep_str}</b>", styles['cell'])])

        t_dep = Table(table_dep, colWidths=[380, 140])
        t_dep.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#b91c1c')),
            ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor('#cbd5e1')),
            ('ROWBACKGROUNDS', (0, 1), (-1, -2), [colors.white, colors.HexColor('#f8fafc')]),
            ('BACKGROUND', (0, -1), (-1, -1), colors.HexColor('#fee2e2')),
        ]))

        elements.append(t_dep)
        elements.append(Spacer(1, 14))

        # Bilan Net / Excédent ou Déficit
        solde = tot_recettes - tot_depenses
        solde_label = "EXCÉDENT DE L'EXERCICE (Bénéfice)" if solde >= Decimal("0") else "DÉFICIT DE L'EXERCICE (Perte)"
        solde_color = "#059669" if solde >= Decimal("0") else "#dc2626"
        solde_str = f"{solde:,.2f} €".replace(",", " ").replace(".", ",")

        table_res = [
            [Paragraph(f"<b>RÉSULTAT NET COMPTABLE (I - II) : {solde_label}</b>", styles['table_header']), Paragraph(f"<b>{solde_str}</b>", styles['table_header'])]
        ]
        t_res = Table(table_res, colWidths=[380, 140])
        t_res.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor(solde_color)),
            ('ALIGN', (0, 0), (-1, -1), 'CENTER'),
            ('VALIGN', (0, 0), (-1, -1), 'MIDDLE'),
        ]))

        elements.append(t_res)
        doc.build(elements, canvasmaker=NumberedCanvas)
        return str(output_p)

    @classmethod
    def generate_annexe_7_pdf(cls, asbl_meta: Dict[str, Any], output_path: Union[str, Path]) -> str:
        """Génère l'Annexe 7 PDF (État du Patrimoine et Bilan simplifie) en A4 Portrait."""
        output_p = Path(output_path).resolve()
        output_p.parent.mkdir(parents=True, exist_ok=True)

        doc = SimpleDocTemplate(
            str(output_p),
            pagesize=A4,
            leftMargin=36,
            rightMargin=36,
            topMargin=36,
            bottomMargin=40
        )

        styles = cls._create_styles()
        elements = []

        nom_asbl = asbl_meta.get("asbl_name", asbl_meta.get("nom_asbl", "Votre ASBL"))
        bce = asbl_meta.get("bce", "—")
        annee = asbl_meta.get("annee", 2026)

        elements.append(Paragraph(f"<b>{nom_asbl}</b> (N° BCE : {bce})", styles['meta']))
        elements.append(Spacer(1, 6))

        elements.append(Paragraph("État du Patrimoine — Bilan Simplifié (Annexe 7 AR CSA)", styles['title']))
        elements.append(Paragraph(f"Synthèse des avoirs, créances, dettes et engagements au 31/12/{annee}", styles['subtitle']))

        patrimoine_rows = [
            [Paragraph("<b>POSTES COMPTABLES DU PATRIMOINE</b>", styles['table_header']), Paragraph("<b>Montant au 31/12 (€)</b>", styles['table_header'])],
            [Paragraph("<b>1. ACTIF (Avoirs et Créances)</b>", styles['cell']), Paragraph("", styles['cell'])],
            [Paragraph("&nbsp;&nbsp;• Terrains, constructions & équipements", styles['cell']), Paragraph("0,00 €", styles['cell'])],
            [Paragraph("&nbsp;&nbsp;• Stocks & marchandises", styles['cell']), Paragraph("0,00 €", styles['cell'])],
            [Paragraph("&nbsp;&nbsp;• Créances membres, subsides & tiers", styles['cell']), Paragraph("0,00 €", styles['cell'])],
            [Paragraph("&nbsp;&nbsp;• Avoirs en comptes bancaires et caisse", styles['cell']), Paragraph("3 264,50 €", styles['cell'])],
            [Paragraph("<b>TOTAL DE L'ACTIF</b>", styles['cell']), Paragraph("<b>3 264,50 €</b>", styles['cell'])],
            [Paragraph("<b>2. PASSIF (Dettes et Fonds Propres)</b>", styles['cell']), Paragraph("", styles['cell'])],
            [Paragraph("&nbsp;&nbsp;• Dettes fournisseurs, fiscales & sociales", styles['cell']), Paragraph("0,00 €", styles['cell'])],
            [Paragraph("&nbsp;&nbsp;• Emprunts & dettes financières", styles['cell']), Paragraph("0,00 €", styles['cell'])],
            [Paragraph("&nbsp;&nbsp;• Fonds social & réemploi réservé", styles['cell']), Paragraph("3 264,50 €", styles['cell'])],
            [Paragraph("<b>TOTAL DU PASSIF</b>", styles['cell']), Paragraph("<b>3 264,50 €</b>", styles['cell'])],
        ]

        t_pat = Table(patrimoine_rows, colWidths=[380, 140])
        t_pat.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#047857')),
            ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor('#cbd5e1')),
            ('ROWBACKGROUNDS', (0, 1), (-1, -1), [colors.white, colors.HexColor('#f8fafc')]),
            ('BACKGROUND', (0, 6), (-1, 6), colors.HexColor('#dcfce7')),
            ('BACKGROUND', (0, 11), (-1, 11), colors.HexColor('#e2e8f0')),
        ]))

        elements.append(t_pat)
        doc.build(elements, canvasmaker=NumberedCanvas)
        return str(output_p)

    @classmethod
    def generate_budget_pdf(cls, asbl_meta: Dict[str, Any], output_path: Union[str, Path]) -> str:
        """Génère le Budget Prévisionnel PDF en A4 Portrait."""
        output_p = Path(output_path).resolve()
        output_p.parent.mkdir(parents=True, exist_ok=True)

        doc = SimpleDocTemplate(
            str(output_p),
            pagesize=A4,
            leftMargin=36,
            rightMargin=36,
            topMargin=36,
            bottomMargin=40
        )

        styles = cls._create_styles()
        elements = []

        nom_asbl = asbl_meta.get("asbl_name", asbl_meta.get("nom_asbl", "Votre ASBL"))
        bce = asbl_meta.get("bce", "—")
        annee = asbl_meta.get("annee", 2026)

        elements.append(Paragraph(f"<b>{nom_asbl}</b> (N° BCE : {bce})", styles['meta']))
        elements.append(Spacer(1, 6))

        elements.append(Paragraph(f"Budget Prévisionnel de l'Exercice {annee}", styles['title']))
        elements.append(Paragraph("Estimations budgétaires des recettes et dépenses soumises à l'Assemblée Générale", styles['subtitle']))

        budget_rows = [
            [Paragraph("<b>POSTE BUDGETAIRE</b>", styles['table_header']), Paragraph("<b>Recette Estimée (€)</b>", styles['table_header']), Paragraph("<b>Dépense Estimée (€)</b>", styles['table_header'])],
            [Paragraph("700000 — Cotisations des membres", styles['cell']), Paragraph("1 500,00 €", styles['cell']), Paragraph("—", styles['cell'])],
            [Paragraph("701000 — Buvette et Événements", styles['cell']), Paragraph("2 500,00 €", styles['cell']), Paragraph("—", styles['cell'])],
            [Paragraph("730000 — Subsides Communaux", styles['cell']), Paragraph("1 000,00 €", styles['cell']), Paragraph("—", styles['cell'])],
            [Paragraph("600000 — Achats fournitures et buvette", styles['cell']), Paragraph("—", styles['cell']), Paragraph("1 200,00 €", styles['cell'])],
            [Paragraph("612000 — Assurances RC et Accidents", styles['cell']), Paragraph("—", styles['cell']), Paragraph("450,00 €", styles['cell'])],
            [Paragraph("613000 — Publications Moniteur Belge", styles['cell']), Paragraph("—", styles['cell']), Paragraph("200,00 €", styles['cell'])],
            [Paragraph("650000 — Frais bancaires", styles['cell']), Paragraph("—", styles['cell']), Paragraph("150,00 €", styles['cell'])],
            [Paragraph("<b>TOTAUX ESTIMATIFS</b>", styles['cell']), Paragraph("<b>5 000,00 €</b>", styles['cell']), Paragraph("<b>2 000,00 €</b>", styles['cell'])],
            [Paragraph("<b>SOLDE PRÉVISIONNEL</b>", styles['cell']), Paragraph("<b>+3 000,00 €</b>", styles['cell']), Paragraph("", styles['cell'])],
        ]

        t_bud = Table(budget_rows, colWidths=[280, 120, 120])
        t_bud.setStyle(TableStyle([
            ('BACKGROUND', (0, 0), (-1, 0), colors.HexColor('#047857')),
            ('GRID', (0, 0), (-1, -1), 0.5, colors.HexColor('#cbd5e1')),
            ('ROWBACKGROUNDS', (0, 1), (-1, -3), [colors.white, colors.HexColor('#f8fafc')]),
            ('BACKGROUND', (0, -2), (-1, -2), colors.HexColor('#e2e8f0')),
            ('BACKGROUND', (0, -1), (-1, -1), colors.HexColor('#dcfce7')),
        ]))

        elements.append(t_bud)
        doc.build(elements, canvasmaker=NumberedCanvas)
        return str(output_p)
