"""
PdfReportManager — Official PDF reports (journal, annexes 7 and 8, budget)
ASB€L v0.7.64
Copyright (C) 2026 Hervé Mathy - GNU GPLv3
"""

from decimal import Decimal
from pathlib import Path
from typing import Any

from reportlab.lib import colors
from reportlab.lib.enums import TA_RIGHT
from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.pdfgen import canvas
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

from core.managers.fiscal_year import FiscalYearManager
from core.managers.i18n import I18nManager
from core.managers.pcmn import PCMNManager
from core.models.journal_entry import JournalEntry
from core.utils.pdf_fonts import get_pdf_fonts


def _format_euro(value: Decimal, sign: str = "") -> str:
    """Format an amount as ``1 234,56 €`` (space as thousands separator, comma as decimal separator)."""
    return f"{sign}{value:,.2f} €".replace(",", " ").replace(".", ",")


def _account_label(account: str) -> str:
    """
    Return the translated label of the account code of a journal entry.

    Args:
        account: the account as stored in the entry (``bank`` or ``cash``).

    Returns:
        The label in the current language, or the account itself when it is not a known code.
    """
    if account in ("bank", "cash"):
        return I18nManager.tr(account)
    return account


def _org_fields(org_meta: dict[str, Any]) -> tuple[str, str, str, int]:
    """
    Extract ``(name, cbe_number, iban, year)`` from the identity of the organization.

    Accepts either the dictionary returned by ``get_organization_metadata()`` (``name`` key) or the raw
    content of ``meta.json`` (``org_name`` key).
    """
    name = org_meta.get("name") or org_meta.get("org_name") or I18nManager.tr("org_default_name")
    return name, org_meta.get("cbe_number", "—"), org_meta.get("iban", "—"), org_meta.get("year", 2026)


class NumberedCanvas(canvas.Canvas):
    """ReportLab canvas adding the footer and the "Page X sur Y" numbering to every page."""

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self._saved_page_states = []

    def showPage(self):
        """Keep the state of the finished page; it is drawn once the total page count is known."""
        self._saved_page_states.append(dict(self.__dict__))
        self._startPage()

    def save(self):
        """Replay every page with its decorations, then write the document."""
        page_count = len(self._saved_page_states)
        for state in self._saved_page_states:
            self.__dict__.update(state)
            self.draw_page_decorations(page_count)
            super().showPage()
        super().save()

    def draw_page_decorations(self, page_count: int):
        """Draw the separator line, the footer text and the page number."""
        self.saveState()
        self.setFont(get_pdf_fonts()["main"], 8)
        self.setFillColor(colors.HexColor("#64748b"))
        width, _height = self._pagesize

        self.setStrokeColor(colors.HexColor("#cbd5e1"))
        self.setLineWidth(0.5)
        self.line(30, 30, width - 30, 30)

        self.drawString(30, 18, "ASB€L — Logiciel Libre de Gestion Comptable pour Nano-ASBL Belges")
        self.drawRightString(width - 30, 18, f"Page {self._pageNumber} sur {page_count}")
        self.restoreState()


