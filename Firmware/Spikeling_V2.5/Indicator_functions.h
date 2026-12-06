/* SPDX-License-Identifier: GPL-3.0-or-later */
/**
 * @file Indicator_functions.h
 * @brief Vm/spike indication and optional audible-feedback button for V2.
 *
 * The legacy drive is based on the archived V2.5 implementation and the
 * observed red Vm / white spike behaviour, not a verified RGB pinout.
 * GPIO27 supplies PWM power, GPIO14/12 select the active-low cathodes.
 * Only the common-anode power and the separate optical stimulus use LEDC.
 * No independent colour palette or stimulus-status RGB exists on V2.
 */
#pragma once
#include <Arduino.h>
#include <cstdint>
#include <cmath>
#include "General_settings.h"
#include "Hardware_settings.h"
#include "User_settings.h"

struct ButtonDebounce {
  uint8_t lastStable;
  uint8_t lastRaw;
  uint32_t lastChange_ms;
  uint32_t debounce_ms;
  uint8_t raw;
  uint32_t now_ms;
};

inline ButtonDebounce buzzerButton{LOW, LOW, 0, 30, LOW, 0};

// Cache only successful PWM API requests. Digital cathode caches represent
// requested levels, not measured electrical feedback.
inline constexpr uint32_t PWM_DUTY_UNKNOWN = UINT32_MAX;
struct Spike {
  int ledc_Resolution;
  int ledc_Max;
  int ledc_Freq;
  uint32_t led_power_last;
  bool green_on;
  bool blue_on;
  bool Buzzer_enable;
  bool LED_enable;
};
inline Spike spike{10, (1 << 10) - 1, 20000, PWM_DUTY_UNKNOWN,
                  false, false, true, true};

// Keep power off while configuring the two cathodes. Called once before LEDC
// attachment. Pin directions after boot do not guarantee reset-time levels.
inline void initVmIndicatorPins() {
  pinMode(pins.gpio.led_common_anode, OUTPUT);
  digitalWrite(pins.gpio.led_common_anode, LOW);
  pinMode(pins.gpio.led_green_cathode, OUTPUT);
  digitalWrite(pins.gpio.led_green_cathode, HIGH);
  pinMode(pins.gpio.led_blue_cathode, OUTPUT);
  digitalWrite(pins.gpio.led_blue_cathode, HIGH);
  spike.green_on = false;
  spike.blue_on = false;
  spike.led_power_last = PWM_DUTY_UNKNOWN;
}

inline bool setVmIndicatorPower(uint16_t duty) {
  if (spike.led_power_last == duty) return true;
  const bool ok = ledcWrite(pins.gpio.led_common_anode, duty);
  spike.led_power_last = ok ? uint32_t(duty) : PWM_DUTY_UNKNOWN;
  return ok;
}

inline void setVmCathodes(bool green, bool blue) {
  if (green != spike.green_on) {
    digitalWrite(pins.gpio.led_green_cathode, green ? LOW : HIGH);
    spike.green_on = green;
  }
  if (blue != spike.blue_on) {
    digitalWrite(pins.gpio.led_blue_cathode, blue ? LOW : HIGH);
    spike.blue_on = blue;
  }
}

// Use the archived functional topology. Turn the extra cathodes off when
// leaving white; request zero power before enabling additional cathodes.
// A failed zero request prevents entering white until a successful retry.
inline void writeVmIndicator(uint16_t duty, bool white) {
  if (duty > spike.ledc_Max) duty = uint16_t(spike.ledc_Max);
  if (!white || duty == 0) {
    setVmCathodes(false, false);
    setVmIndicatorPower(duty);
    return;
  }
  if (!spike.green_on || !spike.blue_on) {
    if (!setVmIndicatorPower(0)) return;
    setVmCathodes(true, true);
  }
  if (!setVmIndicatorPower(duty)) {
    setVmCathodes(false, false);
  }
}

inline void clearIndicatorOutputs() {
  writeVmIndicator(0, false);
}

// --- Perceptual membrane-voltage brightness mapping ---
// Vm is first normalised between the fixed Vm_min and Vm_spike endpoints (mV).
// The normalised voltage represents a target CIE L* lightness from 0 to 100.
// Invert the CIE L* relation to obtain relative luminance, then convert it to a PWM duty code.
// This approximates a linear change in perceived lightness if emitted luminance is proportional to PWM duty.
// Actual perception depends on LED efficiency, colour, optics and ambient illumination; this is not photometric calibration.
// The mapping does not change the neuronal model, the analogue Vm output or spike detection.

/** @brief Approximate a perceptually linear voltage-to-brightness mapping.
 * @param vm Rendered membrane voltage in mV.
 * @return Rounded PWM duty (0..ledc_Max), or zero for invalid inputs.
 * @details -110 mV maps to darkness, -30 mV to full brightness; the latter
 *          is an indicator endpoint, not a mathematical spike criterion.
 *          A white spike is rendered separately from this graded mapping.
 */
