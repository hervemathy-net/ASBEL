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
from ui.utils.assets import get_icon_path

RESOURCE_DIR = ROOT / "docs" / "manual"
SOURCE_DIR = RESOURCE_DIR / "src"
STYLE_FILE = RESOURCE_DIR / "style.css"
FONTS_FILE = RESOURCE_DIR / "fonts.css"  # embedded in the PDF manuals only
IMAGES_DIR = RESOURCE_DIR / "images"
IMAGE_COLORS = 256  # the screenshots of the manuals (HTML and PDF) are reduced to this number of colours
LOGO_SIZE = 256  # largest side, in pixels, of the logo shown on the title page
OUTPUT_DIR = ROOT / "assets" / "manual"

# Places the logo above the title of the manual (the file logo.png is written next to this style sheet)
COVER_CSS = """header#title-block-header::before {
    content: "";
    display: block;
    width: 8rem;
    height: 8rem;
    margin: 0 auto 1.5rem;
    background-image: url("logo.png");
    background-repeat: no-repeat;
    background-position: center;
    background-size: contain;
}
"""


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
            image.convert("RGB").quantize(colors=IMAGE_COLORS, dither=Image.Dither.NONE).save(destination, optimize=True)


def prepare_cover(target_dir: Path) -> Path | None:
    """
    Write the logo and the style sheet placing it on the title page.

    Args:
        target_dir: Folder receiving ``logo.png`` and ``cover.css``.

    Returns:
        The style sheet, or None when the icon of the application cannot be found.
    """
    icon_path = get_icon_path()
    if not icon_path:
        print("[skipped] logo: icon of the application not found")
        return None
    with Image.open(icon_path) as image:
        logo = image.convert("RGBA")
    logo.thumbnail((LOGO_SIZE, LOGO_SIZE))
    logo.save(target_dir / "logo.png", optimize=True)
    css_file = target_dir / "cover.css"
    css_file.write_text(COVER_CSS, encoding="utf-8")
    return css_file


def get_pdf_options() -> tuple[str, ...]:
    """
    Return the pandoc options selecting WeasyPrint, with the reduction of the PDF size when this version supports it.

    The option was named ``--optimize-images`` in older versions of WeasyPrint and ``--optimize-size`` in recent ones.
    """
    options = ["--pdf-engine=weasyprint"]
    help_text = subprocess.run(["weasyprint", "--help"], capture_output=True, text=True, check=False).stdout
    if "--optimize-size" in help_text:
        options.append("--pdf-engine-opt=--optimize-size=all")
    elif "--optimize-images" in help_text:
        options.append("--pdf-engine-opt=--optimize-images")
    return tuple(options)


def run_pandoc(
    source: Path,
    target: Path,
    version: str,
    css_files: tuple[Path, ...],
    work_dir: Path,
    extra_options: tuple[str, ...] = (),
) -> None:
    """
    Convert a Markdown source with the options shared by the HTML and PDF manuals.

    Args:
        source: Markdown file.
        target: Output file (its extension tells pandoc the format).
        version: Application version, shown under the title.
        css_files: Style sheets embedded in the output.
        work_dir: Folder holding the reduced screenshots (``images/<lang>/<name>.png``) and the logo.
            Pandoc runs from it, because the PDF engine resolves the relative paths from the working directory.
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
        str(work_dir),
        "--metadata",
        "document-css=false",
        "--metadata",
        f"date=v{version}",
        *extra_options,
    ]
    subprocess.run(command, check=True, cwd=work_dir)
    print(f"[built] {target.relative_to(ROOT)}")


def build_manual(lang: str, version: str, pdf_options: tuple[str, ...] | None, assets_dir: Path, css_files: tuple[Path, ...]) -> bool:
    """
    Build the HTML manual, and the PDF manual, of one language.

    Both use the reduced screenshots. The HTML manual uses the fonts of the reader, to stay light;
    the PDF manual embeds Andika and Hack.

    Args:
        lang: Language code (fr, nl, de or en).
        version: Application version, shown under the title.
        pdf_options: Pandoc options building the PDF file (requires weasyprint), or None to skip the PDF file.
        assets_dir: Folder holding the reduced screenshots and the logo.
        css_files: Style sheets of the manuals (the fonts are added for the PDF file).

    Returns:
        True when the manual was built, False when its source does not exist yet.
    """
    source = SOURCE_DIR / f"user_manual.{lang}.md"
    if not source.exists():
        print(f"[skipped] {source.relative_to(ROOT)} not found")
        return False
    run_pandoc(source, OUTPUT_DIR / f"user_manual.{lang}.html", version, css_files, assets_dir)
    if pdf_options is not None:
        run_pandoc(source, OUTPUT_DIR / f"user_manual.{lang}.pdf", version, (*css_files, FONTS_FILE), assets_dir, pdf_options)
    return True


def main() -> int:
    """Build the manuals of all the supported languages."""
    if shutil.which("pandoc") is None:
        print("pandoc is required (for instance: sudo dnf install pandoc).", file=sys.stderr)
        return 1
    OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    version = read_version()
    pdf_options = get_pdf_options() if shutil.which("weasyprint") else None
    if pdf_options is None:
        print("[skipped] PDF files: weasyprint not found (for instance: sudo dnf install weasyprint).")
    try:
        with tempfile.TemporaryDirectory(prefix="asbel_manual_") as temp_dir:
            assets_dir = Path(temp_dir)
            optimize_images(assets_dir)
            cover_css = prepare_cover(assets_dir)
            css_files = (STYLE_FILE, cover_css) if cover_css else (STYLE_FILE,)
            built = [lang for lang in SUPPORTED_LANGUAGES if build_manual(lang, version, pdf_options, assets_dir, css_files)]
    except subprocess.CalledProcessError as error:
        print(f"pandoc failed: {error}", file=sys.stderr)
        return 1
    print(f"{len(built)} manual(s) built: {', '.join(built)}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