class PdfReportManager:
    """
    Produces the regulatory PDF reports: journal, annex 8 (income statement), annex 7 (statement
    of assets) and budget.

    Journal entries are accepted as dictionaries or ``JournalEntry`` objects. The identity of the
    organization is given as described in ``_org_fields``.
    """

    @classmethod
    def _create_styles(cls) -> dict[str, ParagraphStyle]:
        """Build the paragraph styles shared by all the reports."""
        styles = getSampleStyleSheet()
        fonts = get_pdf_fonts()
        title_style = ParagraphStyle(
            "DocTitle", parent=styles["Heading1"], fontName=fonts["bold"], fontSize=16, leading=20, textColor=colors.HexColor("#047857"), spaceAfter=6
        )
        subtitle_style = ParagraphStyle(
            "DocSubTitle", parent=styles["Normal"], fontName=fonts["italic"], fontSize=10, leading=13, textColor=colors.HexColor("#475569"), spaceAfter=14
        )
        header_meta_style = ParagraphStyle(
            "HeaderMeta", parent=styles["Normal"], fontName=fonts["main"], fontSize=9, leading=12, textColor=colors.HexColor("#0f172a")
        )
        table_cell_style = ParagraphStyle(
            "TableCell", parent=styles["Normal"], fontName=fonts["main"], fontSize=8.5, leading=11, textColor=colors.HexColor("#0f172a")
        )
        mono_style = ParagraphStyle(
            "TableMono", parent=styles["Normal"], fontName=fonts["mono"], fontSize=7.5, leading=11, textColor=colors.HexColor("#0f172a")
        )
        amount_style = ParagraphStyle(
            "TableAmount", parent=mono_style, alignment=TA_RIGHT
        )
        table_header_style = ParagraphStyle("TableHeader", parent=styles["Normal"], fontName=fonts["bold"], fontSize=9, leading=12, textColor=colors.white)
        return {
            "title": title_style,
            "subtitle": subtitle_style,
            "meta": header_meta_style,
            "cell": table_cell_style,
            "mono": mono_style,
            "amount": amount_style,
            "table_header": table_header_style,
        }

    @classmethod
    def generate_journal_pdf(cls, journal_items: list[Any], org_meta: dict[str, Any], output_path: str | Path) -> str:
        """
        Generate the official journal in A4 landscape.

        Args:
            journal_items: Journal entries (dictionaries or ``JournalEntry``).
            org_meta: Identity of the organization.
            output_path: File to create.

        Returns:
            The path of the created PDF.
        """
        output_file = Path(output_path).resolve()
        output_file.parent.mkdir(parents=True, exist_ok=True)

        doc = SimpleDocTemplate(str(output_file), pagesize=landscape(A4), leftMargin=30, rightMargin=30, topMargin=30, bottomMargin=40)

        styles = cls._create_styles()
        elements = []

        name, cbe_number, iban, year = _org_fields(org_meta)

        elements.append(Paragraph(f"<b>{name}</b> &nbsp;|&nbsp; N° BCE : {cbe_number} &nbsp;|&nbsp; Compte IBAN : {iban}", styles["meta"]))
        elements.append(Spacer(1, 8))

        elements.append(Paragraph(f"Livre-Journal des Recettes et Dépenses (Exercice {year})", styles["title"]))
        elements.append(Paragraph("Conforme à l'Arrêté Royal d'exécution du Code des Sociétés et des Associations (AR CSA) pour Nano-ASBL", styles["subtitle"]))

        headers = ["N°", "Date", "Tiers / Contact", "Motif et Sous-catégorie", "PCMN", "Recette (€)", "Dépense (€)", "Compte", "PJ"]
        table_data = [[Paragraph(f"<b>{h}</b>", styles["table_header"]) for h in headers]]

        total_income = Decimal("0.00")
        total_expense = Decimal("0.00")

        for position, item in enumerate(journal_items, 1):
            entry = item if isinstance(item, JournalEntry) else JournalEntry.from_dict(item)
            number = item.get("number") if isinstance(item, dict) else None
            total_income += entry.income
            total_expense += entry.expense

            income_text = _format_euro(entry.income, "+") if entry.income > Decimal(0) else "—"
            expense_text = _format_euro(entry.expense, "-") if entry.expense > Decimal(0) else "—"

            table_data.append(
                [
                    Paragraph(str(number or entry.entry_id or position), styles["mono"]),
                    Paragraph(str(entry.date), styles["mono"]),
                    Paragraph(str(entry.counterparty[:25]), styles["cell"]),
                    Paragraph(f"{entry.reason} / {entry.category}"[:35], styles["cell"]),
                    Paragraph(str(entry.pcmn_code), styles["mono"]),
                    Paragraph(income_text, styles["amount"]),
                    Paragraph(expense_text, styles["amount"]),
                    Paragraph(_account_label(str(entry.account)), styles["cell"]),
                    Paragraph(str(entry.supporting_doc), styles["cell"]),
                ]
            )

        net_result = total_income - total_expense
        table_data.append(
            [
                Paragraph("<b>TOTAUX</b>", styles["cell"]),
                Paragraph("", styles["cell"]),
                Paragraph("", styles["cell"]),
                Paragraph(f"<b>Résultat Net = {_format_euro(net_result)}</b>", styles["cell"]),
                Paragraph("", styles["cell"]),
                Paragraph(f"<b>{_format_euro(total_income, '+')}</b>", styles["amount"]),
                Paragraph(f"<b>{_format_euro(total_expense, '-')}</b>", styles["amount"]),
                Paragraph("", styles["cell"]),
                Paragraph("", styles["cell"]),
            ]
        )

        col_widths = [54, 62, 130, 180, 52, 84, 84, 50, 60]
        table = Table(table_data, colWidths=col_widths, repeatRows=1)
        table.setStyle(
            TableStyle(
                [
                    ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#047857")),
                    ("ALIGN", (0, 0), (-1, -1), "LEFT"),
                    ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                    ("BOTTOMPADDING", (0, 0), (-1, 0), 6),
                    ("TOPPADDING", (0, 0), (-1, 0), 6),
                    ("ROWBACKGROUNDS", (0, 1), (-1, -2), [colors.white, colors.HexColor("#f8fafc")]),
                    ("GRID", (0, 0), (-1, -2), 0.5, colors.HexColor("#e2e8f0")),
                    ("BACKGROUND", (0, -1), (-1, -1), colors.HexColor("#e2e8f0")),
                    ("LINEABOVE", (0, -1), (-1, -1), 1.5, colors.HexColor("#047857")),
                ]
            )
        )

        elements.append(table)
        doc.build(elements, canvasmaker=NumberedCanvas)
        return str(output_file)

    @classmethod
    def generate_annex_8_pdf(cls, journal_items: list[Any], org_meta: dict[str, Any], output_path: str | Path) -> str:
        """
        Generate annex 8 (income statement: income and expenses by PCMN account) in A4 portrait.

        Args:
            journal_items: Journal entries (dictionaries or ``JournalEntry``).
            org_meta: Identity of the organization.
            output_path: File to create.

        Returns:
            The path of the created PDF.
        """
        output_file = Path(output_path).resolve()
        output_file.parent.mkdir(parents=True, exist_ok=True)

        doc = SimpleDocTemplate(str(output_file), pagesize=A4, leftMargin=36, rightMargin=36, topMargin=36, bottomMargin=40)

        styles = cls._create_styles()
        elements = []

        name, cbe_number, _iban, year = _org_fields(org_meta)

        elements.append(Paragraph(f"<b>{name}</b> (N° BCE : {cbe_number})", styles["meta"]))
        elements.append(Spacer(1, 6))

        elements.append(Paragraph("Compte de Résultats — Recettes et Dépenses (Annexe 8 AR CSA)", styles["title"]))
        elements.append(Paragraph(f"Modèle légal abrégé d'état des recettes et dépenses pour l'Exercice {year}", styles["subtitle"]))

        # Breakdown by PCMN account
        totals_by_account: dict[str, Decimal] = {}
        total_income = Decimal("0.00")
        total_expense = Decimal("0.00")

        for item in journal_items:
            entry = item if isinstance(item, JournalEntry) else JournalEntry.from_dict(item)
            code = entry.pcmn_code or PCMNManager.detect_pcmn_code(entry.reason, entry.category, entry.is_income)
            totals_by_account.setdefault(code, Decimal("0.00"))

            if entry.is_income:
                totals_by_account[code] += entry.income
                total_income += entry.income
            else:
                totals_by_account[code] += entry.expense
                total_expense += entry.expense

        accounts = PCMNManager.load_accounts()

        # Income table (class 7)
        income_rows = [
            [Paragraph("<b>I. RECETTES (PRODUITS) — CLASSE 7 PCMN</b>", styles["table_header"]), Paragraph("<b>Montant (€)</b>", styles["table_header"])]
        ]
        for code in sorted(accounts.keys()):
            if code.startswith("7"):
                value = totals_by_account.get(code, Decimal("0.00"))
                income_rows.append([Paragraph(f"<b>{code}</b> — {accounts[code]['label']}", styles["cell"]), Paragraph(_format_euro(value), styles["amount"])])

        income_rows.append([Paragraph("<b>TOTAL DES RECETTES (I)</b>", styles["cell"]), Paragraph(f"<b>{_format_euro(total_income, '+')}</b>", styles["amount"])])

        income_table = Table(income_rows, colWidths=[380, 140])
        income_table.setStyle(
            TableStyle(
                [
                    ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#047857")),
                    ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#cbd5e1")),
                    ("ROWBACKGROUNDS", (0, 1), (-1, -2), [colors.white, colors.HexColor("#f8fafc")]),
                    ("BACKGROUND", (0, -1), (-1, -1), colors.HexColor("#dcfce7")),
                ]
            )
        )

        elements.append(income_table)
        elements.append(Spacer(1, 14))

        # Expense table (class 6)
        expense_rows = [
            [Paragraph("<b>II. DÉPENSES (CHARGES) — CLASSE 6 PCMN</b>", styles["table_header"]), Paragraph("<b>Montant (€)</b>", styles["table_header"])]
        ]
        for code in sorted(accounts.keys()):
            if code.startswith("6"):
                value = totals_by_account.get(code, Decimal("0.00"))
                expense_rows.append([Paragraph(f"<b>{code}</b> — {accounts[code]['label']}", styles["cell"]), Paragraph(_format_euro(value), styles["amount"])])

        expense_rows.append([Paragraph("<b>TOTAL DES DÉPENSES (II)</b>", styles["cell"]), Paragraph(f"<b>{_format_euro(total_expense, '-')}</b>", styles["amount"])])

        expense_table = Table(expense_rows, colWidths=[380, 140])
        expense_table.setStyle(
            TableStyle(
                [
                    ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#b91c1c")),
                    ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#cbd5e1")),
                    ("ROWBACKGROUNDS", (0, 1), (-1, -2), [colors.white, colors.HexColor("#f8fafc")]),
                    ("BACKGROUND", (0, -1), (-1, -1), colors.HexColor("#fee2e2")),
                ]
            )
        )

        elements.append(expense_table)
        elements.append(Spacer(1, 14))

        # Net result: surplus or deficit
        net_result = total_income - total_expense
        result_label = "EXCÉDENT DE L'EXERCICE (Bénéfice)" if net_result >= Decimal(0) else "DÉFICIT DE L'EXERCICE (Perte)"
        result_color = "#059669" if net_result >= Decimal(0) else "#dc2626"

        result_table = Table(
            [
                [
                    Paragraph(f"<b>RÉSULTAT NET COMPTABLE (I - II) : {result_label}</b>", styles["table_header"]),
                    Paragraph(f"<b>{_format_euro(net_result)}</b>", styles["table_header"]),
                ]
            ],
            colWidths=[380, 140],
        )
        result_table.setStyle(
            TableStyle(
                [
                    ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor(result_color)),
                    ("ALIGN", (0, 0), (-1, -1), "CENTER"),
                    ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                ]
            )
        )

        elements.append(result_table)
        doc.build(elements, canvasmaker=NumberedCanvas)
        return str(output_file)

    @classmethod
    def generate_annex_7_pdf(
        cls,
        org_meta: dict[str, Any],
        output_path: str | Path,
        journal_items: list[Any] | None = None,
        initial_bank: Decimal = Decimal("0.00"),
        initial_cash: Decimal = Decimal("0.00"),
    ) -> str:
        """
        Generate annex 7 (statement of assets, simplified balance sheet) in A4 portrait.

        The treasury is computed from the opening balances and the journal. The own funds are split into
        the carryover (opening treasury) and the result of the year, so that assets and liabilities balance.
        The other items (land, stocks, receivables, debts) have no data source yet and stay at zero.

        Args:
            org_meta: Identity of the organization.
            output_path: File to create.
            journal_items: Journal entries (dictionaries or ``JournalEntry``); none by default.
            initial_bank: Bank balance on 1 January.
            initial_cash: Cash balance on 1 January.

        Returns:
            The path of the created PDF.
        """
        output_file = Path(output_path).resolve()
        output_file.parent.mkdir(parents=True, exist_ok=True)

        doc = SimpleDocTemplate(str(output_file), pagesize=A4, leftMargin=36, rightMargin=36, topMargin=36, bottomMargin=40)

        styles = cls._create_styles()
        elements = []

        name, cbe_number, _iban, year = _org_fields(org_meta)

        elements.append(Paragraph(f"<b>{name}</b> (N° BCE : {cbe_number})", styles["meta"]))
        elements.append(Spacer(1, 6))

        elements.append(Paragraph("État du Patrimoine — Bilan Simplifié (Annexe 7 AR CSA)", styles["title"]))
        elements.append(Paragraph(f"Synthèse des avoirs, créances, dettes et engagements au 31/12/{year}", styles["subtitle"]))

        entries = [item.to_dict() if isinstance(item, JournalEntry) else item for item in journal_items or []]
        totals = FiscalYearManager.calculate_totals_and_carryover(entries, initial_bank, initial_cash)
        carryover = initial_bank + initial_cash

        assets_rows = [
            [Paragraph("<b>POSTES COMPTABLES DU PATRIMOINE</b>", styles["table_header"]), Paragraph("<b>Montant au 31/12 (€)</b>", styles["table_header"])],
            [Paragraph("<b>1. ACTIF (Avoirs et Créances)</b>", styles["cell"]), Paragraph("", styles["cell"])],
            [Paragraph("&nbsp;&nbsp;• Terrains, constructions & équipements", styles["cell"]), Paragraph("0,00 €", styles["amount"])],
            [Paragraph("&nbsp;&nbsp;• Stocks & marchandises", styles["cell"]), Paragraph("0,00 €", styles["amount"])],
            [Paragraph("&nbsp;&nbsp;• Créances membres, subsides & tiers", styles["cell"]), Paragraph("0,00 €", styles["amount"])],
            [Paragraph("&nbsp;&nbsp;• Avoirs en comptes bancaires", styles["cell"]), Paragraph(_format_euro(totals["final_bank"]), styles["amount"])],
            [Paragraph("&nbsp;&nbsp;• Avoirs en caisse", styles["cell"]), Paragraph(_format_euro(totals["final_cash"]), styles["amount"])],
            [Paragraph("<b>TOTAL DE L'ACTIF</b>", styles["cell"]), Paragraph(f"<b>{_format_euro(totals['total_treasury'])}</b>", styles["amount"])],
            [Paragraph("<b>2. PASSIF (Dettes et Fonds Propres)</b>", styles["cell"]), Paragraph("", styles["cell"])],
            [Paragraph("&nbsp;&nbsp;• Dettes fournisseurs, fiscales & sociales", styles["cell"]), Paragraph("0,00 €", styles["amount"])],
            [Paragraph("&nbsp;&nbsp;• Emprunts & dettes financières", styles["cell"]), Paragraph("0,00 €", styles["amount"])],
            [Paragraph("&nbsp;&nbsp;• Report à nouveau (fonds propres au 01/01)", styles["cell"]), Paragraph(_format_euro(carryover), styles["amount"])],
            [Paragraph("&nbsp;&nbsp;• Résultat de l'exercice (excédent ou déficit)", styles["cell"]), Paragraph(_format_euro(totals["net_result"]), styles["amount"])],
            [Paragraph("<b>TOTAL DU PASSIF</b>", styles["cell"]), Paragraph(f"<b>{_format_euro(carryover + totals['net_result'])}</b>", styles["amount"])],
        ]

        assets_table = Table(assets_rows, colWidths=[380, 140])
        assets_table.setStyle(
            TableStyle(
                [
                    ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#047857")),
                    ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#cbd5e1")),
                    ("ROWBACKGROUNDS", (0, 1), (-1, -1), [colors.white, colors.HexColor("#f8fafc")]),
                    ("BACKGROUND", (0, 7), (-1, 7), colors.HexColor("#dcfce7")),
                    ("BACKGROUND", (0, 13), (-1, 13), colors.HexColor("#e2e8f0")),
                ]
            )
        )

        elements.append(assets_table)
        doc.build(elements, canvasmaker=NumberedCanvas)
        return str(output_file)

    @classmethod
    def generate_budget_pdf(cls, org_meta: dict[str, Any], output_path: str | Path, amounts: dict[str, Decimal] | None = None) -> str:
        """
        Generate the forecast budget of the fiscal year in A4 portrait.

        Only the accounts with a budgeted amount are listed: class 7 accounts as income, the others as expenses.

        Args:
            org_meta: Identity of the organization.
            output_path: File to create.
            amounts: Budgeted amount by PCMN account code (see ``BudgetManager``); an empty budget by default.

        Returns:
            The path of the created PDF.
        """
        output_file = Path(output_path).resolve()
        output_file.parent.mkdir(parents=True, exist_ok=True)

        doc = SimpleDocTemplate(str(output_file), pagesize=A4, leftMargin=36, rightMargin=36, topMargin=36, bottomMargin=40)

        styles = cls._create_styles()
        elements = []

        name, cbe_number, _iban, year = _org_fields(org_meta)

        elements.append(Paragraph(f"<b>{name}</b> (N° BCE : {cbe_number})", styles["meta"]))
        elements.append(Spacer(1, 6))

        elements.append(Paragraph(f"Budget Prévisionnel de l'Exercice {year}", styles["title"]))
        elements.append(Paragraph("Estimations budgétaires des recettes et dépenses soumises à l'Assemblée Générale", styles["subtitle"]))

        accounts = PCMNManager.load_accounts()
        budget = {code: value for code, value in (amounts or {}).items() if value}

        budget_rows = [
            [
                Paragraph("<b>POSTE BUDGETAIRE</b>", styles["table_header"]),
                Paragraph("<b>Recette Estimée (€)</b>", styles["table_header"]),
                Paragraph("<b>Dépense Estimée (€)</b>", styles["table_header"]),
            ]
        ]

        total_income = Decimal("0.00")
        total_expense = Decimal("0.00")
        for code in sorted(budget):
            value = budget[code]
            title = Paragraph(f"{code} — {accounts.get(code, {}).get('label', '')}", styles["cell"])
            if code.startswith("7"):
                total_income += value
                budget_rows.append([title, Paragraph(_format_euro(value), styles["amount"]), Paragraph("—", styles["amount"])])
            else:
                total_expense += value
                budget_rows.append([title, Paragraph("—", styles["amount"]), Paragraph(_format_euro(value), styles["amount"])])

        if not budget:
            budget_rows.append([Paragraph("Aucun montant budgété", styles["cell"]), Paragraph("", styles["cell"]), Paragraph("", styles["cell"])])

        balance = total_income - total_expense
        budget_rows.append(
            [
                Paragraph("<b>TOTAUX ESTIMATIFS</b>", styles["cell"]),
                Paragraph(f"<b>{_format_euro(total_income)}</b>", styles["amount"]),
                Paragraph(f"<b>{_format_euro(total_expense)}</b>", styles["amount"]),
            ]
        )
        budget_rows.append(
            [
                Paragraph("<b>SOLDE PRÉVISIONNEL</b>", styles["cell"]),
                Paragraph(f"<b>{_format_euro(balance, '+' if balance >= Decimal(0) else '')}</b>", styles["amount"]),
                Paragraph("", styles["cell"]),
            ]
        )

        budget_table = Table(budget_rows, colWidths=[280, 120, 120])
        budget_table.setStyle(
            TableStyle(
                [
                    ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#047857")),
                    ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#cbd5e1")),
                    ("ROWBACKGROUNDS", (0, 1), (-1, -3), [colors.white, colors.HexColor("#f8fafc")]),
                    ("BACKGROUND", (0, -2), (-1, -2), colors.HexColor("#e2e8f0")),
                    ("BACKGROUND", (0, -1), (-1, -1), colors.HexColor("#dcfce7")),
                ]
            )
        )

        elements.append(budget_table)
        doc.build(elements, canvasmaker=NumberedCanvas)
        return str(output_file)
