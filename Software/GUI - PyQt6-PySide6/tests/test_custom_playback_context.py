"""Independent operating-state monitoring during custom playback."""

from types import SimpleNamespace
from unittest.mock import Mock

import pytest

from spikeling_gui.hardware.serial_manager import SerialPortManager
from spikeling_gui.features.neuron_interface import page, scope
from spikeling_gui.features.neuron_interface.experiment_observer import (
    PlaybackContextGuard,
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


def observation(**changes):
    return {"context": dict(CONTEXT, **changes)}


def test_missing_initial_context_remains_unverified():
    guard = PlaybackContextGuard("CC")

    assert guard.observe(None) == ()
    assert guard.unverified
    assert guard.baseline is None


def test_late_context_establishes_observed_baseline():
    guard = PlaybackContextGuard("CC")

    guard.observe(None)

    assert guard.observe(observation()) == ()
    assert not guard.unverified
    assert guard.baseline == CONTEXT


def test_stable_context_continues():
    guard = PlaybackContextGuard("CC")

    assert guard.observe(observation()) == ()
    assert guard.observe(observation()) == ()


@pytest.mark.parametrize("field,value", [
    ("model_id", 3),
    ("model_id", -1),
    ("step_us", 500),
    ("a", 0.03),
    ("b", 0.25),
    ("c", -60.0),
    ("d", 4.0),
    ("v_rest", -70.0),
    ("clamp", "VC"),
])
def test_incompatible_context_change(field, value):
    guard = PlaybackContextGuard("CC")
    guard.observe(observation())

    assert guard.observe(
        observation(**{field: value})
    ) == (field,)


def test_cc_backend_change_is_compatible():
    guard = PlaybackContextGuard("CC")

    guard.observe(observation())

    assert guard.observe(
        observation(vc_backend="passive")
    ) == ()


def test_vc_backend_change_is_incompatible():
    guard = PlaybackContextGuard("VC", "Active")

    assert guard.observe(
        observation(clamp="VC")
    ) == ()

    assert guard.observe(
        observation(clamp="VC", vc_backend="passive")
    ) == ("vc_backend",)


def test_initial_wrong_clamp_is_rejected():
    guard = PlaybackContextGuard("VC", "Active")

    assert guard.observe(observation()) == ("clamp",)
    assert guard.baseline is None


def test_initial_wrong_backend_is_rejected():
    guard = PlaybackContextGuard("VC", "Passive")

    assert guard.observe(
        observation(clamp="VC")
    ) == ("vc_backend",)

    assert guard.baseline is None


def test_context_loss_does_not_replace_baseline():
    guard = PlaybackContextGuard("CC")

    guard.observe(observation())

    assert guard.observe(None) == ()
    assert guard.unverified
    assert guard.baseline == CONTEXT

    assert guard.observe(
        observation(model_id=3)
    ) == ("model_id",)


def test_identical_context_recovers_from_uncertainty():
    guard = PlaybackContextGuard("CC")

    guard.observe(observation())
    guard.observe(None)

    assert guard.observe(observation()) == ()
    assert not guard.unverified


def test_ordinary_input_changes_are_not_monitored():
    guard = PlaybackContextGuard("CC")
    guard.observe(observation())

    assert guard.observe(
        observation(cc_patch_current=30)
    ) == ()


def controller(report):
    guard = PlaybackContextGuard("CC")
    guard.observe(observation())

    return SimpleNamespace(
        running=True,
        board_output_unverified=False,
        _playback_context_guard=guard,
        _operating_observation=Mock(return_value=report),
        abort_for_operating_context=Mock(),
        _show_status=Mock(),
        stop=Mock(),
        _set_status=Mock(),
    )


def test_controller_aborts_on_context_change():
    c = controller(observation(model_id=3))

    page.CustomStimulusController.observe_operating_context(c)

    c.abort_for_operating_context.assert_called_once_with()


def test_controller_warns_when_context_expires():
    c = controller(None)

    page.CustomStimulusController.observe_operating_context(c)

    assert c._playback_context_guard.unverified
    c._show_status.assert_called_once()
    c.abort_for_operating_context.assert_not_called()


def test_idle_controller_does_not_observe():
    c = controller(observation(model_id=3))
    c.running = False

    page.CustomStimulusController.observe_operating_context(c)

    c._operating_observation.assert_not_called()
    c.abort_for_operating_context.assert_not_called()


def test_abort_does_not_restore_stale_commands():
    c = controller(observation(model_id=3))

    page.CustomStimulusController.abort_for_operating_context(c)

    assert c.board_output_unverified
    c.stop.assert_called_once_with(
        send=False,
        reason="operating_state_changed",
    )
    c._set_status.assert_called_once_with(
        "Stopped: board operating context changed"
    )


def test_abort_when_already_idle_is_noop():
    c = controller(None)
    c.running = False

    page.CustomStimulusController.abort_for_operating_context(c)

    c.stop.assert_not_called()


def test_real_stop_does_not_transmit_during_abort(monkeypatch):
    serial = Mock()
    serial.is_open = True
    monkeypatch.setattr(page, "serial_port", serial)

    c = controller(observation(model_id=3))
    c.command_timer = Mock()
    c._set_apply_checked = Mock()
    c._unlock_normal_controls = Mock()
    c._refresh_controls = Mock()
    c.filename = "protocol"
    c.last_sent_value = -70.0

    c.stop = lambda **kw: (
        page.CustomStimulusController.stop(c, **kw)
    )

    page.CustomStimulusController.abort_for_operating_context(c)

    assert not c.running
    assert c.board_output_unverified
    assert c._playback_context_guard is None
    assert c.last_sent_value is None

    c.command_timer.stop.assert_called_once()
    c._unlock_normal_controls.assert_called_once()
    serial.write.assert_not_called()


def test_playback_monitored_without_recording():
    custom = Mock()
    custom.running = True

    graph = SimpleNamespace(
        record_flag=False,
        parent=SimpleNamespace(
            custom_stimulus_controller=custom
        ),
    )

    scope.SpikelingGraph._observe_custom_playback_context(graph)

    custom.observe_operating_context.assert_called_once()


def test_idle_playback_not_monitored():
    custom = Mock()
    custom.running = False

    graph = SimpleNamespace(
        parent=SimpleNamespace(
            custom_stimulus_controller=custom
        ),
    )

    scope.SpikelingGraph._observe_custom_playback_context(graph)

    custom.observe_operating_context.assert_not_called()


def test_recording_preserves_aborted_output_uncertainty():
    custom = SimpleNamespace(
        running=False,
        filename="protocol",
        board_output_unverified=True,
    )

    combo = Mock()
    combo.currentData.return_value = 2

    graph = SimpleNamespace(
        _recording_mode_at_start=(False, ""),
        parent=SimpleNamespace(
            custom_stimulus_controller=custom
        ),
        ui=SimpleNamespace(
            Spikeling_NeuronModeComboBox=combo
        ),
    )

    settings = scope.SpikelingGraph._recording_settings(graph)

    assert settings["stimulus"] == {
        "kind": "unverified_after_custom_abort",
        "last_custom_stimulus": "protocol",
        "board_output_verified": False,
    }


@pytest.mark.parametrize("command,expected", [
    ("TR\n", 20),
    ("TR 1\n", 21),
    ("TR\nDT 500\n", 21),
])
def test_trigger_revision_classification(command, expected):
    port = Mock()
    port.isOpen.return_value = True
    port.write.side_effect = len

    manager = SimpleNamespace(
        _serial_port=port,
        command_stream_uncertain=False,
        control_write_revision=10,
        operating_context_revision=20,
        noise_amplitude_known=True,
        error_occurred=Mock(),
        command_stream_fault=Mock(),
    )

    assert SerialPortManager.write(manager, command)
    assert manager.control_write_revision == 11
    assert manager.operating_context_revision == expected
