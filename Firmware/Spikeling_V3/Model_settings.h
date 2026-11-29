/* SPDX-License-Identifier: GPL-3.0-or-later */
/* Spikeling V3 - Fixed numerical configuration.
   Hardware pin assignments and converter definitions remain in Hardware_settings.h.
   Mutable runtime state and control ownership remain in their existing modules. */
#pragma once

#include <cstdint>
#include "Hardware_settings.h"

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
inline constexpr float dt_ms = 0.1f;
// Existing model limits, output mapping endpoints and spike thresholds (mV).
inline constexpr float Vm_min = -110.0f;
inline constexpr float Vm_max = 100.0f;
inline constexpr float Vm_spike = -30.0f;
inline constexpr float Vm_peak = 30.0f;
static_assert(dt_ms > 0.0f, "Invalid model integration interval");
static_assert(Vm_min < Vm_max, "Invalid analogue voltage span");
} // namespace neuron_config

namespace axon_config {
// Reciprocal of the analogue voltage span (1/mV); preserve float arithmetic.
inline constexpr float Vm_range = 1.0f / (neuron_config::Vm_max - neuron_config::Vm_min);
} // namespace axon_config

namespace noise_config {
// Fixed physical amplitude mapping and Gaussian distribution configuration.
inline constexpr float pot_scaling = 1.0f / (bits12/25.0f);
inline constexpr float mean = 0.0f;
inline constexpr float sigma_per_amp = 0.5f;
inline constexpr float kSigmaUpdateEps = 1e-3f;
} // namespace noise_config

namespace photodiode_config {
// Independent optical gain mapping, not a measured dark baseline.
inline constexpr float pot_scaling = 1 / (bits12/25.0f);
inline constexpr uint8_t window_size = 10;
static_assert(window_size > 0, "Invalid photodiode moving-average window");
inline constexpr float inv_window_size = 1.0f / window_size;
inline constexpr float full_counts = 400.0f;
inline constexpr float I_full = 10.0f;
inline constexpr float ampMin = 0.0f;
// Effective coefficients remain mutable for experimental GUI overrides.
inline constexpr float default_decay = 0.001f;
inline constexpr float default_recovery = 0.025f;
} // namespace photodiode_config

// Immutable channel-specific configuration. Hardware pins remain owned by Hardware_settings.h.
struct SynapseConfig {
  uint8_t pin_digital;
  uint8_t pin_analog;
  uint8_t pot_pin;
  float pot_scaling;
  float defaultdecay;
  float analogOffsetLow;
  float analogOffsetHigh;
};

// pins is an inline const HardwarePins object, not constexpr. Keep the hardware map unchanged.
inline const SynapseConfig syn1_config = {
  .pin_digital = pins.gpio.syn1_d,
  .pin_analog = pins.adc1.syn1_a,
  .pot_pin = pins.adc1.syn1_pot,
  .pot_scaling = 1 / (bits12/50.0f),
  .defaultdecay = 0.995f,
  .analogOffsetLow = 0.0f,
  .analogOffsetHigh = 0.0f
};

inline const SynapseConfig syn2_config = {
  .pin_digital = pins.gpio.syn2_d,
  .pin_analog = pins.adc1.syn2_a,
  .pot_pin = pins.adc1.syn2_pot,
  .pot_scaling = 1 / (bits12/50.0f),
  .defaultdecay = 0.990f,
  .analogOffsetLow = 0.0f,
  .analogOffsetHigh = 0.0f
};

namespace clamp_config {
// External Current-In IIR coefficient and CC conversion (legacy units/count).
inline constexpr float alpha_in = 0.25f;
inline constexpr float input_scaling = 0.1f;
// Independent of the physical potentiometer dead zone.
inline constexpr int current_in_deadzone_counts = bits12 / 15;
// Physical CC patch knob mapping and maximum external VC step (mV).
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
