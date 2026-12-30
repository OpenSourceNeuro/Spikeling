<a name="spikeling_v25--pcb-v25"></a>

# Spikeling_V2.5 — development firmware target

> **M2.5 acquisition and communication acceptance recorded (2026-12-02).** This remains development firmware, not a released or electrically validated build. This is the maintained repository guide; the versioned source-only packet retains its original documentation and checksums. The V2.5 through-hole design has never been manufactured, sold or used; its intended controller is ESP32-WROOM-32. The original [M2.5 acceptance record](../V2-M2.5-acquisition-acceptance.md) remains unchanged, but its actual physical test-board revision is unconfirmed. Its V2.5 configuration label is not acceptance of a manufactured V2.5 through-hole board. The [M2 preflight](../V2-M2-bring-up.md) is a reference for separately authorised future bring-up, not permission to power or upload to unremediated original V2 boards. See [hardware development status and restrictions](../../Hardware/#hardware-status-and-electrical-restrictions).

## Provenance

- Source: [Spikeling V3 at `d0414d929ed1`](https://github.com/OpenSourceNeuro/Spikeling/tree/d0414d929ed159027a60d3016fe23f8c4a1a94f5/Firmware/Spikeling_V3)
- Source commit: `d0414d929ed159027a60d3016fe23f8c4a1a94f5`
- Scientific modules and protocol copied unchanged. The V3 entry point was adapted to each target; the temporary M1A–M1G compile guard has been retired. V3's native USB branding `build_opt.h` is intentionally omitted. See the [V3 architecture reference](../Spikeling_V3/README.md) for inherited code; it is not a V2 hardware specification.
- Original V2.5 firmware: [archived sketch](../../Documentation/Archives/Spikeling%20v2.5/Firmware/Spikeling_V2.5/).

<a name="hardware-target-m25-acquisition-acceptance-broader-qualification-pending"></a>

## Historical firmware-target mapping (not the final V2.5 through-hole design)

| Item | Specification |
| --- | --- |
| PCB target label | V2.5 development target; physical test-board revision unconfirmed |
| Processor / board | ESP32-WROOM-32 / ESP32 Dev Module |
| Peripheral supply and ADC reference | 3.3 V nominal |
| Acquisition | Two MCP3208, 12 bit |
| Output | ESP32 internal DACs, 8 bit; Vm GPIO25, stimulus GPIO26 |
| SPI | SCK 18, MOSI 32, MISO 33, CS 0 / 4 |
| Synaptic TTL input | GPIO35 / GPIO34 |
| Axon TTL / optical PWM | GPIO15 / GPIO22 |
| Mode button | GPIO39, first 12 presets |
| Mode LEDs | GPIO2, 5, 19, 21; 12 Charlieplexed LEDs |
| Buzzer | GPIO13; optional physical button GPIO16, disabled by default |
| Vm LED | Legacy drive on GPIO27, 14, 12; red Vm and white spike; actual topology still to verify |
| Photodiode | SFH 203 P (RS 654-8671) |
| Transport | USB-to-UART, 500000 baud |

## Current migration status

The original V2.0–V2.4 migration is a separate target. Its H2/H5/H6/H7 corrections are not automatically applied to V2.5; the H8f.1 audit found no V2.5 source changes from that migration. H8d reported successful compilation, not a new V2.5 hardware qualification.

M2.5 records 129 reported functional checks across speed selection, rollback, CC/VC, GUI commands and sustained acquisition/recording. The buffered ADC optimisation was rejected following physical-control regression, and the original acquisition path was restored. The nominal CC rates measured on the historically reported restored configuration (actual physical test-board revision unconfirmed) were 500.032, 1000.046 and 1789.481 samples/s at x0.05, x0.10 and x0.20. The highest speed is best-effort; do not transfer these results to original V2 or V3 hardware. Broader electrical verification, calibration, physical preset/indicator qualification and public release qualification are separate.

## Historical migration record (M1)

The following M1 sections preserve the early development history and then-pending acceptance status. They do not supersede the later M2.5 evidence above.

M1A: source initialisation. M1B: hardware definitions and user settings completed. M1C: logical ADC acquisition and all U2/U3 input consumers migrated. M1D: native DAC abstraction and provisional electrical calibration implemented. M1E: peripheral initialisation and minimum indicator integration implemented. M1F: UART transport implemented. M1G: both targets compiled successfully without reported warnings; temporary compile gate retired. M2: physical bring-up pending. Subsequent phases cover hardware bring-up, full indicators and physical mode selection, diagnostics, current clamp, connectivity, voltage clamp, STP/pharmacology, GUI and release regression. No scientific algorithms or GUI code have been changed. No measured analogue calibration or RGB electrical validation is claimed.

### M1B board definitions

- Mapping source: V2.5 netlist; RGB operation follows the archived legacy driver and maintainer observations.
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
- `Hardware_calibration.h` separates raw ADC counts and electrical assumptions from scientific parameters. Incoming analogue signals provisionally occupy 0..3.3 V with a 3.3 V ADC reference. Synaptic Vm decoding uses that range (retains inherited extrapolation outside the range). The old legacy 2670-count high endpoint is not a verified transfer measurement.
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
& .\Firmware\compile-v2.ps1 -Target 'Spikeling_V2.5'
```

Omit `-Target` to compile both targets (V2.5 first). The script locates Arduino CLI or accepts `-ArduinoCli`, requires the pinned core, and selects the two bundled libraries explicitly. It compiles into a fresh temporary output root, records complete per-target logs and exit status, and never invokes upload. Use `-ConfigFile` if a non-default Arduino CLI configuration is needed. The script no longer needs the temporary `SPIKELING_V2_COMPILE_CHECK` definition. Both targets passed compilation on the maintainer's Windows toolchain; actual selected-library paths were not shown in the supplied summaries (the script explicitly selects the bundled copies). Use `-VerboseCompiler` to collect detailed library resolution and build options. Hardware acceptance remains a separate phase.


### M1G first compiler result

The maintainer's Windows Arduino CLI 1.6.0 build of commit `53069a9`, using Arduino-ESP32 3.3.12 and the compile-only script, exited successfully (0) for both targets. This target reported 386623 / 1310720 bytes of program storage and 24296 / 327680 bytes of global-variable memory. The two reported warnings were deprecated volatile increments in `spike_io::captureEdge`. M1G warning cleanup replaces those increments with explicit read/add/assignment under the same ISR lock, preserving the saturation conditions and volatile fields. These memory figures apply to the first successful build, not a measured rebuild of the cleanup. A second compile check was required before lifting the ordinary-build guard. No hardware upload or acceptance has occurred.


### M1G final compiler result

The maintainer reported a second successful clean compilation after the warning correction (baseline `83b79eb`). Arduino CLI 1.6.0; Arduino-ESP32 3.3.12; FQBN `esp32:esp32:esp32`. Both exits were 0, with no reported compiler errors or warnings. This target: 386623 / 1310720 bytes program storage, 24296 / 327680 bytes global-variable memory. The finalisation changes remove only the temporary compile gate from the entry points, update comments/documentation and remove the now-unnecessary flag from the compile script; the accepted executable firmware logic is unchanged. Recompile this checkout before hardware acceptance. No firmware upload, measured electrical calibration or functional acceptance is claimed. See [M2 bring-up](../V2-M2-bring-up.md).

Original rights-cleared documentation prose is licensed under [CC BY-SA 4.0](../../LICENSES/CC-BY-SA-4.0.txt); firmware source and dependencies retain their applicable licences. See the [repository licensing policy](../../Governance/LICENSING.md).
