# SPDX-License-Identifier: GPL-3.0-or-later

import re
import traceback

from PySide6.QtCore import QCoreApplication, QDate, QLocale, Qt, QTimer
from PySide6.QtWidgets import QApplication, QMainWindow, QMessageBox

from spikeling_gui.appearance.theme_manager import theme_manager
from spikeling_gui.ui.generated.UI_SplashScreen import Ui_SplashScreen
from spikeling_gui.preferences import product_name
from spikeling_gui.version import RELEASE_DATE, __version__


########################################################################
#                      SplashScreen window class                       #
########################################################################

class SplashScreen(QMainWindow):
    _STAGE_NAMES = {
        30: "stage_build_ui",
        50: "stage_configure_controls",
        70: "stage_scientific_modules",
        85: "stage_preferences_and_theme",
        95: "stage_finalise",
        None: "stage_generator_complete",
    }

    def __init__(self, main_window_factory, *, profile=None):
        super().__init__()
        self._main_window_factory = main_window_factory
        self._profile = profile
        self._startup_scheduled = False
        self.main = None

        # Configure native translucency before creating/showing the window.
        self.setWindowFlag(Qt.FramelessWindowHint)
        self.setAttribute(Qt.WA_TranslucentBackground)
        self.ui = Ui_SplashScreen()
        self.ui.setupUi(self)
        self._apply_splash_theme()
        self.setWindowTitle(f"{product_name()} {__version__}")
        theme_manager.set_widget_artwork(self.ui.label, "SpikyLogo.png")
        theme_manager.set_widget_artwork(self.ui.Sussex_Logo, "SN-Logo.png")
        theme_manager.set_widget_artwork(self.ui.TReND_Logo, "CaMinA.png")

        heading = self.ui.label_3
        release_date = QDate.fromString(RELEASE_DATE, Qt.DateFormat.ISODate)
        language = getattr(QApplication.instance(), "_spikeling_language", "en")
        date_text = QLocale(language).toString(release_date, "MMM yyyy")

        heading.setText(
            re.sub(r"#becdcd\b", theme_manager.active_colour("text_primary"),
                   heading.text(), flags=re.IGNORECASE)
            .replace("{version}", __version__)
            .replace("{release_date}", date_text)
        )

        # Values mark completed startup stages, not elapsed time.
        self.ui.Loading_ProgressBar.setRange(0, 100)
        self._set_progress(0)
        self.show()

    def _apply_splash_theme(self):
        """Keep the shell transparent and colour only the rounded panel."""
        background = theme_manager.active_colour("window_background")
        track = theme_manager.active_colour("panel_background")
        text = theme_manager.active_colour("text_primary")
        start = theme_manager.active_colour("neuron_stimulus")
        end = theme_manager.active_colour("neuron_syn1_input")

        # Replace the generated dark-only sheet, not the application QSS.
        # The latter includes a QWidget background rule, so both enclosing
        # widgets need an explicit transparent background of their own.
        self.setStyleSheet(f"""
            QMainWindow#SplashScreen, QWidget#centralwidget {{
                background: transparent;
                border: none;
            }}
            QFrame, QLabel {{
                background: transparent;
                color: {text};
                border: none;
            }}
            QFrame#SplashFrame {{
                background-color: {background};
                border-radius: 25px;
            }}
            QProgressBar#Loading_ProgressBar {{
                background-color: {track};
                color: {text};
                border: none;
                border-radius: 10px;
                text-align: center;
            }}
            QProgressBar#Loading_ProgressBar::chunk {{
                background-color: qlineargradient(spread:pad, x1:0, y1:0,
                    x2:1, y2:0, stop:0 {start}, stop:1 {end});
                border-radius: 10px;
            }}
        """)
        self.setAutoFillBackground(False)
        self.ui.centralwidget.setAutoFillBackground(False)

    def paintEvent(self, event):
        super().paintEvent(event)
        if not self._startup_scheduled:
            # Schedule once, after the splash has had its first paint event.
            # A zero-duration timer yields to Qt without adding a fixed delay.
            self._startup_scheduled = True
            if self._profile is not None:
                self._profile.mark("first_splash_paint")
            QTimer.singleShot(0, self._start)

    def _set_progress(self, value):
        status = self.tr("<strong>Loading</strong> User interface")
        # Reuse existing translated category names (including Tengwar).
        categories = {
            50: ("Imaging", "Extracellular", "Analysis"),
            70: ("Appearance", "Language", "Settings"),
        }.get(value, ())
        if categories:
            status += " — " + " / ".join(
                QCoreApplication.translate("Spikeling", name) for name in categories
            )
        self.ui.Status_Label.setText(status)
        self.ui.Loading_ProgressBar.setValue(value)
        if self.isVisible():
            # Paint only the splash controls; do not dispatch arbitrary events
            # from inside a partially constructed MainWindow.
            self.ui.Status_Label.repaint()
            self.ui.Loading_ProgressBar.repaint()

    def _start(self):
        if not self.isVisible():
            return
        try:
            # The factory imports the scientific modules and allocates a hidden
            # main window, but does not yet construct its interface.
            if self._profile is None:
                self.main = self._main_window_factory()
            else:
                self.main = self._profile.call("main_window_factory", self._main_window_factory)
            self._set_progress(10)
            QTimer.singleShot(0, self._advance)
        except Exception as error:
            self._startup_failed(error)

    def _advance(self):
        if not self.isVisible():
            return
        try:
            started_at = self._profile.now() if self._profile is not None else None
            milestone = self.main.advance_initialisation()
            if self._profile is not None:
                self._profile.record(self._STAGE_NAMES.get(milestone, "stage_other"), started_at)
            if milestone is not None:
                self._set_progress(milestone)
                QTimer.singleShot(0, self._advance)
                return

            # Only a fully initialised window is ever displayed.
            if self._profile is not None:
                self._profile.mark("initialisation_complete")
                started_at = self._profile.now()
            self._set_progress(100)
            self.main.show()
            self.main.repaint()
            self.close()
            if self._profile is not None:
                self._profile.record("window_handover", started_at)
                self._profile.mark("handover_complete")
                self._profile.finish()
        except Exception as error:
            self._startup_failed(error)

    def _startup_failed(self, error):
        if self._profile is not None:
            self._profile.mark("startup_failed")
            self._profile.finish("failed")
        traceback.print_exc()
        QMessageBox.critical(
            self, self.windowTitle(), str(error) or type(error).__name__,
        )
        self.close()
        QApplication.instance().exit(1)
