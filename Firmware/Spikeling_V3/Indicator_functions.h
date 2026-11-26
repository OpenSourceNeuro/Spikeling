/* SPDX-License-Identifier: GPL-3.0-or-later */
/* ========================================================================================================

  Spikeling V3.0 – Indicator_functions.h
  ---------------------------------------------------------------------------------------------------------
    Project      : Spikeling
    Repository   : https://github.com/OpenSourceNeuro/Spikeling
    File         : Indicator_functions.h
    Board        : ESP32-S3-WROOM-1
    License      : GPL-3.0-or-later

  Description  :
    Defines the shared indicator settings and the physical button debounce state.
    Converts membrane voltage into perceptually adjusted RGB brightness, renders white spike indications,
    controls the buzzer and displays the signed stimulus amplitude on the separate stimulus RGB LED.
    Hardware initialisation is performed in Hardware_functions.h; neuronal spike detection is performed
    by the model/output routines in Core_functions.h.
  ---------------------------------------------------------------------------------------------------------
  Existing implementation and contributor attribution retained from the source firmware.
  ====================================================================================================== */

#pragma once



// // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // //
/*                                   Libraries and firmware modules                                     */

#include <Arduino.h>                                                                    // GPIO, LEDC PWM, millis() and Arduino logic-level definitions.
#include <cstdint>                                                                      // Fixed-width integer types used for PWM values and timestamps.
#include <cmath>                                                                        // Floating-point validity checks, absolute values and rounding.
#include "General_settings.h"                                                           // Shared neuronal and stimulus state.
#include "Hardware_settings.h"                                                          // Physical GPIO assignments.
#include "User_settings.h"                                                              // User-selectable membrane-voltage LED colour.



// // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // //
/*                                    Physical button debounce state                                    */

// Both physical buttons are active HIGH and use internal pull-down resistors.
// A raw transition must remain stable for the debounce interval before being accepted.
// Only an accepted LOW-to-HIGH transition is treated as a button press; holding the button does not repeat it.

struct ButtonDebounce {
  uint8_t  lastStable;                                                                  // Last accepted (debounced) logic level.
  uint8_t  lastRaw;                                                                       // Raw logic level observed during the previous debounce update.
  uint32_t lastChange_ms;                                                                 // Wall-clock timestamp of the most recent observed raw transition (ms).
  uint32_t debounce_ms;                                                                   // Minimum stable duration required to accept a transition (ms).
  uint8_t  raw;                                                                           // Latest physical input sample, supplied by poll_ToggleButtons().
  uint32_t now_ms;                                                                        // Wall-clock timestamp associated with the latest sample (ms).
};

inline ButtonDebounce buzzerButton {                                                    // Independent debounce state for the buzzer toggle button.
  .lastStable         = LOW,                                                              // Initial accepted level; reseeded from the physical input at startup.
  .lastRaw            = LOW,                                                              // Initial raw level; also reseeded during hardware initialisation.
  .lastChange_ms      = 0,                                                                // Initial transition timestamp (ms).
  .debounce_ms        = 30,                                                               // Require 30 ms of stable input before accepting a transition.
  .raw                = LOW,                                                              // Initial sample, replaced during the first button poll.
  .now_ms             = 0                                                                 // Initial sample timestamp (ms).
};

inline ButtonDebounce ledButton {                                                       // Independent debounce state for the LED toggle button.
  .lastStable         = LOW,                                                              // Initial accepted level; reseeded from the physical input at startup.
  .lastRaw            = LOW,                                                              // Initial raw level; also reseeded during hardware initialisation.
  .lastChange_ms      = 0,                                                                // Initial transition timestamp (ms).
  .debounce_ms        = 30,                                                               // Require 30 ms of stable input before accepting a transition.
  .raw                = LOW,                                                              // Initial sample, replaced during the first button poll.
  .now_ms             = 0                                                                 // Initial sample timestamp (ms).
};



// // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // //
/*                                      Indicator configuration                                         */

struct Spike {
  // --- Hardware PWM configuration ---
  int      ledc_Resolution;                                                               // LEDC duty resolution in bits (10 bits by default).
  int      ledc_Max;                                                                      // Maximum Vm LED duty code, normally (2^resolution - 1).
  int      ledc_Freq  = 20000;                                                            // PWM carrier frequency (Hz); 20 kHz by default.

