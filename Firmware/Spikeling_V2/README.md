# Spikeling_V2 — PCB V2.0–V2.4

> **Development only (V2-M1A). Do not compile or flash this sketch.** The entry point deliberately rejects all builds until the hardware and UART adaptation phases are complete. All inherited V3 pin mappings, USB setup and output drivers are still placeholders for migration, not the target configuration.

## Provenance

- Source: [Spikeling V3 at `d0414d929ed1`](https://github.com/OpenSourceNeuro/Spikeling/tree/d0414d929ed159027a60d3016fe23f8c4a1a94f5/Firmware/Spikeling_V3)
- Source commit: `d0414d929ed159027a60d3016fe23f8c4a1a94f5`
- Scientific modules and protocol copied unchanged. The V3 entry point is retained with a blocking preprocessor guard and target-specific filename. V3's native USB branding `build_opt.h` is intentionally omitted. See the [V3 architecture reference](../Spikeling_V3/README.md) for inherited code; it is not a V2 hardware specification.
- Original V2.5 firmware: [archived sketch](../../Documentation/Archives/Spikeling%20v2.5/Firmware/Spikeling_V2.5/).

## Intended hardware target (not yet implemented)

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
| Transport | USB-to-UART, provisional 500000 baud |

The common implementation will be propagated from V2.5 with board-specific settings and calibration. **Electrical limitation:** the original 5 V MCP3208 SPI and mode/button wiring are outside guaranteed ESP32 logic/input specifications. Historical operation does not establish electrical compliance. Compilation support is not electrical validation; do not perform powered hardware acceptance without resolving the interface.

## Migration status

M1A: source initialisation only. M1B–M1F: GPIO and hardware settings, ADC/DAC and calibration, peripheral initialisation, UART transport. M1G: compile both targets. Subsequent phases cover hardware bring-up, indicators and physical mode selection, diagnostics, current clamp, connectivity, voltage clamp, STP/pharmacology, GUI and release regression. No scientific changes or GUI changes in M1A. No measured analogue calibration or RGB electrical validation is claimed.
