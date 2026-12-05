# Specs

This reference separates design information, firmware constants and measured electrical performance. Unless otherwise stated, it describes PCB v3.2 and the V3 firmware at the source baseline linked below. It is not a production acceptance record. See [Revisions](../hardware/revisions.md) before applying it to other boards.

## Electrical specs

| Quantity | Design or firmware value | Interpretation |
| --- | --- | --- |
| Microcontroller | ESP32-S3-WROOM-1-N4 | Production BOM value |
| External ADCs | 2 × MCP3208, 8 channels each | 12-bit codes, 0–4095 |
| External DAC | MCP4922, 2 channels | 12-bit codes, 0–4095 |
| Digital supply | +3.3V | Nominal PCB rail |
| Analogue supply | +3.3VA | Nominal PCB rail, separate regulation |
| DAC references | +3.3VA | Both reference pins connected to the analogue rail in the production netlist |
| USB | USB-C, native USB serial | USB power and communication |
| Signal ground | GNDA | Sleeve connection in the documented signal connector convention |

The PCB uses LM66100 ideal-diode devices on the USB and battery-boost supply paths, a TPS62162 buck regulator for the digital supply and a TPS7A2033 LDO for the analogue supply. The BOM includes MCP73812 charging, BQ29700 protection, FS8205A switching and TPS61200 boost circuitry. Presence of these components does not establish a validated battery configuration, charging current, runtime or safe simultaneous supply behaviour. Use USB for routine initial bring-up.

The nominal converter reference voltage is not an absolute maximum connector rating. Protection and conditioning circuitry, tolerances, output loading and the analogue reference determine actual electrical behaviour. Do not apply a signal outside the verified input range or use these jacks as power outputs.

## Signal representation

### Axonal membrane voltage

The firmware maps model membrane voltage to an unsigned DAC code. For the audited source revision:

| Firmware constant | Value |
| --- | --- |
| `neuron_config::Vm_min` | −110 mV |
| `neuron_config::Vm_max` | +100 mV |
| `neuron_config::Vm_peak` | +30 mV |
| `dac_max` | 4095 |

The output mapping is `round(4095 * clip((Vm + 110) / 210, 0, 1))`. Here `clip` limits the normalised value to 0–1. These are encoding endpoints, not necessarily solver bounds or biological voltage limits. The firmware can substitute the +30 mV marker for a verified spike in current clamp; voltage clamp suppresses spike indication.

| Encoded Vm (mV) | Expected DAC code |
| ---: | ---: |
| −110 | 0 |
| −70 | 780 |
| −30 | 1560 |
| 0 | 2145 |
| +30 | 2730 |
| +100 | 4095 |

For an ideal MCP4922 at unity gain, the voltage at its DAC output is `Vref * code / 4096`. The formula does not establish the voltage at the external connector; measure the complete path. The receiving synaptic ADC decodes the analogue Vm using its configured offsets (both zero at this source revision) and the model encoding endpoints. The separate digital spike input triggers event-driven synaptic responses; an analogue voltage alone is not equivalent to a spike event.

### Stimulus and Current-In

The analogue stimulus encodes a signed percentage command about nominal DAC midscale. The active displacement is rounded from the magnitude in percent times `2047 / 100`; the firmware adds or subtracts it from 2048. Commands in the configured inactive/dead-zone region select neutral rather than a small displacement.

| Signed command | Nominal DAC code |
| ---: | ---: |
| −100% | 1 |
| −50% | 1024 |
| 0% | 2048 |
| +50% | 3072 |
| +100% | 4095 |

A neutral command is not 0 V. With an ideal 3.3 V reference and unity gain, DAC code 2048 corresponds to 1.65 V before output conditioning. Current-In uses a learned ADC zero near code 2048, filtering and a dead zone. The audited firmware has a 273-count nominal dead-zone parameter, a 256-sample startup zero estimate and a runtime acquisition requiring qualifying stable samples spanning 100 ms. These are firmware settings, not measured noise or resolution specifications.

In current clamp, Current-In contributes a signed model current. In voltage clamp, it can contribute a voltage step relative to the holding command rather than a second current contribution. GUI command ownership can supersede hardware control. Model current values are not automatically calibrated amperes, and a stimulus percentage is not a physical current rating.

