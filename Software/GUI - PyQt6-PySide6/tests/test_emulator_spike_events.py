"""Conventional CC spike events and virtual synapse integrity."""

from types import SimpleNamespace

import pytest

from spikeling_gui.features.emulator.models import (
    IntrinsicPharmacology,
    Synapse,
    izhikevich,
)
from spikeling_gui.features.emulator import scope


DT = 0.1
TONIC = (0.02, 0.20, -65.0, 6.0)
NO_DRUGS = (0.0,) * 8


@pytest.mark.parametrize(
    "v,u,current,expected_voltage,expected_event",
    [
        (-70.0, -14.0, 0.0, -70.0, False),
        (-29.0, -14.0, 0.0, -24.736, False),
        (10.0, 0.0, 6.0, -65.0, True),
        (29.0, -14.0, 0.0, -65.0, True),
        (-100.0, 0.0, -500.0, -110.0, False),
    ],
)
def test_spike_event_boundaries(
    v, u, current, expected_voltage, expected_event
):
    voltage, recovery, event = izhikevich(
        v, u, current, TONIC, DT
    )

    assert voltage == pytest.approx(expected_voltage)
    assert event is expected_event


def test_tonic_spiking_matches_compiled_firmware_event_ticks():
    # Independently observed from the actual C++ CC header:
    # v0=-70, u0=-14, I=10, dt=0.1 ms.
    expected = [37, 114, 477, 861, 1245, 1629]

    v, u = -70.0, -14.0
    events = []

    for tick in range(1, 2001):
        v, u, spike = izhikevich(v, u, 10.0, TONIC, DT)

        if spike:
            assert v == TONIC[2]
            events.append(tick)

    assert events == expected


def test_zero_drug_pharmacology_matches_conventional_cc():
    conventional = (-70.0, -14.0)
    pharmacological = conventional

    intrinsic = IntrinsicPharmacology(-70.0)

    for _ in range(2000):
        cv, cu, ce = izhikevich(
            *conventional, 10.0, TONIC, DT
        )

        pv, pu, pe = intrinsic.step(
            *pharmacological, 10.0, TONIC, DT, NO_DRUGS
        )

        assert pv == pytest.approx(cv, abs=1e-10)
        assert pu == pytest.approx(cu, abs=1e-10)
        assert pe is ce

        conventional = cv, cu
        pharmacological = pv, pu


def test_consecutive_synaptic_events_are_not_merged():
    synapse = Synapse(0, 123)

    def advance(event, time):
        current, _, _ = synapse.step(
            event, 2.0, 1.0, time, DT,
            -70.0, NO_DRUGS,
            False, False, None, 1,
        )
        return current

    assert advance(True, 0.0) == pytest.approx(2.0)
    assert advance(True, 0.1) == pytest.approx(4.0)
    assert advance(False, 0.2) == pytest.approx(4.0)
    assert advance(True, 0.3) == pytest.approx(6.0)


def make_experiment(voltage, recovery, parameters, current):
    controls = SimpleNamespace(
        next_sample=lambda: (0.0, False, scope.NO_STEP),
    )

    graph = SimpleNamespace(
        emulator_controls=controls,
        Emulator_v=voltage,
        Emulator_u=recovery,
        Emulator_sim_time_ms=0.0,
        Emulator_model_tick=0,
        Emulator_Photodiode_Value=0.0,
        _emulator_synapses=[
            Synapse(0, 123),
            Synapse(1, 123),
        ],
        _emulator_syn_connected=[False, False],
        _emulator_aux_state=[
            (voltage, recovery, 1.0),
            (-70.0, -14.0, 1.0),
        ],
    )

    state = SimpleNamespace(
        stim_as_light=False,
        stim_as_current=False,
        syn_enabled=(True, False),
        syn_as_light=(False, False),
        syn_as_current=(False, False),
        syn_patch_clamp=(current, 0.0),
        aux_parameters=(parameters, TONIC),
        syn_gain=(2.0, 0.0),
        syn_decay=(1.0, 1.0),
        block=NO_DRUGS,
        pharmacology=False,
        nmda=False,
        probabilities=(None, None),
        sites=(1, 1),
        voltage_clamp=False,
        patch_clamp=current,
        izh=parameters,
    )

    return graph, state


def test_scope_preserves_consecutive_discrete_events():
    # c=29 is within the firmware's accepted custom range.
    # This intentionally stresses successive reset events.
    parameters = (0.02, 0.20, 29.0, 0.0)

    graph, state = make_experiment(
        29.0, 0.0, parameters, 10.0
    )

    recording = [[] for _ in range(6)]
    imaging = []

    first = scope.GetData(
        graph, state, (0.0, 0.0, 0.0),
        recording, imaging,
    )

    second = scope.GetData(
        graph, state, (0.0, 0.0, 0.0),
        recording, imaging,
    )

    # Somatic and presynaptic rendered peaks.
    assert first[0] == 30.0
    assert second[0] == 30.0
    assert first[3] == 30.0
    assert second[3] == 30.0

    # Both events reach the synapse.
    assert first[4] == pytest.approx(2.0)
    assert second[4] == pytest.approx(4.0)

    # Both events reach recording and imaging independently.
    assert recording[1] == [1, 1]
    assert recording[2] == [0, 0]
    assert imaging == [[1, 1, 0], [1, 1, 0]]

    assert graph.Emulator_v == 29.0
    assert graph.Emulator_model_tick == 2


def test_scope_does_not_render_premature_spikes():
    graph, state = make_experiment(
        -29.0, -14.0, TONIC, 0.0
    )

    recording = [[] for _ in range(6)]
    imaging = []

    result = scope.GetData(
        graph, state, (0.0, 0.0, 0.0),
        recording, imaging,
    )

    assert result[0] == pytest.approx(-24.736)
    assert result[3] == pytest.approx(-24.736)

    assert result[4] == 0.0
    assert recording[1] == [0]
    assert recording[2] == [0]
    assert imaging == [[0, 0, 0]]
