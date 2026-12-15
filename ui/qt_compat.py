"""
Compatibilité PySide6 / PyQt6 avec gestion de secours
Copyright (C) 2026 Hervé Mathy - GNU GPLv3
"""

try:
    from PySide6.QtCore import (
        QEvent,
        QLibraryInfo,
        QLocale,
        QObject,
        QSize,
        QStandardPaths,
        Qt,
        QThread,
        QTimer,
        QTranslator,
        QUrl,
    )
    from PySide6.QtGui import (
        QColor,
        QDesktopServices,
        QFont,
        QFontDatabase,
        QGuiApplication,
        QIcon,
        QImage,
        QKeySequence,
        QPainter,
        QPalette,
        QPixmap,
    )
    from PySide6.QtWidgets import (
        QApplication,
        QButtonGroup,
        QCheckBox,
        QComboBox,
        QDialog,
        QDialogButtonBox,
        QDoubleSpinBox,
        QFileDialog,
        QFileIconProvider,
        QFormLayout,
        QFrame,
        QGridLayout,
        QGroupBox,
        QHBoxLayout,
        QHeaderView,
        QInputDialog,
        QLabel,
        QLineEdit,
        QListWidget,
        QListWidgetItem,
        QMainWindow,
        QMenu,
        QMessageBox,
        QProgressBar,
        QPushButton,
        QRadioButton,
        QScrollArea,
        QSizeGrip,
        QSizePolicy,
        QSpinBox,
        QStackedWidget,
        QTableWidget,
        QTableWidgetItem,
        QTextEdit,
        QToolButton,
        QVBoxLayout,
        QWidget,
    )

    try:
        from PySide6.QtGui import QShortcut
    except ImportError:
        from PySide6.QtWidgets import QShortcut
    try:
        from PySide6.QtSvg import QSvgRenderer
    except ImportError:
        QSvgRenderer = None
    try:
        from PySide6.QtPrintSupport import QPrintDialog, QPrinter, QPrintPreviewDialog
    except ImportError:
        QPrinter = QPrintDialog = QPrintPreviewDialog = None
    QT_AVAILABLE = True
except ImportError:
    try:
        from PyQt6.QtCore import (
            QEvent,
            QLibraryInfo,
            QLocale,
            QObject,
            QSize,
            QStandardPaths,
            Qt,
            QThread,
            QTimer,
            QTranslator,
            QUrl,
        )
        from PyQt6.QtGui import (
            QColor,
            QDesktopServices,
            QFont,
            QFontDatabase,
            QGuiApplication,
            QIcon,
            QImage,
            QKeySequence,
            QPainter,
            QPalette,
            QPixmap,
        )
        from PyQt6.QtWidgets import (
            QApplication,
            QButtonGroup,
            QCheckBox,
            QComboBox,
            QDialog,
            QDialogButtonBox,
            QDoubleSpinBox,
            QFileDialog,
            QFileIconProvider,
            QFormLayout,
            QFrame,
            QGridLayout,
            QGroupBox,
            QHBoxLayout,
            QHeaderView,
            QInputDialog,
            QLabel,
            QLineEdit,
            QListWidget,
            QListWidgetItem,
            QMainWindow,
            QMenu,
            QMessageBox,
            QProgressBar,
            QPushButton,
            QRadioButton,
            QScrollArea,
            QSizeGrip,
            QSizePolicy,
            QSpinBox,
            QStackedWidget,
            QTableWidget,
            QTableWidgetItem,
            QTextEdit,
            QToolButton,
            QVBoxLayout,
            QWidget,
        )

        try:
            from PyQt6.QtGui import QShortcut
        except ImportError:
            from PyQt6.QtWidgets import QShortcut
        try:
            from PyQt6.QtSvg import QSvgRenderer
        except ImportError:
            QSvgRenderer = None
        try:
            from PyQt6.QtPrintSupport import QPrintDialog, QPrinter, QPrintPreviewDialog
        except ImportError:
            QPrinter = QPrintDialog = QPrintPreviewDialog = None
        QT_AVAILABLE = True
    except ImportError:
        QT_AVAILABLE = False

        class DummyQt:
            def __init__(self, *args, **kwargs):
                pass

            def __getattr__(self, name):
                return DummyQt()

            def __call__(self, *args, **kwargs):
                return DummyQt()

        QApplication = QMainWindow = QWidget = QVBoxLayout = QHBoxLayout = QGridLayout = DummyQt
        QLabel = QPushButton = QFrame = QGroupBox = QLineEdit = QComboBox = QCheckBox = DummyQt
        QTableWidget = QTableWidgetItem = QHeaderView = QStackedWidget = QScrollArea = QFormLayout = QSizePolicy = DummyQt
        QFileDialog = QInputDialog = QMessageBox = QMenu = QDialog = QTextEdit = DummyQt
        QRadioButton = QSpinBox = QDoubleSpinBox = QToolButton = QListWidget = QListWidgetItem = DummyQt
        QFileIconProvider = QSizeGrip = QDialogButtonBox = QButtonGroup = QProgressBar = QObject = DummyQt
        Qt = QSize = QEvent = QIcon = QFont = QPixmap = QFontDatabase = QLocale = QTranslator = QLibraryInfo = QPalette = QColor = QImage = QPainter = (
            QDesktopServices
        ) = QUrl = QStandardPaths = QSvgRenderer = QTimer = QShortcut = QKeySequence = QPrinter = QPrintDialog = QPrintPreviewDialog = QGuiApplication = QThread = DummyQt
