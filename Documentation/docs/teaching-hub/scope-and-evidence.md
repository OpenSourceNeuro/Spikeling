# Scope, evidence and teaching limits

This page records the evidential basis for the curriculum and the limits that must accompany biological interpretation. It should be read before adapting or releasing a module.

## Executive summary

| **Core recommendation.** Develop Spikeling as a curriculum library with a common module contract, not as a single syllabus. The proposed library contains 80 modules across 14 families, each designed for 30, 45 or 60 minutes and tagged by implementation mode, prerequisite, output, evidence level and interpretive boundary. |
|------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|

- The platform has strongest direct coverage for controlled stimulation, phenomenological membrane-voltage behaviour, threshold and firing-pattern exploration, signed synaptic integration, photodiode-driven sensory analogies, physical multi-board motifs, recording/export, and comparison of electrical model references with synthetic fluorescence or extracellular signals. Reference events may be native model flags or inferred crossings, depending on the source.

- Its strongest advanced pedagogical value is methodological: students can move from manipulation to protocol design, data acquisition, analysis, model comparison, uncertainty and reproducibility while retaining visibility into the instrument and software pipeline.

- Biophysical claims must remain bounded. CC uses arbitrary model-current units; passive and active VC solve a separate numerical equivalent circuit and report model clamp current in nA. V3 and the desktop emulator also implement event-driven short-term plasticity (STP), probabilistic release and reduced pharmacology models. These enable controlled model comparisons, not identification of biological channels, receptors, transmitters or molecular mechanisms. Imaging and extracellular modes are reduced forward simulations.

