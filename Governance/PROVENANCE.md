# Project provenance

## Development history

| Period | Development | Evidence |
| --- | --- | --- |
| 2017–2018 (maintainer account) | Collaborative original Spikeling development in the Baden Lab, including Maxime J. Y. Zimmermann's hardware and teaching contributions | [Original publication](https://doi.org/10.1371/journal.pbio.2006760), [Baden Lab repository](https://github.com/BadenLab/Spikeling), maintainer account |
| October 2018; major redesign from 2020 | Early experiments towards V2 with Lucia Zanetti; substantial V2 redesign led by Zimmermann. Euler’s earlier ESP8266 improvement is retrospectively V1.1, distinct from the OSN redesign. | Maintainer account; archived revisions and subsequent Git history |
| March 2023 | Initial commit of the present repository | [57576a1](https://github.com/OpenSourceNeuro/Spikeling/commit/57576a12527dd4dd991807b96f52bdf7524cb89a) |
| April 2023 | Dedicated CERN hardware licence introduced | [6a000c8](https://github.com/OpenSourceNeuro/Spikeling/commit/6a000c8ad539a4dc46ef18a4accc6721e200a278), archived V2.4 licence |
| Subsequent development | V3 evolved from V2 under Open Source Neuro; desktop GUI, firmware and teaching resources expanded | Maintainer account, revision sources and Git history |
| November–December 2026 | Component licence texts corrected and formal documentation policy adopted | [ff5857e](https://github.com/OpenSourceNeuro/Spikeling/commit/ff5857e362a301359e93b4b85a5ca28741dda699), [67e70fe](https://github.com/OpenSourceNeuro/Spikeling/commit/67e70fead0afa33664faeed54e79b053efaad4aa) |

## Component provenance register

The [original Baden Lab design](https://github.com/BadenLab/Spikeling) brought neuron modelling into the classroom. Thomas Euler's ESP8266 work on that generation is distinct from the subsequent V2 redesign. V3 builds on the V2 platform. See the [contributor register](AUTHORS.md), [historical versions](../Archives/) and [component terms](LICENSING.md).

### Historical and contributor material

The 2018 paper calls Thomas Euler’s ESP8266 update version 2.0. The project history calls that work V1.1 and reserves V2 for the subsequent Open Source Neuro redesign. The [V2 history](../Archives/Spikeling_V2/) identifies the early development checkpoints. V2.4 is the canonical occurrence for the matching V2.3 files.

Zimmermann reports that he initiated the V2 redesign independently, outside assigned research duties and without institutional funding, and completed it after the relevant employment ended. The maintainer subsequently reported no known institutional restriction on that work. This account documents how the design arose. The declaration documents the maintainer’s understanding and conveys no institutional grant or copyright assignment. For a particular reused circuit, illustration or code fragment, follow its own history and applicable agreements.

| Material | Origin | Record to carry forward |
| --- | --- | --- |
| First-generation board, sketch and classroom resources | Baden Lab collaboration. Tom Baden designed the initial circuit and firmware. Zimmermann contributed hardware, assembly and teaching work. | [V1 source history](../Archives/Spikeling_V1/) and the preserved project notice. Thomas Euler wrote the Python analysis notebook and Ben James wrote the early MATLAB script. |
| V2 and V3 | Zimmermann led the redesign. Open Source Neuro continued the V3 electronics and firmware work. | Match the revision to its design notice and sketch. The historical hardware and software terms have different histories. |
| Desktop and molecular illustrations | Zimmermann developed the application. Paul Rignanese contributed software and the original rendering workflow and style. | Retain the [original rendering credit](https://github.com/OpenSourceNeuro/Spikeling/commit/361fa5e6e3c4b52273a687e6274dd12751bf822d), [structure citations](THIRD_PARTY_NOTICES.md#indicator-structures) and the [edition-specific terms](LICENSING.md#indicator-illustrations). |
| Teaching and visual material | Artemis Koumoundourou contributed teaching materials and evaluation. Lucia Zanetti contributed development experiments and teaching feedback. Agathe Berenger collaborated on the logo and cover illustrations. | Preserve individual [credits](AUTHORS.md) and [asset terms](LICENSING.md#artwork-and-photographs). Classroom use alone establishes no broader permission. |
| Android | Experimental project placeholder | Future development only. No supported Android release is identified. |

### Hardware source provenance

V2.5 is the through-hole design in development. It has never been manufactured, sold or used and will have no battery circuit. The archived V2.5 firmware is an earlier development snapshot. V3.2 is a documented reference design with a known battery-circuit defect. V3.3 is a separate development effort to correct that circuit.

The [editable firmware](../Firmware/) and [V3.2 PCB project](../Hardware/Spikeling_V3/PCB/V3.2/) each have a versioned source distribution. Their inventories identify source snapshots independently of the desktop release.

## Licence continuity

Preserve the [Baden Lab MIT notice](../LICENSES/MIT.txt) with the inherited material it covers. The [archived V2.4 PCB licence](../Documentation/Archives/Spikeling%20v2.4/PCB/Spikeling%202.4/LICENSE) records CERN-OHL v1.2. Follow the version option in the applicable design notice and retain its modification history and source location. The [maintained hardware policy](LICENSING.md#licence-scope) applies within its stated scope. A GPLv3-only file keeps that version restriction unless its own terms permit later versions. The current repository policy leaves those historical distinctions in place.

## Audit status

The [versioned source packets](REDISTRIBUTION.md#published-source-and-remaining-obligations) establish availability for named materials. The [PCB register](../Hardware/Spikeling_V3/PCB/V3.2/Source-Release-Notices/FILE-RIGHTS.json) identifies the portable design’s supplied definitions. Imported material elsewhere, editable mechanical masters and earlier manufacturing exports each require separate provenance. See the [hardware checklist](OSHWA_READINESS.md) for the future device decision and [recipient support](REDISTRIBUTION.md#request-source-or-notices) for earlier releases.

## Scientific models and teaching

The [original paper](https://doi.org/10.1371/journal.pbio.2006760) documents the first teaching instrument. Later clamp, optical and extracellular features require their own scientific references. Cite the particular model and implementation revision used in an experiment.

The [original teaching paper](https://doi.org/10.1371/journal.pbio.2006760) describes the early instrument. The model uses Izhikevich's [two-variable neuron](https://doi.org/10.1109/TNN.2003.820440) and [firing-pattern catalogue](https://doi.org/10.1109/TNN.2004.832719). The threshold event, displayed peak and physical output are distinct. Integration steps, reset rules, current scaling and initial conditions affect the observed firing pattern. Cite the implementation revision alongside the model.

Short-term synaptic dynamics use facilitation and depletion in the tradition of [Tsodyks and Markram](https://doi.org/10.1073/pnas.94.2.719) and [Tsodyks, Pawelzik and Markram](https://doi.org/10.1162/089976698300017502). Voltage clamp uses Hodgkin–Huxley kinetics adapted for teaching. See the [NEURON reference notice](../Firmware/tools/NEURON-Copyright.txt) and [generator](../Firmware/tools/generate_vc_gate_table.py). The extracellular waveform is a teaching approximation, informed by [Gold et al.](https://doi.org/10.1152/jn.00979.2005), [Henze et al.](https://doi.org/10.1152/jn.2000.84.1.390) and [Harris et al.](https://doi.org/10.1152/jn.2000.84.1.401). Its amplitude depends on the simulated electrode geometry.

Fluorescence simulations use response curves and effective time constants. For scientific context see [Chen et al.](https://doi.org/10.1038/nature12354), [Dana et al.](https://doi.org/10.7554/eLife.12727), [Zhao et al.](https://doi.org/10.1126/science.1208592) and [Kerruth et al.](https://doi.org/10.1074/jbc.RA118.004543). Experimental conditions affect these measurements. Individual teaching presets may differ from published values. See [structure credits](THIRD_PARTY_NOTICES.md#indicator-structures) and the [citation record](../CITATION.cff).

### Interpreting model output

Voltage clamp follows the 6.3 °C reference convention in the Hodgkin–Huxley gate rates. The reference kinetics, generated lookup tables and teaching conductances have distinct roles. Preserve the [firmware notice](../Firmware/Source-Release-Notices/THIRD-PARTY-NOTICES.md) with the implementation.

In the desktop model, compare the spike events used for validation with the estimate inferred from fluorescence alone. The sparse non-negative estimate uses accelerated proximal updates in the tradition of [Beck and Teboulle (FISTA)](https://doi.org/10.1137/080716542). Record sampling frequency, indicator, normalisation and inference parameters alongside any inferred events.

### Scientific and educational resources

For firing-pattern experiments, report the preset, integration interval, reset rule and current convention. The firmware and emulator use the Izhikevich equations for teaching. Matching a preset name alone does not reproduce the stimulus protocol in the original demonstrations. For a clamp experiment, distinguish the kinetics referenced in the source from the generated table and the operating conditions of the instrument.

For optical experiments, distinguish the molecular structure used for an illustration from the empirical measurements behind a response curve. Keep the preset, sampling interval and indicator identity with the result. For historical data, consult the [recording and stimulus register](../Documentation/docs/assets/downloads/example-data/rights-additional-assets.json) and retain the acquisition credit. A teaching fixture, simulated signal and physical recording serve different purposes.

### Redistribution and certification status

For a particular device, follow the hardware revision, firmware identifier and recipient’s source route together. The [version-specific record](REDISTRIBUTION.md#version-specific-delivery) distinguishes the downloadable source packets from the work remaining for earlier recipients. Certification is deferred.
