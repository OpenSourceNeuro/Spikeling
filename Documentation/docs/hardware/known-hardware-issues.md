# Known hardware issues

!!! note "Hardware development status"
    V2.5 is the developing through-hole design, without battery circuitry in its intended configuration; it has never been produced, sold or used. Archived V2.5 firmware is an earlier development snapshot, not field recovery firmware. V3.2 is the existing documented design with a known battery-circuit defect; V3.3 is the in-development correction. Earlier qualification records apply only to their exact tested configurations. No fabrication, deployment or OSHWA certification is implied.

This page tracks documented hardware design limitations, repository portability issues, unverified operating characteristics and common diagnostic symptoms. It is not a list of defects known to affect every assembled Spikeling. The principal reference is V3.2; identify the board, firmware and GUI before applying any workaround.

!!! important "Stop conditions"
    Disconnect power if safe to do so and remove a unit from service if it shows abnormal heat, smoke, odour, damaged connectors, suspected shorts or liquid ingress. Do not repeatedly power a suspect assembly. Read [Safety and handling](safety-and-handling.md) before probing circuitry, changing wiring or considering battery operation.

## Historical checks and current limitations

The V3.2 packet provides local libraries for the earlier design. Its battery defect remains.

New third-party mechanical assets and the associated V3.2
model-reference changes were excluded pending verification
of provenance, redistribution rights and mechanical accuracy.

An obsolete machine-specific PADS footprint-library reference
was removed after its nickname was confirmed unused. The
historical imported schematic-symbol dependency remains
unresolved. Embedded schematic and PCB data are retained;
complete independent library editing is not qualified.

### V2.5 project migration

The KiCad migration comparison established equivalence for
46 component records, 170 pin-to-net connections and 724
PCB net assignments. Compared manufacturing exports were
assessed as equivalent.

Under the KiCad 10.0.1 comparison configuration, the legacy
V2.5 design file retains 52 DRC errors and 98 warnings. No unconnected
items were reported, and no new DRC findings were introduced
by the assessed migration. Some check categories were disabled.

These results establish non-regression within the compared
scope, not absolute DRC compliance or manufacturing approval.
New fabrication requires a separate complete engineering
review of the exact source revision.

The ongoing V2.5 through-hole redesign is excluded from
this release scope.

### Legacy V2 electrical compatibility

The representative V2.2 functional acceptance does not
establish ESP32 electrical compatibility with every original
5 V V2.0–V2.4 interface. Electrical qualification remains
blocked for unremediated boards. Follow the restrictions
in [Safety and handling](safety-and-handling.md).

## Issue register

