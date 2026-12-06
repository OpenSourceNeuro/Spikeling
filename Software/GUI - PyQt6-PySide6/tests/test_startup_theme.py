# SPDX-License-Identifier: GPL-3.0-or-later
"""Startup QSS reuse must never suppress an explicit theme refresh."""
from types import SimpleNamespace
from unittest.mock import Mock, patch

import pytest

from spikeling_gui.appearance.theme_manager import ThemeManager


def test_dark_startup_reuses_identical_application_stylesheet():
    app = Mock()
    app.styleSheet.return_value = "QWidget { color: red; }"
    manager = SimpleNamespace(
        _app=app, _active=SimpleNamespace(mode="dark"),
        stylesheet=lambda: app.styleSheet.return_value,
    )

    ThemeManager._apply_application_stylesheet(manager, True)

    app.setStyleSheet.assert_not_called()


def test_startup_installs_changed_application_stylesheet():
    app = Mock()
    app.styleSheet.return_value = "QWidget { color: red; }"
    manager = SimpleNamespace(
        _app=app, _active=SimpleNamespace(mode="dark"),
        stylesheet=lambda: "QWidget { color: blue; }",
    )

    ThemeManager._apply_application_stylesheet(manager, True)

    app.setStyleSheet.assert_called_once_with("QWidget { color: blue; }")


@pytest.mark.parametrize("mode", ["dark", "light", "custom"])
def test_explicit_repaint_reinstalls_identical_application_stylesheet(mode):
    app = Mock()
    app.styleSheet.return_value = "QWidget { color: red; }"
    manager = SimpleNamespace(
        _app=app, _active=SimpleNamespace(mode=mode),
        stylesheet=lambda: app.styleSheet.return_value,
    )

    ThemeManager._apply_application_stylesheet(manager)

    app.setStyleSheet.assert_called_once_with(app.styleSheet.return_value)


@pytest.mark.parametrize("mode", ["light", "custom"])
def test_non_dark_startup_reinstalls_identical_application_stylesheet(mode):
    app = Mock()
    app.styleSheet.return_value = "QWidget { color: red; }"
    manager = SimpleNamespace(
        _app=app, _active=SimpleNamespace(mode=mode),
        stylesheet=lambda: app.styleSheet.return_value,
    )

    ThemeManager._apply_application_stylesheet(manager, True)

    app.setStyleSheet.assert_called_once_with(app.styleSheet.return_value)


def test_reusing_global_qss_preserves_all_window_theme_operations():
    app = Mock()
    app.styleSheet.return_value = "QWidget { color: red; }"
    manager = Mock()
    manager._app = app
    manager._active = SimpleNamespace(mode="dark", colours={"test": "#000000"})
    manager.stylesheet.return_value = app.styleSheet.return_value
    manager._apply_application_stylesheet.side_effect = (
        lambda reuse: ThemeManager._apply_application_stylesheet(manager, reuse)
    )
    with patch("spikeling_gui.appearance.theme_manager.QToolTip") as tooltip:
        ThemeManager.repaint(manager, reuse_application_stylesheet=True)

    app.setStyleSheet.assert_not_called()
    manager.bind.assert_called_once_with(None, None, None)
    manager._push_palette.assert_called_once_with()
    app.setPalette.assert_called_once_with(manager.qpalette.return_value)
    tooltip.setPalette.assert_called_once_with(manager.qpalette.return_value)
    manager._restyle_visible_tooltips.assert_called_once_with()
    manager._restyle_window_widgets.assert_called_once_with()
    manager._restyle_plot_widgets.assert_called_once_with()
    manager._restyle_toggles.assert_called_once_with()
    manager.style_traces.assert_called_once_with()
    manager.themeChanged.emit.assert_called_once_with("dark", {"test": "#000000"})


@pytest.mark.parametrize("mode", ["light", "custom"])
def test_non_dark_startup_refreshes_global_and_window_theme_operations(mode):
    app = Mock()
    app.styleSheet.return_value = "QWidget { color: red; }"
    manager = Mock()
    manager._app = app
    manager._active = SimpleNamespace(mode=mode, colours={"test": "#ffffff"})
    manager.stylesheet.return_value = app.styleSheet.return_value
    manager._apply_application_stylesheet.side_effect = (
        lambda reuse: ThemeManager._apply_application_stylesheet(manager, reuse)
    )
    with patch("spikeling_gui.appearance.theme_manager.QToolTip") as tooltip:
        ThemeManager.repaint(manager, reuse_application_stylesheet=True)

    app.setStyleSheet.assert_called_once_with(app.styleSheet.return_value)
    app.setPalette.assert_called_once_with(manager.qpalette.return_value)
    tooltip.setPalette.assert_called_once_with(manager.qpalette.return_value)
    manager._restyle_window_widgets.assert_called_once_with()
    manager._restyle_plot_widgets.assert_called_once_with()
    manager._restyle_toggles.assert_called_once_with()
    manager.style_traces.assert_called_once_with()
    manager.themeChanged.emit.assert_called_once_with(mode, {"test": "#ffffff"})
