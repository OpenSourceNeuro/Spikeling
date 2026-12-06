"""Experimental operating context observation and revision isolation."""

from types import SimpleNamespace
from unittest.mock import Mock

import pytest

from spikeling_gui.features.neuron_interface.experiment_observer import (
    ExperimentObserver,
    operating_context,
    CONTEXT_TIMEOUT_S,
)
from spikeling_gui.hardware.serial_manager import SerialPortManager


OWNERSHIP = {
    "clamp": "CC",
    "vc_backend": "active",
}

NUMERICAL = {
    "model_id": 2,
    "step_us": 2000,
    "a": 0.02,
    "b": 0.2,
    "c": -65.0,
    "d": 8.0,
    "v_rest": -65.0,
}


class Clock:
    def __init__(self):
        self.now = 0.0

    def __call__(self):
        return self.now


@pytest.fixture
def fixture():
    clock = Clock()
    return ExperimentObserver(clock), clock


def poll(observer, request, revision=0, ownership=None, numerical=None):
    observer.begin_poll(request, 1, revision)
    observer.expect_numerical(request)

    assert observer.accept_ownership(
        request, OWNERSHIP if ownership is None else ownership
    )

    return observer.accept_numerical(
        request,
        NUMERICAL if numerical is None else numerical,
        revision,
    )


def test_two_consistent_observations_required(fixture):
    observer, clock = fixture

    assert poll(observer, 1) is None
    clock.now += 1

    result = poll(observer, 2)

    assert result is not None
    assert result["context"]["model_id"] == 2
    assert result["context"]["step_us"] == 2000
    assert result["observation_sequence"] == 1


@pytest.mark.parametrize("field,value", [
    ("model_id", 3),
    ("step_us", 500),
    ("a", 0.03),
    ("v_rest", -70.0),
])
def test_changed_numerical_context_requires_reconfirmation(
    fixture, field, value
):
    observer, clock = fixture

    poll(observer, 1)
    clock.now += 1
    assert poll(observer, 2) is not None

    changed = dict(NUMERICAL, **{field: value})

    clock.now += 1
    assert poll(observer, 3, numerical=changed) is None
    assert observer.fresh(0) is None

    clock.now += 1
    result = poll(observer, 4, numerical=changed)

    assert result["context"][field] == value


@pytest.mark.parametrize("field,value", [
    ("clamp", "VC"),
    ("vc_backend", "passive"),
])
def test_changed_clamp_context(fixture, field, value):
    observer, clock = fixture

    poll(observer, 1)
    clock.now += 1
    poll(observer, 2)

    changed = dict(OWNERSHIP, **{field: value})

    clock.now += 1
    assert poll(observer, 3, ownership=changed) is None

    clock.now += 1
    result = poll(observer, 4, ownership=changed)

    assert result["context"][field] == value


def test_group_zero_does_not_break_complete_group_one_sequence(fixture):
    observer, clock = fixture

    assert poll(observer, 1) is None

    clock.now += 0.5
    observer.begin_poll(2, 0, 0)

    clock.now += 0.5
    assert poll(observer, 3) is not None


def test_missing_group_one_pair_breaks_confirmation(fixture):
    observer, clock = fixture

    poll(observer, 1)

    clock.now += 1
    observer.begin_poll(2, 1, 0)
    observer.expect_numerical(2)

    clock.now += 0.5
    observer.begin_poll(3, 0, 0)

    clock.now += 0.5
    assert poll(observer, 4) is None

    clock.now += 1
    assert poll(observer, 5) is not None


def test_unmatched_request_rejected(fixture):
    observer, clock = fixture

    observer.begin_poll(1, 1, 0)
    observer.expect_numerical(2)

    assert not observer.accept_ownership(99, OWNERSHIP)
    assert observer.accept_numerical(99, NUMERICAL, 0) is None
    assert observer.accept_numerical(2, NUMERICAL, 0) is None


def test_duplicate_ownership_ignored(fixture):
    observer, clock = fixture

    observer.begin_poll(1, 1, 0)
    observer.expect_numerical(1)

    assert observer.accept_ownership(1, OWNERSHIP)

    assert not observer.accept_ownership(
        1, dict(OWNERSHIP, clamp="VC")
    )


def test_delayed_response_rejected(fixture):
    observer, clock = fixture

    observer.begin_poll(1, 1, 0)
    observer.expect_numerical(1)
    observer.accept_ownership(1, OWNERSHIP)

    clock.now += 0.6

    assert observer.accept_numerical(1, NUMERICAL, 0) is None
    assert observer.fresh(0) is None


def test_intervening_context_write_rejects_pair(fixture):
    observer, clock = fixture

    observer.begin_poll(1, 1, 3)
    observer.expect_numerical(1)
    observer.accept_ownership(1, OWNERSHIP)

    assert observer.accept_numerical(1, NUMERICAL, 4) is None


