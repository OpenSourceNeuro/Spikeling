# SPDX-License-Identifier: GPL-3.0-or-later
"""Pure-Python tests for startup timing and its report format."""

import io
import json
from unittest import TestCase

from spikeling_gui.startup_profile import StartupProfile


class StartupProfileTest(TestCase):
    def test_marks_durations_nested_calls_and_single_report(self):
        time = [10.0]
        stream = io.StringIO()
        profile = StartupProfile(9.0, clock=lambda: time[0], stream=stream)
        profile.mark("first_splash_paint")

        def inner():
            time[0] += 0.125
            return "result"

        def outer():
            time[0] += 0.25
            result = profile.call("detail", inner)
            time[0] += 0.125
            return result

        self.assertEqual(profile.call("stage", outer), "result")
        profile.mark("handover_complete")
        profile.finish()
        profile.finish()
        lines = stream.getvalue().splitlines()
        self.assertEqual(len(lines), 1)
        self.assertTrue(lines[0].startswith("SPIKELING_STARTUP "))
        report = json.loads(lines[0].split(" ", 1)[1])
        self.assertEqual(report["schema"], 1)
        self.assertEqual(report["status"], "ok")
        self.assertEqual(report["marks_ms"], {"first_splash_paint": 1000, "handover_complete": 1500})
        self.assertEqual(report["operations"], [
            {"name": "detail", "duration_ms": 125, "end_ms": 1375},
            {"name": "stage", "duration_ms": 500, "end_ms": 1500},
        ])

    def test_failing_operation_is_timed_and_exception_propagates(self):
        stream = io.StringIO()
        profile = StartupProfile(clock=lambda: 1.0, stream=stream)

        def fail():
            raise RuntimeError("initialisation failed")

        with self.assertRaisesRegex(RuntimeError, "initialisation failed"):
            profile.call("factory", fail)
        profile.finish("failed")
        report = json.loads(stream.getvalue().split(" ", 1)[1])
        self.assertEqual(report["status"], "failed")
        self.assertEqual(report["operations"][0]["name"], "factory")

    def test_closed_output_stream_does_not_break_startup(self):
        stream = io.StringIO()
        stream.close()
        profile = StartupProfile(stream=stream)
        profile.finish()

    def test_designer_profile_is_opt_in(self):
        stream = io.StringIO()
        profile = StartupProfile(stream=stream)
        self.assertEqual(profile.call("designer_setup", sum, [1, 2]), 3)
        profile.finish()
        report = json.loads(stream.getvalue().split(" ", 1)[1])
        self.assertNotIn("designer_profile", report)

    def test_detailed_profile_only_measures_designer_setup(self):
        stream = io.StringIO()
        profile = StartupProfile(stream=stream, detailed_designer=True)

        def designer_work():
            return sum(range(10))

        def unrelated_work():
            return 7

        self.assertEqual(profile.call("designer_setup", designer_work), 45)
        self.assertEqual(profile.call("other_stage", unrelated_work), 7)
        profile.finish()
        report = json.loads(stream.getvalue().split(" ", 1)[1])
        details = report["designer_profile"]
        functions = [row["function"] for row in details["by_cumulative_time"]]
        self.assertTrue(any("(designer_work)" in name for name in functions))
        self.assertFalse(any("(unrelated_work)" in name for name in functions))
        self.assertGreater(details["total_calls"], 0)
        self.assertEqual([row["name"] for row in report["operations"]],
                         ["designer_setup", "other_stage"])

    def test_detailed_profile_preserves_startup_exception(self):
        stream = io.StringIO()
        profile = StartupProfile(stream=stream, detailed_designer=True)

        def fail():
            raise RuntimeError("designer failed")

        with self.assertRaisesRegex(RuntimeError, "designer failed"):
            profile.call("designer_setup", fail)
        profile.finish("failed")
        report = json.loads(stream.getvalue().split(" ", 1)[1])
        self.assertEqual(report["status"], "failed")
        self.assertIn("designer_profile", report)

    def test_detailed_profile_summary_failure_is_nonfatal(self):
        from unittest.mock import patch

        stream = io.StringIO()
        profile = StartupProfile(stream=stream, detailed_designer=True)
        profile.call("designer_setup", sum, [1, 2])
        with patch.object(profile, "_designer_summary", side_effect=ValueError):
            profile.finish()
        report = json.loads(stream.getvalue().split(" ", 1)[1])
        self.assertEqual(report["status"], "ok")
        self.assertEqual(report["designer_profile_error"], "ValueError")
