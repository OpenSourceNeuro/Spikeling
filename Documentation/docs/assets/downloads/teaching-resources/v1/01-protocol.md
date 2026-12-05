# Experimental protocol planning sheet

Module / protocol ID: __________  Revision: __________  Date: __________

Group or station code: __________  Intended pathway (board / emulator / prepared data / independent numerical exercise): __________

## Before formal acquisition

| Field | Planned specification |
| --- | --- |
| Testable question | |
| Prediction and competing prediction | |
| Independent variable, actual control, units and levels | |
| Dependent variable, units, operational definition | |
| Reference, preset, clamp mode and initial state | |
| Effective control ownership and unrelated drives | |
| Noise, speed, geometry, processing and other controlled conditions | |
| Board revision, firmware, GUI/build, environment and accessories | |
| Observation clock and timebase evidence (EPH-04 if applicable) | |
| Number of attempted repeats per condition; experimental unit | |
| Condition order/randomisation, recovery and stop rule | |
| Acquisition channels, marker, filename and companions | |
| Eligibility, gaps, missing data and exclusion rules | |
| Detector/feature rule, fixed analysis windows and comparison direction | |
| Planned descriptive summary/uncertainty and contributor counts | |
| Safety, accessibility and fallback | |

Record the actual revision of this plan before the formal series. If exploratory settings are adjusted, distinguish those runs from the formal test and retain a revision history. Time is model time unless independently specified; do not substitute wall-clock elapsed time for model timing.

## Execution

1. Commission the applicable station and verify input delivery and a suitable reference. For prepared data, record source identity and eligibility instead.
2. Record planned and actual conditions. Perform the intervention, observe, recover and repeat as specified. Preserve failures and unexpected outcomes.
3. Stop/finalise before disconnecting. Preserve original acquisition and companions and reopen with the appropriate reader.
4. Log every attempted trial and assess eligibility before calculating the planned endpoint. Use `trial-log.csv` or the observation sheet.

## After acquisition

Actual deviations and reason: __________________________________________

Reference/recovery evidence and acquisition IDs: _______________________

Valid and excluded trial counts (by condition): _________________________

Result, units and uncertainty/limitations: ______________________________

How does the observation constrain the prediction and alternatives? ______

What is model behaviour, what is instrument representation, and what is not supported as a biological claim? ______________________________________

Local readiness status and evidence: ____________________________________