def test_new_revision_requires_fresh_confirmation(fixture):
    observer, clock = fixture

    poll(observer, 1, revision=3)
    clock.now += 1
    assert poll(observer, 2, revision=3) is not None

    assert observer.fresh(4) is None

    clock.now += 1
    assert poll(observer, 3, revision=4) is None

    clock.now += 1
    assert poll(observer, 4, revision=4) is not None


def test_confirmation_expires(fixture):
    observer, clock = fixture

    poll(observer, 1)
    clock.now += 1
    assert poll(observer, 2) is not None

    clock.now += CONTEXT_TIMEOUT_S + 0.01

    assert observer.fresh(0) is None


def test_long_gap_breaks_candidate_confirmation(fixture):
    observer, clock = fixture

    poll(observer, 1)

    clock.now += CONTEXT_TIMEOUT_S + 0.01

    assert poll(observer, 2) is None


def test_reset_discards_all_observations(fixture):
    observer, clock = fixture

    poll(observer, 1)
    clock.now += 1
    poll(observer, 2)

    replacement = ExperimentObserver(clock)

    assert replacement.fresh(0) is None


def test_returned_context_is_independent(fixture):
    observer, clock = fixture

    poll(observer, 1)
    clock.now += 1
    result = poll(observer, 2)

    result["context"]["model_id"] = 19

    assert observer.fresh(0)["context"]["model_id"] == 2


def test_ordinary_input_changes_not_in_context():
    changed = dict(
        NUMERICAL,
        cc_patch_current=25.0,
        vc_hold_mV=-80.0,
        stim_strength_analog=40.0,
    )

    assert operating_context(OWNERSHIP, changed) == (
        operating_context(OWNERSHIP, NUMERICAL)
    )


@pytest.mark.parametrize("field,value", [
    ("model_id", 20),
    ("step_us", 0),
    ("a", float("nan")),
    ("b", float("inf")),
    ("v_rest", None),
])
def test_invalid_context(field, value):
    assert operating_context(
        OWNERSHIP, dict(NUMERICAL, **{field: value})
    ) is None


def manager(accepted=None):
    port = Mock()
    port.isOpen.return_value = True

    if accepted is None:
        port.write.side_effect = len
    else:
        port.write.return_value = accepted

    m = SimpleNamespace(
        _serial_port=port,
        command_stream_uncertain=False,
        control_write_revision=10,
        operating_context_revision=20,
        noise_amplitude_known=True,
        error_occurred=Mock(),
        command_stream_fault=Mock(),
    )

    m._mark_command_stream_uncertain = (
        lambda reason:
        SerialPortManager._mark_command_stream_uncertain(m, reason)
    )

    return m


@pytest.mark.parametrize("command", [
    "SC1 50\n",
    "SC1 -10\n",
    "VCMD -70.00\n",
])
def test_waveform_commands_preserve_operating_revision(command):
    m = manager()

    assert SerialPortManager.write(m, command)
    assert m.control_write_revision == 11
    assert m.operating_context_revision == 20


@pytest.mark.parametrize("command", [
    "BOW 1\n",
    "BNV 2 1\n",
    "BDG 3\n",
])
def test_status_queries_preserve_both_revisions(command):
    m = manager()

    assert SerialPortManager.write(m, command)
    assert m.control_write_revision == 10
    assert m.operating_context_revision == 20


@pytest.mark.parametrize("command", [
    "DT 500\n",
    "NEU 3\n",
    "NE 0.02 0.2 -65 8\n",
    "VCM 1\n",
    "VCA 0\n",
    "NOA 25\n",
    "SC1 50\nDT 500\n",
])
def test_other_commands_invalidate_operating_context(command):
    m = manager()

    assert SerialPortManager.write(m, command)
    assert m.control_write_revision == 11
    assert m.operating_context_revision == 21


def test_partial_waveform_write_invalidates_operating_context():
    m = manager(accepted=1)

    assert not SerialPortManager.write(m, "SC1 50\n")
    assert m.command_stream_uncertain
    assert m.operating_context_revision == 21


def test_waveform_playback_does_not_invalidate_observation(fixture):
    observer, clock = fixture
    m = manager()

    observer.begin_poll(1, 1, m.operating_context_revision)
    observer.expect_numerical(1)

    observer.accept_ownership(1, OWNERSHIP)

    for value in (10, 20, 30, 40):
        assert SerialPortManager.write(m, f"SC1 {value}\n")

    assert observer.accept_numerical(
        1, NUMERICAL, m.operating_context_revision
    ) is None

    clock.now += 1

    assert poll(
        observer, 2, revision=m.operating_context_revision
    ) is not None


def test_real_context_command_invalidates_pending_observation(fixture):
    observer, clock = fixture
    m = manager()

    observer.begin_poll(1, 1, m.operating_context_revision)
    observer.expect_numerical(1)
    observer.accept_ownership(1, OWNERSHIP)

    assert SerialPortManager.write(m, "DT 500\n")

    assert observer.accept_numerical(
        1, NUMERICAL, m.operating_context_revision
    ) is None
