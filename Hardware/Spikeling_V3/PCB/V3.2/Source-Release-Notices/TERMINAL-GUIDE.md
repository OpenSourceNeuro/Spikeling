# Terminal guide — Spikeling V3.2 PCB

These are **recorded design connections**, not a new verification of supplier pin numbering, device polarity, schematic electrical pin types, or procurement. The seven adjusted symbols are independent functional graphics. No schematic pins, wire endpoints, names, pin types or PCB connections were changed. For the other five families this guide supplies additional role identification without changing their graphics.

## D10 — BAT54S

Existing A/K labels retained; pin 3 is the signal junction in this design. See exact historical supplier reference for procurement confirmation.

| Ref | Terminal-to-net correspondence | Recorded supplier/MPN |
|---|---|---|
| D6 | 1 → GNDA, 2 → +3.3VA, 3 → SynapseIn1 | BAT54S / C916425 |
| D7 | 1 → GNDA, 2 → +3.3VA, 3 → Synapse1_Spike | BAT54S / C916425 |
| D9 | 1 → GNDA, 2 → +3.3VA, 3 → SynapseIn2 | BAT54S / C916425 |
| D10 | 1 → GNDA, 2 → +3.3VA, 3 → Synapse2_Spike | BAT54S / C916425 |
| D12 | 1 → GNDA, 2 → +3.3VA, 3 → CurrentInput | BAT54S / C916425 |
| D19 | 1 → GNDA, 2 → +3.3VA, 3 → OscilloscopeStimulus | BAT54S / C916425 |

## SW1 — K3-1260D-L1

Slide switch; pin 1 Boost_In, pin 2 Cell+, pin 3 unconnected in the recorded design. No new assertion about contact operation.

| Ref | Terminal-to-net correspondence | Recorded supplier/MPN |
|---|---|---|
| SW1 | 1 → Boost_In, 2 → Cell+, 3 → unconnected-(SW1-Pad3) | K3-1260D-L1 / C92657 |

## B1 — 4kHz

4 kHz buzzer. Numeric terminals and design nets shown; no inferred polarity or internal topology.

| Ref | Terminal-to-net correspondence | Recorded supplier/MPN |
|---|---|---|
| B1 | 1 → Net-(B1-Pad1), 2 → GNDD |  / C7421651 |

## U13 — OPA380AIDGKR

OPA380: NC 1, 5 and 8 (TI data sheet). Outline now meets all existing terminals.

| Ref | Terminal-to-net correspondence | Recorded supplier/MPN |
|---|---|---|
| U13 | 1 → unconnected-(U13-NC-Pad1), 2 → Net-(D13-C), 3 → GNDA, 4 → GNDA, 5 → unconnected-(U13-NC-Pad5), 6 → Net-(U13-OUT), 7 → +3.3VA, 8 → unconnected-(U13-NC-Pad8) | OPA380AIDGKR / C2057355 |

## SW2 — Tactile Button, 160gf

Momentary tactile button. Existing A/B pin names and original pin types retained.

| Ref | Terminal-to-net correspondence | Recorded supplier/MPN |
|---|---|---|
| SW2 | 1 → Net-(SW2-A), 2 → GNDD | TS-1088-AR02016 / C720477 |

## D2 — Red

Red LEDs; pin 1 connects to the relevant ground, pin 2 to the series branch. Exact part pin-to-physical-polarity must be checked before assembly.

| Ref | Terminal-to-net correspondence | Recorded supplier/MPN |
|---|---|---|
| D2 | 1 → GNDD, 2 → Net-(D2-Pad2) | KT-0603R / C2286 |
| D3 | 1 → GNDA, 2 → Net-(D3-Pad2) | KT-0603R / C2286 |

## D4 — Yellow

Yellow LED; pin 1 connects to Q3 drain, pin 2 to series branch. Exact part pin-to-physical-polarity must be checked before assembly.

| Ref | Terminal-to-net correspondence | Recorded supplier/MPN |
|---|---|---|
| D4 | 1 → Net-(Q3-D), 2 → Net-(D4-Pad2) | NCD0603Y2 / C89811 |

