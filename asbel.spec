# -*- mode: python ; coding: utf-8 -*-
"""
PyInstaller specification of ASB€L (one-folder build).

Build with: uv run --with pyinstaller pyinstaller asbel.spec --noconfirm
The result is the folder dist/ASBEL/ (executable ASBEL, or ASBEL.exe on Windows).
"""

from pathlib import Path

root = Path(SPECPATH)

# Resources read at run time (ui/utils/assets.py resolves them from sys._MEIPASS).
datas = [
    (str(root / "assets"), "assets"),
    (str(root / "core" / "regulatory"), "core/regulatory"),
]

# Application icons that live in the root folder (those of assets/ are already included above).
for icon_name in ("icon.png", "asbel_icon.png", "icon.ico"):
    icon_file = root / icon_name
    if icon_file.exists():
        datas.append((str(icon_file), "."))

# Icon of the executable: the first one found (Pillow converts the PNG when needed).
icon = next(
    (
        str(candidate)
        for candidate in (
            root / "assets" / "icon.ico",
            root / "icon.ico",
            root / "assets" / "icon.png",
            root / "icon.png",
        )
        if candidate.exists()
    ),
    None,
)

# Qt modules that the application never uses and that weigh several hundred MB.
excludes = [
    "PyQt6",
    "PySide6.QtWebEngineCore",
    "PySide6.QtWebEngineWidgets",
    "PySide6.QtWebEngineQuick",
    "PySide6.Qt3DCore",
    "PySide6.Qt3DRender",
    "PySide6.QtQuick",
    "PySide6.QtQml",
    "PySide6.QtDesigner",
    "PySide6.QtCharts",
    "PySide6.QtDataVisualization",
]

a = Analysis(
    [str(root / "main.py")],
    pathex=[str(root)],
    datas=datas,
    hiddenimports=[],
    excludes=excludes,
)
pyz = PYZ(a.pure)

exe = EXE(
    pyz,
    a.scripts,
    [],
    exclude_binaries=True,
    name="ASBEL",
    console=False,
    icon=icon,
)

coll = COLLECT(
    exe,
    a.binaries,
    a.datas,
    name="ASBEL",
)
