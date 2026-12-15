"""
ConfigManager — Global application preferences stored in a JSON file
ASB€L
Copyright (C) 2026 Hervé Mathy - GNU GPLv3
"""

import json
import os
import sys
from pathlib import Path

DEFAULT_CONFIG = {
    "theme": "light",  # "light", "dark", "contrast"
    "font_scale": "normal",  # "normal", "large", "xlarge"
    "density": "comfortable",  # "comfortable", "compact"
    "language": "fr",  # "fr", "nl", "de", "en"
    "show_legal_reminders": True,
    "reason_presets": {},  # {preset name: {reason: [category, ...]}}
}


def _log_ignored(err: Exception) -> None:
    """Log an ignored incident at debug level, without ever raising."""
    try:
        from core.managers.session import SessionManager

        SessionManager.get_logger().debug(f"Ignored incident in config.py: {err}")
    except Exception:
        pass


class ConfigManager:
    """
    Central access point to the persistent, user-wide preferences of the application.

    Values are cached in memory so that frequent reads (such as ``I18nManager.tr``)
    do not hit the disk.
    """

    _config_path = None
    _cached_config = None

    @classmethod
    def get_config_dir(cls) -> Path:
        """Return the user configuration directory for the current operating system."""
        if sys.platform == "win32":
            appdata = os.getenv("APPDATA")
            base = Path(appdata) / "ASBEL" if appdata else Path.home() / "AppData" / "Roaming" / "ASBEL"
        else:
            xdg = os.getenv("XDG_CONFIG_HOME")
            base = Path(xdg) / "asbel" if xdg else Path.home() / ".config" / "asbel"
        try:
            base.mkdir(parents=True, exist_ok=True)
        except Exception:
            base = Path.home() / ".asbel"
            base.mkdir(parents=True, exist_ok=True)
        return base

    @classmethod
    def get_config_path(cls) -> Path:
        """Return the path of the ``config.json`` file."""
        if cls._config_path is None:
            cls._config_path = cls.get_config_dir() / "config.json"
        return cls._config_path

    @classmethod
    def set_config_path(cls, path_str: str):
        """Override the path of ``config.json`` (used by the tests) and clear the cache."""
        cls._config_path = Path(path_str).resolve()
        cls._cached_config = None

    @classmethod
    def load(cls) -> dict:
        """
        Read the configuration from disk.

        Unknown keys are ignored and missing keys take their default value.

        Returns:
            A copy of the configuration dictionary.
        """
        config_file = cls.get_config_path()
        config = dict(DEFAULT_CONFIG)
        if config_file.exists() and config_file.is_file():
            try:
                with open(config_file, encoding="utf-8") as f:
                    data = json.load(f)
                    if isinstance(data, dict):
                        config.update({k: v for k, v in data.items() if k in DEFAULT_CONFIG})
            except Exception as err:
                _log_ignored(err)
        cls._cached_config = config
        return dict(config)

    @classmethod
    def save(cls, data: dict) -> dict:
        """
        Merge ``data`` into the configuration and write it to disk.

        Args:
            data: Values to update (unknown keys are ignored).

        Returns:
            A copy of the saved configuration.
        """
        config_file = cls.get_config_path()
        config = cls.load()
        if isinstance(data, dict):
            for key, value in data.items():
                if key in DEFAULT_CONFIG:
                    config[key] = value
        try:
            with open(config_file, "w", encoding="utf-8") as f:
                json.dump(config, f, ensure_ascii=False, indent=2)
        except Exception as err:
            _log_ignored(err)
        cls._cached_config = config
        return dict(config)

    @classmethod
    def get(cls, key: str, default=None):
        """
        Return one configuration value.

        The in-memory cache is used to avoid a disk read on every call.

        Args:
            key: Configuration key.
            default: Value returned when the key is unknown (the built-in default is used when None).
        """
        config = cls._cached_config if cls._cached_config is not None else cls.load()
        if key in config:
            return config[key]
        return default if default is not None else DEFAULT_CONFIG.get(key)

    @classmethod
    def set(cls, key: str, value) -> dict:
        """Update one configuration value, save it and return the new configuration."""
        config = cls.load()
        config[key] = value
        return cls.save(config)

    @classmethod
    def reset(cls) -> dict:
        """Restore the default configuration and return it."""
        return cls.save(DEFAULT_CONFIG)
