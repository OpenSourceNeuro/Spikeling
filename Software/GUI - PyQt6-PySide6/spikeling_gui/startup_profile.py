# SPDX-License-Identifier: GPL-3.0-or-later
"""Opt-in, GUI-independent timing of application startup.

Marks are elapsed times from the Python entry point. Operation durations can
nest (e.g. designer_setup is part of stage_build_ui); do not sum them.
"""

import json
import sys
from time import perf_counter


class StartupProfile:
    def __init__(self, started_at=None, *, clock=perf_counter, stream=None,
                 detailed_designer=False):
        self._clock = clock
        self._started_at = clock() if started_at is None else started_at
        self._stream = stream
        self._marks = {}
        self._operations = []
        self._finished = False
        self._detailed_designer = detailed_designer
        self._designer_profiler = None

    def now(self):
        return self._clock()

    def _elapsed_ms(self, instant):
        return round((instant - self._started_at) * 1000, 3)

    def mark(self, name):
        self._marks[name] = self._elapsed_ms(self.now())

    def record(self, name, started_at):
        ended_at = self.now()
        self._operations.append({
            "name": name,
            "duration_ms": round((ended_at - started_at) * 1000, 3),
            "end_ms": self._elapsed_ms(ended_at),
        })

    def call(self, name, operation, *args, **kwargs):
        if self._detailed_designer and name == "designer_setup":
            import cProfile

            profiler = cProfile.Profile()
            self._designer_profiler = profiler
            started_at = self.now()
            try:
                return profiler.runcall(operation, *args, **kwargs)
            finally:
                self.record(name, started_at)
        started_at = self.now()
        try:
            return operation(*args, **kwargs)
        finally:
            self.record(name, started_at)

    def _designer_summary(self):
        """Summarise the opt-in profile without exposing absolute source paths."""
        import pstats

        stats = pstats.Stats(self._designer_profiler).strip_dirs()
        rows = [
            {"function": f"{filename}:{line}({function})",
             "primitive_calls": primitive, "total_calls": total,
             "self_ms": round(own * 1000, 3),
             "cumulative_ms": round(cumulative * 1000, 3)}
            for (filename, line, function), (primitive, total, own, cumulative, _) in
            stats.stats.items()
        ]
        return {
            "total_calls": stats.total_calls,
            "primitive_calls": stats.prim_calls,
            "total_ms": round(stats.total_tt * 1000, 3),
            "by_self_time": sorted(rows, key=lambda row: row["self_ms"], reverse=True)[:30],
            "by_cumulative_time": sorted(rows, key=lambda row: row["cumulative_ms"], reverse=True)[:30],
        }

    def finish(self, status="ok"):
        """Emit one machine-readable line; diagnostics must not stop startup."""
        if self._finished:
            return
        self._finished = True
        payload = {
            "schema": 1,
            "status": status,
            "marks_ms": self._marks,
            "operations": self._operations,
        }
        if self._designer_profiler is not None:
            try:
                payload["designer_profile"] = self._designer_summary()
            except Exception as error:
                # Optional diagnostic generation must not break window handover.
                payload["designer_profile_error"] = type(error).__name__
        stream = self._stream if self._stream is not None else sys.stdout
        if stream is None:
            return
        try:
            print("SPIKELING_STARTUP " + json.dumps(payload, separators=(",", ":")),
                  file=stream, flush=True)
        except (OSError, ValueError):
            # Windowed builds can have no usable console or a closed stream.
            pass
