# Spikeling_V2 — PCB V2.0–V2.4

> **H7 functional acceptance complete on representative V2.2-class hardware (2026-12-04); electrical acceptance remains blocked.** The maintainer reported 246 PASS and 2 N/A across 248 scheduled checks. The firmware-only migration was tested without the proposed electrical retrofit. This is not approval for powered use of unremediated original 5 V hardware, all PCB revisions or public distribution. Do not power or upload to these boards until their electrical interfaces have been reviewed and remediated. See the [H7 migration acceptance record](../V2-H7-migration-acceptance.md).

## Provenance

- Source: [Spikeling V3 at `d0414d929ed1`](https://github.com/OpenSourceNeuro/Spikeling/tree/d0414d929ed159027a60d3016fe23f8c4a1a94f5/Firmware/Spikeling_V3)
- Source commit: `d0414d929ed159027a60d3016fe23f8c4a1a94f5`
- Scientific modules and protocol copied unchanged. The V3 entry point was adapted to each target; the temporary M1A–M1G compile guard has been retired. V3's native USB branding `build_opt.h` is intentionally omitted. See the [V3 architecture reference](../Spikeling_V3/README.md) for inherited code; it is not a V2 hardware specification.
- Original V2.5 firmware: [archived sketch](../../Documentation/Archives/Spikeling%20v2.5/Firmware/Spikeling_V2.5/).

## Hardware target (functional acceptance on representative hardware)

| Item | Specification |
| --- | --- |
| PCB | V2.0–V2.4 |
| Processor / board | ESP32-WROOM-32 / ESP32 Dev Module |
| Peripheral supply and ADC reference | 5 V nominal |
| Acquisition | Two MCP3208, 12 bit |
| Output | ESP32 internal DACs, 8 bit; Vm GPIO25, stimulus GPIO26 |
| SPI | SCK 18, MOSI 32, MISO 33, CS 0 / 4 |
| Synaptic TTL input | GPIO35 / GPIO34 |
| Axon TTL / optical PWM | GPIO15 / GPIO22 |
| Mode button | GPIO39, first 12 presets |
| Mode LEDs | GPIO2, 5, 19, 21; 12 Charlieplexed LEDs |
| Buzzer | GPIO13; optional physical button GPIO36, disabled by default |
| Vm LED | Legacy drive on GPIO27, 14, 12; red Vm and white spike; actual topology still to verify |
| Photodiode | SFH 203 P (RS 654-8671) |
| Transport | USB-to-UART, 500000 baud |

**Electrical limitation:** the nominal 5 V MCP3208 SPI interfaces and legacy button inputs are outside guaranteed ESP32/MCP3208 logic specifications. In the V2.2c design, 5 V MISO and button signals can exceed the ESP32 input limits; a 3.3 V SPI output also does not guarantee a valid HIGH at a 5 V MCP3208. The proposed retrofit was cancelled, not completed. Firmware cannot correct these electrical limitations. Historical operation and functional testing do not establish electrical compliance.

## Current migration status

The H2/H5/H6/H7 corrections apply to `Spikeling_V2` only. H8d reported successful compilation of all three firmware targets. H8f.1 reviewed the local V2 source diff, including the new button driver and the absence of the temporary Current-In diagnostic identifiers. V2.5 and V3 sources remained unchanged in that diff. Release preparation is not public release approval.

| Area | Accepted configuration / scope |
| --- | --- |
| Numerical model | V3-derived solver, 0.1 ms integration timestep |
| ADC and DAC | Legacy sequential MCP3208 acquisition, nominal 5 V ADC reference, ESP32 internal DAC |
| Physical presets | First 12 built-in presets, shared UART/physical selection, 30 ms wall-clock debounce |
| Mode indicators | Static one-of-twelve Charlieplex driver, break-before-make, high-impedance inactive lines |
| Current-In | Fixed nominal zero; immediate suppression at raw ADC <= 40 counts; disarm after 20 ms of qualifying low observations (maximum gap 4 ms); 100 ms runtime neutral qualification |
| Photodiode | 40-count above-baseline normalisation, `I_full = 40.0f`; default adaptation/recovery 0.001/0.025 |
| GUI speeds | x0.05, x0.10, x0.20; 500, 1000, 2000 nominal updates/s; maximum best-effort, not a measured original V2 rate |
| Host | Windows RC3: Python 3.12.16, PySide6 6.11.3, PyInstaller 6.17.0; 357 passed, 5 skipped, 114 subtests passed; 40/40 manual checks reported |

### Functional scope and remaining limitations

- H7 covered neuronal dynamics, CC/VC, both synapses and STP, pharmacology, analogue and optical stimulus, control ownership, preset synchronisation, recording/analysis and endurance. Two passive VC parameter controls were N/A. A second board was tested, but its revision was not specified. These are maintainer-reported checks, not independent samples or certification across V2.0–V2.4.
- The optical scale is empirical, not an irradiance calibration. At the nominal 5 V ADC reference, 40 counts correspond to about 48.8 mV; adaptation changes sustained current. Absolute DAC and ADC transfer calibration and RGB electrical validation remain incomplete.
- Current-In uses a signal-loss heuristic, not hardware cable detection. Valid inputs at or below 40 counts may be suppressed; a floating input need not remain below the threshold. Sustained non-neutral DC startup remains untested and may not arm until a neutral input is present. Exact loss latency is not independently measured.
- Reconnection no longer replays the GUI neuron preset. Despite reported H7f functional checks, the source still suppresses operating-state reconciliation during active recording and custom stimulus playback. Do not promise continuous preset synchronisation in these states.
- The separate [V2.5 acquisition benchmark](../V2-M2.5-acquisition-acceptance.md) is not a measurement of this target. No new high-speed optimisation is planned. The optional buzzer switch remains disabled by default.
- The electrical gate above remains unresolved. Final commit-based builds, artifact traceability and Linux/macOS qualification are pending.

## Historical migration record (M1–M2)

The following sections preserve the earlier development history, including then-pending checks and superseded optical constants. They are not current configuration instructions. The current H7 configuration above supersedes the earlier candidate values and functional acceptance status.

M1A: source initialisation. M1B: hardware definitions and user settings completed. M1C: logical ADC acquisition and all U2/U3 input consumers migrated. M1D: native DAC abstraction and provisional electrical calibration implemented. M1E: peripheral initialisation and minimum indicator integration implemented. M1F: UART transport implemented. M1G: both targets compiled successfully without reported warnings; temporary compile gate retired. M2: physical bring-up pending. Subsequent phases cover hardware bring-up, full indicators and physical mode selection, diagnostics, current clamp, connectivity, voltage clamp, STP/pharmacology, GUI and release regression. Scientific solver algorithms remain unchanged; M2.1 corrected GUI modem-line handling. No measured analogue calibration or RGB electrical validation is claimed.

### M1B board definitions

- Mapping source: V2.2c netlist (representative of v2.0–v2.4, as confirmed by the maintainer); RGB operation follows the archived legacy driver and maintainer observations.
- ADC1 (U2) CH0–6: patch, Syn1 gain, Syn2 gain, photodiode gain, stimulus strength, stimulus frequency, noise.
- ADC2 (U3) CH0–3: Syn1 Vm, Syn2 Vm, photodiode signal, Current-In. Unused channels are deliberately not exposed.
- Native DAC GPIO25/26, nominal code range 0–255, stimulus neutral 128, symmetric span 127. Actual voltage transfer remains unmeasured.
- The twelve Charlieplexing entries specify source/sink indices into GPIO2, 5, 19, 21. The driver is not implemented yet.
- `enablePhysicalBuzzerButton` is false by default; the legacy mode and buzzer input voltage limitations are not repaired by firmware. GPIO34/35 inputs may float when disconnected.
- No dummy GPIOs are assigned to absent V3 hardware. V3 colour palette, stimulus RGB and physical LED button dependencies were removed in M1E. The temporary build guard used during adaptation has been retired after M1G.


### M1C analogue input abstraction

`AnalogIO_functions.h` owns the logical ADC read and converter-start calls. All eleven input identifiers select the correct MCP3208 and channel via `Hardware_settings.h`. Potentiometer startup and runtime sampling, photodiode baseline and live observations, synaptic Vm and Current-In calibration/arming/measurement now use this interface. `SynapseConfig` stores logical Vm and gain-input identifiers rather than bare channel numbers. The potentiometer helper preserves one observation per ordinary update and three consecutive observations on an invalidated-filter handover; ownership and filter equations are unchanged. The ADC initialization call remains at the original position after SPI setup. ADC observations remain raw counts: revision-specific nominal scaling is now in Hardware_calibration.h (M1D); measured calibration is pending. Full-sketch compilation passed M1G; hardware acceptance remains pending.


### M1D analogue outputs and provisional calibration

- `AnalogIO::write(AnalogOutput, code)` saturates signed input before narrowing and calls native ESP32 `dacWrite` on GPIO25 (Vm) or GPIO26 (stimulus). Stimulus starts at code 128; axon Vm is rendered at the inherited setup point. No external DAC SPI chip select or driver remains in the acquisition/output path.
- Vm endpoints remain -110 and +100 model mV, corresponding to DAC codes 0 and 255; signed stimulus uses codes 1..255 around 128. Telemetry and waveform timing/filtering remain unchanged.
- `Hardware_calibration.h` separates raw ADC counts and electrical assumptions from scientific parameters. Incoming analogue signals provisionally occupy 0..3.3 V with a 5 V ADC reference. Synaptic Vm decoding uses that range (retains inherited extrapolation outside the range). The old legacy 2670-count high endpoint is not a verified transfer measurement.
- Current-In zero is derived from the nominal voltage of DAC code 128, and span from 127 DAC codes converted into receiver ADC counts. V3 physical-voltage equivalents of dead zone, stability window and CC gain are retained. The VC denominator is explicitly an ADC span, independent of DAC resolution. Zero learning, filter coefficients, arming and the 70 mV cap are unchanged. Dead-zone subtraction means full nominal input does not necessarily reach the cap.
- Photodiode normalisation preserves the V3 400-count / 3.3 V equivalent voltage change; the different direct V2 sensor circuit has not been optically characterised. Increasing-count polarity follows the archived firmware. Baseline subtraction, signed gain, adaptation and recovery are preserved, not the old V2 direct-current formula.
- Nominal transfer constants do not imply measured DAC output voltage, mixed-board compatibility or electrical safety. Verify zero, endpoints, polarity, loading and optical response during M2/M5/M6. The original 5 V boards remain electrically unvalidated. Both targets retain their board/core configuration checks.


### M1E hardware initialisation and indicators

- GPIO startup requests buzzer and axon TTL LOW, optical PWM zero, RGB power zero and cathodes HIGH. The legacy RGB topology is an observed functional mapping, not a verified electrical schematic. Two PWM outputs use the inherited 20 kHz carrier and 10-bit resolution; startup attachment/zero fault masks cover only these outputs (bits 0 and 6). API success does not prove electrical behaviour.
- Vm brightness retains the V3 inverse CIE L* transfer and fixed red colour; actual CC events request white at full power. LED1/LED0 govern this RGB indicator only. Disabled rendering retries zero-duty requests. Optical stimulus and scientific output are independent. BZ1/BZ0 and the optional externally pulled-down buzzer button share the enable flag. The optional switch is not configured or sampled by default.
- The four Charlieplex lines start high-impedance and GPIO39 is configured as INPUT, using its external pull-down. Physical preset cycling, display synchronisation and the complete Charlieplex driver are deferred to M3. No mode LEDs are driven in M1E.
- Existing startup calibration and model scheduling are retained. UART startup/checks have been adapted in M1F. Both targets retain their board/core configuration checks. Boot-strap levels, actual RGB wiring/current limiting and legacy 5 V logic interfaces remain unverified; no upload or powered acceptance is claimed.


### M1F UART transport

- UART0 uses GPIO3 RX / GPIO1 TX through the DevKitC USB-to-UART bridge, 500000 baud, 8N1; Arduino-ESP32 3.3.12, original dual-core ESP32 and Arduino core 1 are required for initial acceptance. RX buffer 1024 bytes; TX ring disabled. The FIFO is used directly via `uart_tx_chars` after a capacity check. The model loop and synchronous handlers are the sole TX producer; select Core Debug Level: None (enforced when CORE_DEBUG_LEVEL is defined) and do not use Serial.print or concurrent UART0 writers. This avoids waiting for FIFO space, not every possible mutex or scheduling delay. No retry or flush of a partial frame is attempted.
- Standard samples (18 bytes) and extended VC samples (20 bytes) consume 360 and 400 us on the wire. DT accepts 500..1000000 us, keeping 2000/1000/500 us GUI speeds (x0.05/x0.1/x0.2); smaller periods are silently rejected like other invalid DT commands. Model dt stays 0.1 ms. At 500 us, sample-only occupancy is 72%/80%; status bursts, command processing and catch-up can still cause drops. Real throughput must be measured.
- All sample and status frames use whole-frame capacity admission. BDG v1 remains 93 bytes with the same eleven counters; the sample-zero field is total zero-byte admission (actual zero return plus capacity skips, saturated). Separate sample capacity skips remain internally available. Status skips retain their dedicated field. Full admission is not host delivery; the GUI's existing zero-byte-write label should be clarified at GUI integration. No packet layout or command identifier changes.
- The exact transport and submission headers passed host C++17 tests with mocked Arduino/IDF APIs: UART initialisation, period limits, zero/full/short writes, whole-frame capacity skips, saturated diagnostic totals and failed initialisation. This does not compile the complete sketch against the ESP32 core. The M1G temporary compile-check flag has been retired after successful compilation. No upload, UART throughput measurement or hardware acceptance is claimed. The legacy 5 V board electrical limitation remains unresolved.


### M1G compilation acceptance

The active dependency audit identifies only the bundled `MCP_ADC` 0.5.1 and `SerialCommand Advanced` 1.0.0 outside the Arduino-ESP32 core. Wi-Fi is not included; MCP_DAC and Gaussian are not needed for this target. Compile against Arduino-ESP32 3.3.12, FQBN `esp32:esp32:esp32` (ESP32 Dev Module), dual core, Arduino core 1, Core Debug Level None. From the repository root in PowerShell:

```powershell
& .\Firmware\compile-v2.ps1 -Target 'Spikeling_V2'
```

Omit `-Target` to compile both targets (V2.5 first). The script locates Arduino CLI or accepts `-ArduinoCli`, requires the pinned core, and selects the two bundled libraries explicitly. It compiles into a fresh temporary output root, records complete per-target logs and exit status, and never invokes upload. Use `-ConfigFile` if a non-default Arduino CLI configuration is needed. The script no longer needs the temporary `SPIKELING_V2_COMPILE_CHECK` definition. Both targets passed compilation on the maintainer's Windows toolchain; actual selected-library paths were not shown in the supplied summaries (the script explicitly selects the bundled copies). Use `-VerboseCompiler` to collect detailed library resolution and build options. Hardware acceptance remains a separate phase.


### M1G first compiler result

The maintainer's Windows Arduino CLI 1.6.0 build of commit `53069a9`, using Arduino-ESP32 3.3.12 and the compile-only script, exited successfully (0) for both targets. This target reported 386635 / 1310720 bytes of program storage and 24296 / 327680 bytes of global-variable memory. The two reported warnings were deprecated volatile increments in `spike_io::captureEdge`. M1G warning cleanup replaces those increments with explicit read/add/assignment under the same ISR lock, preserving the saturation conditions and volatile fields. These memory figures apply to the first successful build, not a measured rebuild of the cleanup. A second compile check was required before lifting the ordinary-build guard. No hardware upload or acceptance has occurred.


### M1G final compiler result

The maintainer reported a second successful clean compilation after the warning correction (baseline `83b79eb`). Arduino CLI 1.6.0; Arduino-ESP32 3.3.12; FQBN `esp32:esp32:esp32`. Both exits were 0, with no reported compiler errors or warnings. This target: 386635 / 1310720 bytes program storage, 24296 / 327680 bytes global-variable memory. The finalisation changes remove only the temporary compile gate from the entry points, update comments/documentation and remove the now-unnecessary flag from the compile script; the accepted executable firmware logic is unchanged. Recompile this checkout before hardware acceptance. No firmware upload, measured electrical calibration or functional acceptance is claimed. See [M2 bring-up](../V2-M2-bring-up.md).


### M2.1a — V2.2 physical-control corrective acceptance

The maintainer reported E1–E14 PASS on V2.2 after GUI commit `57c8bf3` (DTR deasserted for USB-UART bridges). Physical and host control handovers, initial traces, patch/noise/stimulus potentiometers, both synaptic gain controls, basic optical response, standalone controls after disconnect and five reconnect cycles passed. This establishes functional recovery, not electrical compliance of the nominal 5 V interfaces. The photodiode response remained too weak to elicit an action potential at maximum gain; sensitivity acceptance is separate and pending. The GUI log showed positive physical optical gain 10.81807 with zero patch, noise and synaptic gains in the final segment. Raw optical counts and optical current were not reported.

### M2.2 — Provisional optical sensitivity correction (V2 only)

The M1D normalisation was 264 counts at the nominal 5 V ADC reference, giving an unadapted slope of 10/264 = 0.037879 model-current units per above-baseline count per unit gain. The archived V2.4 implementation used 1/0.5 = 2 units/count/gain (unrectified raw average), and the later V2.5 archive used 0.25 units/count/gain. Select a provisional 40-count normalisation for the V2.0–V2.4 target, matching the latter slope before saturation, a 6.6-fold sensitivity increase. Keep the 10-unit full-scale current per unit gain, signed gain mapping, startup baseline subtraction, moving average, saturation and adaptation/recovery unchanged. V2.5 and V3 calibration remain unchanged. The new value is a conservative legacy-derived candidate, not a measured optical calibration. Recompile and review optical response after electrical preflight; compare reproducible brief illumination changes, positive/negative gain, zero gain, adaptation and recovery. No new firmware compilation or physical acceptance is claimed. If inadequate or excessive, measure raw optical baseline and illuminated counts before further adjustment. The original 5 V electrical gate remains unresolved.


### M2.2a — V2.2 optical sensitivity refinement

The maintainer reported F1–F10 PASS at commit `a66f062` (40-count optical normalisation), including compilation/upload, zero/positive/negative gain response, action-potential generation, GUI gain ownership and return to physical control, adaptation/recovery and other physical-control regression. The reported gain ranged from -10.83028 to +10.82418 physically, and -10 to +10 via the GUI. At the maintainer's request for a modest further sensitivity increase, reduce the V2-only normalisation threshold to 30 counts. Before saturation and adaptation, the slope increases from 10/40 to 10/30 model-current units per above-baseline count per unit gain (+33.3%; 8.8 times the original M1D slope). The ideal 5 V-reference displacement at full normalisation decreases from about 48.8 mV to 36.6 mV. Baseline subtraction, gain mapping, adaptation/recovery settings, moving average and maximum current are unchanged. Lowering the threshold also increases sensitivity to ADC noise and ambient-light variations; verify low-light response, stable ambient behaviour, useful gain range and adaptation/recovery again. The 30-count candidate has not yet been compiled or accepted on hardware; the 40-count configuration remains a validated functional fallback. V2.5 and V3 are unchanged. Raw optical counts remain unmeasured, and legacy 5 V electrical acceptance is still unresolved.


### M2.2b — Selected V2 optical sensitivity

The maintainer selected `photodiode_full_counts = 20.0f` after comparing the archived V2.4 (2 units/count/gain, no baseline subtraction or normalisation cap) and V2.5 (0.25 units/count/gain, adaptation disabled in the archived runtime) implementations. The modern unadapted, unsaturated slope is now 10/20 = 0.5 units/count/gain: +50% over 30 counts and 13.2 times the initial 264-count M1D slope. At a nominal 5 V reference the normalisation cap is reached at about 24.4 mV above the startup baseline. Maximum current, gain mapping, averaging, baseline subtraction and adaptation/recovery are unchanged. The 40-count build has documented F1–F10 acceptance; the 30-count build was followed by a request for higher sensitivity, not a recorded G1–G7 acceptance. The 20-count setting is selected, not yet compiled or hardware-validated. Recheck low-light response, ambient stability and progressive gain adjustment before declaring the final optical calibration accepted. V2.5/V3 are unchanged; measured optical calibration and legacy 5 V electrical compliance remain pending.


### M2.3 — Automated connection-state regression

The full GUI run at `c43006a` completed with 303 passed, 7 failed, 5 skipped and 112 subtests passed. The failures were in emulator forwarding, extracellular session UI, neuron import and tutorial appearance tests, not the serial modem-line or connection-state tests. The maintainer subsequently reported all eight requested targeted tests passing at the test-maintenance baseline `1ba735e` (seven previously failed cases plus the adjacent emulator pacing case). The full suite was not rerun after that maintenance commit. This records targeted software regression acceptance only: the H1–H12 physical regression and the 20-count optical retest have not been explicitly reported. Proceed with source-level M2.4 preparation and consolidate pending hardware checks in the [V2.2 analogue calibration procedure](../V2-M2.4-analogue-calibration.md). No runtime or calibration constants are changed in this documentation step. The original 5 V electrical gate remains unresolved.

Original rights-cleared documentation prose is licensed under [CC BY-SA 4.0](../../LICENSES/CC-BY-SA-4.0.txt); firmware source and dependencies retain their applicable licences. See the [repository licensing policy](../../Governance/LICENSING.md).