inline uint16_t vmLedDuty(float vm) {                                                   // Convert membrane voltage (mV) to a perceptually adjusted PWM duty code.
  const float minimum = neuron_config::Vm_min;                                                    // Lower voltage endpoint: LED off (mV).
  const float threshold = neuron_config::Vm_spike;                                                // Upper voltage endpoint: maximum duty (mV), not the model reset peak.
  const float span = threshold - minimum;                                                 // Voltage interval available for graded brightness (mV).
  const int maximum = spike.ledc_Max;                                                     // Maximum duty code for the Vm indicator.

  // Reject non-finite inputs, degenerate voltage ranges and invalid uint16_t duty limits.
  if (!std::isfinite(vm) || !std::isfinite(minimum) ||
      !std::isfinite(threshold) || !std::isfinite(span) || span <= 0.0f ||
      maximum <= 0 || maximum > 65535) return 0;
  if (vm <= minimum) return 0;                                                            // Saturate voltages at or below the lower endpoint to darkness.
  if (vm >= threshold) return static_cast<uint16_t>(maximum);                             // Saturate voltages at or above the upper endpoint to maximum duty.

  const float x = (vm - minimum) / span;                                                  // Normalised voltage and desired L*/100 (0 to 1).
  float light;                                                                            // Relative luminance, before conversion to a PWM code (0 to 1).
  if (x <= 0.08f) {                                                                       // Use the linear segment of the inverse CIE L* relation (L* <= 8).
    light = x * (2700.0f / 24389.0f);                                                       // Equivalent to L* / (24389/27), retaining detail near darkness.
  } else {                                                                                // Use the cubic segment for higher target lightness values.
    const float t = (100.0f * x + 16.0f) / 116.0f;                                          // Transform normalised voltage to the inverse CIE L* cubic base.
    light = t * t * t;                                                                      // Cube the base directly, avoiding a general power-function call.
  }
  const float duty = light * static_cast<float>(maximum);                                 // Scale relative luminance to the configured PWM duty range.
  return static_cast<uint16_t>(duty + 0.5f);                                              // Round the non-negative duty to the nearest integer code.
}

inline void setVmRgbLed(uint16_t vmDuty) {
  writeVmIndicator(vmDuty, false);
}

// White is requested only on a mathematical CC event; no pulse stretcher.
inline void setSpikeRgbLedWhite() {
  writeVmIndicator(uint16_t(spike.ledc_Max), true);
}

inline void setBuzzerEnabled(bool enable) {
  spike.Buzzer_enable = enable;
  if (!enable) digitalWrite(pins.gpio.spike, LOW);
}
inline void toggleBuzzerEnabled() {
  setBuzzerEnabled(!spike.Buzzer_enable);
}

// LED1/LED0 govern the Vm/spike RGB only. Optical stimulus and the future
// preset-selection LEDs are independent of this enable flag.
inline void setLedEnabled(bool enable) {
  spike.LED_enable = enable;
  if (!enable) clearIndicatorOutputs();
}

// External pull-down on fitted boards; GPIO36 has no internal pull.
// Do not initialise, sample or debounce the optional unpopulated input
// when its compile-time setting is disabled (the default).
inline void init_ToggleButtons() {
  if constexpr (enablePhysicalBuzzerButton) {
    pinMode(pins.gpio.buzzer_button, INPUT);
    const uint8_t level = digitalRead(pins.gpio.buzzer_button);
    const uint32_t now = millis();
    buzzerButton = {level, level, now, 30, level, now};
  }
}
inline void poll_ToggleButtons() {
  if constexpr (enablePhysicalBuzzerButton) {
    buzzerButton.now_ms = millis();
    buzzerButton.raw = digitalRead(pins.gpio.buzzer_button);
  }
}

/** @brief Consume the latest polled level and recognise one stable press.
 * @param btn Per-button sampled level, wall timestamp and debounce history.
 * @return True only for a newly accepted rising edge after 30 ms by default.
 * @note No delay or busy wait; a stable release rearms the next press.
 *       Stability is inferred from sampled levels, not continuous monitoring.
 */
inline bool debouncedRisingEdge(ButtonDebounce &btn) {                                  // Return true only for a newly accepted button press.

  if (btn.raw != btn.lastRaw) {                                                         // Detect any observed raw transition, including contact bounce.
    btn.lastRaw = btn.raw;                                                                // Record the new raw level.
    btn.lastChange_ms = btn.now_ms;                                                       // Restart the debounce timer from the latest transition.
  }

  if ((btn.now_ms - btn.lastChange_ms) < btn.debounce_ms) {                             // Check whether the new raw level has been stable long enough.
    return false;                                                                         // Defer acceptance without blocking or delaying the model loop.
  }

  if (btn.raw != btn.lastStable) {                                                      // Check whether a stable transition still needs to be accepted.
    btn.lastStable = btn.raw;                                                             // Commit the new debounced logic level.

    if (btn.lastStable == HIGH) {                                                         // With an external pull-down, a rising edge corresponds to a press.
      return true;                                                                          // Report exactly one press event for this accepted transition.
    }
  }

  return false;                                                                         // No new press; releases and held buttons do not generate events.
}

inline void update_ToggleButtons() {
  if constexpr (enablePhysicalBuzzerButton) {
    if (debouncedRisingEdge(buzzerButton)) toggleBuzzerEnabled();
  }
}