## Sampling / update rates

| Quantity | Source configuration | Meaning |
| --- | --- | --- |
| Numerical integration interval | 0.1 ms | Model time per numerical step |
| Default requested wall-clock interval | 2000 µs | Nominal 500 model updates/s in real time, if scheduling meets the target |
| Default hardware PWM carrier | 20 kHz | Carrier for indicators and optical stimulus |
| Default PWM resolution | 10 bits | 1024 duty codes, 0–1023 |
| Serial API baud argument | 500000 | Native USB Serial/JTAG does not use a physical UART baud rate |

Numerical model time, actual wall-clock loop timing, ADC conversion throughput, GUI refresh and saved telemetry cadence are different quantities. Do not infer simultaneous sampling, guaranteed real-time rates or usable analogue bandwidth from these defaults. Record board speed, firmware version and the observed sampling interval for an experiment. Current local firmware may differ from the audited snapshot; confirm constants for the version being used.

## Environmental and mechanical

No validated operating temperature range, ingress protection rating, mechanical tolerances, maximum connector loading, battery endurance or electrical accuracy specification is established by this documentation. Consult the design sources and [Mechanical mounting](../hardware/mechanical-mounting.md) for fit checks. Use [Calibration](../hardware/calibration.md) for measurement planning and [Safety and handling](../hardware/safety-and-handling.md) for operating precautions.

## Source evidence

- [Production BOM](https://github.com/OpenSourceNeuro/Spikeling/blob/b8657ae6f069321f6cc683c34aa8d6272b151798/Hardware/PCB/Spikeling%203.2/production/bom.csv) and [IPC netlist](https://github.com/OpenSourceNeuro/Spikeling/blob/b8657ae6f069321f6cc683c34aa8d6272b151798/Hardware/PCB/Spikeling%203.2/production/netlist.ipc): components, nets and reference connections; exports require reconciliation with the editable design.
- [KiCad schematic](https://github.com/OpenSourceNeuro/Spikeling/blob/b8657ae6f069321f6cc683c34aa8d6272b151798/Hardware/PCB/Spikeling%203.2/Spikeling_v3.2.kicad_sch): editable electrical design; consult before wiring external equipment.
- [Hardware settings](https://github.com/OpenSourceNeuro/Spikeling/blob/b8657ae6f069321f6cc683c34aa8d6272b151798/Firmware/Spikeling_V3/Hardware_settings.h), [model settings](https://github.com/OpenSourceNeuro/Spikeling/blob/b8657ae6f069321f6cc683c34aa8d6272b151798/Firmware/Spikeling_V3/Model_settings.h) and [core functions](https://github.com/OpenSourceNeuro/Spikeling/blob/b8657ae6f069321f6cc683c34aa8d6272b151798/Firmware/Spikeling_V3/Core_functions.h): pin assignments, Vm encoding and digital spike behaviour.
- [Stimulus functions](https://github.com/OpenSourceNeuro/Spikeling/blob/b8657ae6f069321f6cc683c34aa8d6272b151798/Firmware/Spikeling_V3/Stimulus_functions.h) and [clamp functions](https://github.com/OpenSourceNeuro/Spikeling/blob/b8657ae6f069321f6cc683c34aa8d6272b151798/Firmware/Spikeling_V3/Clamp_functions.h): bipolar stimulus encoding, Current-In processing and clamp interpretation.
- [General settings](https://github.com/OpenSourceNeuro/Spikeling/blob/b8657ae6f069321f6cc683c34aa8d6272b151798/Firmware/Spikeling_V3/General_settings.h), [hardware initialisation](https://github.com/OpenSourceNeuro/Spikeling/blob/b8657ae6f069321f6cc683c34aa8d6272b151798/Firmware/Spikeling_V3/Hardware_functions.h) and [indicator functions](https://github.com/OpenSourceNeuro/Spikeling/blob/b8657ae6f069321f6cc683c34aa8d6272b151798/Firmware/Spikeling_V3/Indicator_functions.h): timing defaults, USB and PWM configuration.

See also [Pinout and connectors](pinout-and-connectors.md), [Calibration](../hardware/calibration.md) for the complete Current-In transfer function and measurement procedures, and [Hardware overview](../hardware/index.md) for the hardware validation roadmap.