The following identifiers are local documentation tracking labels, not GitHub issue numbers. Evidence is based on the V3.2 design exports and firmware at repository commit [`b8657ae`](https://github.com/OpenSourceNeuro/Spikeling/tree/b8657ae6f069321f6cc683c34aa8d6272b151798). A stored report does not necessarily describe the latest local design, and source-level behaviour is not a substitute for physical measurements.

| ID | Topic | Evidence status | Operational consequence / next action |
| --- | --- | --- | --- |
| HW-01 | USB-C hole clearance | Stored DRC exclusions | Review the two J1 clearance exceptions and manufacturer capability before fabrication |
| HW-02 | J7 footprint mismatch | Stored DRC exclusion | Reconcile the placed footprint with the intended connector and library before design changes |
| HW-03 | KiCad library portability | Historical paths | Use the portable V3.2 packet and keep its project libraries together |
| HW-04 | Dedicated oscilloscope connector J7 | Netlist and firmware reviewed; physical behaviour unverified | Do not assume that both contacts are independently driven outputs |
| HW-05 | Battery operation | Design components present; acceptance outstanding | Keep battery disconnected for initial USB-only commissioning and routine use until separately approved |
| HW-06 | Current-In acquisition and unplug behaviour | Firmware acquisition rules confirmed; physical behaviour configuration-dependent | Establish neutral reference and test disconnect/return-to-neutral behaviour before using external commands |
| HW-07 | PWM startup diagnostics | Source-level diagnostic masks present | A successful software operation does not prove that the external or RGB LED is working electrically |
| HW-08 | Analogue accuracy and reproducibility | Quantitative characterisation outstanding | Measure gain, offset, noise and unit-to-unit variation before claiming precision |
| HW-09 | Mechanical stack | PCB geometry verified; full assembly specifications outstanding | Check cover, fasteners, insulation and underside clearances on the actual board |

### HW-01 and HW-02: manufacturing and footprint review

The [stored V3.2 DRC report](https://github.com/OpenSourceNeuro/Spikeling/blob/main/Hardware/PCB/Spikeling%203.2/DRC.rpt), dated 28 April 2026, lists 18 excluded violations: two J1 hole-clearance errors, one J7 footprint-library mismatch warning and 15 silkscreen text-height warnings. The J1 reported clearance is 0.2036 mm against the configured 0.2500 mm minimum. It also lists ignored checks. The report's zero unconnected pads and zero reported footprint errors do not override these exclusions. The stored V3.2 outline and drill exports are dated 24 June 2026, after the April report; the report therefore does not demonstrate that the exported manufacturing revision was checked. Regenerate the checks and exports from the same selected source revision.

This is not evidence that an assembled connector will fail or that the board cannot be manufactured. Before a new order, rerun ERC/DRC on the exact sources, justify or resolve each relevant exception, inspect the manufacturing outputs and obtain any required manufacturer approval. See [Bill of materials](bom.md) for the manufacturing workflow.

### HW-03: project portability

The historical V3.2 design used an absolute footprint path and mismatched imported symbol names. The [portable design](https://github.com/OpenSourceNeuro/Spikeling-Distribution/releases/tag/pcb-v3.2-source-r1) carries project-relative tables and its own libraries. These changes address library lookup. The battery-circuit defect remains.

Preserve the embedded PCB/schematic data. Resolve project-local libraries against the intended parts and licences, then open the project on a clean installation and verify ERC/DRC, footprints and exports. Do not bulk-replace embedded footprints merely to clear library warnings.

### HW-04: oscilloscope connector

The [V3.2 IPC netlist](https://github.com/OpenSourceNeuro/Spikeling/blob/main/Hardware/PCB/Spikeling%203.2/production/netlist.ipc) connects one J7 signal contact to `SYNAPSEOUT` and the other through R82 to `OSCOPESTIMULUS`, which reaches U11 channel 3. ADC2 channel 3 has no active assignment in the audited [firmware hardware mapping](https://github.com/OpenSourceNeuro/Spikeling/blob/main/Firmware/Spikeling_V3/Hardware_settings.h). This observation is not a complete electrical description of J7. Verify the contact assignment, direction, loading and reference before using the connector. Use a verified compatible signal route instead if its intended function is not established.

### HW-05: battery validation { #hw-05-battery-validation }

V3.2 has a known battery-circuit defect. V3.3 is being developed to address it.

The design contains charging, protection and boost circuitry, but the reviewed sources do not establish an approved battery pack, measured charging performance or a validated battery operating envelope. Follow [Safety and handling](safety-and-handling.md#lipo-battery-notes-if-applicable); do not infer pack compatibility from the connector. A battery is not required for initial USB-only bring-up, provided the actual assembly has been commissioned for that configuration.

### HW-06: Current-In behaviour

The [clamp firmware](https://github.com/OpenSourceNeuro/Spikeling/blob/main/Firmware/Spikeling_V3/Clamp_functions.h) acquires a neutral reference only near nominal ADC midscale. If startup acquisition fails, runtime acquisition requires stable near-midscale observations spanning at least 100 ms. Until armed, the external contribution remains neutral. Once armed, the accepted zero is retained rather than continuously relearned from a sustained command. The source explicitly distinguishes the acquisition gate from a general cable-disconnect detector.

A neutral external command, an unplugged cable and a grounded analogue contact are not necessarily electrically equivalent. Bring the source to neutral before changing a known-compatible connection, and verify return to baseline after removal. If necessary, restart with the intended neutral reference under the commissioning procedure. A repeatable unexpected input offset or failure to return to neutral merits investigation; do not assume that the acquisition algorithm proves physical disconnection. See [Calibration](calibration.md) for the transfer and test protocol.

### HW-07: indicators and optical PWM

The [hardware initialisation firmware](https://github.com/OpenSourceNeuro/Spikeling/blob/main/Firmware/Spikeling_V3/Hardware_functions.h) records PWM attachment and startup-zero fault masks. These are boot-latched internal diagnostics, not ordinary serial telemetry or physical voltage measurements. Absence of a reported failure cannot establish LED polarity, soldering, optical output or load compatibility. Check physical/GUI enable states, stimulus sign and magnitude and the correct connector before probing an output.

### HW-08 and HW-09: characterisation gaps

Converter bit depth is not a measured accuracy specification. Use [Calibration](calibration.md) for electrical characterisation, including gain, offset, timing and inter-unit variation. For mechanical fit use [Mechanical mounting](mechanical-mounting.md): nominal PCB geometry is established by production exports, but cover thickness, spacer heights, fastener lengths and final clearances need physical verification. These are documentation and validation gaps, not demonstrated manufacturing defects.

## Symptoms → likely causes

Begin with a known-good USB data cable, no battery or external inputs, a commissioned compatible board and the correct GUI/firmware. Use a simple current-clamp preset with noise disabled and neutral command. Check that data are updating rather than assuming a flat trace is a connection failure. Introduce only one new cable, subsystem or configuration at a time.

| Symptom | Possible causes (not a diagnosis) | First discriminating check |
| --- | --- | --- |
| Board not detected over USB | Cable, port, power, driver, firmware boot state, connector damage | Inspect and test with a known-good cable/host; identify the board revision and follow [Quickstart troubleshooting](../quickstart/troubleshooting.md) |
| USB port exists but no telemetry | Port ownership, wrong device/firmware, stalled communication | Close other serial tools and reconnect manually; compare with a known-good board |
| Intermittent resets or disconnects | Loose cable/socket, unstable supply, software or firmware timing, overload | Remove external loads and compare a known-good cable and USB source; stop on abnormal power behaviour |
| Physical knob appears inactive | GUI ownership override, dead zone, wrong mode, wiring or ADC fault | Confirm the selected ownership and clamp mode, then move one control outside its dead zone |
| Vm remains flat while plots update | Resting state, wrong trace, clamp mode, inadequate command | Use current clamp and a known depolarising command with a spiking preset |
| Vm responds but LED or buzzer is inactive | Disabled indicator, no verified spike, component or PWM fault | Verify indicator enable state and a clear spiking trace; compare each indicator separately |
| No response to Current-In | Unarmed input, neutral dead zone, wrong connector/command mode, incompatible source | Use a known-compatible neutral stimulus loopback, acquire zero and then apply one signed step |
| Persistent offset after external command | Source not neutral, reference mismatch, cable or analogue path behaviour | Set source to neutral, remove the connection safely and record the recovery; compare with a reference unit |
| Synaptic input fails | Incorrect connection, no presynaptic spike, zero gain, GUI override, cable fault | Connect one known-good axon-to-synapse pair and verify gain and presynaptic activity |
| Analogue synaptic trace present but no postsynaptic response | Digital event path missing or inactive; gain/pharmacology settings | Verify the separate digital spike pathway and postsynaptic settings |
| Light stimulus LED is dark | Wrong cable/port, polarity, negative/neutral command, PWM/output fault | Test a compatible LED cable with a known positive optical command |
| Photodiode response absent or reduced | Startup light baseline, optical geometry, zero gain, adaptation, hardware fault | Restart under controlled ambient light, fix LED position and use a known positive gain |
| Noisy or unstable traces | Intentional model noise, ambient light, grounding, cable pickup or power noise | Disable simulated noise and remove external signals one at a time; compare baseline and rail measurements if needed |
| Cover or connectors interfere | Wrong cover revision, component height, spacer/fastener choice | Disconnect power and inspect the mechanical fit without forcing the assembly |
| Abnormal heating, odour or suspected short | Potential electrical fault | Stop immediately and isolate; do not attempt further classroom troubleshooting |

## Workarounds

A workaround restores a defined workflow without necessarily removing the underlying cause. It must not bypass a protection circuit or establish undocumented electrical limits.

1. **Isolate the problem:** reproduce it on a single board in USB-only operation, with no external signal connections. Save the settings and observed symptom.
2. **Control variables:** select a known preset and clamp mode, disable intentional noise, and inspect physical versus GUI ownership. Reset to a neutral command as appropriate. Record board speed because model time and wall-clock timing differ.
3. **Substitute one item:** use a known-good cable, computer port or compatible commissioned reference board while keeping other conditions fixed. Do not exchange a battery or unidentified external source as an informal diagnostic test.
4. **Reintroduce pathways individually:** test the physical controls, indicators, stimulus output, Current-In, photodiode and synaptic inputs in the order described in [Assembly](assembly.md).
5. **Classify the failure:** distinguish software/communication, model configuration, cable/accessory, mechanical fit, power and analogue/digital circuitry. If the symptom persists, retain the unit for bench diagnosis instead of repeatedly restarting it.

For a session in progress, a commissioned spare unit or the software emulator can maintain teaching continuity. The emulator does not validate the electrical condition of a failed board. See [Emulator mode](../user-guide/emulator-mode.md).

## Permanent fixes

A permanent correction should be traceable to a demonstrated cause and a tested design or implementation change. Avoid changing multiple subsystems at once.

| Issue | Closure evidence |
| --- | --- |
| HW-01 / HW-02 | Current design review, documented ERC/DRC decisions, correct library footprint and manufacturer acceptance where relevant |
| HW-03 | Portable project libraries and a clean-environment project-open and export test |
| HW-04 | Verified schematic/contact mapping and measured function with compatible instrumentation |
| HW-05 | Reviewed cell specification, electrical and thermal qualification, approved operating and handling procedure |
| HW-06 | Reproducible neutral, signed input, sustained-command and disconnect tests in the relevant clamp modes |
| HW-07 | Verified electrical and optical behaviour of the affected outputs and recorded startup diagnostics if available |
| HW-08 | Documented measurement setup, results, uncertainties and justified acceptance criteria |
| HW-09 | Dimensioned mechanical BOM, cover fit and verified clearance/retention checks |

For any repair, document the original fault, the exact component or firmware change and the resulting test evidence. Repeat the relevant acceptance gates in [Assembly](assembly.md), including electrical checks after soldering or power-path repairs. A repair that restores USB communication alone is not evidence of complete commissioning.

### Fault report template

Use the following information when filing an [issue](https://github.com/OpenSourceNeuro/Spikeling/issues) or keeping a local maintenance record. Do not include private credentials or unrelated serial logs.

```text
Board revision / unit identifier:
Assembly batch or design-source commit (if known):
Firmware version / commit:
GUI version / commit and operating system:
Power configuration and accessories:
Neuron preset / clamp mode / board speed:
Physical versus GUI control ownership:
Connected ports and cable arrangement:
Expected behaviour:
Observed behaviour and reproducible steps:
Comparison with a known-good board or accessory:
Measurements (units, reference, equipment, settings):
Changes already attempted:
Safety observations / unit removed from service:
Retest results and remaining limitations:
```

Attach relevant photos, traces, CSV data or logs if available. Mark an unresolved problem as open rather than labelling a proposed repair as validated.

See also [Safety and handling](safety-and-handling.md), [Calibration](calibration.md) and [Quickstart troubleshooting](../quickstart/troubleshooting.md).
