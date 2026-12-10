"""
ResponsiveManager — Central management of the responsive behaviour and of the screen breakpoints
ASB€L v0.7.64
Copyright (C) 2026 Hervé Mathy - GNU GPLv3
"""

import contextlib

from core.managers.session import SessionManager
from ui.qt_compat import QT_AVAILABLE


def _log_ignored(err):
    """Log an ignored incident without ever raising an exception."""
    with contextlib.suppress(Exception):
        SessionManager.get_logger().debug(f"Incident ignoré dans responsive.py: {err}")


class ResponsiveBreakpoint:
    """Names of the screen width classes."""

    NARROW = "narrow"  # < 950px (compact screens, laptops)
    MEDIUM = "medium"  # 950px - 1280px (standard resolution)
    WIDE = "wide"  # > 1280px (large screens)


class ResponsiveManager:
    """
    Central manager of the breakpoints and of the responsive behaviour: it rearranges the
    grids and the banners automatically according to the window size.
    """

    BREAKPOINT_NARROW_MAX = 950
    BREAKPOINT_WIDE_MIN = 1280

    @classmethod
    def get_breakpoint(cls, width: int) -> str:
        """Return the breakpoint (``narrow``, ``medium`` or ``wide``) matching a width in pixels."""
        if width < cls.BREAKPOINT_NARROW_MAX:
            return ResponsiveBreakpoint.NARROW
        elif width > cls.BREAKPOINT_WIDE_MIN:
            return ResponsiveBreakpoint.WIDE
        return ResponsiveBreakpoint.MEDIUM

    @classmethod
    def is_narrow(cls, width: int) -> bool:
        """Return True when the width falls in the narrow class."""
        return width < cls.BREAKPOINT_NARROW_MAX

    @classmethod
    def is_wide(cls, width: int) -> bool:
        """Return True when the width falls in the wide class."""
        return width > cls.BREAKPOINT_WIDE_MIN

    @classmethod
    def handle_window_resize(cls, window):
        """
        Handle the resizing of a window.

        Refreshes the fiscal year banner, then forces the rearrangement of the
        ``ResponsiveGrid`` widgets of the current view.

        Args:
            window: The main window (any object exposing ``update_fiscal_year_display`` and
                ``stacked_widget`` is accepted).
        """
        if not QT_AVAILABLE or not window:
            return

        if hasattr(window, "update_fiscal_year_display") and callable(window.update_fiscal_year_display):
            try:
                window.update_fiscal_year_display()
            except Exception as err:
                _log_ignored(err)

        if hasattr(window, "stacked_widget") and window.stacked_widget:
            try:
                current_view = window.stacked_widget.currentWidget()
                if current_view:
                    # Imported here: ResponsiveGrid must not be loaded while ui.managers is initializing.
                    from ui.components.responsive_grid import ResponsiveGrid

                    for grid in current_view.findChildren(ResponsiveGrid):
                        try:
                            grid._rearrange(force=True)
                        except Exception as err:
                            _log_ignored(err)
            except Exception as err:
                _log_ignored(err)