  // --- Cached membrane-voltage RGB duty values ---
  uint16_t led_r_last;                                                                    // Last requested red-channel duty code; used to avoid redundant writes.
  uint16_t led_g_last;                                                                    // Last requested green-channel duty code.
  uint16_t led_b_last;                                                                    // Last requested blue-channel duty code.

  // --- Indicator enable flags ---
  bool     Buzzer_enable;                                                                 // Allow the model's spike indication to drive the buzzer GPIO.
  bool     LED_enable;                                                                    // Enable both the Vm RGB LED and the stimulus-status RGB LED.
};

inline Spike spike{                                                                     // Shared indicator configuration and runtime state.
  .ledc_Resolution = 10,                                                                  // Use 1024 possible PWM duty codes (0 to 1023).
  .ledc_Max        = (1 << 10) - 1,                                                       // Maximum duty code for the default 10-bit resolution (1023).
  .ledc_Freq       = 20000,                                                               // Configure the hardware PWM carrier at 20 kHz.
  .led_r_last      = 0,                                                                   // Assume the red Vm LED channel starts with zero duty.
  .led_g_last      = 0,                                                                   // Assume the green Vm LED channel starts with zero duty.
  .led_b_last      = 0,                                                                   // Assume the blue Vm LED channel starts with zero duty.
  .Buzzer_enable   = true,                                                                // Enable audible spike indication by default.
  .LED_enable      = true,                                                                // Enable visual Vm and stimulus-status indication by default.
};



// // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // //
/*                                      RGB Vm LED colour palette                                       */

struct LedRgb8 {                                                                        // Relative RGB channel weights, expressed as unsigned 8-bit codes.
  uint8_t r;                                                                              // Red component (0 to 255).
  uint8_t g;                                                                              // Green component (0 to 255).
  uint8_t b;                                                                              // Blue component (0 to 255).
};

// The palette maps named colours to explicit RGB ratios, independently of the enumeration order.
// These are relative channel weights, not the final PWM duty codes or calibrated optical colours.
// The membrane-voltage brightness is applied to all three components by scaleLedChannel().

constexpr LedRgb8 getVmLedRgb(VmLedColour colour) {                                     // Resolve a named colour to its fixed RGB components.
  switch (colour) {                                                                       // Select the mapping by enumeration value, not by numerical index.

    // --- Red, orange and yellow ---
    case VmLedColour::Red:        return {255,   0,   0};                                   // #FF0000
    case VmLedColour::Coral:      return {255,  96,  64};                                   // #FF6040
    case VmLedColour::Peach:      return {255, 173, 128};                                   // #FFAD80
    case VmLedColour::Orange:     return {255,  55,   0};                                   // #FF3700
    case VmLedColour::Amber:      return {255, 110,   0};                                   // #FF6E00
    case VmLedColour::Gold:       return {255, 160,  35};                                   // #FFA023
    case VmLedColour::Yellow:     return {255, 180,   0};                                   // #FFB400

    // --- Green and turquoise ---
    case VmLedColour::Chartreuse: return {200, 255,   0};                                   // #C8FF00
    case VmLedColour::Lime:       return {120, 255,   0};                                   // #78FF00
    case VmLedColour::Green:      return {  0, 255,   0};                                   // #00FF00
    case VmLedColour::Emerald:    return {  0, 255,  65};                                   // #00FF41
    case VmLedColour::Mint:       return {100, 255, 150};                                   // #64FF96
    case VmLedColour::Teal:       return {  0, 255, 150};                                   // #00FF96
    case VmLedColour::Turquoise:  return {  0, 255, 220};                                   // #00FFDC

    // --- Blue and violet ---
    case VmLedColour::Cyan:       return {  0, 180, 255};                                   // #00B4FF
    case VmLedColour::IceBlue:    return {125, 220, 255};                                   // #7DDCFF
    case VmLedColour::SkyBlue:    return {  0,  90, 255};                                   // #005AFF
    case VmLedColour::Blue:       return {  0,   0, 255};                                   // #0000FF
    case VmLedColour::Indigo:     return { 64,   0, 255};                                   // #4000FF
    case VmLedColour::Violet:     return {110,   0, 255};                                   // #6E00FF
    case VmLedColour::Purple:     return {180,   0, 255};                                   // #B400FF

    // --- Pink and pastel ---
    case VmLedColour::Lavender:   return {180, 150, 255};                                   // #B496FF
    case VmLedColour::Magenta:    return {255,   0, 180};                                   // #FF00B4
    case VmLedColour::Rose:       return {255,   0,  75};                                   // #FF004B
    case VmLedColour::Pink:       return {255,  40, 120};                                   // #FF2878

    // --- White ---
    case VmLedColour::WarmWhite:  return {255, 200, 120};                                   // #FFC878
    case VmLedColour::White:      return {255, 255, 255};                                   // #FFFFFF
    case VmLedColour::CoolWhite:  return {170, 215, 255};                                   // #AAD7FF
  }

  return {0, 0, 0};                                                                       // Sentinel for an invalid or unimplemented colour selection.
}

