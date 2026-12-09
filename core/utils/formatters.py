"""
Formatters — Utilitaires de conversion et de formatage de données
Copyright (C) 2026 Hervé Mathy - GNU GPLv3
"""


def clean_float(val) -> float:
    if val is None:
        return 0.0
    v_str = str(val).strip().replace("€", "").replace("EUR", "").replace(" ", "")
    if not v_str or v_str.lower() in ["nan", "none", "null"]:
        return 0.0
    v_str = v_str.replace(",", ".")
    try:
        return abs(float(v_str))
    except Exception:
        return 0.0


def filtrer_doublons_importation(anciennes_ecritures: list[dict], nouvelles_ecritures: list[dict]) -> tuple[list[dict], list[dict]]:
    """
    Compare 'nouvelles_ecritures' à 'anciennes_ecritures' de manière 1-à-1.
    Retourne (non_doublons, doublons).
    """
    if not nouvelles_ecritures:
        return [], []

    if not anciennes_ecritures:
        return list(nouvelles_ecritures), []

    pool = list(anciennes_ecritures)
    non_doublons = []
    doublons = []

    for new_op in nouvelles_ecritures:
        n_dt = str(new_op.get("date", "")).strip()
        n_t = str(new_op.get("tiers", "")).strip().lower()
        n_m = str(new_op.get("motif", "")).strip().lower()
        n_rec = float(new_op.get("recette", 0.0) or 0.0)
        n_dep = float(new_op.get("depense", 0.0) or 0.0)

        match_idx = -1
        for idx, ex in enumerate(pool):
            e_dt = str(ex.get("date", "")).strip()
            if e_dt != n_dt:
                continue

            e_rec = float(ex.get("recette", 0.0) or 0.0)
            e_dep = float(ex.get("depense", 0.0) or 0.0)

            if abs(e_rec - n_rec) > 0.005 or abs(e_dep - n_dep) > 0.005:
                continue

            e_t = str(ex.get("tiers", "")).strip().lower()
            e_m = str(ex.get("motif", "")).strip().lower()

            tiers_match = (e_t == n_t) or (n_t in e_t) or (e_t in n_t)
            motif_match = (e_m == n_m) or (n_m in e_m) or (e_m in n_m) or ("import" in e_m) or ("import" in n_m)

            if tiers_match or motif_match:
                match_idx = idx
                break

        if match_idx >= 0:
            pool.pop(match_idx)
            doublons.append(new_op)
        else:
            non_doublons.append(new_op)

    return non_doublons, doublons
