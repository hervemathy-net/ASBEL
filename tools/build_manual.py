"""
Build the self-contained HTML user manuals shipped in assets/manual/.

Usage: uv run python tools/build_manual.py   (requires pandoc)
ASB€L
Copyright (C) 2026 Hervé Mathy - GNU GPLv3
"""

import re
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from core.managers.i18n import SUPPORTED_LANGUAGES

RESOURCE_DIR = ROOT / "docs" / "manual"
SOURCE_DIR = RESOURCE_DIR / "src"
STYLE_FILE = RESOURCE_DIR / "style.css"
OUTPUT_DIR = ROOT / "assets" / "manual"


def read_version() -> str:
    """Return the application version declared in main.py."""
    text = (ROOT / "main.py").read_text(encoding="utf-8")
    match = re.search(r"""^APP_VERSION\b[^=]*=\s*["']([^"']+)["']""", text, re.MULTILINE)
    if not match:
        raise SystemExit("APP_VERSION not found in main.py")
    return match.group(1)


def build_manual(lang: str, version: str) -> bool:
    """
    Build the HTML manual of one language.

    Args:
        lang: Language code (fr, nl, de or en).
        version: Application version, shown under the title.

    Returns:
        True when the manual was built, False when its source does not exist yet.
    """
    source = SOURCE_DIR / f"user_manual.{lang}.md"
    if not source.exists():
        print(f"[skipped] {source.relative_to(ROOT)} not found")
        return False
    target = OUTPUT_DIR / f"user_manual.{lang}.html"
    command = [
        "pandoc",
        str(source),
        "-o",
        str(target),
        "--standalone",
        "--embed-resources",
        "--toc",
        "--toc-depth=2",
        "--number-sections",
        "--css",
        str(STYLE_FILE),
        "--resource-path",
        str(RESOURCE_DIR),
        "--metadata",
        "document-css=false",
        "--metadata",
        f"date=v{version}",
    ]
    subprocess.run(command, check=True)
    print(f"[built] {target.relative_to(ROOT)}")
    return True


def main() -> int:
    """Build the manuals of all the supported languages."""
    if shutil.which("pandoc") is None:
        print("pandoc is required (for instance: sudo dnf install pandoc).", file=sys.stderr)
        return 1
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    version = read_version()
    try:
        built = [lang for lang in SUPPORTED_LANGUAGES if build_manual(lang, version)]
    except subprocess.CalledProcessError as error:
        print(f"pandoc failed: {error}", file=sys.stderr)
        return 1
    print(f"{len(built)} manual(s) built: {', '.join(built)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
