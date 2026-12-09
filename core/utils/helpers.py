"""
ASB€L v0.7.64 — Utilitaires Facade et Moteur Métier Central
Separation stricte core / ui sans imports circulaires.
Copyright (C) 2026 Hervé Mathy - GNU GPLv3
"""

import os, json
from pathlib import Path
from core.storage.session import SessionManager
from core.storage.container import ArchiveManager, AsbelContainerManager
from core.calculators.regulatory import VATCalculator, HeritageTaxCalculator, VolunteerExpenseCalculator, DepreciationCalculator
from core.utils.formatters import clean_float, filtrer_doublons_importation


def get_asbl_metadata() -> dict:
    """
    Lit meta.json du conteneur d'exercice actif et renvoie les coordonnées officielles de l'ASBL.
    Gère toutes les variantes de clés (asbl_name, asbel_name, nom_asbl, nom, iban, numero_compte_bancaire).
    """
    meta_p = SessionManager.get_path("meta.json")
    meta_data = {}
    if meta_p.exists():
        try:
            with open(meta_p, "r", encoding="utf-8") as f:
                meta_data = json.load(f)
        except Exception as err:

            try:

                
                SessionManager.get_logger().debug(f"Incident ignoré dans helpers.py: {err}")

            except Exception:

                pass

    nom = meta_data.get("asbl_name") or meta_data.get("asbel_name") or meta_data.get("nom_asbl") or meta_data.get("nom") or "Votre ASBL"
    bce = meta_data.get("bce") or "0000.000.000"
    iban = meta_data.get("iban") or meta_data.get("numero_compte_bancaire") or "BE68 0000 0000 0000"
    annee = int(meta_data.get("annee", 2026) or 2026)

    return {
        "nom": nom,
        "asbl_name": nom,
        "bce": bce,
        "iban": iban,
        "annee": annee,
        "raw": meta_data
    }


def generer_prochaine_vcs_asbel(target_year: int = None) -> str:
    """
    Génère une communication structurée VCS belge officielle (12 chiffres, Modulo 97)
    +++YYYY/CCCC/CCCC5+++ centralisée et 100% unique enregistrée dans meta.json.
    """
    meta_p = SessionManager.get_path("meta.json")
    meta_data = {}
    if meta_p.exists():
        try:
            with open(meta_p, "r", encoding="utf-8") as f:
                meta_data = json.load(f)
        except Exception as err:

            try:

                
                SessionManager.get_logger().debug(f"Incident ignoré dans helpers.py: {err}")

            except Exception:

                pass

    annee = target_year or meta_data.get("annee", 2026) or 2026
    vcs_counter = int(meta_data.get("vcs_counter", 0)) + 1
    meta_data["vcs_counter"] = vcs_counter

    try:
        with open(meta_p, "w", encoding="utf-8") as f:
            json.dump(meta_data, f, indent=2, ensure_ascii=False)
    except Exception as err:

        try:

            
            SessionManager.get_logger().debug(f"Incident ignoré dans helpers.py: {err}")

        except Exception:

            pass

    base_num = int(f"{annee:04d}{vcs_counter:06d}")
    rem = base_num % 97
    check_digits = 97 if rem == 0 else rem

    full_12 = f"{base_num}{check_digits:02d}"
    vcs_formatted = f"+++{full_12[:3]}/{full_12[3:7]}/{full_12[7:]}+++"
    return vcs_formatted


def ouvrir_fichier_systeme(filepath_or_dir) -> bool:
    """
    Ouvre un fichier ou un dossier avec l'application système par défaut via QDesktopServices ou sub-process.
    """
    if not filepath_or_dir:
        return False
    p = Path(filepath_or_dir).resolve()
    if not p.exists():
        return False
    try:
        from ui.qt_compat import QDesktopServices, QUrl
        res = QDesktopServices.openUrl(QUrl.fromLocalFile(str(p)))
        if res:
            return True
    except Exception as err:

        try:

            
            SessionManager.get_logger().debug(f"Incident ignoré dans helpers.py: {err}")

        except Exception:

            pass
    try:
        import subprocess, sys
        if sys.platform.startswith('linux'):
            subprocess.run(['xdg-open', str(p)], check=False)
            return True
        elif sys.platform == 'win32':
            os.startfile(str(p))
            return True
        elif sys.platform == 'darwin':
            subprocess.run(['open', str(p)], check=False)
            return True
    except Exception as err:

        try:

            
            SessionManager.get_logger().debug(f"Incident ignoré dans helpers.py: {err}")

        except Exception:

            pass
    return False

ouvrir_piece_justificative_systeme = ouvrir_fichier_systeme

# --- Wrapper facades avec lazy imports pour eviter les imports circulaires ---

def afficher_message_asbel(*args, **kwargs):
    from ui.dialogs.messages import afficher_message_asbel as _fn
    return _fn(*args, **kwargs)

def check_exercise_or_prompt(*args, **kwargs):
    from ui.dialogs.exercise_wizard import check_exercise_or_prompt as _fn
    return _fn(*args, **kwargs)

def assistant_nouveau_conteneur_qt(*args, **kwargs):
    from ui.dialogs.exercise_wizard import assistant_nouveau_conteneur_qt as _fn
    return _fn(*args, **kwargs)

def editer_coordonnees_asbel_qt(*args, **kwargs):
    from ui.dialogs.legal_dialogs import editer_coordonnees_asbel_qt as _fn
    return _fn(*args, **kwargs)

def afficher_calendrier_echeances_qt(*args, **kwargs):
    from ui.dialogs.legal_dialogs import afficher_calendrier_echeances_qt as _fn
    return _fn(*args, **kwargs)

def afficher_piece_justificative(*args, **kwargs):
    from ui.dialogs.detail_dialogs import afficher_piece_justificative as _fn
    return _fn(*args, **kwargs)

def afficher_fiche_detaillee_operation(*args, **kwargs):
    from ui.dialogs.detail_dialogs import afficher_fiche_detaillee_operation as _fn
    return _fn(*args, **kwargs)

def traiter_importation_avec_doublons(*args, **kwargs):
    from ui.dialogs.messages import traiter_importation_avec_doublons as _fn
    return _fn(*args, **kwargs)

def get_qicon(*args, **kwargs):
    from ui.utils.assets import get_qicon as _fn
    return _fn(*args, **kwargs)

def charger_polices_custom(*args, **kwargs):
    from ui.utils.assets import charger_polices_custom as _fn
    return _fn(*args, **kwargs)

def installer_fichier_desktop_linux(*args, **kwargs):
    from ui.utils.assets import installer_fichier_desktop_linux as _fn
    return _fn(*args, **kwargs)


def get_hd_action_icon(*args, **kwargs):
    from ui.utils.assets import get_hd_action_icon as _fn
    return _fn(*args, **kwargs)

def get_lucide_icon(*args, **kwargs):
    from ui.utils.assets import get_lucide_icon as _fn
    return _fn(*args, **kwargs)


def get_icon(*args, **kwargs):
    from ui.managers import get_icon as _fn
    return _fn(*args, **kwargs)
