
/* SPDX-License-Identifier: GPL-3.0-or-later */
#pragma once
#include "Hardware_settings.h"

/**
 * @file Hardware_calibration.h
 * @brief Provisional electrical transfer constants, not measured calibration.
 * Nominal endpoint interpolation uses ADC codes 0..4095 and DAC codes
 * 0..255. Actual offsets, gain, nonlinearity, loading, rail tolerance and
 * optical response require board-specific verification. Firmware cannot
 * correct the legacy 5 V logic hazard.
 */
namespace hardware_calibration {
// Incoming analogue signals are assumed to span 0..3.3 V, including on
// receivers whose MCP3208 reference is nominally 5 V.
inline constexpr float source_nominal_low_mV = 0.0f;
inline constexpr float source_nominal_high_mV = 3300.0f;
inline constexpr float adc_counts_per_mV = float(bits12) / adc_reference_mV;
constexpr float nominalAdcCode(float mV) { return mV * adc_counts_per_mV; }
inline constexpr float synapse_adc_low = nominalAdcCode(source_nominal_low_mV);
inline constexpr float synapse_adc_high = nominalAdcCode(source_nominal_high_mV);

// Match the ideal physical voltage of the 8-bit stimulus codes; do not
// equate a 12-bit ADC displacement to an 8-bit DAC displacement.
inline constexpr float current_in_zero_mV =
    source_nominal_low_mV + (source_nominal_high_mV - source_nominal_low_mV)
    * float(stim_dac_zero) / float(dac_max);
inline constexpr float current_in_span_mV =
    (source_nominal_high_mV - source_nominal_low_mV)
    * float(stim_dac_span) / float(dac_max);
inline constexpr float current_in_nominal_zero_counts = nominalAdcCode(current_in_zero_mV);
inline constexpr float current_in_span_counts = nominalAdcCode(current_in_span_mV);

// Preserve the V3 nominal physical-voltage equivalent of 273-count
// dead zone, 8-count stability window and 0.1 model unit/count CC gain.
inline constexpr float reference_adc_mV = 3300.0f;
inline constexpr float reference_count_ratio = reference_adc_mV / adc_reference_mV;
constexpr uint16_t roundedCount(float value) { return uint16_t(value + 0.5f); }
inline constexpr uint16_t current_in_deadzone_counts =
    roundedCount(float(bits12 / 15) * reference_count_ratio);
inline constexpr uint16_t current_in_stable_delta_counts =
    roundedCount(8.0f * reference_count_ratio);
inline constexpr float current_in_cc_units_per_count = 0.1f / reference_count_ratio;

// M2.2: V2.2 hardware acceptance found weak optical response even at
// maximum positive gain. The archived V2.4 used 1 / 0.5 = 2 model-current
// units/count/gain; the later V2.5 archive used 0.25. Start conservatively
// at the latter slope (10 model-current units / 40 counts / gain).
// This is an empirical candidate, not measured optical calibration.
// Retain increasing-count polarity, baseline subtraction, normalisation
// cap, gain mapping and the modern adaptation/recovery model. V2.5 and V3
// are deliberately unchanged pending their own acceptance.
// M2.2a: 40-count candidate passed F1-F10 on V2.2. At the maintainer's
// request, refine to 30 counts (+33.3% unsaturated slope); retest optical
// response and baseline-noise sensitivity. The saturation cap is unchanged.
// H6/H7: final accepted V2 configuration uses 40 counts and I_full = 40.
// Empirical optical response tuning; not an absolute optical calibration.
inline constexpr float photodiode_full_counts = 40.0f;

static_assert(synapse_adc_low >= 0.0f && synapse_adc_high <= float(bits12) + 0.001f &&
              synapse_adc_high > synapse_adc_low, "Invalid synapse ADC span");
static_assert(current_in_nominal_zero_counts - current_in_span_counts >= 0.0f &&
              current_in_nominal_zero_counts + current_in_span_counts <= float(bits12) + 0.001f,
              "Invalid Current-In calibration span");
static_assert(current_in_deadzone_counts > 0 && current_in_span_counts > current_in_deadzone_counts &&
              current_in_stable_delta_counts > 0 && current_in_stable_delta_counts < current_in_deadzone_counts,
              "Invalid Current-In calibration thresholds");
static_assert(photodiode_full_counts > 0.0f && current_in_cc_units_per_count > 0.0f,
              "Invalid input calibration scale");
} // namespace hardware_calibration
