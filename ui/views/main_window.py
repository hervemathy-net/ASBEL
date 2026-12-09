from ui.managers import (
    I18nManager,
    ShortcutManager,
    SidebarManager,
    ThemeManager,
    create_button,
)

"""
Main Window — ASB€L v0.7.73
Barre latérale réductible (icônes uniquement / développée), défilement fluide et gestionnaire d'exercice (.asbel).
Copyright (C) 2026 Hervé Mathy - GNU GPLv3
"""

import contextlib
import os

from core.storage.config import ConfigManager
from core.storage.container import AsbelContainerManager
from core.storage.session import SessionManager
from ui.dialogs.exercise_wizard import assistant_nouveau_conteneur_qt
from ui.dialogs.legal_dialogs import (
    afficher_calendrier_echeances_qt,
    editer_coordonnees_asbel_qt,
)
from ui.dialogs.messages import afficher_message_asbel, demander_fichier_asbel
from ui.qt_compat import (
    QApplication,
    QFrame,
    QHBoxLayout,
    QLabel,
    QMainWindow,
    QPixmap,
    QPushButton,
    QStackedWidget,
    Qt,
    QVBoxLayout,
    QWidget,
)
from ui.utils.assets import appliquer_icone, get_hd_action_icon, get_icon_path, get_qss_font_px
from ui.views.campaigns_view import CampaignsView
from ui.views.counter_view import CounterView
from ui.views.dashboard_view import DashboardView
from ui.views.documents_archive_view import DocumentsArchiveView
from ui.views.governance_view import GovernanceView
from ui.views.journal_view import JournalView
from ui.views.members_dues_view import MembersDuesView
from ui.views.reports_view import ReportsView
from ui.views.satellites_view import SatellitesView
from ui.views.settings_view import SettingsView


