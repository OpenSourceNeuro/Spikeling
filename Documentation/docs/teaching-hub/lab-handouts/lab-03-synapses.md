# Synapses — pilot worksheet

!!! warning "Pilot, not yet instructor-ready"
    This worksheet implements [SYN-01 — From presynaptic event to postsynaptic current](../modules/synapses.md#syn-01) and [SYN-02 — Excitation, inhibition and signed gain](../modules/synapses.md#syn-02). The suggested settings and duration have not been accepted on the intended hardware and emulator. Pilot the full [synapses and inputs practical](../../experiments/synapses-and-inputs.md) before classroom use; this is not a validated answer key.

## Question and prediction

How does the sign of a synaptic gain affect the receiving model neuron's current, membrane potential and firing? Predict the response to zero, positive and negative gain. Explain what you would expect to see when presynaptic Vm remains visible at zero gain.

## Equipment and configuration

Allow 45–60 minutes for two to four learners. Use two compatible Spikeling units, USB data cables and a compatible TRS cable, or one computer running the emulator. Follow the [port conventions](../../user-guide/controls-and-io.md); make physical connections with the boards unpowered. Use CC and Tonic Spiking for both cells, isolated Synapse 1 with retention 0.995, STP Off, probabilistic release Off, all virtual drugs cleared and unrelated inputs minimised. Start the sender at +5 a.u. Patch drive, then pilot for a stable, preferably sparse train; keep the accepted sender setting fixed. Use fixed speed and a silent receiver bias for the initial experiment.

| Record before starting | Student entry |
| --- | --- |
| Backend, hardware/firmware and GUI versions | |
| Presets, sender Patch, receiver Patch and speed | |
| Synapse gain ownership, decay, STP, release and drug settings | |
| Event evidence (recorded flag or analogue voltage proxy) | |
| Planned recording duration, detector and measurement windows | |

## Activity

1. Connect A Axon Output to B Synapse 1, or enable Auxiliary Neuron 1's virtual connection. With receiver gain zero, establish a reproducible sender spike train and check the receiver's current and incoming Vm.
2. Record separate conditions at gain 0, +4, +8, -4 and -8. Allow old tails and model state to settle between conditions. Keep the sender and receiver biases unchanged; acquire at least three eligible windows or recordings per gain with at least 500 ms of model time each. Extend for sparse events. Use distinct filenames and preserve CSV/metadata pairs.
3. Reopen recordings. Verify time, settings and event evidence. Measure signed synaptic-current changes in isolated eligible events where possible and compare non-spiking Vm responses. If events overlap, report descriptive traces rather than claim single-event amplitudes.
4. Optional suppression task: establish a new receiver baseline with stable firing and gain zero. Hold this bias fixed, compare negative gain, then restore zero gain and record recovery. Count spikes over equal model-time windows using a fixed reviewed threshold. Keep these recordings separate from the silent-bias task.
5. Stop recording, restore neutral inputs and disconnect safely.

## Results

| Condition | Eligible count | Sender rate (Hz; flag/proxy) | Signed current change (a.u.) | Signed subthreshold Vm change (mV) | Receiver rate (Hz) |
| --- | ---: | ---: | ---: | ---: | ---: |
| Zero gain | | | | | |
| +4 | | | | | |
| +8 | | | | | |
| -4 | | | | | |
| -8 | | | | | |

Report individual observations, then summarise comparable conditions. Missing or invalid measurements are not zero. If the suppression task is run, include its separate zero-gain, negative-gain and recovery rows. Include the observed/model time basis, event definition, exclusion reasons and source recording filenames with the table.

## Interpretation and assessment

- Did presynaptic activity alone establish a functional receiving current? What does the zero-gain control show?
- Did reversing gain reverse the current sign? Was postsynaptic firing necessary for a successful transmission?
- For one isolated accepted event with zero preceding current and no plasticity, the calculated first updated sample is $0.995\times0.25G$. Compare this prediction to your data only if the event tick and current are observable; explain deviations.
- Why is a negative gain not proof of GABAergic transmission? Why is postsynaptic silence not proof of a release failure?
- Submit the annotated traces, results table, one evidence-based conclusion, one limitation and all relevant acquisition settings. Distinguish model current units from physical amperes and analogue voltage proxies from received digital events.

For instructors: review EI-01–EI-07 in the practical before using this worksheet. The expected sign contrast and the discrete-model prediction are theoretical; missing event evidence makes precise amplitude checks not assessable rather than a failed learner outcome. Record the actual pilot results and deviations before publishing validated settings. Further temporal summation, plasticity and receptor-specific activities are separate developments.

## Supporting material

- [Synapses and inputs practical](../../experiments/synapses-and-inputs.md)
- [Two-unit network practical](../../experiments/network-two-units.md)
- [Controls and I/O](../../user-guide/controls-and-io.md)
- [Recording and export](../../user-guide/recording-and-export.md)
- [Spike detection](../../data-analysis/spike-detection.md)
- [Assessment and learner evidence](../assessment-rubrics.md)
