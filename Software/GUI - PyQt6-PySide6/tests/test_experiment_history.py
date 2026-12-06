"""Operating-state recording provenance and deferred capture termination."""

from types import SimpleNamespace
from unittest.mock import Mock

import pytest

from spikeling_gui.recording_metadata import RecordingMetadata
from spikeling_gui.features.neuron_interface import scope
from spikeling_gui.features.neuron_interface.experiment_history import (
    ExperimentHistory,
)


CONTEXT = {
    "model_id": 2,
    "step_us": 2000,
    "clamp": "CC",
    "vc_backend": "active",
    "a": 0.02,
    "b": 0.2,
    "c": -65.0,
    "d": 8.0,
    "v_rest": -65.0,
}

TIMESTAMP = "2026-12-05T18:00:00+00:00"


def observation(sequence=1, **changes):
    return {
        "context": dict(CONTEXT, **changes),
        "host_observed_utc": TIMESTAMP,
        "revision": 0,
        "observation_sequence": sequence,
        "ownership_request_id": sequence,
        "numerical_request_id": sequence,
    }


def history(clamp="CC", backend=None):
    return ExperimentHistory(
        clamp, backend, clock=lambda: TIMESTAMP
    )


def test_confirmed_initial_context():
    h = history()

    assert not h.observe(observation(), 0, initial=True)

    document = h.document()

    assert document["initial_context"]["context"] == CONTEXT
    assert not document["continuity_verified"]
    assert not document["transition_time_verified"]


def test_late_observation_not_backdated():
    h = history()

    h.observe(None, 0, initial=True)
    h.observe(observation(), 250)

    document = h.document()

    assert document["initial_context"] is None
    assert document["first_observed_context"][
        "samples_received_at_detection"
    ] == 250


@pytest.mark.parametrize("changes,fields", [
    ({"model_id": 3}, ["model_id"]),
    ({"step_us": 500}, ["step_us"]),
    ({"a": 0.03}, ["a"]),
    ({"v_rest": -70.0}, ["v_rest"]),
    ({"model_id": -1, "d": 4.0}, ["d", "model_id"]),
    ({"vc_backend": "passive"}, ["vc_backend"]),
])
def test_compatible_transition(changes, fields):
    h = history()

    h.observe(observation(), 0, initial=True)

    assert not h.observe(observation(2, **changes), 500)

    event = h.document()["transitions"][0]

    assert event["changed_fields"] == fields
    assert event["application_sample_index"] is None
    assert not event["application_time_verified"]

    assert event["current_observation"][
        "samples_received_at_detection"
    ] == 500


def test_duplicate_observation_does_not_create_transition():
    h = history()

    h.observe(observation(), 0, initial=True)
    h.observe(observation(), 100)
    h.observe(observation(2), 200)

    assert not h.transitions


def test_unverified_intervals_are_not_repeated():
    h = history()

    h.observe(None, 0, initial=True)
    h.observe(None, 100)
    h.observe(None, 200)

    assert h.unverified
    assert len(h.unverified_intervals) == 1

    h.observe(observation(), 300)

    assert not h.unverified

    interval = h.unverified_intervals[0]

    assert interval["start"]["samples_received_at_detection"] == 0
    assert interval["end"]["samples_received_at_detection"] == 300
    assert interval["end_reason"] == "context_observed"


def test_repeated_loss_and_recovery():
    h = history()

    h.observe(observation(), 0, initial=True)

    h.observe(None, 100)
    h.observe(observation(2), 200)

    h.observe(None, 300)
    h.observe(observation(3), 400)

    assert len(h.unverified_intervals) == 2


def test_clamp_transition_is_incompatible():
    h = history()

    h.observe(observation(), 0, initial=True)

    assert h.observe(observation(2, clamp="VC"), 500)

    event = h.capture_incompatibility

    assert event["reason"] == "incompatible_clamp_context"
    assert event["expected_clamp"] == "CC"
    assert event["earlier_samples_may_be_affected"]


def test_initial_context_incompatible():
    h = history()

    assert h.observe(
        observation(clamp="VC"), 0, initial=True
    )


def test_vc_backend_change_is_incompatible():
    h = history("VC", "Active")

    h.observe(
        observation(clamp="VC"), 0, initial=True
    )

    assert h.observe(
        observation(2, clamp="VC", vc_backend="passive"),
        100,
    )


