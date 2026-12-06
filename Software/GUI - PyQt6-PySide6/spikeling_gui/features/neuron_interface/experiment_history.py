"""Recording history derived from non-atomic board status observations."""

from copy import deepcopy
from datetime import datetime, timezone


def utc_now():
    return datetime.now(timezone.utc).isoformat()


class ExperimentHistory:
    """Preserve observations without claiming exact transition boundaries."""

    def __init__(self, clamp, backend=None, clock=utc_now):
        self._clock = clock
        self.expected_clamp = clamp
        self.expected_backend = (
            backend.lower()
            if isinstance(backend, str) else None
        )

        self.initial_context = None
        self.first_observed_context = None
        self.latest_confirmed_context = None
        self.transitions = []
        self.unverified_intervals = []
        self.capture_incompatibility = None

        self._open_interval = None
        self._last_observation_key = None
        self._finished = False

    @property
    def unverified(self):
        return self._open_interval is not None

    def _boundary(self, count):
        return {
            "samples_received_at_detection": count,
            "host_detection_time_utc": self._clock(),
        }

    def _begin_unverified(self, count):
        if self._open_interval is not None:
            return

        self._open_interval = {
            "start": self._boundary(count),
            "end": None,
        }

        self.unverified_intervals.append(self._open_interval)

    def _end_unverified(self, count, reason, timestamp=None):
        if self._open_interval is None:
            return

        boundary = self._boundary(count)

        if timestamp is not None:
            boundary["host_detection_time_utc"] = timestamp

        self._open_interval["end"] = boundary
        self._open_interval["end_reason"] = reason
        self._open_interval = None

    def _snapshot(self, observation, count):
        return {
            "context": dict(observation["context"]),
            "host_observed_utc": observation["host_observed_utc"],
            "observation_sequence": observation["observation_sequence"],
            "revision": observation["revision"],
            "ownership_request_id": observation["ownership_request_id"],
            "numerical_request_id": observation["numerical_request_id"],
            **self._boundary(count),
        }

    def _incompatible(self, context):
        if context["clamp"] != self.expected_clamp:
            return True

        return (
            self.expected_clamp == "VC"
            and self.expected_backend in ("active", "passive")
            and context["vc_backend"] != self.expected_backend
        )

    def observe(self, observation, count, *, initial=False):
        """Return True when a confirmed observation conflicts with capture."""

        if self._finished:
            return False

        if observation is None:
            self._begin_unverified(count)
            return False

        self._end_unverified(count, "context_observed")

        key = (
            observation["revision"],
            observation["observation_sequence"],
        )

        if key == self._last_observation_key:
            return False

        self._last_observation_key = key

        snapshot = self._snapshot(observation, count)

        if initial:
            self.initial_context = deepcopy(snapshot)

        if self.first_observed_context is None:
            self.first_observed_context = deepcopy(snapshot)

        previous = self.latest_confirmed_context

        if previous is not None:
            before = previous["context"]
            after = snapshot["context"]

            changed = sorted(
                name for name in after
                if before.get(name) != after[name]
            )

            if changed:
                self.transitions.append({
                    "previous_observation": deepcopy(previous),
                    "current_observation": deepcopy(snapshot),
                    "changed_fields": changed,
                    "application_sample_index": None,
                    "application_time_verified": False,
                })

        self.latest_confirmed_context = snapshot

        if self._incompatible(snapshot["context"]):
            if self.capture_incompatibility is None:
                self.capture_incompatibility = {
                    "reason": "incompatible_clamp_context",
                    "expected_clamp": self.expected_clamp,
                    "expected_vc_backend": self.expected_backend,
                    "observation": deepcopy(snapshot),
                    "application_sample_index": None,
                    "earlier_samples_may_be_affected": True,
                }

                return True

        return False

    def finish(self, count, timestamp):
        if self._finished:
            return False

        self._end_unverified(
            count,
            "capture_ended_unverified",
            timestamp,
        )

        self._finished = True
        return True

    def document(self):
        return deepcopy({
            "provenance": "board_reported_non_atomic_status",
            "continuity_verified": False,
            "transition_time_verified": False,
            "observation_positions": "host_detection_sample_count",
            "initial_context": self.initial_context,
            "first_observed_context": self.first_observed_context,
            "latest_confirmed_context": self.latest_confirmed_context,
            "transitions": self.transitions,
            "unverified_intervals": self.unverified_intervals,
            "capture_incompatibility": self.capture_incompatibility,
        })
