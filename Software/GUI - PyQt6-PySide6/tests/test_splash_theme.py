# SPDX-License-Identifier: GPL-3.0-or-later
"""Splash appearance must follow the active palette without an opaque shell."""
from unittest.mock import patch

import pytest
from PySide6.QtCore import Qt, QTimer
from PySide6.QtWidgets import QApplication

from spikeling_gui.appearance.theme_manager import theme_manager
from spikeling_gui.splash import SplashScreen
from spikeling_gui.version import __version__


@pytest.mark.parametrize("colours", [
    ("#001e26", "#002b36", "#becdcd", "#268bd2", "#2aa198"),
    ("#fdf6e3", "#eee8d5", "#073642", "#268bd2", "#2aa198"),
    ("#452345", "#563456", "#fef0e0", "#abc123", "#12abcd"),
])
def test_splash_uses_active_palette_and_transparent_shell(colours):
    app = QApplication.instance() or QApplication([])
    palette = dict(zip(("window_background", "panel_background", "text_primary",
                        "neuron_stimulus", "neuron_syn1_input"), colours))
    previous_quit = app.quitOnLastWindowClosed()
    app.setQuitOnLastWindowClosed(False)
    splash = None
    try:
        with patch.object(theme_manager, "active_colour", side_effect=palette.__getitem__), \
                patch.object(QTimer, "singleShot"):
            splash = SplashScreen(lambda: pytest.fail("Unexpected startup"))
            sheet = splash.styleSheet()
            assert "QMainWindow#SplashScreen, QWidget#centralwidget" in sheet
            assert "background: transparent;" in sheet
            assert f"background-color: {colours[0]};" in sheet
            assert f"background-color: {colours[1]};" in sheet
            assert f"color: {colours[2]};" in sheet
            assert f"stop:0 {colours[3]}, stop:1 {colours[4]}" in sheet
            assert colours[2] in splash.ui.label_3.text()
            assert __version__ in splash.ui.label_3.text()
            assert splash.testAttribute(Qt.WA_TranslucentBackground)
            assert splash.windowFlags() & Qt.FramelessWindowHint
            assert not splash.autoFillBackground()
            assert not splash.ui.centralwidget.autoFillBackground()
            assert splash.ui.SplashFrame.graphicsEffect() is None
            assert splash.ui.Loading_ProgressBar.value() == 0
            splash._set_progress(70)
            splash._progress_animation.setCurrentTime(splash._progress_animation.duration())
            assert splash.ui.Loading_ProgressBar.value() == 70
    finally:
        if splash is not None:
            splash.close()
        app.setQuitOnLastWindowClosed(previous_quit)
