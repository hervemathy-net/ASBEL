"""
Order forms — Creation of SEPA order forms / payment slips (double-sided PDF) merged with a
PDF background template, from a CSV list of participants.
Copyright (C) 2026 Hervé Mathy - GNU GPLv3
"""

import contextlib
import csv
import io
import os
import re
import shutil
import tempfile

from reportlab.lib.colors import HexColor
from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib.units import mm
from reportlab.pdfgen import canvas

from core.managers.i18n import SUPPORTED_LANGUAGES, I18nManager
from core.managers.session import SessionManager
from core.sepa.qr_generator import generate_sepa_qr, strip_accents_qr
from core.utils.formatters import format_euro
from core.utils.organization import get_organization_metadata
from core.utils.pdf_fonts import get_pdf_fonts
from core.utils.structured_reference import next_structured_reference

try:
    from pypdf import PdfReader, PdfWriter

    PYPDF_AVAILABLE = True
except ImportError:
    PYPDF_AVAILABLE = False


def _log_ignored(err):
    """Log an ignored incident at debug level, without ever raising."""
    with contextlib.suppress(Exception):
        SessionManager.get_logger().debug(f"Ignored incident in order_form.py: {err}")


def clean_value(value: str) -> str:
    """Make a CSV value safe for printing: no accents, no line break, only letters, digits, spaces and hyphens."""
    if not value:
        return ""
    no_accents = strip_accents_qr(str(value))
    clean = re.sub(r"[\r\n\t]+", " ", no_accents)
    clean = re.sub(r"[^a-zA-Z0-9 -]", "", clean)
    return re.sub(r" +", " ", clean).strip()


def build_label(row_values: list) -> str:
    """Join the cleaned, non-empty values of a CSV row into the label printed on a participant's form."""
    cleaned = [clean_value(v) for v in row_values if str(v).strip()]
    return " ".join(c for c in cleaned if c)


# Words identifying the first row of a participants CSV as a header row.
_HEADER_WORDS = frozenset({"nom", "prénom", "prenom", "client", "contact", "email", "adresse", "rue", "famille", "id", "name"})


def _is_header_row(cells: list[str]) -> bool:
    """Tell whether a CSV row looks like a header row (one of its words is a known column name)."""
    words = re.findall(r"\w+", " ".join(cells).lower())
    return any(word in _HEADER_WORDS for word in words)


def read_recipients(csv_path: str) -> list[list[str]]:
    """
    Read the participants of a CSV file, the encoding and the separator being detected.

    This is the only reader of the participants list: the orders registered in the campaign and
    the printed order forms are both built from its result, so that they stay aligned.

    Args:
        csv_path: Path of the CSV file.

    Returns:
        One list of non-empty cells per participant. Empty rows are ignored, and so is the first
        row when it looks like a header.
    """
    raw_rows = []
    for encoding in ("utf-8-sig", "latin-1"):
        try:
            with open(csv_path, encoding=encoding, newline="") as f:
                sample = f.read(4096)
                f.seek(0)
                delimiter = ";" if sample.count(";") > sample.count(",") else ("," if "," in sample else "\t")
                raw_rows = list(csv.reader(f, delimiter=delimiter))
        except (OSError, UnicodeDecodeError, csv.Error) as err:
            _log_ignored(err)
            continue
        if raw_rows:
            break

    rows = [[cell.strip() for cell in row if cell.strip()] for row in raw_rows]
    rows = [row for row in rows if row]
    if rows and _is_header_row(rows[0]):
        rows = rows[1:]
    return rows


def draw_wrapped_centred_text(pdf, text: str, cx: float, y_top: float, max_w_mm: float, font_name: str, font_size: float, color, leading_mm: float = 3.5):
    """
    Draw a text centred on ``cx``, wrapped on several lines so that none is wider than ``max_w_mm``.

    Args:
        pdf: ReportLab canvas.
        text: Text to draw.
        cx: Horizontal centre, in points.
        y_top: Vertical position of the first line, in points.
        max_w_mm: Maximum width of a line, in millimetres.
        font_name: ReportLab font name.
        font_size: Font size in points.
        color: Fill colour.
        leading_mm: Distance between two lines, in millimetres.

    Returns:
        The vertical position under the last line, in points.
    """
    pdf.setFont(font_name, font_size)
    pdf.setFillColor(color)
    max_w = max_w_mm * mm
    words = str(text).split(" ")
    lines = []
    current_line = ""
    for word in words:
        test_line = f"{current_line} {word}".strip()
        if pdf.stringWidth(test_line, font_name, font_size) <= max_w:
            current_line = test_line
        else:
            if current_line:
                lines.append(current_line)
            current_line = word
    if current_line:
        lines.append(current_line)

    y = y_top
    for line in lines:
        pdf.drawCentredString(cx, y, line)
        y -= leading_mm * mm
    return y