def test_passive_vc_initial_context_is_compatible():
    h = history("VC", "Passive")

    assert not h.observe(
        observation(clamp="VC", vc_backend="passive"),
        0,
        initial=True,
    )


def test_cc_backend_change_does_not_stop_capture():
    h = history("CC")

    h.observe(observation(), 0, initial=True)

    assert not h.observe(
        observation(2, vc_backend="passive"),
        100,
    )


def test_finish_preserves_unverified_capture_end():
    h = history()

    h.observe(None, 0, initial=True)
    h.finish(120, TIMESTAMP)

    interval = h.unverified_intervals[0]

    assert interval["end_reason"] == "capture_ended_unverified"
    assert interval["end"]["samples_received_at_detection"] == 120

    assert not h.finish(121, TIMESTAMP)


def test_finished_history_cannot_be_modified():
    h = history()

    h.observe(observation(), 0, initial=True)
    h.finish(100, TIMESTAMP)

    original = h.document()

    h.observe(observation(2, model_id=3), 101)

    assert h.document() == original


def test_exported_history_is_independent():
    h = history()

    h.observe(observation(), 0, initial=True)

    document = h.document()
    document["initial_context"]["context"]["model_id"] = 19

    assert h.initial_context["context"]["model_id"] == 2


def metadata():
    m = RecordingMetadata(
        "board", "CC", 0.1,
        "nominal_sample_index",
        "board application unverified",
    )

    m.operating_state_history = history()

    return m


def test_history_persisted_by_recording_metadata():
    m = metadata()

    m.operating_state_history.observe(
        observation(), 0, initial=True
    )

    m.operating_state_history.observe(None, 50)
    m.finish("Stopped", 100)

    result = m.document("checksum", 100, {})

    assert result["termination"]["reason"] == "user_stopped"

    recorded = result["operating_state_observations"]

    assert recorded["initial_context"]["context"] == CONTEXT
    assert recorded["unverified_intervals"][0][
        "end_reason"
    ] == "capture_ended_unverified"


def graph(report):
    m = metadata()
    observer = Mock()
    observer.fresh.return_value = report

    return SimpleNamespace(
        record_flag=True,
        _recording_metadata=m,
        _experiment_observer=observer,
        _experiment_stop_pending=None,
        spikeling_data=[[], [0.0] * 100],
        stop_recording=Mock(),
    )


def test_incompatible_context_defers_save(monkeypatch):
    manager = SimpleNamespace(operating_context_revision=0)
    monkeypatch.setattr(scope, "serial_manager", manager)

    scheduled = Mock()
    monkeypatch.setattr(
        scope, "QTimer",
        SimpleNamespace(singleShot=scheduled),
    )

    g = graph(observation(clamp="VC"))

    scope.SpikelingGraph._observe_recording_context(g)

    assert g._experiment_stop_pending is g._recording_metadata

    termination = g._recording_metadata.termination

    assert termination["reason"] == "operating_state_changed"
    assert termination["samples_recorded"] == 100

    scheduled.assert_called_once()
    g.stop_recording.assert_not_called()


def test_pending_stop_blocks_further_samples():
    g = SimpleNamespace(
        _experiment_stop_pending=object(),
    )

    scope.SpikelingGraph.on_data_received(
        g, [0.0] * 8
    )


def test_deferred_stop_requires_matching_recording():
    g = graph(None)
    old = metadata()

    g._experiment_stop_pending = g._recording_metadata

    scope.SpikelingGraph._finish_experiment_stop(g, old)

    g.stop_recording.assert_not_called()

    scope.SpikelingGraph._finish_experiment_stop(
        g, g._recording_metadata
    )

    g.stop_recording.assert_called_once_with(
        reason="Clamp mode/model changed"
    )


def test_missing_observation_records_uncertainty(monkeypatch):
    manager = SimpleNamespace(operating_context_revision=0)
    monkeypatch.setattr(scope, "serial_manager", manager)

    g = graph(None)

    scope.SpikelingGraph._observe_recording_context(g)

    assert g._recording_metadata.operating_state_history.unverified
    assert g._experiment_stop_pending is None
    assert g.record_flag
