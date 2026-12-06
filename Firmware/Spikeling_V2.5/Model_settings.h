/* SPDX-License-Identifier: GPL-3.0-or-later */
/** @file Model_settings.h
 * @brief Fixed numerical defaults and model-to-hardware conversion constants.
 * @details Hardware pins and converter resolution belong to Hardware_settings.h;
 *          live values and their owners belong to General_settings.h. These
 *          constants are teaching-model configuration, not measured cell properties.
 *          Model-time quantities use the fixed 0.1 ms integration interval;
 *          physical knob filtering is referenced to wall-clock time instead.
 */
#pragma once

#include <cstdint>
#include "Hardware_settings.h"
#include "AnalogIO_functions.h" // Logical external ADC acquisition.
#include "Hardware_calibration.h" // Provisional electrical transfer constants.

namespace pot_config {
// Physical knob mapping; distinct from the external Current-In dead zone.
inline constexpr int deadzone_counts = bits12 / 15;
inline constexpr int half_range = (bits12 + 1) / 2;

// Reference IIR coefficient at the 2 ms wall-clock interval and output deadbands.
// Hardware initialisation copies these defaults into independent PotFilter instances.
inline constexpr float alpha_pot = 0.20f;
inline constexpr uint16_t deadband_detent = 6;
inline constexpr uint16_t deadband_smooth = 2;

static_assert(deadzone_counts >= 0 && deadzone_counts < half_range,
              "Invalid physical potentiometer dead zone");
} // namespace pot_config

namespace neuron_config {
// Model-time interval, independent of the adjustable wall-clock interval.
// Keep the reference interval in Timing_functions.h independently defined.
inline constexpr uint32_t dt_us = 100;  // Exact model-time tick, independent of wall-clock scheduling.
inline constexpr float dt_ms = dt_us / 1000.0f;
// Shared voltage constants (mV) with distinct roles: Vm_min floors CC state and
// bounds DAC mapping; Vm_max is the upper DAC mapping endpoint, not a CC reset
// or a VC command limit. Vm_peak is the conventional CC reset/rendered peak.
inline constexpr float Vm_min = -110.0f;
inline constexpr float Vm_max = 100.0f;
inline constexpr float Vm_spike = -30.0f;  // Upper endpoint of Vm LED brightness; not a CC event threshold.
inline constexpr float Vm_peak = 30.0f;
static_assert(dt_ms > 0.0f, "Invalid model integration interval");
static_assert(Vm_min < Vm_max, "Invalid analogue voltage span");
} // namespace neuron_config

namespace axon_config {
// Reciprocal of the analogue voltage span (1/mV); preserve float arithmetic.
inline constexpr float Vm_range = 1.0f / (neuron_config::Vm_max - neuron_config::Vm_min);
} // namespace axon_config

namespace noise_config {
// Raw knob displacement to legacy noise amplitude; sigma_per_amp converts the
// effective amplitude to the Gaussian standard deviation in model current units.
inline constexpr float pot_scaling = 1.0f / (bits12/25.0f);
inline constexpr float mean = 0.0f;
inline constexpr float sigma_per_amp = 0.5f;
} // namespace noise_config

namespace photodiode_config {
// Optical gain mapping is independent of the measured dark baseline.
// window_size is in model samples; full_counts is the rectified signal scale
// in ADC counts, and I_full is the corresponding legacy current scale.
inline constexpr float pot_scaling = 1 / (bits12/25.0f);
inline constexpr uint8_t window_size = 10;
static_assert(window_size > 0, "Invalid photodiode moving-average window");
inline constexpr float inv_window_size = 1.0f / window_size;
inline constexpr float full_counts = hardware_calibration::photodiode_full_counts;
inline constexpr float I_full = 10.0f;
inline constexpr float ampMin = 0.0f;
// Per-model-step adaptation and recovery defaults; live coefficients can be
// overridden independently of the physical/host optical gain owner.
inline constexpr float default_decay = 0.001f;
inline constexpr float default_recovery = 0.025f;
} // namespace photodiode_config

/** @brief Immutable wiring and numerical defaults for one synaptic input.
 * @details pin_digital is an ESP32 GPIO; vm_input and gain_input are logical
 *          analogue input identifiers, not physical channel indices or GPIOs. defaultdecay is a dimensionless per-model-step
 *          retention factor. Analogue voltage offsets are calibration terms.
 */
struct SynapseConfig {
  uint8_t pin_digital;
  AnalogInput vm_input;
  AnalogInput gain_input;
  float pot_scaling;
  float defaultdecay;
  float adc_low;   // ADC code corresponding to Vm_min.
  float adc_high;  // ADC code corresponding to Vm_max.
};

// Logical analogue identifiers resolve to the board map only through AnalogIO.
inline const SynapseConfig syn1_config = {
  .pin_digital = pins.gpio.syn1_d,
  .vm_input = AnalogInput::Synapse1Vm,
  .gain_input = AnalogInput::Synapse1GainPot,
  .pot_scaling = 1 / (bits12/50.0f),
  .defaultdecay = 0.995f,
  .adc_low = hardware_calibration::synapse_adc_low,
  .adc_high = hardware_calibration::synapse_adc_high
};

inline const SynapseConfig syn2_config = {
  .pin_digital = pins.gpio.syn2_d,
  .vm_input = AnalogInput::Synapse2Vm,
  .gain_input = AnalogInput::Synapse2GainPot,
  .pot_scaling = 1 / (bits12/50.0f),
  .defaultdecay = 0.990f,
  .adc_low = hardware_calibration::synapse_adc_low,
  .adc_high = hardware_calibration::synapse_adc_high
};

namespace clamp_config {
// External Current-In reference IIR coefficient per model tick (also reused
// by the independent unarmed calibration poll) and legacy current units/count.
inline constexpr float alpha_in = 0.25f;
inline constexpr float input_scaling = hardware_calibration::current_in_cc_units_per_count;
// Independent of the physical potentiometer dead zone.
inline constexpr int current_in_deadzone_counts = hardware_calibration::current_in_deadzone_counts;
// CC physical knob scaling in legacy current units/count; v_step_max is the
// cap on the signed external Current-In voltage increment, not a command limit.
inline constexpr float pot_scaling = 1.0f / (bits12/200.0f);
inline constexpr float v_step_max = 70.0f;
} // namespace clamp_config

namespace stimulus_config {
// Preserve the integer division bits12/2 (2047), not the 2048 knob midpoint.
inline constexpr float str_digitalMap = 100.0f / ((bits12 / 2) - pot_config::deadzone_counts);
inline constexpr float str_analogMap = 100.0f / ((bits12 / 2) - pot_config::deadzone_counts);
inline constexpr int str_analog_min = 5;
// Host custom command conditioning.
inline constexpr int cmd_deadband = 2;
inline constexpr float cmd_alpha = 0.25f;
// DAC displacement per percentage point of stimulus magnitude.
inline constexpr float current_scaling = (float)stim_dac_span / 100.0f;
// Base period and additive offset in model ticks; not duty-cycle percentages.
inline constexpr int dutyCycle = 500;
inline constexpr int dutyCycle_Min = 10;
} // namespace stimulus_config
