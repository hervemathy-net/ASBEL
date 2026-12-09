"""
Compatibilité PySide6 / PyQt6 avec gestion de secours
Copyright (C) 2026 Hervé Mathy - GNU GPLv3
"""

import sys

try:
    from PySide6.QtWidgets import (
        QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QGridLayout,
        QLabel, QPushButton, QFrame, QGroupBox, QLineEdit, QComboBox, QCheckBox,
        QTableWidget, QTableWidgetItem, QHeaderView, QStackedWidget, QScrollArea, QFormLayout, QSizePolicy,
        QFileDialog, QInputDialog, QMessageBox, QMenu, QDialog, QTextEdit,
        QRadioButton, QSpinBox, QDoubleSpinBox, QToolButton, QListWidget, QListWidgetItem,
        QFileIconProvider, QSizeGrip, QDialogButtonBox, QButtonGroup, QProgressBar
    )
    from PySide6.QtCore import Qt, QSize, QEvent, QLocale, QTranslator, QLibraryInfo, QUrl, QTimer
    from PySide6.QtGui import QIcon, QFont, QPixmap, QFontDatabase, QPalette, QColor, QImage, QPainter, QDesktopServices, QKeySequence, QGuiApplication
    try:
        from PySide6.QtGui import QShortcut
    except ImportError:
        from PySide6.QtWidgets import QShortcut
    try:
        from PySide6.QtSvg import QSvgRenderer
    except ImportError:
        QSvgRenderer = None
    try:
        from PySide6.QtPrintSupport import QPrinter, QPrintDialog, QPrintPreviewDialog
    except ImportError:
        QPrinter = QPrintDialog = QPrintPreviewDialog = None
    QT_AVAILABLE = True
except ImportError:
    try:
        from PyQt6.QtWidgets import (
            QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QGridLayout,
            QLabel, QPushButton, QFrame, QGroupBox, QLineEdit, QComboBox, QCheckBox,
            QTableWidget, QTableWidgetItem, QHeaderView, QStackedWidget, QScrollArea, QFormLayout, QSizePolicy,
            QFileDialog, QInputDialog, QMessageBox, QMenu, QDialog, QTextEdit,
            QRadioButton, QSpinBox, QDoubleSpinBox, QToolButton, QListWidget, QListWidgetItem,
            QFileIconProvider, QSizeGrip, QDialogButtonBox, QButtonGroup, QProgressBar
        )
        from PyQt6.QtCore import Qt, QSize, QEvent, QLocale, QTranslator, QLibraryInfo, QUrl, QTimer
        from PyQt6.QtGui import QIcon, QFont, QPixmap, QFontDatabase, QPalette, QColor, QImage, QPainter, QDesktopServices, QKeySequence, QGuiApplication
        try:
            from PyQt6.QtGui import QShortcut
        except ImportError:
            from PyQt6.QtWidgets import QShortcut
        try:
            from PyQt6.QtSvg import QSvgRenderer
        except ImportError:
            QSvgRenderer = None
        try:
            from PyQt6.QtPrintSupport import QPrinter, QPrintDialog, QPrintPreviewDialog
        except ImportError:
            QPrinter = QPrintDialog = QPrintPreviewDialog = None
        QT_AVAILABLE = True
    except ImportError:
        QT_AVAILABLE = False
        class DummyQt:
            def __init__(self, *args, **kwargs): pass
            def __getattr__(self, name): return DummyQt()
            def __call__(self, *args, **kwargs): return DummyQt()
        
        QApplication = QMainWindow = QWidget = QVBoxLayout = QHBoxLayout = QGridLayout = DummyQt
        QLabel = QPushButton = QFrame = QGroupBox = QLineEdit = QComboBox = QCheckBox = DummyQt
        QTableWidget = QTableWidgetItem = QHeaderView = QStackedWidget = QScrollArea = QFormLayout = QSizePolicy = DummyQt
        QFileDialog = QInputDialog = QMessageBox = QMenu = QDialog = QTextEdit = DummyQt
        QRadioButton = QSpinBox = QDoubleSpinBox = QToolButton = QListWidget = QListWidgetItem = DummyQt
        QFileIconProvider = QSizeGrip = QDialogButtonBox = QButtonGroup = QProgressBar = DummyQt
        Qt = QSize = QEvent = QIcon = QFont = QPixmap = QFontDatabase = QLocale = QTranslator = QLibraryInfo = QPalette = QColor = QImage = QPainter = QDesktopServices = QUrl = QSvgRenderer = QTimer = QShortcut = QKeySequence = QPrinter = QPrintDialog = QPrintPreviewDialog = QGuiApplication = DummyQt
