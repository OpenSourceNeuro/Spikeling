# SPDX-License-Identifier: GPL-3.0-or-later

import re
import traceback

from PySide6.QtCore import QCoreApplication, QDate, QLocale, QPropertyAnimation, Qt, QTimer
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
        25: "stage_designer_setup",
        30: "stage_ui_artwork",
        40: "stage_window_controls",
        45: "stage_slider_setup",
        50: "stage_toggle_setup",
        70: "stage_scientific_modules",
        80: "stage_preferences",
        94: "stage_theme_repaint",
        98: "stage_finalise",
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

        # Milestones cap the displayed value; animation is presentation only.
        bar = self.ui.Loading_ProgressBar
        bar.setRange(0, 100)
        bar.setValue(0)
        self._progress_target = 0
        self._theme_progress_origin = None
        self._progress_animation = QPropertyAnimation(bar, b"value", self)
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
        if 50 <= value < 70:
            categories = ("Imaging", "Extracellular", "Analysis")
        elif 70 <= value < 94:
            categories = ("Appearance", "Language", "Settings")
        else:
            categories = ()
        if categories:
            status += " — " + " / ".join(
                QCoreApplication.translate("Spikeling", name) for name in categories
            )
        label = self.ui.Status_Label
        if label.text() != status:
            label.setText(status)
            if self.isVisible():
                label.repaint()
        self._animate_progress(value)

    def _animate_progress(self, value):
        """Interpolate up to a completed checkpoint, never delay construction."""
        if value < self._progress_target:
            return
        bar = self.ui.Loading_ProgressBar
        animation = self._progress_animation
        previous_target = self._progress_target
        if value == previous_target and value != 100:
            return
        animation.stop()
        self._progress_target = value
        if value == 100:
            # Handover must not wait for the presentation animation.
            bar.setValue(100)
        else:
            # Keep short, consecutive checkpoints from repeatedly snapping
            # to the previous target. Bound the outstanding lag without
            # delaying the next initialisation operation.
            start = max(bar.value(), previous_target - 4)
            bar.setValue(start)
            if start < value:
                animation.setStartValue(start)
                animation.setEndValue(value)
                animation.setDuration(min(240, max(32, 16 * (value - start))))
                animation.start()
        if self.isVisible():
            bar.repaint()

    def _show_theme_progress(self, processed, total):
        """Paint real inline-theme work without pumping unrelated Qt events."""
        if not self.isVisible() or total <= 0 or self._progress_target >= 94:
            return
        bar = self.ui.Loading_ProgressBar
        if self._theme_progress_origin is None:
            # Begin at the displayed value, even if a blocked animation has
            # fallen behind. Catch up across the actual work rather than snap.
            self._progress_animation.stop()
            self._theme_progress_origin = bar.value()
        processed = max(0, min(processed, total))
        # Reserve 94 for completion of the full theme pass and 100 for handover.
        confirmed = 80 + 13 * processed // total
        origin = self._theme_progress_origin
        displayed = min(confirmed, origin + (93 - origin) * processed // total)
        self._progress_target = max(self._progress_target, confirmed)
        if displayed > bar.value():
            bar.setValue(displayed)
            bar.repaint()

    def closeEvent(self, event):
        self._progress_animation.stop()
        super().closeEvent(event)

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
            milestone = self.main.advance_initialisation(
                theme_progress=self._show_theme_progress,
            )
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
            confirmation = getattr(self, "_update_startup_confirmation", None)
            if confirmation is not None:
                QTimer.singleShot(0, lambda: confirmation(self.main))
        except Exception as error:
            self._startup_failed(error)

    def _startup_failed(self, error):
        # Do not keep animating during the modal startup-error dialog.
        self._progress_animation.stop()
        if self._profile is not None:
            self._profile.mark("startup_failed")
            self._profile.finish("failed")
        traceback.print_exc()
        QMessageBox.critical(
            self, self.windowTitle(), str(error) or type(error).__name__,
        )
        self.close()
        QApplication.instance().exit(1)
