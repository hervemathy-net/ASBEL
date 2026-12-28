"""
Build the user manuals shipped in assets/manual/: a self-contained HTML file and a PDF file per language.

Usage: uv run python tools/build_manual.py   (requires pandoc; the PDF files also require weasyprint)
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


def run_pandoc(source: Path, target: Path, version: str, extra_options: tuple[str, ...] = ()) -> None:
    """
    Convert a Markdown source with the options shared by the HTML and PDF manuals.

    Args:
        source: Markdown file.
        target: Output file (its extension tells pandoc the format).
        version: Application version, shown under the title.
        extra_options: Additional pandoc options (for instance the PDF engine).
    """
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
        *extra_options,
    ]
    # Run from the manual folder: the PDF engine resolves the relative image paths (images/<lang>/...) from the working directory
    subprocess.run(command, check=True, cwd=RESOURCE_DIR)
    print(f"[built] {target.relative_to(ROOT)}")


def build_manual(lang: str, version: str, with_pdf: bool) -> bool:
    """
    Build the HTML manual, and the PDF manual, of one language.

    Args:
        lang: Language code (fr, nl, de or en).
        version: Application version, shown under the title.
        with_pdf: Also build the PDF file (requires weasyprint).

    Returns:
        True when the manual was built, False when its source does not exist yet.
    """
    source = SOURCE_DIR / f"user_manual.{lang}.md"
    if not source.exists():
        print(f"[skipped] {source.relative_to(ROOT)} not found")
        return False
    run_pandoc(source, OUTPUT_DIR / f"user_manual.{lang}.html", version)
    if with_pdf:
        run_pandoc(source, OUTPUT_DIR / f"user_manual.{lang}.pdf", version, ("--pdf-engine=weasyprint",))
    return True


def main() -> int:
    """Build the manuals of all the supported languages."""
    if shutil.which("pandoc") is None:
        print("pandoc is required (for instance: sudo dnf install pandoc).", file=sys.stderr)
        return 1
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    version = read_version()
    with_pdf = shutil.which("weasyprint") is not None
    if not with_pdf:
        print("[skipped] PDF files: weasyprint not found (for instance: sudo dnf install weasyprint).")
    try:
        built = [lang for lang in SUPPORTED_LANGUAGES if build_manual(lang, version, with_pdf)]
    except subprocess.CalledProcessError as error:
        print(f"pandoc failed: {error}", file=sys.stderr)
        return 1
    print(f"{len(built)} manual(s) built: {', '.join(built)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
