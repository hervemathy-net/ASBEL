"""
SessionManager — Gestionnaire du Répertoire Temporaire de Session et Backups Automatiques
ASB€L v0.7.64
Copyright (C) 2026 Hervé Mathy - GNU GPLv3
"""

import os, sys, tempfile, shutil, logging
from pathlib import Path
from typing import Optional

class SessionManager:
    """
    Gestionnaire centralisé pour l'isolation, l'accès au répertoire
    temporaire de travail de l'exercice actif, les sauvegardes de sécurité (.bak) et les logs.
    """
    _session_dir = None
    _logger = None

    @classmethod
    def get_session_dir(cls) -> Path:
        if cls._session_dir is None or not os.path.exists(cls._session_dir):
            cls._session_dir = tempfile.mkdtemp(prefix="asbel_session_")
        return Path(cls._session_dir)

    @classmethod
    def set_session_dir(cls, path_dir: str):
        cls.cleanup()
        cls._session_dir = str(Path(path_dir).resolve())

    @classmethod
    def get_path(cls, rel_path: str = "") -> Path:
        s_dir = cls.get_session_dir()
        if not rel_path:
            return s_dir
        return s_dir / rel_path

    @classmethod
    def create_automatic_backup(cls, active_asbel_file: str) -> Optional[Path]:
        """
        Crée une sauvegarde automatique de sécurité (.asbel.bak) avant toute opération critique.
        """
        if not active_asbel_file or not os.path.exists(active_asbel_file):
            return None
        
        try:
            src_p = Path(active_asbel_file).resolve()
            bak_p = src_p.with_suffix(src_p.suffix + ".bak")
            shutil.copy2(src_p, bak_p)
            cls.get_logger().info(f"Sauvegarde automatique de sécurité créée : {bak_p.name}")
            return bak_p
        except Exception as err:
            cls.get_logger().error(f"Échec de la sauvegarde de sécurité : {err}")
            return None

    @classmethod
    def get_logger(cls) -> logging.Logger:
        if cls._logger is None:
            logger = logging.getLogger("ASBEL")
            logger.setLevel(logging.INFO)
            log_file = cls.get_path("asbel_session.log")
            file_handler = logging.FileHandler(log_file, encoding="utf-8")
            formatter = logging.Formatter("%(asctime)s [%(levelname)s] %(message)s")
            file_handler.setFormatter(formatter)
            if not logger.handlers:
                logger.addHandler(file_handler)
            cls._logger = logger
        return cls._logger

    @classmethod
    def cleanup(cls):
        if cls._session_dir and os.path.exists(cls._session_dir):
            try:
                shutil.rmtree(cls._session_dir, ignore_errors=True)
            except Exception as err:

                try:

                    
                    SessionManager.get_logger().debug(f"Incident ignoré dans session.py: {err}")

                except Exception:

                    pass
        cls._session_dir = None
        cls._logger = None
