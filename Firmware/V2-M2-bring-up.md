# V2-M2 — Controlled V2.5 hardware bring-up

Status: pending physical acceptance. M1G compilation of both targets passed, with no reported warnings, at the warning-cleanup baseline `83b79eb`. The current checkout should be recompiled without the retired compile-only flag. This procedure is for V2.5 only; no tests are assumed passed.

**Electrical gate:** original V2.0–V2.4 boards have nominal 5 V ADC and button interfaces which exceed or do not guarantee the relevant ESP32 logic specifications. Do not power or upload on those assemblies pending remediation and electrical review. V2.5 uses nominal 3.3 V ADC rails, but fitted RGB wiring/current limiting and boot-strap loading are unresolved. Do not energise an assembled board with an unverified RGB current path. If needed, first test the removable ESP32 DevKitC separately from the PCB. Never change wiring while powered. This equipment is not for use on living subjects.

## A — Preflight and recovery (unpowered)

| ID | Check | Evidence / condition |
| --- | --- | --- |
| A1 | Identify revision | Confirm PCB V2.5, original ESP32-WROOM-32, not S3. |
| A2 | Electrical inspection | Confirm board-matched 3.3 V ADC and button wiring against actual assembly; verify no 5 V applied to ESP32 inputs. |
| A3 | RGB verification | Confirm fitted LED pinout, actual common-anode/cathode paths and safe current limiting on every driven path, including white. If unresolved, keep LED electrically disconnected or test only the isolated module. |
| A4 | Recovery | Retain known-good board-matched legacy source or verified binary, toolchain and settings. Do not overwrite the archive. |
| A5 | Compile | Run `Firmware/compile-v2.ps1 -Target Spikeling_V2.5 -VerboseCompiler`; record commit, library paths, options, warnings and memory. |

Proceed to B only after electrical preflight for the hardware being energised. Module-only tests do not establish PCB acceptance.

## B — Controlled initial upload and connection

Start with no TRS interconnections, no external stimulus, stable ambient light and the intended neutral input. Use a known-good data USB cable and an appropriate current-limited test supply arrangement where practical; avoid multiple power sources. Close GUI and serial monitors before upload. Select ESP32 Dev Module, core 3.3.12, original dual core / Arduino core 1, Core Debug Level None. Use the matching V2.5 sketch only. Record actual flash settings and port. After upload, open the desktop GUI and explicitly connect at 500000 baud. Do not use a text Serial Monitor to interpret binary telemetry.

| ID | Check | Evidence / condition |
| --- | --- | --- |
| B1 | Upload | Successful upload to matching V2.5, no reset loop, port enumerates. |
| B2 | Basic connection | GUI connects, receives plausible changing data, no hang. |
| B3 | Default cadence | 2000 us wall period / x0.05; initial stable acquisition. |
| B4 | Disconnect/reconnect | Five manual cycles, no unexpected GUI freeze or state changes. |
| B5 | Restart | Disconnect, power cycle, reconnect; initial state restored and streaming resumes. |
| B6 | Unconnected input | Check unexplained synaptic events or unstable Current-In with no cables. If floating inputs or anomalies occur, report them; do not assume pass. |

Stop if excessive heating, abnormal current, unstable rail, reset loop or unsafe voltage is observed. Disconnect power before investigating.

## C — Basic signals and measurement

Only after A and B on the actual assembled board. For measurement, use a high-impedance meter or oscilloscope with verified common ground; do not inject voltage into output jacks or short TRS contacts. Observe polarity and record actual readings rather than imposing nominal endpoints as measured results.

| ID | Check | Evidence / condition |
| --- | --- | --- |
| C1 | ADC/knob sweep | Individually test seven physical potentiometers with corresponding GUI overrides off. Record range, monotonicity and unwanted coupling. |
| C2 | Axon output | Vm at J1 ring relative to sleeve, TTL at tip. Check analogue response and TTL correspondence to CC action potentials. |
| C3 | Stimulus neutral | J5 ring voltage at zero command (ideal DAC code 128, about 1.66 V; actual offset is to be measured). |
| C4 | Stimulus endpoints | Sustained known negative and positive analogue commands, measure J5 ring relative to sleeve (ideal codes 1 and 255); record actual min/mid/max. Use an oscilloscope if waveform is not held steady. |
| C5 | Optical output | Optical stimulus PWM at J5 tip; positive active stimulus only. |
| C6 | Photodiode | Baseline in stable ambient light; controlled light change, gain response and return. |
| C7 | Indicator inactivity | Mode LEDs remain off (M3 deferred); LED/buzzer GUI disable requests respected. RGB colour and current acceptance only after A3; otherwise mark deferred. |

Do not connect two boards yet. A measured DAC/ADC calibration fixture, synapse/Current-In loopbacks, detailed CC/VC scientific checks and fastest-speed throughput acceptance belong to subsequent stages. Nominal 0–3.3 V transfer in Hardware_calibration.h is not measured. Current-In zero is learned only near neutral, and an unplugged input is not automatically a valid neutral reference.

## Return the results

Record each A/B/C ID as PASS, FAIL, PENDING or N/A with a reason; identify the physical board, commit, compiler and GUI version. For C3–C4 include actual voltages, and for B2–B5 include observed behaviour. Stop at a failed electrical gate rather than proceeding to powered checks. If an issue requires firmware changes, keep the same board and test conditions and repeat the affected checks. M3 physical mode cycling and full Charlieplexing driver are intentionally not implemented yet.
