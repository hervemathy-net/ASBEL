"""
Consistency tests of the user manuals (docs/manual/src and assets/manual).

French is the reference: the other languages must have the same chapters, the same images, the same table rows,
and the labels of the interface they quote in bold must be the exact ones of ``TRANSLATIONS``.

Copyright (C) 2026 Hervé Mathy - GNU GPLv3
"""

import re
from pathlib import Path

import pytest

from core.managers.i18n import SUPPORTED_LANGUAGES, TRANSLATIONS

ROOT = Path(__file__).resolve().parents[2]
SOURCE_DIR = ROOT / "docs" / "manual" / "src"
IMAGES_DIR = ROOT / "docs" / "manual" / "images"
BUILT_DIR = ROOT / "assets" / "manual"
REFERENCE = "fr"
LANGUAGES = tuple(SUPPORTED_LANGUAGES)
OTHER_LANGUAGES = tuple(lang for lang in LANGUAGES if lang != REFERENCE)

HEADING = re.compile(r"^(#{1,6}) ", re.MULTILINE)
IMAGE = re.compile(r"!\[[^\]]*\]\(([^)]+)\)")
BOLD = re.compile(r"\*\*([^*]+)\*\*")


def read_manual(lang: str) -> str:
    """Return the Markdown source of the manual of a language."""
    return (SOURCE_DIR / f"user_manual.{lang}.md").read_text(encoding="utf-8")


def get_headings(text: str) -> list[int]:
    """Return the levels of the headings, in order."""
    return [len(match.group(1)) for match in HEADING.finditer(text)]


def get_images(text: str) -> list[str]:
    """Return the paths of the images, in order."""
    return IMAGE.findall(text)


def get_table_rows(text: str) -> int:
    """Return the number of table rows."""
    return sum(1 for line in text.splitlines() if line.startswith("|"))


def get_bold_texts(text: str) -> list[str]:
    """Return the texts written in bold, in order."""
    return [match.group(1).strip() for match in BOLD.finditer(text)]


@pytest.mark.parametrize("lang", LANGUAGES)
def test_source_and_built_html_exist(lang):
    assert (SOURCE_DIR / f"user_manual.{lang}.md").is_file(), f"user_manual.{lang}.md is missing"
    assert (BUILT_DIR / f"user_manual.{lang}.html").is_file(), "run tools/build_manual.py"


@pytest.mark.parametrize("lang", LANGUAGES)
def test_header_declares_the_language(lang):
    assert f"\nlang: {lang}\n" in read_manual(lang)


@pytest.mark.parametrize("lang", OTHER_LANGUAGES)
def test_same_chapters_as_the_reference(lang):
    assert get_headings(read_manual(lang)) == get_headings(read_manual(REFERENCE))


@pytest.mark.parametrize("lang", OTHER_LANGUAGES)
def test_same_tables_as_the_reference(lang):
    assert get_table_rows(read_manual(lang)) == get_table_rows(read_manual(REFERENCE))


@pytest.mark.parametrize("lang", LANGUAGES)
def test_images_are_those_of_the_reference_and_exist(lang):
    reference_names = [Path(path).name for path in get_images(read_manual(REFERENCE))]
    paths = get_images(read_manual(lang))
    assert [Path(path).name for path in paths] == reference_names
    for path in paths:
        assert path.startswith(f"images/{lang}/"), f"{path} does not point to the folder of the language"
        assert (IMAGES_DIR / lang / Path(path).name).is_file(), f"{path} is missing (run tools/generate_screenshots.py)"


@pytest.mark.parametrize("lang", OTHER_LANGUAGES)
def test_quoted_labels_are_the_exact_ones_of_the_interface(lang):
    """Every capitalised bold text of the French manual that is a label of the interface has its translation in bold."""
    own_bold = {text.casefold() for text in get_bold_texts(read_manual(lang))}
    checked = 0
    missing = []
    for label in sorted({text for text in get_bold_texts(read_manual(REFERENCE)) if text[:1].isupper()}):
        keys = [key for key, texts in TRANSLATIONS.items() if texts[REFERENCE].strip().casefold() == label.casefold()]
        if not keys:
            continue
        checked += 1
        expected = {TRANSLATIONS[key][lang].strip() for key in keys}
        if not {text.casefold() for text in expected} & own_bold:
            missing.append(f"{label} -> {sorted(expected)}")
    assert checked > 40, "the check found too few labels of the interface"
    assert not missing, "labels not written in bold as in the interface:\n" + "\n".join(missing)
