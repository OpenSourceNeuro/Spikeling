# SPDX-License-Identifier: GPL-3.0-or-later
"""Regression tests for the splash-controlled, staged startup lifecycle."""

import io
import json
from unittest import TestCase
from unittest.mock import Mock, patch

from PySide6.QtCore import QAbstractAnimation, QThread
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
        milestones = iter((25, 30, 40, 45, 50, 70, 80, 94, 98, None))
        observed = []

        def advance(*, theme_progress=None):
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
            self.assertEqual(splash._progress_target, 10)
            splash._progress_animation.setCurrentTime(splash._progress_animation.duration())
            self.assertEqual(bar.value(), 10)
            self.assertTrue(splash.isVisible())
            self.assertFalse(main.isVisible())

            for value in (25, 30, 40, 45, 50, 70, 80, 94, 98):
                delay, callback = schedule.call_args.args
                self.assertEqual(delay, 0)
                before = schedule.call_count
                callback()
                self.assertEqual(schedule.call_count, before + 1)
                self.assertEqual(splash._progress_target, value)
                self.assertLessEqual(bar.value(), value)
                splash._progress_animation.setCurrentTime(splash._progress_animation.duration())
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
            self.assertEqual(observed, [10, 25, 30, 40, 45, 50, 70, 80, 94, 98])

    def test_progress_interpolates_without_exceeding_completed_checkpoint(self):
        with patch("spikeling_gui.splash.QTimer.singleShot"):
            splash = SplashScreen(Mock())
            self.addCleanup(splash.close)
            bar = splash.ui.Loading_ProgressBar
            animation = splash._progress_animation
            splash._set_progress(10)
            duration = animation.duration()
            values = [bar.value()]
            for elapsed in (duration // 4, duration // 2, 3 * duration // 4, duration):
                animation.setCurrentTime(elapsed)
                values.append(bar.value())
            self.assertEqual(values[0], 0)
            self.assertEqual(values[-1], 10)
            self.assertEqual(values, sorted(values))
            self.assertTrue(all(0 < value < 10 for value in values[1:-1]))

            splash._set_progress(25)
            animation.setCurrentTime(animation.duration() // 2)
            intermediate = bar.value()
            self.assertTrue(10 < intermediate < 25)
            splash._set_progress(30)
            self.assertEqual(bar.value(), max(intermediate, 21))
            self.assertGreaterEqual(bar.value(), intermediate)
            self.assertLessEqual(bar.value(), 30)
            animation.setCurrentTime(animation.duration())
            self.assertEqual(bar.value(), 30)
            splash._set_progress(25)
            self.assertEqual(bar.value(), 30)

    def test_theme_progress_reports_completed_work_without_event_loop(self):
        with patch("spikeling_gui.splash.QTimer.singleShot"):
            splash = SplashScreen(Mock())
            self.addCleanup(splash.close)
            bar = splash.ui.Loading_ProgressBar
            splash._set_progress(80)
            splash._progress_animation.setCurrentTime(splash._progress_animation.duration())
            values = []
            for done in (0, 10, 25, 50, 75, 100):
                splash._show_theme_progress(done, 100)
                values.append(bar.value())
            self.assertEqual(values[1:], [81, 83, 86, 89, 93])
            self.assertEqual(values, sorted(values))
            splash._show_theme_progress(50, 100)
            self.assertEqual(bar.value(), 93)
            splash._set_progress(94)
            self.assertEqual(splash._progress_target, 94)
            splash._set_progress(100)
            self.assertEqual(bar.value(), 100)
            splash.close()
            splash._show_theme_progress(100, 100)
            self.assertEqual(bar.value(), 100)

    def test_theme_progress_catches_up_from_displayed_value(self):
        with patch("spikeling_gui.splash.QTimer.singleShot"):
            splash = SplashScreen(Mock())
            self.addCleanup(splash.close)
            splash._set_progress(70)
            splash._progress_animation.setCurrentTime(splash._progress_animation.duration())
            splash._set_progress(80)
            bar = splash.ui.Loading_ProgressBar
            self.assertEqual(bar.value(), 70)
            splash._show_theme_progress(10, 100)
            self.assertEqual(bar.value(), 72)
            self.assertEqual(splash._progress_target, 81)
            splash._show_theme_progress(50, 100)
            self.assertEqual(bar.value(), 81)
            splash._show_theme_progress(100, 100)
            self.assertEqual(bar.value(), 93)
            splash._set_progress(94)
            splash._show_theme_progress(100, 100)
            self.assertEqual(splash._progress_target, 94)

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
            bar = splash.ui.Loading_ProgressBar
            before_value = bar.value()
            before = schedule.call_count
            splash._advance()
            self.assertEqual(schedule.call_count, before)
            self.assertEqual(bar.value(), before_value)
            self.assertLessEqual(bar.value(), 30)
            self.assertEqual(splash._progress_animation.state(), QAbstractAnimation.State.Stopped)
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
            self.assertEqual(splash._progress_animation.state(), QAbstractAnimation.State.Stopped)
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
        for value in (25, 30, 40, 45, 50, 70, 80, 94, 98):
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
        main = StagedWindow(Mock(side_effect=[25, 30, 40, 45, 50, 70, 80, 94, 98, None]))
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
            # Deliver the startup callbacks without waiting for animation.
            for _ in range(10):
                self.assertEqual(schedule.call_args.args[0], 0)
                schedule.call_args.args[1]()
            self.assertEqual(splash.ui.Loading_ProgressBar.value(), 100)
            self.assertEqual(splash._progress_animation.state(), QAbstractAnimation.State.Stopped)
            self.assertTrue(main.isVisible())
            self.assertFalse(splash.isVisible())
        report = json.loads(stream.getvalue().split(" ", 1)[1])
        self.assertEqual(report["status"], "ok")
        self.assertLessEqual(report["marks_ms"]["first_splash_paint"],
                             report["marks_ms"]["handover_complete"])
        self.assertEqual([row["name"] for row in report["operations"]], [
            "main_window_factory", "stage_designer_setup", "stage_ui_artwork",
            "stage_window_controls", "stage_slider_setup", "stage_toggle_setup",
            "stage_scientific_modules", "stage_preferences", "stage_theme_repaint",
            "stage_finalise", "stage_generator_complete", "window_handover",
        ])