class MainWindow(QMainWindow):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setWindowTitle("ASB€L — Comptabilité et Gestion simplifiée des Nano-ASBL")
        self.resize(1180, 800)
        appliquer_icone(self)

        self.annee_active = 2026
        self.active_asbel_file = None
        self.exercice_gele = False
        self._sidebar_collapsed_val = False
        self.current_index = 0

        self._init_ui()

    def _init_ui(self):
        self.modules = [
            ("dashboard", "layout-grid", I18nManager.tr("dashboard"), DashboardView),
            ("journal", "book-open", I18nManager.tr("journal"), JournalView),
            ("campaigns", "rocket", I18nManager.tr("campaigns"), CampaignsView),
            ("counter", "shopping-bag", I18nManager.tr("counter"), CounterView),
            ("members", "users", I18nManager.tr("members"), MembersDuesView),
            ("satellites", "shield-check", I18nManager.tr("satellites"), SatellitesView),
            ("governance", "file-check", I18nManager.tr("governance"), GovernanceView),
            ("documents", "folder", I18nManager.tr("documents"), DocumentsArchiveView),
            ("reports", "pie-chart", I18nManager.tr("reports"), ReportsView),
            ("settings", "settings", I18nManager.tr("settings"), SettingsView),
        ]

        main_widget = QWidget(self)
        self.setCentralWidget(main_widget)
        main_vbox = QVBoxLayout(main_widget)
        main_vbox.setContentsMargins(8, 8, 8, 8)
        main_vbox.setSpacing(6)

        # 1. Header Banner
        header_frame = QFrame(self)
        header_frame.setObjectName("headerFrame")
        header_frame.setAttribute(Qt.WA_StyledBackground, True)
        header_lay = QHBoxLayout(header_frame)
        header_lay.setContentsMargins(10, 6, 10, 6)

        icon_path = get_icon_path()
        if icon_path and os.path.exists(icon_path):
            lbl_logo = QLabel()
            pix = QPixmap(icon_path)
            if not pix.isNull():
                lbl_logo.setPixmap(pix.scaled(36, 36, Qt.KeepAspectRatio, Qt.SmoothTransformation))
                header_lay.addWidget(lbl_logo)

        lbl_title = QLabel("<b>ASB€L</b><font color='#ffffff' size='3'>v0.7.73</font>")
        lbl_title.setObjectName("headerTitle")
        header_lay.addWidget(lbl_title)

        header_lay.addStretch()

        self.lbl_ex_info = QLabel()
        self.lbl_ex_info.setObjectName("exerciseInfo")
        self.lbl_ex_info.setAlignment(Qt.AlignRight | Qt.AlignVCenter)
        header_lay.addWidget(self.lbl_ex_info)

        main_vbox.addWidget(header_frame)

        # 2. Barre dédiée de Gestion de l'Exercice Comptable (.asbel)
        exercise_bar = QFrame(self)
        exercise_bar.setObjectName("exerciseBar")
        exercise_bar.setAttribute(Qt.WA_StyledBackground, True)
        ex_lay = QHBoxLayout(exercise_bar)
        ex_lay.setContentsMargins(8, 4, 8, 4)
        ex_lay.setSpacing(6)

        self.btn_new_ex = QPushButton(f"{I18nManager.tr('new')} (.asbel)")
        self.btn_new_ex.setObjectName("secondaryBtn")
        icon_btn_new_ex = get_hd_action_icon("new")
        if icon_btn_new_ex:
            self.btn_new_ex.setIcon(icon_btn_new_ex)
        self.btn_new_ex.setToolTip("Créer un nouvel exercice comptable annuel (.asbel)")
        self.btn_new_ex.clicked.connect(self.creer_nouvel_exercice)
        ex_lay.addWidget(self.btn_new_ex)

        self.btn_open_ex = QPushButton(f"{I18nManager.tr('open')} (.asbel)")
        self.btn_open_ex.setObjectName("secondaryBtn")
        icon_btn_open_ex = get_hd_action_icon("open")
        if icon_btn_open_ex:
            self.btn_open_ex.setIcon(icon_btn_open_ex)
        self.btn_open_ex.setToolTip("Ouvrir et désarchiver un fichier d'exercice (.asbel)")
        self.btn_open_ex.clicked.connect(self.ouvrir_exercice)
        ex_lay.addWidget(self.btn_open_ex)

        self.btn_save_ex = QPushButton(I18nManager.tr("save"))
        self.btn_save_ex.setObjectName("secondaryBtn")
        icon_btn_save_ex = get_hd_action_icon("save")
        if icon_btn_save_ex:
            self.btn_save_ex.setIcon(icon_btn_save_ex)
        self.btn_save_ex.setToolTip("Sauvegarder l'exercice en cours sous un conteneur .asbel")
        self.btn_save_ex.clicked.connect(self.enregistrer_exercice)
        ex_lay.addWidget(self.btn_save_ex)

        acronym = I18nManager.get_entity_acronym()
        self.btn_asbel_meta = QPushButton(f"{I18nManager.tr('identity')} {acronym}")
        self.btn_asbel_meta.setObjectName("secondaryBtn")
        icon_btn_asbel_meta = get_hd_action_icon("identity")
        if icon_btn_asbel_meta:
            self.btn_asbel_meta.setIcon(icon_btn_asbel_meta)
        self.btn_asbel_meta.setToolTip("Consulter et modifier le nom, le BCE et l'IBAN de l'association pour l'exercice actif")
        self.btn_asbel_meta.clicked.connect(lambda: editer_coordonnees_asbel_qt(self))
        ex_lay.addWidget(self.btn_asbel_meta)

        self.btn_echeances = QPushButton(I18nManager.tr("calendar"))
        self.btn_echeances.setObjectName("secondaryBtn")
        icon_btn_echeances = get_hd_action_icon("calendar")
        if icon_btn_echeances:
            self.btn_echeances.setIcon(icon_btn_echeances)
        self.btn_echeances.setToolTip("Consulter le calendrier des formalités et échéances légales belges (AG, Greffe, TVA, IPM, UBO)")
        self.btn_echeances.clicked.connect(lambda: afficher_calendrier_echeances_qt(self))
        ex_lay.addWidget(self.btn_echeances)

        self.btn_help_sc = QPushButton(f"{I18nManager.tr('help')} (F1)")
        self.btn_help_sc.setObjectName("secondaryBtn")
        icon_btn_help = get_hd_action_icon("search")
        if icon_btn_help:
            self.btn_help_sc.setIcon(icon_btn_help)
        self.btn_help_sc.setToolTip("Afficher le récapitulatif des raccourcis clavier et l'aide rapide (F1 ou Ctrl+H)")
        self.btn_help_sc.clicked.connect(lambda: ShortcutManager.show_shortcuts_dialog(self))
        ex_lay.addWidget(self.btn_help_sc)

        self.btn_freeze = create_button(
            "Dégelé",
            role="secondary",
            icon="unfreeze",
            tooltip="Clôturer ou geler l'exercice actif pour empêcher les modifications",
            on_click=self.basculer_gel_exercice,
        )
        ex_lay.addWidget(self.btn_freeze)

        ex_lay.addStretch()

        main_vbox.addWidget(exercise_bar)

        # 3. Layout principal (Sidebar Scrollable via SidebarManager + Stacked Views)
        middle_layout = QHBoxLayout()
        middle_layout.setSpacing(8)

        self.stacked_widget = QStackedWidget(self)
        for idx, (mod_key, icon_str, label, view_class) in enumerate(self.modules):
            view_instance = view_class(self)
            self.stacked_widget.addWidget(view_instance)

        self.sidebar_manager = SidebarManager(self, self.modules, lambda idx: self.switch_view(idx, from_sidebar=True))

        middle_layout.addWidget(self.sidebar_manager.get_widget())
        middle_layout.addWidget(self.stacked_widget, 1)

        main_vbox.addLayout(middle_layout, 1)

        self.update_exercise_display()
        self.switch_view(0)
        ShortcutManager.setup_window_shortcuts(self)
        self.statusBar().showMessage("Conception : Hervé Mathy")

    @property
    def sidebar_scroll(self):
        if hasattr(self, "sidebar_manager") and self.sidebar_manager:
            return self.sidebar_manager.scroll_area
        return None

    @sidebar_scroll.setter
    def sidebar_scroll(self, val):
        pass

    @property
    def sidebar_buttons(self):
        if hasattr(self, "sidebar_manager") and self.sidebar_manager:
            return self.sidebar_manager.buttons
        return []

    @sidebar_buttons.setter
    def sidebar_buttons(self, val):
        pass

    @property
    def btn_toggle_sidebar(self):
        if hasattr(self, "sidebar_manager") and self.sidebar_manager:
            return self.sidebar_manager.btn_toggle
        return None

    @btn_toggle_sidebar.setter
    def btn_toggle_sidebar(self, val):
        pass

    @property
    def sidebar_collapsed(self) -> bool:
        if hasattr(self, "sidebar_manager") and self.sidebar_manager:
            return self.sidebar_manager.collapsed
        return getattr(self, "_sidebar_collapsed_val", False)

    @sidebar_collapsed.setter
    def sidebar_collapsed(self, val: bool):
        self._sidebar_collapsed_val = bool(val)
        if hasattr(self, "sidebar_manager") and self.sidebar_manager:
            self.sidebar_manager.set_collapsed(val)

    def toggle_sidebar_collapse(self):
        self.sidebar_manager.toggle_collapse()

    def update_sidebar_toggle_icon(self):
        self.sidebar_manager.update_toggle_icon()

    def resizeEvent(self, event):
        super().resizeEvent(event)
        from ui.managers import ResponsiveManager

        ResponsiveManager.handle_window_resize(self)

    def apply_language_update(self, lang_code: str | None = None):
        """
        Applique dynamiquement les traductions à toute l'interface lors du changement de langue.
        """
        lang_code = lang_code or I18nManager.get_current_language()
        I18nManager.set_language(lang_code)
        I18nManager.apply_qt_translator(QApplication.instance(), lang_code)

        acronym = I18nManager.get_entity_acronym(lang_code)

        if lang_code == "nl":
            self.setWindowTitle(f"ASB€L — Boekhouding en vereenvoudigd beheer voor Nano-{acronym}'s")
        elif lang_code == "de":
            self.setWindowTitle(f"ASB€L — Buchhaltung und vereinfachte Verwaltung für Nano-{acronym}")
        elif lang_code == "en":
            self.setWindowTitle(f"ASB€L — Accounting and Simplified Management for Nano-{acronym}s")
        else:
            self.setWindowTitle(f"ASB€L — Comptabilité et Gestion simplifiée des Nano-{acronym}")

        if hasattr(self, "btn_new_ex") and self.btn_new_ex:
            self.btn_new_ex.setText(f"{I18nManager.tr('new', lang_code)} (.asbel)")
        if hasattr(self, "btn_open_ex") and self.btn_open_ex:
            self.btn_open_ex.setText(f"{I18nManager.tr('open', lang_code)} (.asbel)")
        if hasattr(self, "btn_save_ex") and self.btn_save_ex:
            self.btn_save_ex.setText(I18nManager.tr("save", lang_code))
        if hasattr(self, "btn_asbel_meta") and self.btn_asbel_meta:
            self.btn_asbel_meta.setText(f"{I18nManager.tr('identity', lang_code)} {acronym}")
        if hasattr(self, "btn_echeances") and self.btn_echeances:
            self.btn_echeances.setText(I18nManager.tr("calendar", lang_code))
        if hasattr(self, "btn_help_sc") and self.btn_help_sc:
            self.btn_help_sc.setText(f"{I18nManager.tr('help', lang_code)} (F1)")

        new_modules = []
        for mod_key, icon_key, label, view_class in self.modules:
            new_label = I18nManager.tr(mod_key, lang_code)
            new_modules.append((mod_key, icon_key, new_label, view_class))
        self.modules = new_modules

        if hasattr(self, "sidebar_manager") and self.sidebar_manager:
            self.sidebar_manager.modules = self.modules
            self.sidebar_manager.switch_view(self.current_index)

        self.update_exercise_display()
        self.refresh_all_views()

    def update_exercise_display(self):
        freeze_str = "GELÉ" if self.exercice_gele else "DÉGELÉ"
        from ui.managers import ResponsiveManager

        is_narrow = ResponsiveManager.is_narrow(self.width())

        if not self.active_asbel_file:
            if is_narrow:
                text = "<b>Aucun exercice chargé</b><br><i>[ Aucun conteneur .asbel ]</i><br><b>Statut :</b>Non chargé"
            else:
                text = "<b>Aucun exercice chargé</b>&nbsp;|&nbsp; <i>[ Aucun conteneur .asbel ]</i>&nbsp;|&nbsp; <b>Statut :</b>Non chargé"
        else:
            fname = os.path.basename(self.active_asbel_file)
            if is_narrow:
                text = f"<b>Exercice Actif :</b>{self.annee_active}<br><i>[ Fichier : {fname} ]</i><br><b>Statut :</b>{freeze_str}"
            else:
                text = f"<b>Exercice Actif :</b>{self.annee_active} &nbsp;|&nbsp; <i>[ Fichier : {fname} ]</i>&nbsp;|&nbsp; <b>Statut :</b>{freeze_str}"

        self.lbl_ex_info.setText(text)
        if self.exercice_gele:
            self.btn_freeze.setText(" Exercice Gelé")
            self.btn_freeze.setObjectName("dangerBtn")
            ic_f = get_hd_action_icon("lock")
            if ic_f:
                self.btn_freeze.setIcon(ic_f)
        else:
            self.btn_freeze.setText(" Exercice Actif")
            self.btn_freeze.setObjectName("secondaryBtn")
            ic_f = get_hd_action_icon("unlock")
            if ic_f:
                self.btn_freeze.setIcon(ic_f)

    def refresh_all_views(self):
        for idx in range(self.stacked_widget.count()):
            w = self.stacked_widget.widget(idx)
            if hasattr(w, "refresh_data"):
                try:
                    w.refresh_data()
                except Exception as err:
                    with contextlib.suppress(Exception):
                        SessionManager.get_logger().debug(f"Incident ignoré dans main_window.py: {err}")

    def creer_nouvel_exercice(self):
        """Déclenche l'assistant pas-à-pas de création d'un nouvel exercice comptable (.asbel)."""
        assistant_nouveau_conteneur_qt(self)

    def ouvrir_exercice(self):
        """Ouvre un conteneur d'exercice .asbel existant."""
        import shutil
        import tempfile

        sel = demander_fichier_asbel(self, "Ouvrir un conteneur d'exercice (.asbel)", "Conteneurs d'exercice ASB€L (*.asbel *.zip)", mode="open")
        if sel:
            tmp_dir = tempfile.mkdtemp(prefix="asbel_ex_")
            res = AsbelContainerManager.unpack_asbel(sel, tmp_dir)
            if res.get("success"):
                SessionManager.set_session_dir(tmp_dir)
                self.active_asbel_file = sel
                self.annee_active = res.get("annee", 2026)
                self.update_exercise_display()
                self.refresh_all_views()
                afficher_message_asbel(
                    self,
                    "Exercice Chargé",
                    f"<b>Conteneur d'exercice chargé avec succès !</b><br><br><b>Année :</b>{self.annee_active}<br><b>Fichier :</b>{os.path.basename(sel)}",
                    "success",
                )
                if ConfigManager.get("show_legal_reminders", True):
                    from ui.dialogs.legal_dialogs import (
                        verifier_et_afficher_rappel_echeances_qt,
                    )

                    verifier_et_afficher_rappel_echeances_qt(self)
            else:
                shutil.rmtree(tmp_dir, ignore_errors=True)
                afficher_message_asbel(self, "Erreur d'Ouverture", f"️ Erreur lors de l'ouverture du conteneur :<br>{res.get('error')}", "error")

    def enregistrer_exercice(self):
        """Sauvegarde le conteneur d'exercice .asbel sous un nouvel emplacement ou nom."""
        default_name = f"exercice_{self.annee_active}.asbel"
        sel = demander_fichier_asbel(
            self, "Enregistrer l'exercice sous (.asbel)", "Conteneurs d'exercice ASB€L (*.asbel *.zip)", mode="save", default_name=default_name
        )
        if sel:
            if not sel.endswith(".asbel") and not sel.endswith(".zip"):
                sel += ".asbel"
            self.active_asbel_file = sel
            s_dir = SessionManager.get_session_dir()
            AsbelContainerManager.pack_asbel(self.active_asbel_file, str(s_dir), annee=self.annee_active)
            afficher_message_asbel(
                self,
                "Enregistrement Réussi",
                f"<b>Exercice {self.annee_active} sauvegardé avec succès sous :</b><br>{os.path.basename(self.active_asbel_file)}",
                "success",
            )
            self.update_exercise_display()
            self.refresh_all_views()

    def basculer_gel_exercice(self):
        self.exercice_gele = not self.exercice_gele
        st = "GELÉ (lecture seule)" if self.exercice_gele else "DÉGELÉ (modifications autorisées)"
        afficher_message_asbel(self, "Statut Exercice", f"<b>Statut de l'exercice {self.annee_active} :</b><br>{st}", "info")
        self.update_exercise_display()
        self.refresh_all_views()

    def apply_theme_update(self, theme_name: str = "light"):
        from ui.qt_compat import QApplication

        # La taille de police et la densité viennent de la configuration : sans elles,
        # chaque changement de thème remettait 13 px et la densité « confortable ».
        cfg = ConfigManager.load()
        qss = ThemeManager.get_theme_qss(
            theme_name,
            font_size=get_qss_font_px(cfg.get("font_scale", "normal")),
            density=cfg.get("density", "comfortable"),
        )
        app = QApplication.instance()
        if app:
            app.setStyleSheet(qss)
        self.switch_view(self.current_index)
        self.update_exercise_display()

    def switch_view(self, index: int, from_sidebar: bool = False):
        if 0 <= index < len(self.modules):
            self.current_index = index
            self.stacked_widget.setCurrentIndex(index)
            if hasattr(self, "sidebar_manager") and self.sidebar_manager and not from_sidebar:
                self.sidebar_manager.switch_view(index)
            self.statusBar().showMessage("Conception : Hervé Mathy")
            cur_widget = self.stacked_widget.currentWidget()
            if cur_widget:
                if hasattr(cur_widget, "refresh_data"):
                    try:
                        cur_widget.refresh_data()
                    except Exception as err:
                        with contextlib.suppress(Exception):
                            SessionManager.get_logger().debug(f"Incident ignoré dans main_window.py: {err}")
                from ui.components.responsive_grid import ResponsiveGrid

                for grid in cur_widget.findChildren(ResponsiveGrid):
                    grid._rearrange(force=True)

    def closeEvent(self, event):
        if getattr(self, "active_asbel_file", None) and os.path.exists(self.active_asbel_file):
            try:
                s_dir = SessionManager.get_session_dir()
                AsbelContainerManager.pack_asbel(self.active_asbel_file, str(s_dir), annee=self.annee_active)
            except Exception as err:
                with contextlib.suppress(Exception):
                    SessionManager.get_logger().debug(f"Incident ignoré dans main_window.py: {err}")
        SessionManager.cleanup()
        super().closeEvent(event)