// Resolve the user-selected colour once at compile time; no palette lookup is required in the model loop.
inline constexpr LedRgb8 VM_LED_RGB =
    getVmLedRgb(VM_LED_COLOUR);                                                         // Read the selection defined in User_settings.h.

// Reject an invalid mapping at compilation rather than silently rendering an always-dark Vm LED.
static_assert(
  VM_LED_RGB.r != 0 ||                                                                  // At least one colour component must be non-zero.
  VM_LED_RGB.g != 0 ||
  VM_LED_RGB.b != 0,
  "VM_LED_COLOUR has no valid RGB definition"
);



// // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // //
/*                               Membrane-voltage and spike RGB rendering                              */

// --- Cached PWM output ---

inline void setLedc(uint8_t pin, uint16_t value, uint16_t &last) {                      // Update a PWM channel only when its requested duty changes.
  if (value != last) {                                                                    // Compare the requested duty with the cached value.
    last = value;                                                                         // Record the new requested duty code.
    ledcWrite(pin, value);                                                                // Apply the duty using the LEDC peripheral, not digitalWrite().
  }
}

// --- Perceptual membrane-voltage brightness mapping ---
// Vm is first normalised between the live Vm_min and Vm_spike endpoints (mV).
// The normalised voltage represents a target CIE L* lightness from 0 to 100.
// Invert the CIE L* relation to obtain relative luminance, then convert it to a PWM duty code.
// This approximates a linear change in perceived lightness if emitted luminance is proportional to PWM duty.
// Actual perception depends on LED efficiency, colour, optics and ambient illumination; this is not photometric calibration.
// The mapping does not change the neuronal model, the analogue Vm output or spike detection.

