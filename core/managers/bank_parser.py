"""
BankParserManager — Gestionnaire Centralisé d'Importation d'Extraits Bancaires (CSV et CODA)
ASB€L v0.7.64
Copyright (C) 2026 Hervé Mathy - GNU GPLv3
"""

import os, json, csv, re, logging
from pathlib import Path
from decimal import Decimal, ROUND_HALF_UP
from typing import Dict, Any, List, Optional
from core.models.ecriture import EcritureComptable
from core.managers.pcmn import PCMNManager
from core.storage.session import SessionManager

logger = logging.getLogger("ASBEL.BankParserManager")

class BankParserManager:
    """
    Gestionnaire centralisé pour la détection, le parsing, la normalisation
    et la classification PCMN des fichiers d'extraits bancaires (CSV Belges et CODA).
    """

    DEFAULT_IMPORT_MODELS = {
        "Beobank CSV": {
            "delimiter": ";",
            "start_line": 2,
            "date_format": "JJ/MM/AAAA",
            "encoding": "ISO-8859-1",
            "amount_mode": "double",
            "col_date": 1,
            "col_debit": 3,
            "col_credit": 4,
            "col_tiers": 5,
            "col_solde": 6,
            "col_motif": 7,
            "col_amount": 0
        },
        "Belfius CSV": {
            "delimiter": ";",
            "start_line": 2,
            "date_format": "JJ/MM/AAAA",
            "encoding": "ISO-8859-1",
            "amount_mode": "single",
            "col_date": 2,
            "col_tiers": 5,
            "col_amount": 11,
            "col_motif": 15,
            "col_debit": 0,
            "col_credit": 0,
            "col_solde": 0
        },
        "BNP Paribas Fortis CSV": {
            "delimiter": ";",
            "start_line": 2,
            "date_format": "JJ/MM/AAAA",
            "encoding": "ISO-8859-1",
            "amount_mode": "single",
            "col_date": 2,
            "col_amount": 4,
            "col_tiers": 9,
            "col_motif": 10,
            "col_debit": 0,
            "col_credit": 0,
            "col_solde": 0
        },
        "KBC / CBC CSV": {
            "delimiter": ";",
            "start_line": 2,
            "date_format": "JJ/MM/AAAA",
            "encoding": "ISO-8859-1",
            "amount_mode": "double",
            "col_date": 6,
            "col_solde": 10,
            "col_credit": 11,
            "col_debit": 12,
            "col_tiers": 15,
            "col_motif": 18,
            "col_amount": 0
        },
        "ING Belgique CSV": {
            "delimiter": ";",
            "start_line": 2,
            "date_format": "JJ/MM/AAAA",
            "encoding": "ISO-8859-1",
            "amount_mode": "single",
            "col_date": 5,
            "col_amount": 7,
            "col_tiers": 9,
            "col_motif": 11,
            "col_debit": 0,
            "col_credit": 0,
            "col_solde": 0
        },
        "Argenta CSV": {
            "delimiter": ";",
            "start_line": 2,
            "date_format": "JJ/MM/AAAA",
            "encoding": "ISO-8859-1",
            "amount_mode": "single",
            "col_date": 2,
            "col_amount": 6,
            "col_tiers": 10,
            "col_motif": 11,
            "col_debit": 0,
            "col_credit": 0,
            "col_solde": 0
        },
        "Modèle Personnalisé": {
            "delimiter": ";",
            "start_line": 2,
            "date_format": "JJ/MM/AAAA",
            "encoding": "UTF-8",
            "amount_mode": "single",
            "col_date": 1,
            "col_tiers": 2,
            "col_motif": 3,
            "col_amount": 4,
            "col_debit": 0,
            "col_credit": 0,
            "col_solde": 0
        }
    }

    @classmethod
    def load_import_presets(cls) -> Dict[str, Dict[str, Any]]:
        p = SessionManager.get_path("import_models.json")
        if p.exists():
            try:
                with open(p, "r", encoding="utf-8") as f:
                    data = json.load(f)
                    if isinstance(data, dict):
                        merged = dict(data)
                        for k, v in cls.DEFAULT_IMPORT_MODELS.items():
                            if k not in merged:
                                merged[k] = v
                        return merged
            except Exception as err:
                logger.warning(f"Impossible de lire import_models.json : {err}")
        return dict(cls.DEFAULT_IMPORT_MODELS)

    @classmethod
    def save_import_presets(cls, presets_dict: Dict[str, Dict[str, Any]]):
        p = SessionManager.get_path("import_models.json")
        try:
            with open(p, "w", encoding="utf-8") as f:
                json.dump(presets_dict, f, indent=2, ensure_ascii=False)
        except Exception as err:
            logger.error(f"Erreur lors de la sauvegarde d'import_models.json : {err}")

    @classmethod
    def normaliser_date(cls, d_str: str, fmt: str = "JJ/MM/AAAA") -> str:
        d = str(d_str or "").strip()
        if not d:
            return ""
        if re.match(r'^\d{4}-\d{2}-\d{2}$', d):
            return d
        parts = re.split(r'[/.\\-]', d)
        if len(parts) == 3:
            p0, p1, p2 = parts[0].zfill(2), parts[1].zfill(2), parts[2]
            if len(p2) == 4 and fmt in ["JJ/MM/AAAA", "JJ-MM-AAAA"]:
                return f"{p2}-{p1}-{p0}"
            elif len(p0) == 4:
                return f"{p0}-{p1}-{p2.zfill(2)}"
        return d

    @classmethod
    def auto_detect_config(cls, filepath: str) -> Optional[Dict[str, Any]]:
        if not filepath or not os.path.exists(filepath):
            return None

        encodings = ["ISO-8859-1", "UTF-8", "CP1252"]
        best_enc = "ISO-8859-1"
        lines = []

        for enc in encodings:
            try:
                with open(filepath, "r", encoding=enc) as f:
                    lines = [f.readline() for _ in range(25)]
                lines = [l for l in lines if l.strip()]
                if lines:
                    best_enc = enc
                    break
            except Exception as err:
                logger.debug(f"Test encodage {enc} échoué pour {filepath}: {err}")

        if not lines:
            return None

        delims = [";", ",", "\t"]
        best_delim = ";"
        max_cols = 0
        for d in delims:
            counts = [len(l.split(d)) for l in lines[:5]]
            if counts and min(counts) > 1 and min(counts) > max_cols:
                max_cols = min(counts)
                best_delim = d

        start_line = 2
        header_row = []
        for idx, line in enumerate(lines, 1):
            parts = [p.strip().lower() for p in line.split(best_delim)]
            line_txt = "".join(parts)
            if any(k in line_txt for k in ["date", "datum", "tiers", "libellé", "libelle", "nom", "montant", "débit", "debit", "crédit", "credit", "solde", "compte"]):
                start_line = idx + 1
                header_row = [p.strip().lower() for p in line.split(best_delim)]
                break

        fn_lower = os.path.basename(filepath).lower()
        header_str = "".join(header_row)

        if "beobank" in fn_lower or ("débit" in header_row and "crédit" in header_row and "libellé" in header_row):
            return {
                "preset": "Beobank CSV",
                "delimiter": ";",
                "start_line": 2,
                "encoding": best_enc,
                "amount_mode": "double",
                "col_date": 1,
                "col_debit": 3,
                "col_credit": 4,
                "col_tiers": 5,
                "col_solde": 6,
                "col_motif": 7,
                "col_amount": 0
            }
        elif "fortis" in fn_lower or "bnp" in fn_lower or "numéro de séquence" in header_str or "date d'exécution" in header_str:
            return {
                "preset": "BNP Paribas Fortis CSV",
                "delimiter": ";",
                "start_line": 2,
                "encoding": best_enc,
                "amount_mode": "single",
                "col_date": 2,
                "col_amount": 4,
                "col_tiers": 9,
                "col_motif": 10,
                "col_debit": 0,
                "col_credit": 0,
                "col_solde": 0
            }
        elif "belfius" in fn_lower or "date de comptabilisation" in header_str or "nom contrepartie" in header_str:
            return {
                "preset": "Belfius CSV",
                "delimiter": ";",
                "start_line": start_line,
                "encoding": best_enc,
                "amount_mode": "single",
                "col_date": 2,
                "col_tiers": 5,
                "col_amount": 11,
                "col_motif": 15,
                "col_debit": 0,
                "col_credit": 0,
                "col_solde": 0
            }
        elif "kbc" in fn_lower or "cbc" in fn_lower or "nom de la rubrique" in header_str or ("crédit" in header_str and "débit" in header_str and "contrepartie" in header_str):
            return {
                "preset": "KBC / CBC CSV",
                "delimiter": ";",
                "start_line": 2,
                "encoding": best_enc,
                "amount_mode": "double",
                "col_date": 6,
                "col_solde": 10,
                "col_credit": 11,
                "col_debit": 12,
                "col_tiers": 15,
                "col_motif": 18,
                "col_amount": 0
            }
        elif "ing" in fn_lower or ("date comptable" in header_str and "détails du mouvement" in header_str):
            return {
                "preset": "ING Belgique CSV",
                "delimiter": ";",
                "start_line": 2,
                "encoding": best_enc,
                "amount_mode": "single",
                "col_date": 5,
                "col_amount": 7,
                "col_tiers": 9,
                "col_motif": 11,
                "col_debit": 0,
                "col_credit": 0,
                "col_solde": 0
            }
        elif "argenta" in fn_lower or "date de l'opération" in header_str or "communication 1" in header_str:
            return {
                "preset": "Argenta CSV",
                "delimiter": ";",
                "start_line": 2,
                "encoding": best_enc,
                "amount_mode": "single",
                "col_date": 2,
                "col_amount": 6,
                "col_tiers": 10,
                "col_motif": 11,
                "col_debit": 0,
                "col_credit": 0,
                "col_solde": 0
            }

        col_date = 1
        col_tiers = 2
        col_motif = 3
        col_amount = 4
        col_debit = 0
        col_credit = 0
        col_solde = 0
        amount_mode = "single"

        if header_row:
            for idx, col_name in enumerate(header_row, 1):
                if any(k in col_name for k in ["date", "datum", "execution", "comptabilisation"]):
                    col_date = idx
                elif any(k in col_name for k in ["libelle", "libellé", "contrepartie", "tiers", "nom"]):
                    col_tiers = idx
                elif any(k in col_name for k in ["motif", "communication", "remarque", "detail", "message"]):
                    col_motif = idx
                elif "debit" in col_name or "débit" in col_name:
                    col_debit = idx
                    amount_mode = "double"
                elif "credit" in col_name or "crédit" in col_name:
                    col_credit = idx
                    amount_mode = "double"
                elif any(k in col_name for k in ["montant", "bedrag", "amount"]):
                    col_amount = idx
                elif "solde" in col_name or "saldo" in col_name:
                    col_solde = idx

        return {
            "preset": "Modèle Personnalisé",
            "delimiter": best_delim,
            "start_line": start_line,
            "encoding": best_enc,
            "amount_mode": amount_mode,
            "col_date": col_date,
            "col_tiers": col_tiers,
            "col_motif": col_motif,
            "col_amount": col_amount,
            "col_debit": col_debit,
            "col_credit": col_credit,
            "col_solde": col_solde
        }

    @classmethod
    def parse_file(cls, filepath: str, model_config: Optional[Dict[str, Any]] = None) -> List[EcritureComptable]:
        """
        Parse un fichier d'extrait bancaire CSV ou CODA et retourne la liste des écritures typées EcritureComptable.
        """
        if not filepath or not os.path.exists(filepath):
            logger.error(f"Fichier bancaire introuvable : {filepath}")
            return []

        cfg = model_config or cls.auto_detect_config(filepath)
        if not cfg:
            logger.warning(f"Impossible de déterminer la configuration pour {filepath}")
            return []

        d_str = cfg.get("delimiter", ";")
        start_line = int(cfg.get("start_line", 2))
        fmt_date = cfg.get("date_format", "JJ/MM/AAAA")
        enc_code = cfg.get("encoding", "ISO-8859-1")
        is_double = cfg.get("amount_mode", "single") == "double"

        idx_date = int(cfg.get("col_date", 1)) - 1
        idx_tiers = int(cfg.get("col_tiers", 2)) - 1
        idx_motif = int(cfg.get("col_motif", 3)) - 1
        idx_amt = int(cfg.get("col_amount", 4)) - 1
        idx_debit = int(cfg.get("col_debit", 0)) - 1
        idx_credit = int(cfg.get("col_credit", 0)) - 1
        idx_solde = int(cfg.get("col_solde", 0)) - 1

        extracted_ops = []
        lines = []
        try:
            with open(filepath, "r", encoding=enc_code, errors="replace") as f:
                lines = f.readlines()
        except Exception as err:
            logger.warning(f"Échec de lecture avec encodage {enc_code}, bascule latin1 : {err}")
            try:
                with open(filepath, "r", encoding="latin1", errors="replace") as f:
                    lines = f.readlines()
            except Exception as e2:
                logger.error(f"Erreur critique de lecture du fichier : {e2}")
                return []

        if start_line - 1 < len(lines):
            reader = csv.reader(lines[start_line-1:], delimiter=d_str)
            for row in reader:
                if not row:
                    continue

                max_req = max(idx_date, idx_tiers, idx_motif)
                if is_double:
                    max_req = max(max_req, idx_debit, idx_credit)
                else:
                    max_req = max(max_req, idx_amt)

                if len(row) > max_req:
                    dt_raw = row[idx_date].strip() if idx_date < len(row) else ""
                    dt_val = cls.normaliser_date(dt_raw, fmt_date)
                    t_val = row[idx_tiers].strip() if idx_tiers < len(row) else "Divers"
                    m_val = row[idx_motif].strip() if idx_motif < len(row) else "Import CSV"

                    solde_val = Decimal("0.00")
                    if idx_solde >= 0 and idx_solde < len(row):
                        s_raw = row[idx_solde].replace("", "").replace(",", ".").strip()
                        try:
                            solde_val = Decimal(s_raw).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
                        except Exception:
                            solde_val = Decimal("0.00")

                    recette = Decimal("0.00")
                    depense = Decimal("0.00")

                    if is_double:
                        cred_raw = row[idx_credit].replace("", "").replace(",", ".").strip() if idx_credit >= 0 and idx_credit < len(row) else ""
                        deb_raw = row[idx_debit].replace("", "").replace(",", ".").strip() if idx_debit >= 0 and idx_debit < len(row) else ""
                        if cred_raw:
                            try:
                                recette = abs(Decimal(cred_raw)).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
                            except Exception:
                                pass
                        if deb_raw:
                            try:
                                depense = abs(Decimal(deb_raw)).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
                            except Exception:
                                pass
                    else:
                        amt_raw = row[idx_amt].replace("", "").replace(",", ".").strip() if idx_amt >= 0 and idx_amt < len(row) else ""
                        try:
                            val_num = Decimal(amt_raw).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
                            if val_num < Decimal("0.00"):
                                depense = abs(val_num)
                            else:
                                recette = val_num
                        except Exception as err:
                            logger.debug(f"Montant invalide ligne CSV : {err}")

                    if (recette > Decimal("0.00") or depense > Decimal("0.00")) and dt_val:
                        code_pcmn = PCMNManager.detect_pcmn_code(m_val, t_val, is_recipe=(recette > Decimal("0.00")))
                        ecr = EcritureComptable(
                            date=dt_val,
                            tiers=t_val,
                            motif=m_val,
                            categorie="Banque",
                            pcmn_code=code_pcmn,
                            recette=recette,
                            depense=depense,
                            solde=solde_val,
                            compte="Banque",
                            note=f"Import {cfg.get('preset', 'CSV')}",
                            pj="—"
                        )
                        extracted_ops.append(ecr)

        return extracted_ops
