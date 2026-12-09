"""
Module de création et fusion de bons de commande / bulletins de versement SEPA (PDF Recto-Verso)
basé sur une liste de participants CSV et un modèle PDF de fond.
Copyright (C) 2026 Hervé Mathy - GNU GPLv3
"""

import os, re, json, shutil, tempfile, unicodedata, copy
import pandas as pd
from pathlib import Path
from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib.units import mm
from reportlab.pdfgen import canvas
from reportlab.lib.colors import HexColor
from core.sepa.qr_generator import generer_sepa_qr, supprimer_accents_qr
from core.utils.helpers import get_asbl_metadata

try:
    from pypdf import PdfReader, PdfWriter
    PYPDF_AVAILABLE = True
except ImportError:
    PYPDF_AVAILABLE = False


def me_supprimer_accents(text: str) -> str:
    if not text:
        return ""
    nfkd = unicodedata.normalize('NFD', str(text).strip())
    clean = "".join([c for c in nfkd if unicodedata.category(c) != 'Mn'])
    clean = clean.replace('æ', 'ae').replace('Æ', 'AE').replace('œ', 'oe').replace('Œ', 'OE').replace('ß', 'ss')
    return clean


def me_nettoyer_valeur(val: str) -> str:
    if not val:
        return ""
    no_acc = me_supprimer_accents(str(val))
    clean = re.sub(r'[\r\n\t]+', ' ', no_acc)
    clean = re.sub(r'[^a-zA-Z0-9 -]', '', clean)
    return re.sub(r' +', ' ', clean).strip()


def me_preparer_col_str(row_values: list) -> str:
    cleaned = [me_nettoyer_valeur(v) for v in row_values if str(v).strip()]
    cleaned = [c for c in cleaned if c]
    return " ".join(cleaned)


def draw_wrapped_centred_text(c, text: str, cx: float, y_top: float, max_w_mm: float, font_name: str, font_size: float, color, leading_mm: float = 3.5):
    c.setFont(font_name, font_size)
    c.setFillColor(color)
    max_w = max_w_mm * mm
    words = str(text).split(' ')
    lines = []
    cur_line = ''
    for w in words:
        test_line = f"{cur_line} {w}".strip()
        if c.stringWidth(test_line, font_name, font_size) <= max_w:
            cur_line = test_line
        else:
            if cur_line:
                lines.append(cur_line)
            cur_line = w
    if cur_line:
        lines.append(cur_line)
    
    y = y_top
    for line in lines:
        c.drawCentredString(cx, y, line)
        y -= leading_mm * mm
    return y


