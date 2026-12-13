"""
Background — Run a heavy function in a worker thread without freezing the interface
ASB€L v0.7.64
Copyright (C) 2026 Hervé Mathy - GNU GPLv3
"""

from collections.abc import Callable
from typing import Any

from ui.qt_compat import QThread

# Strong references: a running QThread must not be garbage collected.
_running_tasks: set = set()


class BackgroundTask(QThread):
    """
    Thread running one function; the callbacks are called back in the thread of the interface.

    The ``finished`` signal is emitted by the worker thread, but its receiver (``_deliver``) belongs to
    the thread that created the task, so Qt queues the call there and the callbacks may touch widgets.
    """

    def __init__(self, func: Callable[[], Any], on_success: Callable[[Any], None], on_error: Callable[[Exception], None]):
        super().__init__()
        self._func = func
        self._on_success = on_success
        self._on_error = on_error
        self._result = None
        self._error = None
        self.finished.connect(self._deliver)

    def run(self):
        """Execute the function in the worker thread and keep its result or its error."""
        try:
            self._result = self._func()
        except Exception as err:
            self._error = err

    def _deliver(self):
        """Hand the result or the error over to the callbacks, then release the thread."""
        _running_tasks.discard(self)
        try:
            if self._error is not None:
                self._on_error(self._error)
            else:
                self._on_success(self._result)
        finally:
            self.deleteLater()


def run_in_background(func: Callable[[], Any], on_success: Callable[[Any], None], on_error: Callable[[Exception], None]) -> BackgroundTask:
    """
    Run a function in a worker thread.

    Args:
        func: Function without argument, run in the worker thread (it must not touch any widget).
        on_success: Called in the interface thread with the value returned by ``func``.
        on_error: Called in the interface thread with the exception raised by ``func``.

    Returns:
        The started task.
    """
    task = BackgroundTask(func, on_success, on_error)
    _running_tasks.add(task)
    task.start()
    return task
