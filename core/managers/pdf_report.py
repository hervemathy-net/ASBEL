"""
PdfReportManager — Official PDF reports (journal, annexes 7 and 8, budget)
ASB€L
Copyright (C) 2026 Hervé Mathy - GNU GPLv3
"""

import datetime
from decimal import Decimal
from pathlib import Path
from typing import Any
from xml.sax.saxutils import escape

from reportlab.lib import colors
from reportlab.lib.enums import TA_RIGHT
from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib.styles import ParagraphStyle, getSampleStyleSheet
from reportlab.pdfgen import canvas
from reportlab.platypus import Paragraph, SimpleDocTemplate, Spacer, Table, TableStyle

from core.managers.fiscal_year import FiscalYearManager
from core.managers.fixed_assets import FixedAssetManager
from core.managers.i18n import I18nManager
from core.managers.pcmn import PCMNManager
from core.models.fixed_asset import FixedAsset
from core.models.journal_entry import JournalEntry
from core.utils.money import to_money
from core.utils.pdf_fonts import get_pdf_fonts
from core.utils.supporting_docs import get_doc_label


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
    """ReportLab canvas adding the footer and the "Page X of Y" numbering to every page."""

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

        self.drawString(30, 18, I18nManager.tr("pr_footer"))
        self.drawRightString(width - 30, 18, I18nManager.tr("pr_page").format(page=self._pageNumber, total=page_count))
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
        amount_style = ParagraphStyle("TableAmount", parent=mono_style, alignment=TA_RIGHT)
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
    def _start_document(cls, org_meta: dict[str, Any], output_path: str | Path, title: str, subtitle: str) -> tuple[SimpleDocTemplate, Path, dict[str, ParagraphStyle], list]:
        """
        Create the A4 portrait document shared by the short documents (organization line, title and subtitle).

        Returns:
            A tuple ``(document, output file, styles, elements already added)``.
        """
        output_file = Path(output_path).resolve()
        output_file.parent.mkdir(parents=True, exist_ok=True)

        doc = SimpleDocTemplate(str(output_file), pagesize=A4, leftMargin=36, rightMargin=36, topMargin=36, bottomMargin=40, title=title)
        styles = cls._create_styles()

        name, cbe_number, _iban, _year = _org_fields(org_meta)
        elements = [
            Paragraph(I18nManager.tr("pr_org_line").format(name=escape(str(name)), cbe=escape(str(cbe_number))), styles["meta"]),
            Spacer(1, 6),
            Paragraph(escape(title), styles["title"]),
            Paragraph(escape(subtitle), styles["subtitle"]),
        ]
        return doc, output_file, styles, elements

    @staticmethod
    def _cell(text: Any, style: ParagraphStyle, bold: bool = False) -> Paragraph:
        """Build a table cell from a plain text (escaped for ReportLab)."""
        content = escape(str(text))
        return Paragraph(f"<b>{content}</b>" if bold else content, style)

    @staticmethod
    def _grid_table(rows: list[list[Paragraph]], col_widths: list[int], total_row: bool = False) -> Table:
        """Build a table with a green header row, alternating body rows and, optionally, a highlighted last row."""
        table = Table(rows, colWidths=col_widths, repeatRows=1)
        last_body = len(rows) - 2 if total_row else len(rows) - 1
        commands = [
            ("BACKGROUND", (0, 0), (-1, 0), colors.HexColor("#047857")),
            ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#cbd5e1")),
            ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ]
        if last_body >= 1:
            commands.append(("ROWBACKGROUNDS", (0, 1), (-1, last_body), [colors.white, colors.HexColor("#f8fafc")]))
        if total_row:
            commands.append(("BACKGROUND", (0, -1), (-1, -1), colors.HexColor("#dcfce7")))
        table.setStyle(TableStyle(commands))
        return table

    @classmethod
    def generate_journal_pdf(
        cls,
        journal_items: list[Any],
        org_meta: dict[str, Any],
        output_path: str | Path,
        filters: list[tuple[str, str]] | None = None,
    ) -> str:
        """
        Generate the official journal in A4 landscape.

        Args:
            journal_items: Journal entries (dictionaries or ``JournalEntry``).
            org_meta: Identity of the organization.
            output_path: File to create.
            filters: Active filters as ``(label, value)`` pairs. When given and not empty, the report is
                marked as a filtered view and lists them.

        Returns:
            The path of the created PDF.
        """
        output_file = Path(output_path).resolve()
        output_file.parent.mkdir(parents=True, exist_ok=True)

        doc = SimpleDocTemplate(str(output_file), pagesize=landscape(A4), leftMargin=30, rightMargin=30, topMargin=30, bottomMargin=40)

        styles = cls._create_styles()
        elements = []

        name, cbe_number, iban, year = _org_fields(org_meta)

        elements.append(Paragraph(I18nManager.tr("pr_org_line_journal").format(name=name, cbe=cbe_number, iban=iban), styles["meta"]))
        elements.append(Spacer(1, 8))

        elements.append(Paragraph(I18nManager.tr("pr_journal_title").format(year=year), styles["title"]))
        elements.append(Paragraph(I18nManager.tr("pr_journal_subtitle"), styles["subtitle"]))

        if filters:
            lines = [f"<b>{I18nManager.tr('pr_filter_title')}</b>"]
            lines += [f"• <b>{escape(label)}</b> {escape(value)}" for label, value in filters]
            filter_box = Table([[Paragraph("<br/>".join(lines), styles["meta"])]], colWidths=[doc.width])
            filter_box.setStyle(
                TableStyle(
                    [
                        ("BACKGROUND", (0, 0), (-1, -1), colors.HexColor("#fef3c7")),
                        ("BOX", (0, 0), (-1, -1), 0.75, colors.HexColor("#d97706")),
                        ("LEFTPADDING", (0, 0), (-1, -1), 8),
                        ("RIGHTPADDING", (0, 0), (-1, -1), 8),
                        ("TOPPADDING", (0, 0), (-1, -1), 6),
                        ("BOTTOMPADDING", (0, 0), (-1, -1), 6),
                    ]
                )
            )
            elements.append(filter_box)
            elements.append(Spacer(1, 10))

        headers = [
            I18nManager.tr("pr_col_number"),
            I18nManager.tr("col_date"),
            I18nManager.tr("col_counterparty"),
            I18nManager.tr("pr_col_reason"),
            I18nManager.tr("pr_col_pcmn"),
            I18nManager.tr("pr_col_income"),
            I18nManager.tr("pr_col_expense"),
            I18nManager.tr("col_account"),
            I18nManager.tr("pr_col_doc"),
        ]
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
                    Paragraph(escape(str(entry.counterparty)), styles["cell"]),
                    Paragraph(escape(f"{entry.reason} / {entry.category}"), styles["cell"]),
                    Paragraph(str(entry.pcmn_code), styles["mono"]),
                    Paragraph(income_text, styles["amount"]),
                    Paragraph(expense_text, styles["amount"]),
                    Paragraph(_account_label(str(entry.account)), styles["cell"]),
                    Paragraph(get_doc_label(entry.supporting_doc), styles["cell"]),
                ]
            )

        net_result = total_income - total_expense
        table_data.append(
            [
                Paragraph(f"<b>{I18nManager.tr('pr_totals')}</b>", styles["cell"]),
                Paragraph("", styles["cell"]),
                Paragraph("", styles["cell"]),
                Paragraph(f"<b>{I18nManager.tr('pr_net_result').format(amount=_format_euro(net_result))}</b>", styles["cell"]),
                Paragraph("", styles["cell"]),
                Paragraph(f"<b>{_format_euro(total_income, '+')}</b>", styles["amount"]),
                Paragraph(f"<b>{_format_euro(total_expense, '-')}</b>", styles["amount"]),
                Paragraph("", styles["cell"]),
                Paragraph("", styles["cell"]),
            ]
        )

        col_widths = [34, 62, 165, 240, 52, 68, 68, 50, 40]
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
                    ("SPAN", (0, -1), (2, -1)),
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

        elements.append(Paragraph(I18nManager.tr("pr_org_line").format(name=name, cbe=cbe_number), styles["meta"]))
        elements.append(Spacer(1, 6))

        elements.append(Paragraph(I18nManager.tr("pr_a8_title"), styles["title"]))
        elements.append(Paragraph(I18nManager.tr("pr_a8_subtitle").format(year=year), styles["subtitle"]))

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
            [
                Paragraph(f"<b>{I18nManager.tr('pr_a8_income_header')}</b>", styles["table_header"]),
                Paragraph(f"<b>{I18nManager.tr('col_amount')}</b>", styles["table_header"]),
            ]
        ]
        for code in sorted(accounts.keys()):
            if code.startswith("7"):
                value = totals_by_account.get(code, Decimal("0.00"))
                income_rows.append(
                    [Paragraph(f"<b>{code}</b> — {PCMNManager.get_account_name(code)}", styles["cell"]), Paragraph(_format_euro(value), styles["amount"])]
                )

        income_rows.append(
            [
                Paragraph(f"<b>{I18nManager.tr('pr_a8_income_total')}</b>", styles["cell"]),
                Paragraph(f"<b>{_format_euro(total_income, '+')}</b>", styles["amount"]),
            ]
        )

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
            [
                Paragraph(f"<b>{I18nManager.tr('pr_a8_expense_header')}</b>", styles["table_header"]),
                Paragraph(f"<b>{I18nManager.tr('col_amount')}</b>", styles["table_header"]),
            ]
        ]
        for code in sorted(accounts.keys()):
            if code.startswith("6"):
                value = totals_by_account.get(code, Decimal("0.00"))
                expense_rows.append(
                    [Paragraph(f"<b>{code}</b> — {PCMNManager.get_account_name(code)}", styles["cell"]), Paragraph(_format_euro(value), styles["amount"])]
                )

        expense_rows.append(
            [
                Paragraph(f"<b>{I18nManager.tr('pr_a8_expense_total')}</b>", styles["cell"]),
                Paragraph(f"<b>{_format_euro(total_expense, '-')}</b>", styles["amount"]),
            ]
        )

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
        result_label = I18nManager.tr("pr_a8_surplus" if net_result >= Decimal(0) else "pr_a8_deficit")
        result_color = "#059669" if net_result >= Decimal(0) else "#dc2626"

        result_table = Table(
            [
                [
                    Paragraph(f"<b>{I18nManager.tr('pr_a8_result').format(label=result_label)}</b>", styles["table_header"]),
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
        fixed_assets: list[FixedAsset] | None = None,
    ) -> str:
        """
        Generate annex 7 (statement of assets, simplified balance sheet) in A4 portrait.

        The treasury is computed from the opening balances and the journal. The fixed assets come from the
        register of the active fiscal year (residual value on 31 December). The own funds are split into the
        carryover (opening treasury and opening residual value of the fixed assets) and the result of the year
        (journal result + acquisitions - depreciation), so that assets and liabilities balance; this assumes
        that the purchase of an asset is also entered as an expense in the journal.
        The other items (stocks, receivables, debts) have no data source yet and stay at zero.

        Args:
            org_meta: Identity of the organization.
            output_path: File to create.
            journal_items: Journal entries (dictionaries or ``JournalEntry``); none by default.
            initial_bank: Bank balance on 1 January.
            initial_cash: Cash balance on 1 January.
            fixed_assets: Fixed assets of the organization; when ``None``, the register of the active
                fiscal year is read.

        Returns:
            The path of the created PDF.
        """
        output_file = Path(output_path).resolve()
        output_file.parent.mkdir(parents=True, exist_ok=True)

        doc = SimpleDocTemplate(str(output_file), pagesize=A4, leftMargin=36, rightMargin=36, topMargin=36, bottomMargin=40)

        styles = cls._create_styles()
        elements = []

        name, cbe_number, _iban, year = _org_fields(org_meta)

        elements.append(Paragraph(I18nManager.tr("pr_org_line").format(name=name, cbe=cbe_number), styles["meta"]))
        elements.append(Spacer(1, 6))

        elements.append(Paragraph(I18nManager.tr("pr_a7_title"), styles["title"]))
        elements.append(Paragraph(I18nManager.tr("pr_a7_subtitle").format(year=year), styles["subtitle"]))

        entries = [item.to_dict() if isinstance(item, JournalEntry) else item for item in journal_items or []]
        totals = FiscalYearManager.calculate_totals_and_carryover(entries, initial_bank, initial_cash)
        assets = FixedAssetManager.load_assets() if fixed_assets is None else fixed_assets
        assets_summary = FixedAssetManager.summarize(assets, int(year))
        carryover = initial_bank + initial_cash + assets_summary["opening"]
        year_result = totals["net_result"] + assets_summary["acquisitions"] - assets_summary["depreciation"]
        total_assets = totals["total_treasury"] + assets_summary["closing"]

        assets_rows = [
            [
                Paragraph(f"<b>{I18nManager.tr('pr_a7_items_header')}</b>", styles["table_header"]),
                Paragraph(f"<b>{I18nManager.tr('pr_a7_amount_header')}</b>", styles["table_header"]),
            ],
            [Paragraph(f"<b>{I18nManager.tr('pr_a7_assets')}</b>", styles["cell"]), Paragraph("", styles["cell"])],
            [
                Paragraph(f"&nbsp;&nbsp;• {I18nManager.tr('pr_a7_fixed')}", styles["cell"]),
                Paragraph(_format_euro(assets_summary["closing"]), styles["amount"]),
            ],
            [Paragraph(f"&nbsp;&nbsp;• {I18nManager.tr('pr_a7_stocks')}", styles["cell"]), Paragraph("0,00 €", styles["amount"])],
            [Paragraph(f"&nbsp;&nbsp;• {I18nManager.tr('pr_a7_receivables')}", styles["cell"]), Paragraph("0,00 €", styles["amount"])],
            [Paragraph(f"&nbsp;&nbsp;• {I18nManager.tr('pr_a7_bank')}", styles["cell"]), Paragraph(_format_euro(totals["final_bank"]), styles["amount"])],
            [Paragraph(f"&nbsp;&nbsp;• {I18nManager.tr('pr_a7_cash')}", styles["cell"]), Paragraph(_format_euro(totals["final_cash"]), styles["amount"])],
            [
                Paragraph(f"<b>{I18nManager.tr('pr_a7_total_assets')}</b>", styles["cell"]),
                Paragraph(f"<b>{_format_euro(total_assets)}</b>", styles["amount"]),
            ],
            [Paragraph(f"<b>{I18nManager.tr('pr_a7_liabilities')}</b>", styles["cell"]), Paragraph("", styles["cell"])],
            [Paragraph(f"&nbsp;&nbsp;• {I18nManager.tr('pr_a7_debts')}", styles["cell"]), Paragraph("0,00 €", styles["amount"])],
            [Paragraph(f"&nbsp;&nbsp;• {I18nManager.tr('pr_a7_loans')}", styles["cell"]), Paragraph("0,00 €", styles["amount"])],
            [Paragraph(f"&nbsp;&nbsp;• {I18nManager.tr('pr_a7_carryover')}", styles["cell"]), Paragraph(_format_euro(carryover), styles["amount"])],
            [Paragraph(f"&nbsp;&nbsp;• {I18nManager.tr('pr_a7_result')}", styles["cell"]), Paragraph(_format_euro(year_result), styles["amount"])],
            [
                Paragraph(f"<b>{I18nManager.tr('pr_a7_total_liabilities')}</b>", styles["cell"]),
                Paragraph(f"<b>{_format_euro(carryover + year_result)}</b>", styles["amount"]),
            ],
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
        Generate the forecast budget in A4 portrait.

        The budget is titled with the year following the open fiscal year, since it is prepared for the coming year.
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

        elements.append(Paragraph(I18nManager.tr("pr_org_line").format(name=name, cbe=cbe_number), styles["meta"]))
        elements.append(Spacer(1, 6))

        elements.append(Paragraph(I18nManager.tr("pr_bd_title").format(year=int(year) + 1), styles["title"]))
        elements.append(Paragraph(I18nManager.tr("pr_bd_subtitle"), styles["subtitle"]))

        budget = {code: value for code, value in (amounts or {}).items() if value}

        budget_rows = [
            [
                Paragraph(f"<b>{I18nManager.tr('pr_bd_item')}</b>", styles["table_header"]),
                Paragraph(f"<b>{I18nManager.tr('pr_bd_income')}</b>", styles["table_header"]),
                Paragraph(f"<b>{I18nManager.tr('pr_bd_expense')}</b>", styles["table_header"]),
            ]
        ]

        total_income = Decimal("0.00")
        total_expense = Decimal("0.00")
        for code in sorted(budget):
            value = budget[code]
            title = Paragraph(f"{code} — {PCMNManager.get_account_name(code)}", styles["cell"])
            if code.startswith("7"):
                total_income += value
                budget_rows.append([title, Paragraph(_format_euro(value), styles["amount"]), Paragraph("—", styles["amount"])])
            else:
                total_expense += value
                budget_rows.append([title, Paragraph("—", styles["amount"]), Paragraph(_format_euro(value), styles["amount"])])

        if not budget:
            budget_rows.append([Paragraph(I18nManager.tr("pr_bd_none"), styles["cell"]), Paragraph("", styles["cell"]), Paragraph("", styles["cell"])])

        balance = total_income - total_expense
        budget_rows.append(
            [
                Paragraph(f"<b>{I18nManager.tr('pr_bd_totals')}</b>", styles["cell"]),
                Paragraph(f"<b>{_format_euro(total_income)}</b>", styles["amount"]),
                Paragraph(f"<b>{_format_euro(total_expense)}</b>", styles["amount"]),
            ]
        )
        budget_rows.append(
            [
                Paragraph(f"<b>{I18nManager.tr('pr_bd_balance')}</b>", styles["cell"]),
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

    @classmethod
    def _order_listing(cls, orders: list[dict[str, Any]], title: str, styles: dict[str, ParagraphStyle], with_total: bool) -> list:
        """
        Build the listing of orders (customer, items, structured reference, amount), preceded by its title.

        Args:
            orders: Orders to list.
            title: Title shown above the table.
            styles: Paragraph styles, as returned by ``_create_styles``.
            with_total: Whether a last row gives the total amount.

        Returns:
            The flowables to add to the document.
        """
        header, cell, amount = styles["table_header"], styles["cell"], styles["amount"]
        rows = [[cls._cell(I18nManager.tr(key), header, True) for key in ("cp_col_client", "pr_sp_col_items", "pr_col_reference", "col_amount")]]
        total = Decimal("0.00")
        for order in orders:
            value = to_money(order.get("amount"))
            total += value
            items = ", ".join(f"{product} × {quantity}" for product, quantity in (order.get("items") or {}).items()) or "—"
            rows.append(
                [
                    cls._cell(order.get("name", "—"), cell),
                    cls._cell(items, cell),
                    cls._cell(order.get("structured_reference", "—"), styles["mono"]),
                    cls._cell(_format_euro(value), amount),
                ]
            )
        if with_total:
            rows.append([cls._cell(I18nManager.tr("pr_totals"), cell, True), cls._cell("", cell), cls._cell("", cell), cls._cell(_format_euro(total), amount, True)])
        return [Paragraph(f"<b>{escape(title)}</b>", styles["meta"]), Spacer(1, 4), cls._grid_table(rows, [125, 165, 113, 120], with_total)]

    @classmethod
    def generate_supplier_summary_pdf(
        cls, paid_orders: list[dict[str, Any]], unpaid_orders: list[dict[str, Any]], campaign_name: str, org_meta: dict[str, Any], output_path: str | Path
    ) -> str:
        """
        Generate the summary of a campaign to hand over to the supplier, in A4 portrait.

        The totals, the quantities to order per product and the detail only count the paid orders. A second
        table lists the order forms received but not paid yet, which are counted nowhere else.

        Args:
            paid_orders: Paid orders of the campaign.
            unpaid_orders: Orders whose form was handed back but which are not paid.
            campaign_name: Name of the campaign.
            org_meta: Identity of the organization.
            output_path: File to create.

        Returns:
            The path of the created PDF.
        """
        subtitle = I18nManager.tr("pr_sp_subtitle").format(name=campaign_name, date=datetime.date.today().strftime("%d/%m/%Y"))
        doc, output_file, styles, elements = cls._start_document(org_meta, output_path, I18nManager.tr("pr_sp_title"), subtitle)
        header, cell, amount = styles["table_header"], styles["cell"], styles["amount"]

        total = sum((to_money(order.get("amount")) for order in paid_orders), Decimal("0.00"))
        quantities: dict[str, int] = {}
        for order in paid_orders:
            for product, quantity in (order.get("items") or {}).items():
                quantities[product] = quantities.get(product, 0) + int(quantity or 0)

        summary_rows = [
            [cls._cell(I18nManager.tr("pr_sp_summary"), header, True), cls._cell("", header)],
            [cls._cell(I18nManager.tr("pr_sp_order_count"), cell), cls._cell(len(paid_orders), amount)],
            [cls._cell(I18nManager.tr("pr_sp_total_amount"), cell), cls._cell(_format_euro(total), amount)],
        ]
        elements += [cls._grid_table(summary_rows, [380, 143]), Spacer(1, 14)]

        if quantities:
            product_rows = [[cls._cell(I18nManager.tr("pr_sp_products_header"), header, True), cls._cell(I18nManager.tr("pr_sp_col_quantity"), header, True)]]
            product_rows += [[cls._cell(product, cell), cls._cell(quantity, amount)] for product, quantity in sorted(quantities.items())]
            elements += [cls._grid_table(product_rows, [380, 143]), Spacer(1, 14)]

        if paid_orders:
            elements += [*cls._order_listing(paid_orders, I18nManager.tr("pr_sp_orders_header"), styles, with_total=True), Spacer(1, 14)]
        if unpaid_orders:
            elements += cls._order_listing(unpaid_orders, I18nManager.tr("pr_sp_unpaid_header"), styles, with_total=False)

        doc.build(elements, canvasmaker=NumberedCanvas)
        return str(output_file)

    @classmethod
    def generate_campaign_closing_pdf(
        cls, campaign_name: str, summary: dict[str, Any], paid_orders: list[dict[str, Any]], org_meta: dict[str, Any], output_path: str | Path
    ) -> str:
        """
        Generate the closing report of a campaign, in A4 portrait.

        A closed campaign is settled: the report only gives the paid orders (totals, then the detail of
        each order, which makes it the supporting document of all the related entries).

        Args:
            campaign_name: Name of the campaign.
            summary: Figures of the campaign, as returned by ``CampaignManager.summarize_closing``.
            paid_orders: Paid orders of the campaign, listed after the totals.
            org_meta: Identity of the organization.
            output_path: File to create.

        Returns:
            The path of the created PDF.
        """
        subtitle = I18nManager.tr("pr_cl_subtitle").format(name=campaign_name, date=datetime.date.today().strftime("%d/%m/%Y"))
        doc, output_file, styles, elements = cls._start_document(org_meta, output_path, I18nManager.tr("pr_cl_title"), subtitle)
        header, cell, amount = styles["table_header"], styles["cell"], styles["amount"]

        elements += [Paragraph(f"<b>{escape(I18nManager.tr('pr_cl_status'))}</b>", styles["meta"]), Spacer(1, 10)]

        rows = [
            [
                cls._cell(I18nManager.tr("pr_cl_results"), header, True),
                cls._cell(I18nManager.tr("pr_cl_col_orders"), header, True),
                cls._cell(I18nManager.tr("col_amount"), header, True),
            ],
            [
                cls._cell(I18nManager.tr("pr_cl_paid"), cell),
                cls._cell(summary["paid_count"], amount),
                cls._cell(_format_euro(summary["paid_total"]), amount),
            ],
        ]
        elements += [cls._grid_table(rows, [293, 90, 140]), Spacer(1, 16)]
        if paid_orders:
            elements += [*cls._order_listing(paid_orders, I18nManager.tr("pr_cl_listing_header"), styles, with_total=True), Spacer(1, 16)]

        elements.append(Paragraph(f"<b>{escape(I18nManager.tr('pr_cl_attestation_header'))}</b>", styles["meta"]))
        elements.append(Spacer(1, 4))
        elements.append(Paragraph(escape(I18nManager.tr("pr_cl_attestation").format(name=campaign_name)), cell))
        elements.append(Spacer(1, 14))
        elements.append(Paragraph(escape(I18nManager.tr("pr_cl_note")), styles["subtitle"]))

        doc.build(elements, canvasmaker=NumberedCanvas)
        return str(output_file)

    @classmethod
    def generate_cash_sheet_pdf(cls, event_name: str, figures: dict[str, Any], org_meta: dict[str, Any], output_path: str | Path) -> str:
        """
        Generate the cash sheet (closing count) of a counter session, in A4 portrait.

        Args:
            event_name: Name of the event or counter.
            figures: Amounts of the session, under the keys ``initial`` (cash float), ``counted`` (cash counted),
                ``net`` (net cash receipts), ``electronic`` (QR code and card sales) and ``total``.
            org_meta: Identity of the organization.
            output_path: File to create.

        Returns:
            The path of the created PDF.
        """
        subtitle = I18nManager.tr("pr_cs_subtitle").format(event=event_name, date=datetime.date.today().strftime("%d/%m/%Y"))
        doc, output_file, styles, elements = cls._start_document(org_meta, output_path, I18nManager.tr("pr_cs_title"), subtitle)
        header, cell, amount = styles["table_header"], styles["cell"], styles["amount"]
        values = {key: to_money(value) for key, value in figures.items()}

        def section(title: str, lines: list[tuple[str, Decimal]], is_total: bool = False) -> Table:
            rows = [[cls._cell(title, header, True), cls._cell(I18nManager.tr("col_amount"), header, True)]]
            rows += [[cls._cell(label, cell, is_total), cls._cell(_format_euro(value), amount, is_total)] for label, value in lines]
            return cls._grid_table(rows, [380, 143], total_row=is_total)

        elements += [
            section(
                I18nManager.tr("pr_cs_cash_header"),
                [
                    (I18nManager.tr("pr_cs_initial"), values["initial"]),
                    (I18nManager.tr("pr_cs_counted"), values["counted"]),
                    (I18nManager.tr("pr_cs_net"), values["net"]),
                ],
            ),
            Spacer(1, 14),
            section(I18nManager.tr("pr_cs_electronic_header"), [(I18nManager.tr("pr_cs_electronic"), values["electronic"])]),
            Spacer(1, 14),
            section(I18nManager.tr("pr_cs_total_header"), [(I18nManager.tr("pr_cs_total"), values["total"])], is_total=True),
            Spacer(1, 40),
            Paragraph(escape(I18nManager.tr("pr_cs_signature")), cell),
            Spacer(1, 20),
            Paragraph(escape(I18nManager.tr("pr_cs_note")), styles["subtitle"]),
        ]

        doc.build(elements, canvasmaker=NumberedCanvas)
        return str(output_file)
