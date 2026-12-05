"""Reconnect restoration explicitly replays stimulus ownership."""
from types import SimpleNamespace
from unittest.mock import Mock, call

import pytest

from spikeling_gui.features.neuron_interface import page, scope


RESTORERS = (
    "ChangeSpeed", "SyncPatchClampState",
    "SyncNoiseState", "SyncPhotoreceptorState", "SyncDrugState",
    "SyncSynapse1State", "SyncSynapse2State",
)


def fixture(monkeypatch, frequency, strength, controller_present):
    events = Mock()
    monkeypatch.setattr(scope, "serial_manager", events.serial)
    for name in (*RESTORERS, "SelectNeuronMode"):
        monkeypatch.setattr(page.Spikeling, name, getattr(events, name))
    parent = SimpleNamespace(
        stimulus_frequency_binding=events.frequency,
        stimulus_strength_binding=events.strength,
    )
    events.frequency.active = frequency
    events.strength.active = strength
    if controller_present:
        parent.custom_stimulus_controller = events.controller
    return SimpleNamespace(parent=parent), events


@pytest.mark.parametrize("frequency,strength", [
    (False, False), (False, True), (True, False), (True, True),
])
@pytest.mark.parametrize("controller_present", [False, True])
def test_restore_device_state(monkeypatch, frequency, strength, controller_present):
    graph, events = fixture(monkeypatch, frequency, strength, controller_present)
    scope.SpikelingGraph.restore_device_state(graph)
    expected = [call.serial.write("CON\n")]
    if controller_present:
        expected.append(call.controller.restore_after_connection())
    expected.extend(getattr(call, name)(graph.parent) for name in RESTORERS)
    expected.append(call.frequency.cancel_pending())
    expected.append(call.frequency.apply_current() if frequency
                    else call.serial.write("FR0\n"))
    expected.append(call.strength.cancel_pending())
    expected.append(call.strength.apply_current() if strength
                    else call.serial.write("ST0\n"))
    assert events.mock_calls == expected
    # Neither a built-in nor a custom GUI preset may overwrite board identity.
    events.SelectNeuronMode.assert_not_called()


def test_missing_binding_does_not_prevent_other_restore(monkeypatch):
    graph, events = fixture(monkeypatch, False, False, False)
    del graph.parent.stimulus_frequency_binding
    scope.SpikelingGraph.restore_device_state(graph)
    assert events.serial.write.call_args_list == [call("CON\n"), call("ST0\n")]
    events.strength.cancel_pending.assert_called_once_with()


def test_failed_frequency_restore_does_not_prevent_strength_restore(monkeypatch):
    graph, events = fixture(monkeypatch, True, False, True)
    events.frequency.apply_current.side_effect = RuntimeError("test failure")
    scope.SpikelingGraph.restore_device_state(graph)
    assert events.serial.write.call_args_list == [call("CON\n"), call("ST0\n")]
    events.strength.cancel_pending.assert_called_once_with()