- Complete [EPH-04 — Sampling and timebase validation](modules/electrophysiology.md#eph-04) before interpreting latency, frequency, interspike intervals, spectra, phase or kinetic constants. In the reviewed V3 implementation, the numerical step is fixed at 0.1 ms; the independently configurable wall-clock update interval starts at 2,000 µs. A nominal model rate of 10 kHz is not USB throughput or wall-clock update frequency. Review the saved timebase, acquisition integrity and event semantics before analysis.

- The [development shortlist](development-status.md#initial-development-shortlist) identifies 20 initial modules. The 80-module curriculum has since been developed at the documentation level; practical settings, classroom delivery, assessment and release of individual resources still require applicable pilot evidence.

### How to read and use this architecture

| **Element**       | **Meaning**                                                                                                                    |
|-------------------|--------------------------------------------------------------------------------------------------------------------------------|
| Module family     | A stable conceptual namespace such as NPH, SYN, DAT or MET.                                                                    |
| Relationship code | One of nine implementation relationships defined by the user; a module may carry a primary and secondary code.                 |
| Stages            | The Explore-to-Reproduce progression addressed by the module.                                                                  |
| Output            | A reusable artefact: dataset, plot, protocol, parameter table, conclusion, critique or explanation.                            |
| Priority          | Core, high-priority extension, advanced specialised, outreach, dataset-only, future possibility or not recommended.            |
| Validation flag   | A practical behaviour or quantitative scale that must be checked on the target release before final protocol values are fixed. |

## Research method and evidential hierarchy

| **Source hierarchy.** Textbooks and primary/methods papers establish neuroscience content; official project documentation establishes software workflows; the current Spikeling repository establishes platform behaviour. Where these conflict, repository behaviour governs what can be taught directly, while neuroscience sources govern interpretation and limitations. |
|------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------|

| **Source class**            | **Use in this architecture**                                                      | **Examples**                                                                                                   |
|-----------------------------|-----------------------------------------------------------------------------------|----------------------------------------------------------------------------------------------------------------|
| Current implementation      | Ground truth for controls, variables, packet fields, modes and known limitations. | Spikeling firmware, GUI code and repository documentation \[G1–G9\].                                           |
| Major textbooks             | Conceptual spine, terminology, progression and biological context.                | Izhikevich \[T1\], Kandel \[T2\], Bear \[T3\], Purves \[T4\], Dayan & Abbott \[T5\], Neuronal Dynamics \[T6\]. |
| Primary research            | Original model or measurement claims and known-ground-truth comparisons.          | Izhikevich model \[P1\], calcium inference \[P2\], extracellular waveform \[P3\], tetrode accuracy \[P4\].     |
| Reviews/methods             | Experimental caveats, technique interpretation and methodological consensus.      | Axon Guide \[M1\], STP review \[R1\], estimation/statistics \[R4–R5\].                                         |
| Official software/data docs | Modern analysis practice and reusable teaching workflows.                         | Neuromatch \[O1\], SpikeInterface \[O2\], Suite2p \[O3\], Open Ephys \[O4\], NWB \[O5\].                       |
| Open-science guidance       | Protocol transparency, data management and reproducibility.                       | NC3Rs EDA \[O6\], The Turing Way \[O7\], FAIR principles \[P5\].                                               |

**Edition policy.** Page references are supplied when an edition and pagination are verifiable. Izhikevich references use the 2007 MIT Press edition; Bear references use the enhanced fourth edition (2020); Kandel references use the sixth edition. For sources whose pagination varies across print/e-book formats, chapter and section references are used rather than invented page numbers.

## Source map by curriculum domain

| **Domain**                                            | **Strongest sources**                                                                                                         | **Contribution and interpretive note**                                                                                                                                      |
|-------------------------------------------------------|-------------------------------------------------------------------------------------------------------------------------------|-----------------------------------------------------------------------------------------------------------------------------------------------------------------------------|
| Neuron, model and representation                      | T1 Ch.1 pp.1–24, esp. §§1.1.1–1.1.4 and 1.2.4–1.2.5; T2 Chs.3,5; T3 Chs.1–2; O1 Model Types.                                  | Separates biological neuron, mathematical model and experimental representation; supports explicit discussion of “what/how/why” models.                                     |
| Membrane potential and passive properties             | T1 Ch.2 pp.25–52, §§2.1.1–2.1.5; T2 Chs.8–9; T3 Ch.3; T4 Chs.2–4.                                                             | Biological electrochemical gradients, equivalent circuits and passive properties. With Spikeling, use as conceptual grounding, not evidence of channel-specific mechanisms. |
| Action potentials, threshold and refractory behaviour | T1 Ch.1 §§1.1.1–1.1.2; Chs.3 and 7; T2 Ch.10; T3 Ch.4; T4 Chs.2–3.                                                            | Contrasts fixed threshold language with dynamical threshold/excitability; provides biological context for phenomenological spike events.                                    |
| Current and voltage clamp                             | T1 §2.1.5 pp.30–32; T2 Chs.9–10; M1 and official current/voltage-clamp primers.                                               | Defines independent/dependent variables and real experimental limitations. Spikeling current clamp is direct model manipulation; voltage clamp is a numerical analogue.     |
| Neuronal diversity and Izhikevich presets             | T1 Chs.7–9, pp.215–384; P1 Fig.1 and equations; G2 preset table.                                                              | Maps excitability, tonic/phasic spiking, bursting, resonance, rebound, bistability and adaptation to implemented presets without assigning molecular causes.                |
| Synaptic integration                                  | T2 Chs.11–15; T3 Ch.5; T4 Chs.5 and 7; T5 Chs.5–6; T6 Ch.3.                                                                   | Provides EPSP/IPSP, summation and integration concepts. Spikeling represents event-driven signed currents, not transmitter or receptor biology.                             |
| Short-term plasticity | R1 Zucker & Regehr; T6 §3.1.3 and Ch.19; O1 dynamic-synapse tutorial. | Supports controlled Off/Facilitation/Depression/Combined comparisons in the reviewed V3 and emulator implementations, with separate simulation and biological-data comparisons. |
| Sensory coding                                        | T2 Ch.17 and modality chapters; T3 Chs.8–12; T4 Part II; T5 Chs.1–3; O1 GLM tutorial.                                         | Stimulus–response curves, thresholds, reliability, receptive-field and encoding concepts. Photodiode modules remain reduced transduction analogies.                         |
| Networks and computation                              | T1 Ch.10; T5 Chs.7–8; T6 Parts III–IV; O1 Wilson–Cowan and dynamical-systems tutorials.                                       | Feedforward/recurrent motifs, inhibition, oscillation, synchronization and population ideas; physical multi-board circuits provide small-network embodiments.               |
| Spike-train analysis                                  | T5 Chs.1–4; T6 Ch.7 and Chs.10–11; O1 signal-processing and GLM tutorials.                                                    | Firing rate, ISI, PSTH, variability, encoding/decoding and model fitting; requires validated time metadata.                                                                 |
| Statistics and inference                              | O1 statistics/model-fitting tutorials; R4 Estimation for Better Inference; R5 New Statistics for Neuroscience Majors; O6 EDA. | Progresses from distributions to effect sizes, intervals, paired/independent designs, regression, power and multiple-comparison control.                                    |
| Calcium imaging                                       | P2 Vogelstein et al.; O3 Suite2p extraction/neuropil/deconvolution; T2 Ch.6 imaging overview; G6.                             | Forward transformation and inverse inference, temporal filtering, ΔF/F, saturation, noise and ground-truth comparison.                                                      |
| Extracellular recording                               | P3 Gold et al.; P4 Harris et al.; O2 SpikeInterface; O4 Open Ephys; G7.                                                       | Waveform origin, geometry, tetrode advantages, detection, sorting and uncertainty. GUI signals are pedagogical µV-like simulations.                                         |
| Experimental design and reproducibility               | O6 NC3Rs EDA; O7 The Turing Way; P5 FAIR; O5 NWB.                                                                             | Questions, variables, controls, randomisation, blinding, metadata, reproducible code/data and standardised neurophysiology formats.                                         |
| Epistemology and responsible communication            | T1 Ch.1; O1 Model Types; O7; R4.                                                                                              | Observation versus inference, model validity, underdetermination, causal restraint, negative results and transparent reporting.                                             |

### Terminological differences that must be taught explicitly

- Threshold: introductory texts often present a convenient voltage threshold; dynamical-systems treatments emphasise state, trajectory and stimulus history. Spikeling permits both pedagogical levels, but students should not infer a universal biological threshold voltage.

- Current: CC model drive uses a.u.; VC reports equivalent-circuit model current in nA. Neither is a calibrated biological injection or measurement. Physical DAC/ADC calibration is a separate engineering task; do not convert CC model units into pA or nA by analogy.

- Voltage clamp: biological voltage clamp measures current required to control a real membrane and is affected by access resistance, capacitance and space clamp. Spikeling's passive/active equivalent-circuit solver represents capacitance, leak and finite access resistance; Active adds HH-like gates. V3 also supports ideal clamp through firmware commands, while the reviewed emulator uses the access solver. Report interval-mean total clamp current and endpoint Vm, not measured biological channel currents.

- Synaptic weight: in Spikeling the signed gain scales event-driven current increments. Retention, optional STP and release state can alter successive responses; optional receptor/drug models are explicitly numerical. A signed gain does not establish a biological neurotransmitter, reversal potential or receptor kinetics.

- Calcium events and extracellular unit identities are inferred in biological experiments. Spikeling supplies reference channels with source-dependent provenance: board crossings, emulator event flags, or constructed waveform-launch references. A grouped detection or optical peak is not automatically a native model spike or a biological unit.

## Current Spikeling implementation audit

| **Audit basis.** Capability descriptions below are reconciled to the reviewed V3 firmware and shared desktop GUI on `dev_max` at revision `1f290b0`, using the [firmware configuration](../firmware/configuration.md), [GUI implementation guide](../gui/features.md) and D7 practicals. This is source review, not new hardware, emulator or instructor acceptance. Verify earlier revisions separately. |
| --- |

| **Capability**                    | **Interface**                                     | **Representation**                                                               | **Level**                   | **Data output**                                  | **Interpretive limit**                                                                   |
|-----------------------------------|---------------------------------------------------|----------------------------------------------------------------------------------|-----------------------------|--------------------------------------------------|------------------------------------------------------------------------------------------|
| Physical current control          | Patch/current input and GUI override              | Current-clamp command applied directly to the Izhikevich-style model.            | Intro–Master                | Vm, total current, trigger                       | Model/arbitrary current units; not calibrated biological injection.                      |
| Positive and negative stimulation | Signed electrical/model-current pathway | Depolarising or hyperpolarising model input. | School–Master | Stimulus, Vm, total current | Negative electrical drive is not negative light; delivery and gain must be verified. |
| Stimulus frequency                | Physical/GUI square-wave control                  | Repeated controlled stimulation and timing protocols.                            | School–Master               | Stimulus, trigger, Vm                            | Frequency/latency claims require timebase validation.                                    |
| Current clamp                     | Physical knob or GUI command                      | Independent current-like command, dependent model Vm.                            | Undergrad–Master            | Vm and total current                             | Phenomenological model, not cell membrane impedance measurement.                         |
| Model voltage clamp | Passive/active equivalent-circuit solver; V3 access/ideal, reviewed emulator access | Command model Vm and observe interval-mean total clamp current and endpoint Vm. | Advanced undergrad–Doctoral | Vm command where available, Vm, clamp current (nA) | Numerical capacitance, leak and access are model parameters; no biological seal, space clamp or isolated ion-current measurement. |
| Noise                             | Physical/GUI Gaussian current                     | Manipulate variability and reliability.                                          | School–Master               | Noise contribution via total current, Vm, spikes | Noise source is generated model current; not a complete biological noise taxonomy.       |
| Photodiode                        | Light sensor, signed gain, decay/recovery         | Sensory transduction analogue with adaptive current.                             | Outreach–Master             | Photodiode-driven current, Vm, spikes            | Not a retinal photoreceptor or specified transduction cascade.                           |
| Two synaptic inputs | Digital spike events plus analogue presynaptic Vm | Event-driven signed current increments and retention, with optional STP, release and reduced receptor models on supported backends. | Undergrad–Master | Pre-Vm, synaptic currents, post-Vm; event evidence where available | Batched receiver events and source-specific flags require validation; no biological vesicle or receptor identification. |
| Signed synaptic gains             | Centre-detent controls/GUI                        | Excitatory or inhibitory effect by sign.                                         | School–Master               | Synaptic current and post-Vm                     | Sign is functional, not receptor or reversal-potential evidence.                         |
| Analogue Vm output                | DAC axon output                                   | Continuous model voltage for external display/connection.                        | School–Master               | Vm analogue output                               | Scaled electronic output of a model variable.                                            |
| Digital spike output              | TTL axon output                                   | Discrete event communication and network wiring.                                 | Outreach–Master             | Spike TTL                                        | Spike event is a model threshold/reset event.                                            |
| Multiple boards                   | Physical axon-to-synapse cabling                  | Feedforward, recurrent, inhibitory and oscillatory motifs.                       | School–Doctoral             | Multi-neuron Vm, spikes, synaptic currents       | Small deterministic/pseudostochastic network; topology and delays are hardware-specific. |
| GUI recording | Board telemetry or emulator samples; modality-specific exports | Electrophysiology CSV plus metadata, imaging triplets and versioned extracellular sessions. | Undergrad–Master | Raw observations, reference and companion files as available | Metadata, timebase and upstream continuity require explicit QC. |
| Calcium-imaging simulation        | GUI forward model                                 | Vm→spike→Ca→indicator→F/ΔF/F with noise, kinetics and frame sampling.            | Undergrad–Doctoral          | Vm, Ca, fluorescence, frames                     | Synthetic forward model; no real optics, motion or tissue.                               |
| Extracellular/tetrode simulation | GUI template or voltage-slope forward approximation | Source events → four contacts with geometry, noise, hum, reference and filtering. | Advanced undergrad–Doctoral | Broadband, events and processed traces; optional native reference | Synthetic µV units; source references are not guaranteed native spikes. Provisional morphology banks are not an accepted classroom capability. |
| Data-analysis workflow | GUI and external Python | Import, QC, threshold detection, alignment, comparison and offline analysis. | Undergrad–Master | Plots, features, derived tables | Verify the applicable timebase and detector; the existence of a nominal 10 kHz scale is not proof of continuous acquisition. |
| Custom parameters | GUI/serial a,b,c,d | Construct and compare custom Izhikevich-style neurons. | Undergrad–Doctoral | Parameter set, traces, feature table | V3 NE retains the reference voltage; desktop CSV import and generator handling differ. Record effective initial state. |
| Twenty presets                    | Firmware preset table                             | Named firing-pattern starting points.                                            | School–Master               | Preset identity and recordings                   | Preset labels describe phenomenology, not cell type or channel mechanism.                |
| Custom stimulus files | GUI waveform playback | Steps, arbitrary sequences and comparison protocols. | Undergrad–Master | Stimulus waveform and response | Board playback and emulator integration-step playback have different timing; validate delivery and marker alignment. |
| Trigger channel                   | Digital event in stream                           | Trial alignment and protocol segmentation.                                       | Undergrad–Master            | Trigger                                          | Verify edge timing and export alignment before inferential use.                          |

### Implementation findings that change curriculum design

| **Timing and rate metadata — validation required.** V3 uses a 0.1 ms numerical step independent of requested wall pacing (2,000 µs initially). Standard GUI speeds ×0.05, ×0.10 and ×0.20 correspond to nominal wall intervals 2,000, 1,000 and 500 µs. Validate the applicable model timebase and continuity separately; nominal sample-index time may conceal packet loss. Keep wall time, model time, camera frame time and receiver event time distinct. See [EPH-04](modules/electrophysiology.md#eph-04) and [recording schemas](../data-analysis/csv-format.md). |
| --- |

| **Voltage clamp — computational analogue.** Passive VC solves an equivalent RC circuit; Active adds HH-like Na/K gates and optional reduced receptor effects. The V3 firmware offers Access and Ideal modes; the reviewed emulator offers Access. Compare only verified matching settings and report interval-mean total current, endpoint Vm and voltage command separately. See [VC-1 and VC-2](../experiments/patch-clamp-style-labs.md). |
| --- |

| **Synaptic plasticity — implemented, pilot required.** The V3 and emulator STP models have Off, Facilitation, Depression and Combined states. Recovered first-event gain is preserved; subsequent increments depend on utilisation/resource history. Retention alone can enlarge raw paired peaks even with STP Off. Separate STP increments from raw peaks, control optional release and receptor pathways, and verify receiving event timing. See [SYN-06](modules/synapses.md#syn-06) and [synapse practicals](../experiments/synapses-and-inputs.md). |
| --- |

| **Imaging parameter application — validate presets.** Select an indicator and confirm the active affinity, Hill coefficient, kinetics and dynamic range; verify frame spacing, event provenance and schema-2 export. Frame rate is displayed in kHz but stored in Hz. The one-pixel-per-neuron model does not simulate spatial image segmentation. See [imaging simulation](../user-guide/fluorescence-imaging-sim.md) and [IMG-04](modules/calcium-imaging.md#img-04). |
| --- |

| **Extracellular sampling — validate source and observation.** The reduced forward model uses a nominal 0.1 ms source grid and supports multiple bandpass presets or bypass. Preserve versioned broadband sessions before offline referencing, filtering or detection. Native flags, launch references and grouped detections are different evidence streams. Validate timebase, filter warm-up, reference and event provenance before spectral or sorting claims. See [extracellular analysis](../data-analysis/extracellular-analysis.md). |
| --- |

## Coverage and gap analysis

| **Topic**                                     | **Direct coverage**                            | **Best hybrid use**                      | **Prepared data need**                   | **Do not claim**                                                      |
|-----------------------------------------------|------------------------------------------------|------------------------------------------|------------------------------------------|-----------------------------------------------------------------------|
| Stimulus polarity, threshold, firing patterns | Strong direct board/GUI coverage               | Hybrid quantitative analysis             | —                                        | Biophysical mechanism attribution                                     |
| Current clamp                                 | Direct model manipulation                      | Jupyter response curves                  | —                                        | Real electrode/seal/access-resistance training                        |
| Voltage clamp | Passive/active numerical equivalent circuit | Access/ideal and model I–V comparisons | Prepared biological traces recommended | Isolated biological ionic current, seal quality or real space clamp |
| Synaptic excitation/inhibition and summation  | Strong functional coverage                     | Multi-board/Jupyter                      | —                                        | Transmitter, receptor, reversal potential and quantal release         |
| STP/STD | Supported event-driven STP state model; pilot required | Off/active comparison, recurrence and event-increment analysis | Prepared biological/synthetic datasets | Biological vesicle dynamics or universal validity from a model fit |
| Networks and logic                            | Strong small-network physical motifs           | Timing/statistics notebooks              | —                                        | Large-population or anatomical circuit realism                        |
| Sensory transduction                          | Direct photodiode electronics; bounded analogy | Curves, adaptation and detection         | Prepared repeats/population examples     | Specific retinal/auditory receptor mechanisms                         |
| Izhikevich computational neuroscience         | Strong direct parameter/preset coverage        | Simulation, phase portraits, fitting     | —                                        | Interpreting parameters as unique ionic mechanisms                    |
| Neural data analysis                          | Strong CSV/Jupyter pathway                     | Advanced modelling/statistics            | Prepared datasets for breadth            | Unvalidated temporal measures                                         |
| Calcium imaging                               | Strong GUI forward simulation                  | Inference/ground-truth comparison        | Prepared movie/ROI data for segmentation | Real optics, motion correction, tissue/neuropil without external data |
| Extracellular/tetrode                         | Strong reduced GUI simulation                  | Detection, sorting, quality metrics      | Prepared timestamped recordings          | Real field physics, drift, hardware impedance, LFP source inference   |
| Methodology/open science                      | Strong cross-cutting coverage                  | Reproducible notebooks/data packages     | —                                        | Assuming openness alone guarantees validity                           |

### Important neuroscience subjects not presently supported as direct Spikeling claims

- Identification or pharmacological manipulation of specific biological ion channels, pumps, receptors, neurotransmitters or second-messenger pathways. Reduced numerical drug and receptor models do not establish such biological mechanisms.

- Quantitative membrane capacitance, input resistance, series resistance, junction potentials, seal quality, space clamp or dendritic cable properties as real cellular measurements.

- Measurement of biological quantal release, vesicle depletion or release probability, or demonstration of long-term potentiation/depression. Numerical STP and stochastic release are distinct model interventions.

- Morphology-dependent action-potential propagation, axonal conduction velocity or compartmental dendritic computation.

- Anatomical receptive fields, real sensory transduction cascades or genuine population coding without additional data/boards and carefully bounded analogy.

- Real calcium-microscopy motion correction, optical point-spread functions, ROI segmentation and neuropil contamination without external prepared data.

- Real extracellular volume conduction, electrode impedance, tissue damage, drift, LFP source localisation or definitive unit identity.

- Causal biological mechanism from model behaviour, correlation, successful fitting or statistical significance.

## Architectural conclusions

- The most coherent Spikeling curriculum is not organised solely by neuroscience topics. It should be dual-indexed by concept family and by scientific workflow stage, allowing the same threshold, synapse or sensory dataset to reappear in methodology, data-analysis, statistics and epistemology modules.

- The platform is particularly valuable when it makes transformations visible: input to model current, model state to event, event to network input, electrical activity to fluorescence, and intracellular ground truth to extracellular-like signals. These transformations provide a natural route to teach direct versus inferred variables.

- The curriculum should make validation a learning object. Timing, units, saturation, parameter application and analysis assumptions should not be hidden instructor details; they are core lessons in experimental neuroscience and transparent instrumentation.

- Prioritise robust, easily observed behaviour and reusable outputs. Advanced dynamics, STP/STD, imaging inference and spike sorting require their specific local validation gates. Artificial teaching fixtures and independent numerical references support analysis teaching, not hardware acceptance.

- No gap in this architecture should be interpreted as a firmware request. Topics classified as hybrid, dataset-only, analogy or not suitable are pedagogical scope decisions based on the present platform.