inline uint16_t vmLedDuty(float vm) {                                                   // Convert membrane voltage (mV) to a perceptually adjusted PWM duty code.
  const float minimum = neuron.Vm_min;                                                    // Lower voltage endpoint: LED off (mV).
  const float threshold = neuron.Vm_spike;                                                // Upper voltage endpoint: maximum duty (mV), not the model reset peak.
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

// --- RGB channel scaling and graded Vm indication ---

inline uint16_t scaleLedChannel(uint16_t vmDuty, uint8_t channel255) {                  // Apply an 8-bit palette weight to the computed Vm duty.
  return (uint16_t)(((uint32_t)vmDuty * (uint32_t)channel255 + 127U) / 255U);             // Widen before multiplication and round to the nearest integer code.
}

inline void setVmRgbLed(uint16_t vmDuty) {                                              // Render graded membrane-voltage brightness in the selected colour.
  const uint16_t r = scaleLedChannel(vmDuty, VM_LED_RGB.r);                               // Scale the red palette component by the Vm duty.
  const uint16_t g = scaleLedChannel(vmDuty, VM_LED_RGB.g);                               // Scale the green palette component by the Vm duty.
  const uint16_t b = scaleLedChannel(vmDuty, VM_LED_RGB.b);                               // Scale the blue palette component by the Vm duty.

  setLedc(pins.gpio.led_r, r, spike.led_r_last);                                          // Apply the red channel only if its duty has changed.
  setLedc(pins.gpio.led_g, g, spike.led_g_last);                                          // Apply the green channel only if its duty has changed.
  setLedc(pins.gpio.led_b, b, spike.led_b_last);                                          // Apply the blue channel only if its duty has changed.
}

// --- White spike indication ---
// The calling model/output routine decides when a spike is displayed and checks LED_enable.
// White indication bypasses both the colour palette and the graded Vm transfer function.

inline void setSpikeRgbLedWhite() {                                                     // Request full duty on all three Vm RGB channels during a spike.
  setLedc(pins.gpio.led_r, spike.ledc_Max, spike.led_r_last);                             // Drive the red channel at maximum duty.
  setLedc(pins.gpio.led_g, spike.ledc_Max, spike.led_g_last);                             // Drive the green channel at maximum duty.
  setLedc(pins.gpio.led_b, spike.ledc_Max, spike.led_b_last);                             // Drive the blue channel at maximum duty.
}



// // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // //
/*                                      Buzzer and LED enable helpers                                   */

inline void setBuzzerEnabled(bool enable) {                                             // Set the buzzer enable flag and enforce the disabled hardware state.
  spike.Buzzer_enable = enable;                                                           // Store the requested enable state.
  if (!spike.Buzzer_enable) {                                                             // If the buzzer has been disabled:
    digitalWrite(pins.gpio.spike, LOW);                                                   // Silence the buzzer immediately by clearing its ordinary GPIO output.
  }
}

inline void toggleBuzzerEnabled() {                                                     // Invert the current buzzer enable state.
  setBuzzerEnabled(!spike.Buzzer_enable);                                                 // Apply the new state through the shared enable helper.
}

inline void setLedEnabled(bool enable) {                                                // Set the enable state shared by the two RGB indicators.
  spike.LED_enable = enable;                                                              // Store the requested enable state.
  if (!spike.LED_enable) {                                                                // If visual indication has been disabled:
    ledcWrite(pins.gpio.led_r, 0);                                                          // Turn off the red Vm LED PWM channel immediately.
    ledcWrite(pins.gpio.led_g, 0);                                                          // Turn off the green Vm LED PWM channel immediately.
    ledcWrite(pins.gpio.led_b, 0);                                                          // Turn off the blue Vm LED PWM channel immediately.
    ledcWrite(pins.gpio.led_stim_r, 0);                                                     // Turn off the red stimulus-status LED channel.
    ledcWrite(pins.gpio.led_stim_g, 0);                                                     // Turn off the green stimulus-status LED channel.
    ledcWrite(pins.gpio.led_stim_b, 0);                                                     // Turn off the blue stimulus-status LED channel.
    spike.led_r_last = 0;                                                                   // Synchronise the red Vm duty cache with the explicit zero-duty write.
    spike.led_g_last = 0;                                                                   // Synchronise the green Vm duty cache with the explicit zero-duty write.
    spike.led_b_last = 0;                                                                   // Synchronise the blue Vm duty cache with the explicit zero-duty write.
  }                                                                                         // Re-enabling allows the normal rendering routines to restore the indicators.
}

inline void toggleLedEnabled() {                                                          // Invert the current visual-indicator enable state.
  setLedEnabled(!spike.LED_enable);                                                         // Apply the new state through the shared enable helper.
}



// // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // //
/*                                   Physical buzzer and LED toggle buttons                             */

// --- Sample the physical inputs ---

inline void poll_ToggleButtons() {                                                      // Capture both button inputs and a common wall-clock timestamp.
  const uint32_t now = millis();                                                          // Read elapsed wall-clock time (ms), independent of numerical model time.
  buzzerButton.raw = digitalRead(pins.gpio.buzzer_button);                                // Sample the buzzer button (LOW released, HIGH pressed).
  ledButton.raw = digitalRead(pins.gpio.led_button);                                      // Sample the LED button (LOW released, HIGH pressed).
  buzzerButton.now_ms = now;                                                              // Associate the timestamp with the buzzer sample.
  ledButton.now_ms = now;                                                                 // Associate the same timestamp with the LED sample.
}

// --- Non-blocking debounce and rising-edge detection ---
// Restart the timer on every observed raw transition. Accept the new state only after it remains stable.
// Unsigned timestamp subtraction handles millis() wraparound for the short debounce interval.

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

    if (btn.lastStable == HIGH) {                                                         // With INPUT_PULLDOWN, a rising edge corresponds to a press.
      return true;                                                                          // Report exactly one press event for this accepted transition.
    }
  }

  return false;                                                                         // No new press; releases and held buttons do not generate events.
}

