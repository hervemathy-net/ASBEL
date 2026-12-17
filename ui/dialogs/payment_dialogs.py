"""
Payment dialogs — SEPA QR code payment window shared by the counter and the campaigns
ASB€L
Copyright (C) 2026 Hervé Mathy - GNU GPLv3
"""

from core.managers.i18n import I18nManager
from core.sepa.qr_generator import generate_sepa_qr, matrix_to_qpixmap
from core.utils.formatters import format_euro
from core.utils.organization import get_organization_metadata
from ui.dialogs.messages import show_message  # noqa: F401  (kept for the callbacks' convenience)
from ui.managers.dialog import DialogManager
from ui.managers.factory import create_button
from ui.managers.theme import ThemeManager
from ui.qt_compat import QFormLayout, QFrame, QHBoxLayout, QLabel, Qt, QVBoxLayout
from ui.utils.assets import apply_window_icon


def show_payment_qr(parent_widget, amount: float, reference: str, label: str = "", on_confirm=None, on_save_pdf=None):
    """
    Show the SEPA QR code payment window of an amount, under a structured reference.

    Args:
        parent_widget: Widget the dialog is attached to.
        amount: Amount to pay.
        reference: Structured reference (VCS) of the payment.
        label: Optional name of the payer, shown under the title.
        on_confirm: Optional function called with the dialog when the user confirms that the payment is
            received; the dialog is closed afterwards. Without it, the payment is matched later
            with the bank statement.
        on_save_pdf: Optional function called with the dialog when the user asks for the payment sheet as a PDF.
    """
    organization = get_organization_metadata()
    iban = organization.get("iban") or "BE00 0000 0000 0000"
    beneficiary_name = organization.get("name") or I18nManager.tr("org_default_name")
    sepa_data = generate_sepa_qr(iban=iban, beneficiary_name=beneficiary_name, amount=amount, reference=reference)

    dlg = DialogManager.create_dialog(parent_widget, I18nManager.tr("cd_dialog"))
    dlg.setWindowTitle(f"ASB€L — {I18nManager.tr('cd_qr_window')}")
    dlg.resize(460, 560)
    apply_window_icon(dlg)

    lay = QVBoxLayout(dlg)
    lay.setContentsMargins(18, 18, 18, 18)
    lay.setSpacing(12)

    hdr = QLabel(I18nManager.tr("cd_scan_header").format(amount=format_euro(amount)))
    hdr.setObjectName("viewTitle")
    hdr.setAlignment(Qt.AlignCenter)
    lay.addWidget(hdr)

    if label:
        lbl_name = QLabel(f"<b>{label}</b>")
        lbl_name.setAlignment(Qt.AlignCenter)
        lay.addWidget(lbl_name)

    qpix = matrix_to_qpixmap(sepa_data.get("matrix"), target_px=240)
    if qpix:
        lbl_img = QLabel()
        lbl_img.setAlignment(Qt.AlignCenter)
        lbl_img.setPixmap(qpix)
        lay.addWidget(lbl_img)

    card_info = QFrame()
    card_info.setProperty("class", "card-frame")
    f_info = QFormLayout(card_info)
    f_info.addRow(I18nManager.tr("cd_qr_amount"), QLabel(f"<b>{format_euro(amount)}</b>"))
    f_info.addRow(I18nManager.tr("cd_qr_ref"), QLabel(f"<b><font color='{ThemeManager.get_color_hex('info')}'>{reference}</font></b>"))
    f_info.addRow(I18nManager.tr("cd_qr_beneficiary"), QLabel(f"{beneficiary_name}"))
    f_info.addRow(I18nManager.tr("cd_qr_iban"), QLabel(f"<code>{iban}</code>"))
    lay.addWidget(card_info)

    b_lay = QHBoxLayout()
    if on_confirm:

        def confirm_payment():
            on_confirm(dlg)
            dlg.accept()

        b_lay.addWidget(
            create_button(
                I18nManager.tr("cd_paid_button"), role="primary", icon="save", tooltip=I18nManager.tr("cd_paid_tooltip"), on_click=confirm_payment
            ),
            2,
        )
    if on_save_pdf:
        b_lay.addWidget(
            create_button(
                I18nManager.tr("pq_save_pdf"),
                role="secondary" if on_confirm else "primary",
                icon="pdf",
                tooltip=I18nManager.tr("pq_save_pdf_tooltip"),
                on_click=lambda: on_save_pdf(dlg),
            ),
            2,
        )
    b_lay.addWidget(create_button(I18nManager.tr("cancel" if on_confirm else "close"), role="cancel", icon="close", on_click=dlg.reject), 1)
    lay.addLayout(b_lay)

    dlg.exec()
