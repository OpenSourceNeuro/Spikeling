# SPDX-License-Identifier: GPL-3.0-or-later
"""Regression tests for the splash-controlled, staged startup lifecycle."""

import io
import json
from unittest import TestCase
from unittest.mock import Mock, patch

from PySide6.QtCore import QThread
from PySide6.QtWidgets import QApplication, QMainWindow

from spikeling_gui.splash import SplashScreen
from spikeling_gui.startup_profile import StartupProfile


class StagedWindow(QMainWindow):
    def __init__(self, advance):
        super().__init__()
        self.advance_initialisation = advance


class StartupLifecycleTest(TestCase):
    @classmethod
    def setUpClass(cls):
        cls.app = QApplication.instance() or QApplication([])

    def setUp(self):
        previous = self.app.quitOnLastWindowClosed()
        self.app.setQuitOnLastWindowClosed(False)
        self.addCleanup(self.app.setQuitOnLastWindowClosed, previous)

    def test_factory_runs_after_first_paint_and_splash_covers_construction(self):
        milestones = iter((30, 50, 70, 85, 95, None))
        observed = []

        def advance():
            self.assertTrue(splash.isVisible())
            self.assertFalse(main.isVisible())
            self.assertEqual(QThread.currentThread(), self.app.thread())
            observed.append(splash.ui.Loading_ProgressBar.value())
            return next(milestones)

        main = StagedWindow(Mock(side_effect=advance))
        self.addCleanup(main.close)

        def create_window():
            self.assertTrue(splash.isVisible())
            self.assertFalse(main.isVisible())
            return main

        factory = Mock(side_effect=create_window)
        with patch("spikeling_gui.splash.QTimer.singleShot") as schedule:
            splash = SplashScreen(factory)
            self.addCleanup(splash.close)
            self.assertTrue(splash.isVisible())
            factory.assert_not_called()
            bar = splash.ui.Loading_ProgressBar
            self.assertEqual((bar.minimum(), bar.maximum(), bar.value()), (0, 100, 0))
            self.app.processEvents()
            splash.repaint()
            self.app.processEvents()
            schedule.assert_called_once()
            delay, callback = schedule.call_args.args
            self.assertEqual(delay, 0)
            factory.assert_not_called()
            callback()
            factory.assert_called_once_with()
            main.advance_initialisation.assert_not_called()
            self.assertEqual(bar.value(), 10)
            self.assertTrue(splash.isVisible())
            self.assertFalse(main.isVisible())

            for value in (30, 50, 70, 85, 95):
                delay, callback = schedule.call_args.args
                self.assertEqual(delay, 0)
                before = schedule.call_count
                callback()
                self.assertEqual(schedule.call_count, before + 1)
                self.assertEqual(bar.value(), value)
                self.assertTrue(splash.isVisible())
                self.assertFalse(main.isVisible())
            before = schedule.call_count
            schedule.call_args.args[1]()
            self.assertEqual(schedule.call_count, before)
            self.assertEqual(bar.value(), 100)
            self.assertTrue(main.isVisible())
            self.assertFalse(splash.isVisible())
            self.assertIs(splash.main, main)
            self.assertEqual(observed, [10, 30, 50, 70, 85, 95])

    def test_startup_error_closes_splash_and_exits_with_failure(self):
        factory = Mock(side_effect=RuntimeError("startup failed"))
        with (patch("spikeling_gui.splash.QTimer.singleShot"),
              patch("spikeling_gui.splash.QMessageBox.critical") as critical,
              patch("spikeling_gui.splash.traceback.print_exc") as log_error,
              patch.object(self.app, "exit") as exit_app):
            splash = SplashScreen(factory)
            self.addCleanup(splash.close)
            splash._start()
            factory.assert_called_once_with()
            self.assertFalse(splash.isVisible())
            critical.assert_called_once()
            self.assertIn("startup failed", critical.call_args.args[2])
            log_error.assert_called_once_with()
            exit_app.assert_called_once_with(1)

    def test_stage_error_never_shows_partial_window(self):
        main = StagedWindow(Mock(side_effect=[30, RuntimeError("stage failed")]))
        self.addCleanup(main.close)
        with (patch("spikeling_gui.splash.QTimer.singleShot") as schedule,
              patch("spikeling_gui.splash.QMessageBox.critical") as critical,
              patch("spikeling_gui.splash.traceback.print_exc"),
              patch.object(self.app, "exit") as exit_app):
            splash = SplashScreen(lambda: main)
            self.addCleanup(splash.close)
            splash._start()
            splash._advance()
            before = schedule.call_count
            splash._advance()
            self.assertEqual(schedule.call_count, before)
            self.assertEqual(splash.ui.Loading_ProgressBar.value(), 30)
            self.assertFalse(main.isVisible())
            self.assertFalse(splash.isVisible())
            self.assertIn("stage failed", critical.call_args.args[2])
            exit_app.assert_called_once_with(1)

    def test_closed_splash_does_not_start_main_window(self):
        factory = Mock()
        with patch("spikeling_gui.splash.QTimer.singleShot"):
            splash = SplashScreen(factory)
            self.addCleanup(splash.close)
            splash.close()
            splash._start()
            factory.assert_not_called()

    def test_closed_splash_does_not_resume_initialisation(self):
        main = StagedWindow(Mock(return_value=30))
        self.addCleanup(main.close)
        with patch("spikeling_gui.splash.QTimer.singleShot"):
            splash = SplashScreen(lambda: main)
            self.addCleanup(splash.close)
            splash._start()
            splash.close()
            splash._advance()
            main.advance_initialisation.assert_not_called()
            self.assertFalse(main.isVisible())

    def test_real_main_window_can_advance_in_order_while_hidden(self):
        from spikeling_gui.main_window import MainWindow

        stream = io.StringIO()
        profile = StartupProfile(stream=stream)
        main = MainWindow(defer_initialisation=True, startup_profile=profile)
        self.assertFalse(hasattr(main, "ui"))
        self.assertFalse(main.isVisible())
        # Register close only once the real constructor has completed, since
        # closing a deliberately partial window is not a supported operation.
        for value in (30, 50, 70, 85, 95):
            self.assertEqual(main.advance_initialisation(), value)
            self.assertFalse(main.isVisible())
        self.assertIsNone(main.advance_initialisation())
        self.addCleanup(main.close)
        self.assertIsNone(main.advance_initialisation())
        self.assertTrue(hasattr(main, "spikeling_graph"))
        self.assertTrue(hasattr(main, "extracellular_graph"))
        self.assertTrue(hasattr(main, "imaging_graph"))
        self.assertTrue(hasattr(main, "github_page"))
        profile.finish()
        report = json.loads(stream.getvalue().split(" ", 1)[1])
        self.assertEqual([row["name"] for row in report["operations"]], [
            "designer_setup", "tetrode_window", "configure_sliders", "configure_toggles",
            "navigation_and_scopes", "tutorial_controller", "settings_controller",
            "designer_translation", "theme_shared_palette", "theme_global_stylesheet",
            "theme_application_palette", "theme_tooltip_palette", "theme_visible_tooltips",
            "theme_inline_widgets", "theme_plot_widgets", "theme_toggles", "theme_traces",
            "theme_notify_listeners", "theme_repaint", "github_controller", "geci_hover_controller",
        ])

    def test_profile_reports_completed_splash_handover(self):
        main = StagedWindow(Mock(side_effect=[30, 50, 70, 85, 95, None]))
        self.addCleanup(main.close)
        stream = io.StringIO()
        profile = StartupProfile(stream=stream)
        with patch("spikeling_gui.splash.QTimer.singleShot") as schedule:
            splash = SplashScreen(lambda: main, profile=profile)
            self.addCleanup(splash.close)
            self.app.processEvents()
            splash.repaint()
            self.app.processEvents()
            schedule.call_args.args[1]()
            for _ in range(6):
                schedule.call_args.args[1]()
            self.assertTrue(main.isVisible())
            self.assertFalse(splash.isVisible())
        report = json.loads(stream.getvalue().split(" ", 1)[1])
        self.assertEqual(report["status"], "ok")
        self.assertLessEqual(report["marks_ms"]["first_splash_paint"],
                             report["marks_ms"]["handover_complete"])
        self.assertEqual([row["name"] for row in report["operations"]], [
            "main_window_factory", "stage_build_ui", "stage_configure_controls",
            "stage_scientific_modules", "stage_preferences_and_theme",
            "stage_finalise", "stage_generator_complete", "window_handover",
        ])