class BonCommandePdfExporter:
    """
    Module de création et fusion de bons de commande / bulletins de versement SEPA (PDF Recto-Verso)
    basé sur une liste de participants CSV et un modèle PDF de fond.
    """

    @staticmethod
    def _draw_sepa_block(c, p_data: dict, cx_mm: float, mode: int, nom_asbl: str, iban_asbl: str):
        """Dessine les 7 lignes d'instructions SEPA et le code QR centré au Verso."""
        cx = cx_mm * mm
        col_str = p_data['col_str']
        comm_raw = p_data['comm']
        qr_path = p_data['qr_path']

        font_bold = "Helvetica-Bold"
        font_regular = "Helvetica"

        if mode == 1:
            # Mode 1 : 2 colonnes au Verso (cx=74.25mm ou 222.75mm)
            draw_wrapped_centred_text(c, col_str, cx, 196 * mm, 130, font_bold, 10.5, HexColor('#1e3a8a'), 3.4)

            c.setFont(font_bold, 9.5)
            c.setFillColor(HexColor('#1a5276'))
            c.drawCentredString(cx, 189 * mm, "VERSEMENT : Scannez ce code QR")

            c.setFont(font_regular, 9)
            c.setFillColor(HexColor('#475569'))
            c.drawCentredString(cx, 183.5 * mm, "avec votre application bancaire !")

            qr_size = 36 * mm
            if os.path.exists(qr_path):
                c.drawImage(qr_path, cx - qr_size / 2.0, 143 * mm, width=qr_size, height=qr_size)

            c.setFont(font_bold, 9)
            c.setFillColor(HexColor('#dc2626'))
            c.drawCentredString(cx, 135 * mm, "ATTENTION : Adaptez le montant à votre commande !")

            asbl_info_str = f"Compte bancaire : {nom_asbl} — {iban_asbl}"
            draw_wrapped_centred_text(c, asbl_info_str, cx, 127 * mm, 130, font_bold, 8, HexColor('#1e3a8a'), 3.2)

            comm_str = f"Communication : {comm_raw}"
            draw_wrapped_centred_text(c, comm_str, cx, 118 * mm, 130, font_bold, 8.5, HexColor('#0f172a'), 3.2)

        else:
            # Mode 2 : 1 bon par page A4 (Verso droite, cx = 222.75mm)
            draw_wrapped_centred_text(c, col_str, cx, 175 * mm, 135, font_bold, 11, HexColor('#1e3a8a'), 3.6)

            c.setFont(font_bold, 10)
            c.setFillColor(HexColor('#1a5276'))
            c.drawCentredString(cx, 167 * mm, "VERSEMENT : Scannez ce code QR")

            c.setFont(font_regular, 9.5)
            c.setFillColor(HexColor('#475569'))
            c.drawCentredString(cx, 161 * mm, "avec votre application bancaire !")

            qr_size = 44 * mm
            if os.path.exists(qr_path):
                c.drawImage(qr_path, cx - qr_size / 2.0, 112 * mm, width=qr_size, height=qr_size)

            c.setFont(font_bold, 9.5)
            c.setFillColor(HexColor('#dc2626'))
            c.drawCentredString(cx, 102 * mm, "ATTENTION : Adaptez le montant à votre commande !")

            asbl_info_str = f"Compte bancaire : {nom_asbl} — {iban_asbl}"
            draw_wrapped_centred_text(c, asbl_info_str, cx, 93 * mm, 135, font_bold, 8.5, HexColor('#1e3a8a'), 3.5)

            comm_str = f"Communication : {comm_raw}"
            draw_wrapped_centred_text(c, comm_str, cx, 83 * mm, 135, font_bold, 9, HexColor('#0f172a'), 3.5)

    @staticmethod
    def exporter_bons_commande(
        csv_path: str,
        template_pdf_path: str,
        output_pdf_path: str,
        nom_operation: str,
        nom_asbl: str = "",
        iban_asbl: str = "",
        mode_layout: int = 1,
        progress_callback = None,
        **kwargs
    ) -> tuple[bool, str]:
        """
        Génère un fichier PDF prêt à imprimer (Recto/Verso) pour tous les participants du CSV.
        mode_layout: 1 = 2 coupons par page, 2 = 1 coupon par page.
        """
        from core.utils.helpers import get_asbl_metadata
        meta_info = get_asbl_metadata()
        if 'nom_asbel' in kwargs and kwargs['nom_asbel']:
            nom_asbl = kwargs['nom_asbel']
        if not nom_asbl or nom_asbl in ["ASBL", "ASBL Belge", "Votre Nano-ASBL"]:
            nom_asbl = meta_info["nom"] or "Votre ASBL"
        if not iban_asbl or iban_asbl in ["BE68 0000 0000 0000", "BE00 0000 0000 0000"]:
            iban_asbl = meta_info["iban"] or "BE00 0000 0000 0000"

        meta_info = get_asbl_metadata()
        if not nom_asbl or nom_asbl in ["ASBL", "ASBL Belge"]:
            nom_asbl = meta_info["nom"]
        if not iban_asbl or iban_asbl == "BE68 0000 0000 0000":
            iban_asbl = meta_info["iban"]

        if not os.path.exists(csv_path):
            return False, f"Le fichier CSV est introuvable : {csv_path}"

        if not os.path.exists(template_pdf_path):
            return False, f"Le modèle PDF de fond est introuvable : {template_pdf_path}"

        best_df = None
        best_cols = 0
        for enc in ['utf-8-sig', 'utf-8', 'latin-1', 'cp1252']:
            for sep in [';', ',', '\t']:
                try:
                    tmp_df = pd.read_csv(csv_path, sep=sep, encoding=enc, dtype=str).fillna('')
                    if len(tmp_df.columns) > best_cols:
                        best_cols = len(tmp_df.columns)
                        best_df = tmp_df
                except Exception as err:

                    try:

                        
                        SessionManager.get_logger().debug(f"Incident ignoré dans bon_commande.py: {err}")

                    except Exception:

                        pass

        if best_df is None or len(best_df) == 0:
            return False, "Le fichier CSV est vide ou son format n'est pas reconnu."

        def _is_header(first_row):
            combined = " ".join(str(c).lower() for c in first_row.values)
            return any(kw in combined for kw in ["nom", "prénom", "prenom", "client", "contact", "email", "adresse", "rue", "famille", "id", "name"])

        if len(best_df) > 1 and _is_header(best_df.iloc[0]):
            best_df = best_df.iloc[1:].reset_index(drop=True)

        temp_dir = tempfile.mkdtemp(prefix=".temp_order_forms_")

        try:
            w, h = landscape(A4)
            out_dir = os.path.dirname(output_pdf_path)
            if out_dir:
                os.makedirs(out_dir, exist_ok=True)

            op_clean = me_nettoyer_valeur(nom_operation) or "Operation"
            participants = []

            for idx, row in best_df.iterrows():
                vals = [str(v).strip() for v in row.values if str(v).strip()]
                col_str = me_preparer_col_str(vals) if vals else f"Participant {idx+1}"
                
                # Import VCS generator
                from core.utils.helpers import generer_prochaine_vcs_asbel
                comm_raw = generer_prochaine_vcs_asbel()
                qr_path = os.path.join(temp_dir, f"qr_{idx}.png")
                
                try:
                    from PIL import Image
                    qr_res = generer_sepa_qr(iban_asbl, nom_asbl, 0.0, comm_raw)
                    mat = qr_res.get('matrix')
                    if mat:
                        size = len(mat)
                        border = 4
                        scale = 8
                        full_sz = (size + 2 * border) * scale
                        img = Image.new('RGB', (full_sz, full_sz), (255, 255, 255))
                        pixels = img.load()
                        for r in range(size):
                            for col in range(size):
                                if mat[r][col]:
                                    for bx in range(scale):
                                        for by in range(scale):
                                            x = (col + border) * scale + bx
                                            y = (r + border) * scale + by
                                            pixels[x, y] = (0, 0, 0)
                        img.save(qr_path)
                except Exception as e_qr:
                    print(f"Note QR gen: {e_qr}")

                participants.append({
                    'idx': idx,
                    'col_str': col_str,
                    'comm': comm_raw,
                    'qr_path': qr_path
                })
                if progress_callback:
                    progress_callback(idx + 1, len(best_df))

            nb_participants = len(participants)

            if PYPDF_AVAILABLE and template_pdf_path.lower().endswith('.pdf'):
                try:
                    overlay_pdf_path = os.path.join(temp_dir, "sepa_overlay.pdf")
                    c = canvas.Canvas(overlay_pdf_path, pagesize=landscape(A4))

                    if mode_layout == 1:
                        p_idx = 0
                        while p_idx < nb_participants:
                            p1 = participants[p_idx]
                            p2 = participants[p_idx + 1] if (p_idx + 1) < nb_participants else None

                            c.showPage()

                            BonCommandePdfExporter._draw_sepa_block(c, p1, 74.25, 1, nom_asbl, iban_asbl)
                            if p2:
                                BonCommandePdfExporter._draw_sepa_block(c, p2, 222.75, 1, nom_asbl, iban_asbl)
                            c.showPage()
                            p_idx += 2
                    else:
                        for p in participants:
                            c.showPage()
                            BonCommandePdfExporter._draw_sepa_block(c, p, 222.75, 2, nom_asbl, iban_asbl)
                            c.showPage()

                    c.save()

                    bg_reader = PdfReader(template_pdf_path)
                    ov_reader = PdfReader(overlay_pdf_path)
                    writer = PdfWriter()

                    nb_bg = len(bg_reader.pages)
                    nb_ov = len(ov_reader.pages)

                    for idx in range(nb_ov):
                        is_verso = (idx % 2 == 1)
                        if is_verso:
                            if nb_bg >= 2:
                                bg_page = copy.deepcopy(bg_reader.pages[1])
                                ov_page = copy.deepcopy(ov_reader.pages[idx])
                                bg_page.merge_page(ov_page)
                                writer.add_page(bg_page)
                            else:
                                writer.add_page(copy.deepcopy(ov_reader.pages[idx]))
                        else:
                            bg_page = copy.deepcopy(bg_reader.pages[0])
                            ov_page = copy.deepcopy(ov_reader.pages[idx])
                            bg_page.merge_page(ov_page)
                            writer.add_page(bg_page)

                    with open(output_pdf_path, 'wb') as f:
                        writer.write(f)

                    total_pages = len(writer.pages)
                    return True, f"Bons de commande générés avec succès ({nb_participants} participant(s), {total_pages} page(s) au total)."

                except Exception as e_pypdf:
                    print(f"Note pypdf vector merge : {e_pypdf}")

            return False, "Impossible de traiter le modèle PDF."

        finally:
            shutil.rmtree(temp_dir, ignore_errors=True)
