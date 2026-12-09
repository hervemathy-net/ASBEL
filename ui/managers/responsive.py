"""
ResponsiveManager — Gestionnaire Centralisé de la Réactivité et des Points de Rupture Écran
ASB€L v0.7.64
Copyright (C) 2026 Hervé Mathy - GNU GPLv3
"""

from ui.qt_compat import QT_AVAILABLE


class ResponsiveBreakpoint:
    NARROW = "narrow"    # < 950px (écrans compacts/portables)
    MEDIUM = "medium"    # 950px - 1280px (résolution standard)
    WIDE = "wide"        # > 1280px (grands écrans)


class ResponsiveManager:
    """
    Gestionnaire centralisé des points de rupture, du comportement réactif
    et du réagencement automatique des grilles et bannières selon la taille d'écran.
    """

    BREAKPOINT_NARROW_MAX = 950
    BREAKPOINT_WIDE_MIN = 1280

    @classmethod
    def get_breakpoint(cls, width: int) -> str:
        if width < cls.BREAKPOINT_NARROW_MAX:
            return ResponsiveBreakpoint.NARROW
        elif width > cls.BREAKPOINT_WIDE_MIN:
            return ResponsiveBreakpoint.WIDE
        return ResponsiveBreakpoint.MEDIUM

    @classmethod
    def is_narrow(cls, width: int) -> bool:
        return width < cls.BREAKPOINT_NARROW_MAX

    @classmethod
    def is_wide(cls, width: int) -> bool:
        return width > cls.BREAKPOINT_WIDE_MIN

    @classmethod
    def handle_window_resize(cls, window):
        """
        Gère le redimensionnement d'une fenêtre :
        1. Calcule la largeur disponible
        2. Met à jour l'affichage de l'exercice
        3. Force le réagencement des ResponsiveGrid dans la vue courante
        """
        if not QT_AVAILABLE or not window:
            return

        if hasattr(window, "update_exercise_display") and callable(window.update_exercise_display):
            try:
                window.update_exercise_display()
            except Exception as err:

                try:

                    
                    SessionManager.get_logger().debug(f"Incident ignoré dans responsive.py: {err}")

                except Exception:

                    pass

        if hasattr(window, "stacked_widget") and window.stacked_widget:
            try:
                cur_widget = window.stacked_widget.currentWidget()
                if cur_widget:
                    from ui.components.responsive_grid import ResponsiveGrid
                    for grid in cur_widget.findChildren(ResponsiveGrid):
                        try:
                            grid._rearrange(force=True)
                        except Exception as err:

                            try:

                                
                                SessionManager.get_logger().debug(f"Incident ignoré dans responsive.py: {err}")

                            except Exception:

                                pass
            except Exception as err:

                try:

                    
                    SessionManager.get_logger().debug(f"Incident ignoré dans responsive.py: {err}")

                except Exception:

                    pass