class OrderFormPdfExporter:
    """
    Creates the SEPA order forms / payment slips (double-sided PDF) of a campaign: a PDF background
    template merged with the data of a CSV list of participants.
    """

    @staticmethod
    def _draw_sepa_block(pdf, participant: dict, cx_mm: float, mode: int, org_name: str, org_iban: str):
        """Draw the payment instructions and the centred QR code on the back of a form."""
        cx = cx_mm * mm
        label = participant["label"]
        reference = participant["reference"]
        qr_path = participant["qr_path"]

        fonts = get_pdf_fonts()
        font_bold = fonts["bold"]
        font_regular = fonts["main"]
        font_mono = fonts["mono_bold"]

        if mode == 1:
            # Mode 1: 2 columns on the back (cx = 74.25 mm or 222.75 mm)
            draw_wrapped_centred_text(pdf, label, cx, 196 * mm, 130, font_bold, 10.5, HexColor("#1e3a8a"), 3.4)

            pdf.setFont(font_bold, 9.5)
            pdf.setFillColor(HexColor("#1a5276"))
            pdf.drawCentredString(cx, 189 * mm, I18nManager.tr("of_pay_title"))

            pdf.setFont(font_regular, 9)
            pdf.setFillColor(HexColor("#475569"))
            pdf.drawCentredString(cx, 183.5 * mm, I18nManager.tr("of_pay_scan"))

            qr_size = 36 * mm
            if os.path.exists(qr_path):
                pdf.drawImage(qr_path, cx - qr_size / 2.0, 143 * mm, width=qr_size, height=qr_size)

            pdf.setFont(font_bold, 9)
            pdf.setFillColor(HexColor("#dc2626"))
            pdf.drawCentredString(cx, 135 * mm, I18nManager.tr("of_pay_warning"))

            account_text = I18nManager.tr("of_pay_account").format(name=org_name, iban=org_iban)
            draw_wrapped_centred_text(pdf, account_text, cx, 127 * mm, 130, font_mono, 7.5, HexColor("#1e3a8a"), 3.2)

            reference_text = I18nManager.tr("of_pay_reference").format(reference=reference)
            draw_wrapped_centred_text(pdf, reference_text, cx, 118 * mm, 130, font_mono, 8, HexColor("#0f172a"), 3.2)

        else:
            # Mode 2: one form per A4 page (back, right side, cx = 222.75 mm)
            draw_wrapped_centred_text(pdf, label, cx, 175 * mm, 135, font_bold, 11, HexColor("#1e3a8a"), 3.6)

            pdf.setFont(font_bold, 10)
            pdf.setFillColor(HexColor("#1a5276"))
            pdf.drawCentredString(cx, 167 * mm, I18nManager.tr("of_pay_title"))

            pdf.setFont(font_regular, 9.5)
            pdf.setFillColor(HexColor("#475569"))
            pdf.drawCentredString(cx, 161 * mm, I18nManager.tr("of_pay_scan"))

            qr_size = 44 * mm
            if os.path.exists(qr_path):
                pdf.drawImage(qr_path, cx - qr_size / 2.0, 112 * mm, width=qr_size, height=qr_size)

            pdf.setFont(font_bold, 9.5)
            pdf.setFillColor(HexColor("#dc2626"))
            pdf.drawCentredString(cx, 102 * mm, I18nManager.tr("of_pay_warning"))

            account_text = I18nManager.tr("of_pay_account").format(name=org_name, iban=org_iban)
            draw_wrapped_centred_text(pdf, account_text, cx, 93 * mm, 135, font_mono, 8, HexColor("#1e3a8a"), 3.5)

            reference_text = I18nManager.tr("of_pay_reference").format(reference=reference)
            draw_wrapped_centred_text(pdf, reference_text, cx, 83 * mm, 135, font_mono, 8.5, HexColor("#0f172a"), 3.5)

    @staticmethod
    def _draw_centred_block(pdf, participant: dict, page_width: float, page_height: float, org_name: str, org_iban: str):
        """
        Draw the payment instructions and the QR code centred in the upper half of a page (layout 3).

        All the positions are relative to the top of the page, so that the block fits in the upper half
        whatever the orientation of the page.
        """
        cx = page_width / 2.0
        label = participant["label"]
        reference = participant["reference"]
        qr_path = participant["qr_path"]
        max_width_mm = min(130.0, page_width / mm - 20.0)

        fonts = get_pdf_fonts()
        font_bold = fonts["bold"]
        font_regular = fonts["main"]
        font_mono = fonts["mono_bold"]

        def top(offset_mm: float) -> float:
            return page_height - offset_mm * mm

        draw_wrapped_centred_text(pdf, label, cx, top(14), max_width_mm, font_bold, 10.5, HexColor("#1e3a8a"), 3.4)

        pdf.setFont(font_bold, 9.5)
        pdf.setFillColor(HexColor("#1a5276"))
        pdf.drawCentredString(cx, top(22), I18nManager.tr("of_pay_title"))

        pdf.setFont(font_regular, 9)
        pdf.setFillColor(HexColor("#475569"))
        pdf.drawCentredString(cx, top(27.5), I18nManager.tr("of_pay_scan"))

        qr_size = 38 * mm
        if os.path.exists(qr_path):
            pdf.drawImage(qr_path, cx - qr_size / 2.0, top(32) - qr_size, width=qr_size, height=qr_size)

        pdf.setFont(font_bold, 9)
        pdf.setFillColor(HexColor("#dc2626"))
        pdf.drawCentredString(cx, top(76), I18nManager.tr("of_pay_warning"))

        account_text = I18nManager.tr("of_pay_account").format(name=org_name, iban=org_iban)
        draw_wrapped_centred_text(pdf, account_text, cx, top(83), max_width_mm, font_mono, 7.5, HexColor("#1e3a8a"), 3.2)

        reference_text = I18nManager.tr("of_pay_reference").format(reference=reference)
        draw_wrapped_centred_text(pdf, reference_text, cx, top(92), max_width_mm, font_mono, 8, HexColor("#0f172a"), 3.2)

    @staticmethod
    def _write_qr_image(matrix: list[list[bool]], qr_path: str):
        """Save a QR Code matrix as a PNG image (4-module quiet zone, 8 pixels per module)."""
        from PIL import Image

        size = len(matrix)
        border = 4
        scale = 8
        full_size = (size + 2 * border) * scale
        img = Image.new("RGB", (full_size, full_size), (255, 255, 255))
        pixels = img.load()
        for row in range(size):
            for col in range(size):
                if matrix[row][col]:
                    for dx in range(scale):
                        for dy in range(scale):
                            pixels[(col + border) * scale + dx, (row + border) * scale + dy] = (0, 0, 0)
        img.save(qr_path)

    @staticmethod
    def export_payment_page(output_pdf_path: str, label: str, reference: str, amount: float) -> str:
        """
        Create the one-page payment sheet of a single participant.

        It shows the SEPA QR code (amount included), the account of the association and the structured
        reference. It is used for an order form added afterwards, when printing the whole series again
        is not worth it.

        Args:
            output_pdf_path: Path of the PDF to create.
            label: Name of the participant.
            reference: Structured reference to pay with.
            amount: Amount of the order.

        Returns:
            The path of the created PDF.
        """
        organization = get_organization_metadata()
        org_name = organization.get("name") or I18nManager.tr("org_default_name")
        org_iban = organization.get("iban") or "BE00 0000 0000 0000"

        out_dir = os.path.dirname(output_pdf_path)
        if out_dir:
            os.makedirs(out_dir, exist_ok=True)

        fonts = get_pdf_fonts()
        page_width, page_height = A4
        cx = page_width / 2.0
        pdf = canvas.Canvas(output_pdf_path, pagesize=A4)

        y = draw_wrapped_centred_text(pdf, org_name, cx, page_height - 30 * mm, 150, fonts["bold"], 14, HexColor("#047857"), 5.5)
        pdf.setFont(fonts["bold"], 11)
        pdf.setFillColor(HexColor("#1a5276"))
        pdf.drawCentredString(cx, y - 6 * mm, I18nManager.tr("of_page_title"))
        y = draw_wrapped_centred_text(pdf, label, cx, y - 16 * mm, 150, fonts["bold"], 12, HexColor("#1e3a8a"), 5)

        pdf.setFont(fonts["main"], 10)
        pdf.setFillColor(HexColor("#475569"))
        pdf.drawCentredString(cx, y - 8 * mm, I18nManager.tr("of_pay_title"))
        pdf.drawCentredString(cx, y - 13 * mm, I18nManager.tr("of_pay_scan"))

        qr_size = 70 * mm
        qr_bottom = y - 20 * mm - qr_size
        matrix = generate_sepa_qr(org_iban, org_name, float(amount), reference).get("matrix")
        if matrix:
            border = 4
            module = qr_size / (len(matrix) + 2 * border)
            left = cx - qr_size / 2.0
            pdf.setFillColor(HexColor("#000000"))
            for row_index, row in enumerate(matrix):
                for col_index, is_dark in enumerate(row):
                    if is_dark:
                        pdf.rect(
                            left + (col_index + border) * module,
                            qr_bottom + qr_size - (row_index + border + 1) * module,
                            module + 0.1,
                            module + 0.1,
                            stroke=0,
                            fill=1,
                        )

        y = qr_bottom - 10 * mm
        pdf.setFont(fonts["bold"], 12)
        pdf.setFillColor(HexColor("#0f172a"))
        pdf.drawCentredString(cx, y, I18nManager.tr("of_pay_amount").format(amount=format_euro(amount)))
        account_text = I18nManager.tr("of_pay_account").format(name=org_name, iban=org_iban)
        y = draw_wrapped_centred_text(pdf, account_text, cx, y - 9 * mm, 150, fonts["mono"], 9, HexColor("#1e3a8a"), 4)
        reference_text = I18nManager.tr("of_pay_reference").format(reference=reference)
        draw_wrapped_centred_text(pdf, reference_text, cx, y - 3 * mm, 150, fonts["mono_bold"], 10, HexColor("#0f172a"), 4)

        pdf.save()
        return output_pdf_path

    @staticmethod
    def export_order_forms(
        csv_path: str | None,
        template_pdf_path: str,
        output_pdf_path: str,
        operation_name: str,
        org_name: str = "",
        org_iban: str = "",
        layout_mode: int = 1,
        references: list[str] | None = None,
        progress_callback=None,
        recipients: list[list[str]] | None = None,
    ) -> tuple[bool, str]:
        """
        Generate a ready-to-print PDF (front and back) with one order form per participant of the CSV.

        Args:
            csv_path: CSV list of the participants (encoding and separator are detected). Ignored, and may be
                None, when ``recipients`` is given.
            template_pdf_path: PDF background template (page 1 = front, page 2 = back). With layout 3, only
                page 1 is used (front of each form); the back is blank apart from the generated part.
            output_pdf_path: Path of the PDF to create.
            operation_name: Name of the operation (campaign, event). Currently unused.
            org_name: Name of the beneficiary. The organization of the active fiscal year is used when empty or generic.
            org_iban: IBAN of the beneficiary. The one of the active fiscal year is used when empty or generic.
            layout_mode: 1 = two forms per page, 2 = one form per page (landscape, side by side),
                3 = one form per page, user file on the front and generated part centred in the upper half of the back.
            references: Structured references to print, one per participant in the order of ``read_recipients``.
                A new reference is generated for each participant when omitted.
            progress_callback: Optional function called as ``callback(done, total)`` after each participant.
            recipients: Participants given directly (one list of cells per participant, as returned by
                ``read_recipients``) instead of being read from the CSV file.

        Returns:
            A tuple ``(success, message)``; the message is displayed to the user.
        """
        organization = get_organization_metadata()
        generic_names = {"ASBL", "ASBL Belge"}
        generic_names.update(I18nManager.tr("org_default_name", lang) for lang in SUPPORTED_LANGUAGES)
        if not org_name or org_name in generic_names:
            org_name = organization["name"] or I18nManager.tr("org_default_name")
        if not org_iban or org_iban in ["BE68 0000 0000 0000", "BE00 0000 0000 0000"]:
            org_iban = organization["iban"] or "BE00 0000 0000 0000"

        if recipients is None and not (csv_path and os.path.exists(csv_path)):
            return False, I18nManager.tr("of_csv_missing").format(path=csv_path)

        if not os.path.exists(template_pdf_path):
            return False, I18nManager.tr("of_template_missing").format(path=template_pdf_path)

        if recipients is None:
            recipients = read_recipients(csv_path)
        if not recipients:
            return False, I18nManager.tr("of_csv_empty")

        if references is not None and len(references) != len(recipients):
            return False, I18nManager.tr("of_references_mismatch").format(references=len(references), recipients=len(recipients))

        temp_dir = tempfile.mkdtemp(prefix=".temp_order_forms_")

        try:
            out_dir = os.path.dirname(output_pdf_path)
            if out_dir:
                os.makedirs(out_dir, exist_ok=True)

            participants = []

            for idx, values in enumerate(recipients):
                label = build_label(values) or I18nManager.tr("cp_default_participant").format(number=idx + 1)

                reference = references[idx] if references is not None else next_structured_reference()
                qr_path = os.path.join(temp_dir, f"qr_{idx}.png")

                try:
                    qr_data = generate_sepa_qr(org_iban, org_name, 0.0, reference)
                    matrix = qr_data.get("matrix")
                    if matrix:
                        OrderFormPdfExporter._write_qr_image(matrix, qr_path)
                except Exception as qr_err:
                    _log_ignored(f"QR code generation failed: {qr_err}")

                participants.append({"idx": idx, "label": label, "reference": reference, "qr_path": qr_path})
                if progress_callback:
                    progress_callback(idx + 1, len(recipients))

            participant_count = len(participants)
            failure_detail = I18nManager.tr("of_pypdf_missing")

            if PYPDF_AVAILABLE and template_pdf_path.lower().endswith(".pdf"):
                try:
                    overlay_pdf_path = os.path.join(temp_dir, "sepa_overlay.pdf")
                    page_size = landscape(A4)
                    if layout_mode == 3:
                        # The generated pages follow the size of the page supplied by the user
                        first_page = PdfReader(template_pdf_path).pages[0]
                        page_size = (float(first_page.mediabox.width), float(first_page.mediabox.height))
                    overlay = canvas.Canvas(overlay_pdf_path, pagesize=page_size)

                    if layout_mode == 1:
                        index = 0
                        while index < participant_count:
                            left = participants[index]
                            right = participants[index + 1] if (index + 1) < participant_count else None

                            # Front: empty overlay page (the background template is enough)
                            overlay.showPage()

                            OrderFormPdfExporter._draw_sepa_block(overlay, left, 74.25, 1, org_name, org_iban)
                            if right:
                                OrderFormPdfExporter._draw_sepa_block(overlay, right, 222.75, 1, org_name, org_iban)
                            overlay.showPage()
                            index += 2
                    elif layout_mode == 2:
                        for participant in participants:
                            overlay.showPage()
                            OrderFormPdfExporter._draw_sepa_block(overlay, participant, 222.75, 2, org_name, org_iban)
                            overlay.showPage()
                    else:
                        for participant in participants:
                            overlay.showPage()
                            OrderFormPdfExporter._draw_centred_block(overlay, participant, page_size[0], page_size[1], org_name, org_iban)
                            overlay.showPage()

                    overlay.save()

                    with open(template_pdf_path, "rb") as template_file:
                        template_bytes = template_file.read()
                    overlay_reader = PdfReader(overlay_pdf_path)
                    writer = PdfWriter()

                    background_pages = len(PdfReader(io.BytesIO(template_bytes)).pages)
                    overlay_pages = len(overlay_reader.pages)

                    for page_idx in range(overlay_pages):
                        overlay_page = overlay_reader.pages[page_idx]
                        is_back = page_idx % 2 == 1
                        if is_back and (background_pages < 2 or layout_mode == 3):
                            writer.add_page(overlay_page)
                            continue

                        # pypdf 7: a page must be attached to the writer before it is merged. The template is
                        # read again for each page so that every output page gets its own copy of the background.
                        background_page = PdfReader(io.BytesIO(template_bytes)).pages[1 if is_back else 0]
                        merged_page = writer.add_page(background_page)
                        merged_page.merge_page(overlay_page)

                    with open(output_pdf_path, "wb") as f:
                        writer.write(f)

                    total_pages = len(writer.pages)
                    return True, I18nManager.tr("of_done").format(count=participant_count, pages=total_pages)

                except Exception as pdf_err:
                    _log_ignored(f"Vector merge with pypdf failed: {pdf_err}")
                    failure_detail = f"{type(pdf_err).__name__} : {pdf_err}"

            return False, I18nManager.tr("of_failed").format(detail=failure_detail)

        finally:
            shutil.rmtree(temp_dir, ignore_errors=True)
