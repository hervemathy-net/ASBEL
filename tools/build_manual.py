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
import tempfile
from pathlib import Path

from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from core.managers.i18n import SUPPORTED_LANGUAGES

RESOURCE_DIR = ROOT / "docs" / "manual"
SOURCE_DIR = RESOURCE_DIR / "src"
STYLE_FILE = RESOURCE_DIR / "style.css"
FONTS_FILE = RESOURCE_DIR / "fonts.css"  # embedded in the PDF manuals only
IMAGES_DIR = RESOURCE_DIR / "images"
HTML_IMAGE_COLORS = 256  # the screenshots of the HTML manuals are reduced to this number of colours
OUTPUT_DIR = ROOT / "assets" / "manual"


def read_version() -> str:
    """Return the application version declared in main.py."""
    text = (ROOT / "main.py").read_text(encoding="utf-8")
    match = re.search(r"""^APP_VERSION\b[^=]*=\s*["']([^"']+)["']""", text, re.MULTILINE)
    if not match:
        raise SystemExit("APP_VERSION not found in main.py")
    return match.group(1)


def optimize_images(target_dir: Path) -> None:
    """
    Write reduced copies of the screenshots, which keep the ``images/<lang>/<name>.png`` layout.

    Args:
        target_dir: Folder receiving the copies (the originals are never modified).
    """
    for source in IMAGES_DIR.rglob("*.png"):
        destination = target_dir / source.relative_to(RESOURCE_DIR)
        destination.parent.mkdir(parents=True, exist_ok=True)
        with Image.open(source) as image:
            image.convert("RGB").quantize(colors=HTML_IMAGE_COLORS, dither=Image.Dither.NONE).save(destination, optimize=True)


def run_pandoc(
    source: Path,
    target: Path,
    version: str,
    css_files: tuple[Path, ...],
    resource_dir: Path,
    extra_options: tuple[str, ...] = (),
) -> None:
    """
    Convert a Markdown source with the options shared by the HTML and PDF manuals.

    Args:
        source: Markdown file.
        target: Output file (its extension tells pandoc the format).
        version: Application version, shown under the title.
        css_files: Style sheets embedded in the output.
        resource_dir: Folder where pandoc looks for the images (``images/<lang>/<name>.png``).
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
        *[option for css_file in css_files for option in ("--css", str(css_file))],
        "--resource-path",
        str(resource_dir),
        "--metadata",
        "document-css=false",
        "--metadata",
        f"date=v{version}",
        *extra_options,
    ]
    # Run from the manual folder: the PDF engine resolves the relative image paths (images/<lang>/...) from the working directory
    subprocess.run(command, check=True, cwd=RESOURCE_DIR)
    print(f"[built] {target.relative_to(ROOT)}")


def build_manual(lang: str, version: str, with_pdf: bool, html_images_dir: Path) -> bool:
    """
    Build the HTML manual, and the PDF manual, of one language.

    The HTML manual uses the reduced screenshots and the fonts of the reader, to stay light;
    the PDF manual uses the original screenshots and embeds Andika and Hack.

    Args:
        lang: Language code (fr, nl, de or en).
        version: Application version, shown under the title.
        with_pdf: Also build the PDF file (requires weasyprint).
        html_images_dir: Folder holding the reduced screenshots, for the HTML manual.

    Returns:
        True when the manual was built, False when its source does not exist yet.
    """
    source = SOURCE_DIR / f"user_manual.{lang}.md"
    if not source.exists():
        print(f"[skipped] {source.relative_to(ROOT)} not found")
        return False
    run_pandoc(source, OUTPUT_DIR / f"user_manual.{lang}.html", version, (STYLE_FILE,), html_images_dir)
    if with_pdf:
        run_pandoc(source, OUTPUT_DIR / f"user_manual.{lang}.pdf", version, (STYLE_FILE, FONTS_FILE), RESOURCE_DIR, ("--pdf-engine=weasyprint",))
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
        with tempfile.TemporaryDirectory(prefix="asbel_manual_") as temp_dir:
            optimize_images(Path(temp_dir))
            built = [lang for lang in SUPPORTED_LANGUAGES if build_manual(lang, version, with_pdf, Path(temp_dir))]
    except subprocess.CalledProcessError as error:
        print(f"pandoc failed: {error}", file=sys.stderr)
        return 1
    print(f"{len(built)} manual(s) built: {', '.join(built)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
