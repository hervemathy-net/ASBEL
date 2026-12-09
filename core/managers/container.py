"""
ContainerManager — Gestionnaire des Archives et Conteneurs d'Exercice .asbel
ASB€L v0.7.64
Copyright (C) 2026 Hervé Mathy - GNU GPLv3
"""

import os, json, zipfile, hashlib, logging
from pathlib import Path
from typing import Union, Dict, Any, Optional

logger = logging.getLogger("ASBEL.ContainerManager")

_HASH_CHUNK_SIZE = 1024 * 1024  # 1 Mo


class ArchiveManager:
    """Gestionnaire de création et contrôle de somme de contrôle d'archives ZIP."""
    @classmethod
    def create_asbel_archive(cls, source_dir: str, output_asbel_path: str) -> str:
        os.makedirs(os.path.dirname(os.path.abspath(output_asbel_path)), exist_ok=True)
        output_abs = os.path.abspath(output_asbel_path)
        sha = hashlib.sha256()
        with zipfile.ZipFile(output_asbel_path, 'w', zipfile.ZIP_DEFLATED) as zf:
            for root, dirs, files in os.walk(source_dir):
                dirs.sort()
                for file in sorted(files):
                    full_p = os.path.join(root, file)
                    # Ne jamais inclure l'archive dans elle-même
                    if os.path.abspath(full_p) == output_abs:
                        continue
                    rel_p = os.path.relpath(full_p, source_dir)
                    zf.write(full_p, rel_p)
                    with open(full_p, 'rb') as fp:
                        for chunk in iter(lambda: fp.read(_HASH_CHUNK_SIZE), b""):
                            sha.update(chunk)
        return sha.hexdigest()


class AsbelContainerManager:
    """
    Gestionnaire centralisé pour la création, la fermeture, le contrôle d'intégrité
    et le désarchivage des conteneurs d'exercice comptable ASB€L (.asbel / .zip).
    """

    @staticmethod
    def is_exercise_frozen(dossier_session: Union[str, Path]) -> bool:
        """Vérifie au niveau Core si l'exercice comptable est gelé/clôturé."""
        p_src = Path(dossier_session).resolve()
        meta_path = p_src / "meta.json"
        if meta_path.exists():
            try:
                with open(meta_path, 'r', encoding='utf-8') as f:
                    meta = json.load(f)
                    return bool(meta.get("exercice_gele", False) or meta.get("cloture", False))
            except Exception as err:
                logger.warning(f"Impossible d'évaluer le statut de gel de l'exercice : {err}")
        return False

    @staticmethod
    def validate_container_integrity(dossier_session: Union[str, Path]) -> Dict[str, Any]:
        """Vérifie la présence et la validité syntaxique des fichiers JSON clés du conteneur."""
        p_src = Path(dossier_session).resolve()
        errors = []
        warnings = []

        meta_file = p_src / "meta.json"
        if not meta_file.exists():
            warnings.append("Fichier 'meta.json' manquant dans le conteneur.")
        else:
            try:
                with open(meta_file, 'r', encoding='utf-8') as f:
                    json.load(f)
            except Exception as err:
                errors.append(f"Structure JSON invalide dans 'meta.json': {err}")

        for json_name in ["journal.json", "membres.json", "echeances.json"]:
            jf = p_src / json_name
            if jf.exists():
                try:
                    with open(jf, 'r', encoding='utf-8') as f:
                        json.load(f)
                except Exception as err:
                    errors.append(f"Fichier JSON corrompu '{json_name}': {err}")

        return {
            "valid": len(errors) == 0,
            "errors": errors,
            "warnings": warnings
        }

    @staticmethod
    def pack_asbel(chemin_asbel: Union[str, Path], dossier_source: Union[str, Path], annee: Optional[int] = None) -> Path:
        p_asbel = Path(chemin_asbel).resolve()
        p_src = Path(dossier_source).resolve()

        p_asbel.parent.mkdir(parents=True, exist_ok=True)
        meta_path = p_src / "meta.json"
        meta_data = {}
        if meta_path.exists():
            try:
                with open(meta_path, 'r', encoding='utf-8') as f:
                    meta_data = json.load(f)
            except Exception as err:
                logger.warning(f"Erreur de lecture meta.json lors du pack : {err}")

        meta_data["application"] = "ASB€L"
        meta_data["format_version"] = "1.0"
        # L'année explicite prime ; sinon on conserve celle du meta.json (2026 en dernier recours)
        if annee:
            meta_data["annee"] = int(annee)
        elif not meta_data.get("annee"):
            meta_data["annee"] = 2026

        try:
            with open(meta_path, 'w', encoding='utf-8') as f:
                json.dump(meta_data, f, indent=2, ensure_ascii=False)
        except Exception as err:
            logger.error(f"Erreur d'écriture meta.json lors du pack : {err}")

        tmp_asbel = p_asbel.with_suffix(p_asbel.suffix + ".tmp")
        try:
            with zipfile.ZipFile(tmp_asbel, 'w', zipfile.ZIP_DEFLATED) as zf:
                for item in p_src.rglob('*'):
                    if item.is_file() and not item.name.endswith('.tmp') and item.resolve() != p_asbel:
                        rel_p = item.relative_to(p_src)
                        zf.write(item, str(rel_p))
        except Exception:
            # Ne laisse pas de fichier temporaire partiel derrière nous
            try:
                if tmp_asbel.exists():
                    tmp_asbel.unlink()
            except Exception:
                pass
            raise

        if tmp_asbel.exists():
            # Remplacement atomique : l'ancien conteneur n'est jamais perdu en cas d'échec
            os.replace(tmp_asbel, p_asbel)
        return p_asbel

    @staticmethod
    def unpack_asbel(chemin_asbel: Union[str, Path], dossier_destination: Union[str, Path]) -> Dict[str, Any]:
        p_asbel = Path(chemin_asbel).resolve()
        p_dest = Path(dossier_destination).resolve()
        p_dest.mkdir(parents=True, exist_ok=True)

        if not p_asbel.exists():
            logger.error(f"Désarchivage impossible : conteneur '{p_asbel}' introuvable.")
            return {"success": False, "error": "Fichier conteneur introuvable."}

        try:
            with zipfile.ZipFile(p_asbel, 'r') as zf:
                zf.extractall(p_dest)
        except Exception as err:
            logger.error(f"Fichier conteneur '.asbel' corrompu ou illisible : {err}")
            return {"success": False, "error": f"Conteneur ZIP invalide : {err}"}

        integrity = AsbelContainerManager.validate_container_integrity(p_dest)
        if not integrity["valid"]:
            logger.warning(f"Intégrité du conteneur partielle : {integrity['errors']}")

        meta_file = p_dest / "meta.json"
        meta = {"annee": 2026}
        if meta_file.exists():
            try:
                with open(meta_file, 'r', encoding='utf-8') as f:
                    meta = json.load(f)
            except Exception as err:
                logger.warning(f"Lecture meta.json incomplète lors de unpack : {err}")

        return {
            "success": True,
            "annee": meta.get("annee", 2026),
            "meta": meta,
            "path": str(p_asbel),
            "integrity": integrity
        }