// --- Apply the physical button events ---

inline void update_ToggleButtons() {                                                    // Process the most recently sampled button states.
  if (debouncedRisingEdge(buzzerButton)) {                                              // Detect a newly debounced buzzer button press.
    toggleBuzzerEnabled();                                                                // Toggle the audible spike indicator.
  }

  if (debouncedRisingEdge(ledButton)) {                                                 // Detect a newly debounced LED button press.
    toggleLedEnabled();                                                                   // Toggle both visual indicators.
  }
}



// // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // //
/*                                  Stimulus RGB LED: intensity and polarity                           */

inline uint32_t ledcMaxDuty() {                                                         // Compute the PWM duty limit from the stored resolution.
  return (spike.ledc_Resolution >= 1 && spike.ledc_Resolution <= 16)                    // Guard the shift against unexpected resolution values.
         ? ((1UL << spike.ledc_Resolution) - 1UL)                                       // Maximum unsigned duty code: 2^resolution - 1.
         : 255UL;                                                                       // Fall back to an 8-bit duty limit for an invalid stored resolution.
}

// The stimulus-status RGB LED represents the outgoing signed stimulus state rather than the knob polarity.
// Positive stimulus: red. Negative stimulus: blue. Inactive stimulus: off.
// The absolute stimulus magnitude is mapped linearly from 0 to 100 onto the PWM duty range.
// Unlike the Vm LED, this indicator does not use the perceptual lightness mapping or the user colour palette.
// The positive red channel additionally uses a fixed factor of 1/10; the negative blue channel is unscaled.

inline void update_StimulusStatusLED() {                                                // Render the current stimulus state on the separate RGB indicator.

  const uint32_t maxDuty = ledcMaxDuty();                                               // Obtain the maximum duty code for the configured PWM resolution.

  if (!spike.LED_enable) {                                                              // If visual indication is disabled:
    ledcWrite(pins.gpio.led_stim_r, 0);                                                   // Force the red stimulus-status channel off.
    ledcWrite(pins.gpio.led_stim_g, 0);                                                   // Force the green stimulus-status channel off.
    ledcWrite(pins.gpio.led_stim_b, 0);                                                   // Force the blue stimulus-status channel off.
    return;                                                                               // Skip stimulus colour and intensity calculations.
  }

  const float signedStim = stim.state;                                                  // Read the outgoing signed stimulus state (nominal scale -100 to +100).

  if (fabsf(signedStim) < 0.5f) {                                                       // Treat magnitudes below half a stimulus unit as inactive.
    ledcWrite(pins.gpio.led_stim_r, 0);                                                   // Turn off the red channel between pulses or at negligible amplitude.
    ledcWrite(pins.gpio.led_stim_g, 0);                                                   // Turn off the green channel.
    ledcWrite(pins.gpio.led_stim_b, 0);                                                   // Turn off the blue channel.
    return;                                                                               // No active stimulus to display.
  }

  float mag = fabsf(signedStim);                                                        // Use the absolute magnitude for brightness, independently of polarity.
  if (mag > 100.0f) mag = 100.0f;                                                       // Saturate the displayed magnitude at the nominal full-scale value.

  const uint32_t duty = (uint32_t)lroundf((mag / 100.0f) * (float)maxDuty);             // Convert the normalised magnitude to the nearest PWM duty code.

  if (signedStim > 0.0f) {                                                              // Positive stimulus: display red.
    ledcWrite(pins.gpio.led_stim_r, duty / 10);                                           // Apply the existing red-channel attenuation (integer division by 10).
    ledcWrite(pins.gpio.led_stim_g, 0);                                                   // Keep the green channel off.
    ledcWrite(pins.gpio.led_stim_b, 0);                                                   // Keep the blue channel off.
  } else {                                                                              // Negative stimulus: display blue.
    ledcWrite(pins.gpio.led_stim_r, 0);                                                   // Keep the red channel off.
    ledcWrite(pins.gpio.led_stim_g, 0);                                                   // Keep the green channel off.
    ledcWrite(pins.gpio.led_stim_b, duty);                                                // Apply the full magnitude-dependent duty to the blue channel.
  }
}
