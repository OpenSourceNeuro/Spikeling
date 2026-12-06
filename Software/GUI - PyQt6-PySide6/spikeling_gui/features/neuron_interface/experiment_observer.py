"""Observe experimental operating context without adopting GUI controls.

BOW and BNV are separate observations. Confirmation is not proof of
an atomic board snapshot, exact application time or sample continuity.
"""

from datetime import datetime, timezone
from time import monotonic
import math


PAIR_TIMEOUT_S = 0.5
CONTEXT_TIMEOUT_S = 2.5

COEFFICIENTS = ("a", "b", "c", "d", "v_rest")


def operating_context(ownership, numerical):
    """Extract only the operating fields relevant to experiments."""
    if not isinstance(ownership, dict) or not isinstance(numerical, dict):
        return None

    model = numerical.get("model_id")
    period = numerical.get("step_us")
    clamp = ownership.get("clamp")
    backend = ownership.get("vc_backend")

    if type(model) is not int or not -1 <= model < 20:
        return None

    if type(period) is not int or period <= 0:
        return None

    if clamp not in ("CC", "VC"):
        return None

    if backend not in ("active", "passive"):
        return None

    values = {}

    for name in COEFFICIENTS:
        value = numerical.get(name)

        if (
            type(value) not in (int, float)
            or not math.isfinite(value)
        ):
            return None

        values[name] = float(value)

    return {
        "model_id": model,
        "step_us": period,
        "clamp": clamp,
        "vc_backend": backend,
        **values,
    }


class ExperimentObserver:
    """Track fresh and consecutive, independently reported contexts."""

    def __init__(self, clock=monotonic):
        self._clock = clock
        self._pending = None
        self._candidate = None
        self._confirmed = None
        self._sequence = 0

    def reject(self):
        """An incomplete or invalid observation breaks confirmation."""
        self._pending = None
        self._candidate = None
        self._confirmed = None

    def begin_poll(self, ownership_id, group, revision):
        """Only group-1 numerical polls can establish operating context."""
        if self._pending is not None:
            self.reject()

        if group != 1:
            return

        self._pending = {
            "ownership_id": ownership_id,
            "numerical_id": None,
            "revision": revision,
            "started": self._clock(),
            "ownership": None,
        }

    def expect_numerical(self, numerical_id):
        if self._pending is not None:
            self._pending["numerical_id"] = numerical_id

    def accept_ownership(self, request_id, ownership):
        pending = self._pending

        if (
            pending is None
            or pending["ownership_id"] != request_id
            or pending["ownership"] is not None
        ):
            return False

        age = self._clock() - pending["started"]

        if not 0 <= age < PAIR_TIMEOUT_S:
            self.reject()
            return False

        pending["ownership"] = dict(ownership)
        return True

    def accept_numerical(self, request_id, numerical, revision):
        pending = self._pending

        if pending is None or pending["numerical_id"] != request_id:
            return None

        self._pending = None

        now = self._clock()
        age = now - pending["started"]

        if (
            not 0 <= age < PAIR_TIMEOUT_S
            or revision != pending["revision"]
            or pending["ownership"] is None
        ):
            self.reject()
            return None

        context = operating_context(pending["ownership"], numerical)

        if context is None:
            self.reject()
            return None

        previous = self._candidate

        self._candidate = {
            "context": context,
            "revision": revision,
            "time": now,
        }

        if (
            previous is None
            or previous["context"] != context
            or previous["revision"] != revision
            or not 0 <= now - previous["time"] <= CONTEXT_TIMEOUT_S
        ):
            self._confirmed = None
            return None

        self._sequence += 1

        self._confirmed = {
            "context": dict(context),
            "revision": revision,
            "observation_sequence": self._sequence,
            "host_observed_utc": datetime.now(timezone.utc).isoformat(),
            "observed_monotonic": now,
            "ownership_request_id": pending["ownership_id"],
            "numerical_request_id": request_id,
        }

        return self.fresh(revision)

    def fresh(self, revision):
        """Return a recent confirmed observation or None if unverified."""
        confirmed = self._confirmed

        if confirmed is None or confirmed["revision"] != revision:
            return None

        age = self._clock() - confirmed["observed_monotonic"]

        if not 0 <= age <= CONTEXT_TIMEOUT_S:
            return None

        return {
            **confirmed,
            "context": dict(confirmed["context"]),
        }


class PlaybackContextGuard:
    """Compare fresh board observations against playback assumptions."""

    def __init__(self, expected_clamp, expected_backend=None):
        self.expected_clamp = expected_clamp
        self.expected_backend = (
            expected_backend.lower()
            if isinstance(expected_backend, str) else None
        )
        self.baseline = None
        self.unverified = True

    def observe(self, observation):
        """Return incompatible field names, or an empty tuple.

        Missing observations do not establish a baseline and do not
        retroactively verify the beginning of a protocol.
        """
        if observation is None:
            self.unverified = True
            return ()

        context = observation["context"]
        self.unverified = False

        changes = set()

        if context["clamp"] != self.expected_clamp:
            changes.add("clamp")

        if (
            self.expected_clamp == "VC"
            and self.expected_backend in ("active", "passive")
            and context["vc_backend"] != self.expected_backend
        ):
            changes.add("vc_backend")

        if self.baseline is not None:
            fields = (
                "model_id", "step_us", "clamp",
                *COEFFICIENTS,
            )

            if self.expected_clamp == "VC":
                fields += ("vc_backend",)

            changes.update(
                field for field in fields
                if self.baseline[field] != context[field]
            )

        elif not changes:
            self.baseline = dict(context)

        return tuple(sorted(changes))
