# SPDX-License-Identifier: GPL-3.0-or-later
"""Startup tooltip filter suspension must be scoped and exception safe."""
from types import SimpleNamespace
from unittest.mock import Mock, call

import pytest
from PySide6.QtCore import QCoreApplication, QEvent, QObject
from PySide6.QtWidgets import QApplication

from spikeling_gui.appearance.theme_manager import ThemeManager


def manager_for(app):
    return SimpleNamespace(_app=app, _tooltip_filter_suspended=False)


def construct(manager, operation, *args, **kwargs):
    return ThemeManager.construct_without_tooltip_filter(
        manager, operation, *args, **kwargs)


def test_filter_suspended_only_during_construction():
    app = Mock()
    manager = manager_for(app)

    def build(value, *, multiplier):
        assert manager._tooltip_filter_suspended
        assert app.mock_calls == [call.removeEventFilter(manager)]
        return value * multiplier

    assert construct(manager, build, 3, multiplier=4) == 12
    assert app.mock_calls == [call.removeEventFilter(manager),
                              call.installEventFilter(manager)]
    assert not manager._tooltip_filter_suspended


def test_filter_restored_after_exception():
    app = Mock()
    manager = manager_for(app)

    def fail():
        raise ValueError("Designer setup failed")

    with pytest.raises(ValueError, match="Designer setup failed"):
        construct(manager, fail)
    app.installEventFilter.assert_called_once_with(manager)
    assert not manager._tooltip_filter_suspended


def test_unbound_manager_does_not_touch_filter():
    manager = manager_for(None)
    assert construct(manager, lambda: 5) == 5
    assert not manager._tooltip_filter_suspended


def test_nested_construction_does_not_restore_filter_early():
    app = Mock()
    manager = manager_for(app)

    def outer():
        assert construct(manager, lambda: 6) == 6
        app.installEventFilter.assert_not_called()
        assert manager._tooltip_filter_suspended

    construct(manager, outer)
    app.removeEventFilter.assert_called_once_with(manager)
    app.installEventFilter.assert_called_once_with(manager)
    assert not manager._tooltip_filter_suspended


def test_rebinding_does_not_reinstall_filter_on_old_application():
    app = Mock()
    new_app = Mock()
    manager = manager_for(app)

    def rebind():
        manager._app = new_app
        new_app.installEventFilter(manager)

    construct(manager, rebind)
    app.installEventFilter.assert_not_called()
    new_app.installEventFilter.assert_called_once_with(manager)
    assert not manager._tooltip_filter_suspended


def test_real_qt_application_filter_is_restored():
    app = QApplication.instance() or QApplication([])
    target = QObject()

    class Probe(QObject):
        def __init__(self):
            super().__init__()
            self._app = app
            self._tooltip_filter_suspended = False
            self.seen = 0

        def eventFilter(self, watched, event):
            if watched is target and event.type() == QEvent.Type.User:
                self.seen += 1
            return False

    probe = Probe()
    app.installEventFilter(probe)

    def send():
        QCoreApplication.sendEvent(target, QEvent(QEvent.Type.User))

    try:
        send()
        assert probe.seen == 1
        construct(probe, send)
        assert probe.seen == 1
        send()
        assert probe.seen == 2
        assert not probe._tooltip_filter_suspended
    finally:
        app.removeEventFilter(probe)
