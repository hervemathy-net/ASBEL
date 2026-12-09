"""
ConfigManager — Gestionnaire Centralisé de Configuration Globale (.json)
ASB€L v0.7.73
Copyright (C) 2026 Hervé Mathy - GNU GPLv3
"""

import json
import os
import sys
from pathlib import Path

DEFAULT_CONFIG = {
    "theme": "light",              # "light", "dark", "contrast"
    "font_scale": "normal",        # "normal", "large", "xlarge"
    "density": "comfortable",      # "comfortable", "compact"
    "language": "fr",              # "fr", "nl", "de", "en"
    "show_legal_reminders": True
}

class ConfigManager:
    """
    Gestionnaire centralisé pour la persistance et l'accès aux préférences
    utilisateur globales de l'application.
    """
    _config_path = None
    _cached_config = None

    @classmethod
    def get_config_dir(cls) -> Path:
        """Retourne le dossier de configuration utilisateur selon la plateforme OS."""
        if sys.platform == "win32":
            appdata = os.getenv("APPDATA")
            if appdata:
                base = Path(appdata) / "ASBEL"
            else:
                base = Path.home() / "AppData" / "Roaming" / "ASBEL"
        else:
            xdg = os.getenv("XDG_CONFIG_HOME")
            if xdg:
                base = Path(xdg) / "asbel"
            else:
                base = Path.home() / ".config" / "asbel"
        try:
            base.mkdir(parents=True, exist_ok=True)
        except Exception:
            base = Path.home() / ".asbel"
            base.mkdir(parents=True, exist_ok=True)
        return base

    @classmethod
    def get_config_path(cls) -> Path:
        """Retourne le chemin du fichier config.json."""
        if cls._config_path is None:
            cls._config_path = cls.get_config_dir() / "config.json"
        return cls._config_path

    @classmethod
    def set_config_path(cls, path_str: str):
        """Permet de surcharger le chemin du fichier config.json (utile pour les tests)."""
        cls._config_path = Path(path_str).resolve()
        cls._cached_config = None

    @classmethod
    def load(cls) -> dict:
        """Charge la configuration globale depuis le fichier JSON sur le disque."""
        config_file = cls.get_config_path()
        cfg = dict(DEFAULT_CONFIG)
        if config_file.exists() and config_file.is_file():
            try:
                with open(config_file, "r", encoding="utf-8") as f:
                    data = json.load(f)
                    if isinstance(data, dict):
                        for k, v in data.items():
                            if k in DEFAULT_CONFIG:
                                cfg[k] = v
            except Exception as err:
                try:
                    from core.storage.session import SessionManager
                    SessionManager.get_logger().debug(f"Incident ignoré dans config.py: {err}")
                except Exception:
                    pass
        cls._cached_config = cfg
        return dict(cfg)

    @classmethod
    def save(cls, data: dict) -> dict:
        """Enregistre la configuration globale dans le fichier JSON."""
        config_file = cls.get_config_path()
        cfg = cls.load()
        if isinstance(data, dict):
            for k, v in data.items():
                if k in DEFAULT_CONFIG:
                    cfg[k] = v
        try:
            with open(config_file, "w", encoding="utf-8") as f:
                json.dump(cfg, f, ensure_ascii=False, indent=2)
        except Exception as err:
            try:
                from core.storage.session import SessionManager
                SessionManager.get_logger().debug(f"Incident ignoré dans config.py: {err}")
            except Exception:
                pass
        cls._cached_config = cfg
        return dict(cfg)

    @classmethod
    def get(cls, key: str, default=None):
        """
        Récupère une valeur spécifique de configuration.
        Utilise le cache mémoire pour éviter une lecture disque à chaque appel
        (I18nManager.tr() passe par cette méthode pour chaque libellé traduit).
        """
        cfg = cls._cached_config if cls._cached_config is not None else cls.load()
        if key in cfg:
            return cfg[key]
        return default if default is not None else DEFAULT_CONFIG.get(key)

    @classmethod
    def set(cls, key: str, value) -> dict:
        """Modifie et enregistre une clé spécifique de configuration."""
        cfg = cls.load()
        cfg[key] = value
        return cls.save(cfg)

    @classmethod
    def reset(cls) -> dict:
        """Réinitialise la configuration aux valeurs par défaut."""
        return cls.save(DEFAULT_CONFIG)