## J7 — Oscilloscope Output

Three-terminal TRS oscilloscope output. Terminal-number-to-net mapping below; exact physical tip/ring/sleeve numbering must be verified before fabrication.

| Ref | Terminal-to-net correspondence | Recorded supplier/MPN |
|---|---|---|
| J7 | 1 → GNDA, 2 → Net-(D18-IO2), 3 → SynapseOut | PJ-320B贴片 / C18594 |

## VR1 — 10kΩ

10 kΩ potentiometer, pin 2 signal branch, 1 and 3 supply-side terminals, 4 and 5 CHASSIS-connected. Dividing line groups design connections, not an internal circuit.

| Ref | Terminal-to-net correspondence | Recorded supplier/MPN |
|---|---|---|
| VR1 | 1 → GNDA, 2 → Net-(R47-Pad1), 3 → +3.3VA, 4 → CHASSIS, 5 → CHASSIS | RK09D1130C3C / C470316 |
| VR2 | 1 → GNDA, 2 → Net-(R52-Pad1), 3 → +3.3VA, 4 → CHASSIS, 5 → CHASSIS | RK09D1130C3C / C470316 |
| VR3 | 1 → GNDA, 2 → Net-(R57-Pad1), 3 → +3.3VA, 4 → CHASSIS, 5 → CHASSIS | RK09D1130C3C / C470316 |
| VR4 | 1 → GNDA, 2 → Net-(R60-Pad1), 3 → +3.3VA, 4 → CHASSIS, 5 → CHASSIS | RK09D1130C3C / C470316 |
| VR6 | 1 → GNDA, 2 → Net-(R64-Pad1), 3 → +3.3VA, 4 → CHASSIS, 5 → CHASSIS | RK09D1130C3C / C470316 |
| VR7 | 1 → GNDA, 2 → Net-(R65-Pad1), 3 → +3.3VA, 4 → CHASSIS, 5 → CHASSIS | RK09D1130C3C / C470316 |

## SW3 — SKHHLVA010

Tactile switches; terminals 1 and 2 form the switch circuit, 3 and 4 are connected to CHASSIS. No additional inference about physical housing or contact construction.

| Ref | Terminal-to-net correspondence | Recorded supplier/MPN |
|---|---|---|
| SW3 | 1 → En, 2 → GNDD, 3 → CHASSIS, 4 → CHASSIS | SKHHLVA010 /  C2845277 |
| SW4 | 1 → BuzzerButton, 2 → +3.3V, 3 → CHASSIS, 4 → CHASSIS | SKHHLVA010 /  C2845277 |
| SW5 | 1 → LEDButton, 2 → +3.3V, 3 → CHASSIS, 4 → CHASSIS | SKHHLVA010 /  C2845277 |

## TV1 — SRV05-4-P-T7

Four-line ESD protection; ProTek SRV05-4 documentation places I/O on 1,3,4,6; GND on 2 and REF on 5. Design connectivity below.

| Ref | Terminal-to-net correspondence | Recorded supplier/MPN |
|---|---|---|
| TV1 | 1 → USB_D+, 2 → GNDD, 3 → USB_D-, 4 → CC1, 5 → VBUS_RAW, 6 → CC2 | SRV05-4-P-T7 / C85364 |

## VR5 — 10kΩ

Same connection convention as other 10 kΩ potentiometers; separate historical part. 4 and 5 CHASSIS-connected.

| Ref | Terminal-to-net correspondence | Recorded supplier/MPN |
|---|---|---|
| VR5 | 1 → GNDA, 2 → Net-(R63-Pad1), 3 → +3.3VA, 4 → CHASSIS, 5 → CHASSIS | RK09D1130C2P / C361173 |

## Further references

- OPA380 exact pin table: https://www.ti.com/lit/ds/symlink/opa380.pdf
- ProTek SRV05-4 data sheet (part-family pin map): https://datasheet.octopart.com/SRV05-4-P-T7-Protek-datasheet-8325489.pdf
- Historical exact component data-sheet URLs remain in the native schematic fields.
