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
    Membrane-voltage RGB rendering, stimulus feedback, buzzer and button handling.
  ---------------------------------------------------------------------------------------------------------
  Existing implementation and contributor attribution retained from the source firmware.
  ====================================================================================================== */

#pragma once

// // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // //
/*                                   Libraries and firmware modules                                   */

#include <Arduino.h>
#include <cstdint>
#include <cmath>
#include "General_settings.h"                              // Neuron, stimulus and shared model state.
#include "Hardware_settings.h"                             // GPIO and PWM connections.
#include "User_settings.h"

// // // // // // // // // // // // // // // // // // // // // // // //
/*           Button debounce state (shared across modules)           */

struct ButtonDebounce {
  uint8_t  lastStable;                                      // Debounced stable level
  uint8_t  lastRaw;                                         // Last raw read level
  uint32_t lastChange_ms;                                   // Timestamp of last raw transition
  uint32_t debounce_ms;                                     // Debounce window
  uint8_t  raw;                                             // Latest sampled raw level (filled by poll function)
  uint32_t now_ms;                                          // Latest sampled time (filled by poll function)
};
inline ButtonDebounce buzzerButton {
  .lastStable         = LOW,                                // Debounced stable level
  .lastRaw            = LOW,                                // Last raw read level
  .lastChange_ms      = 0,                                  // Timestamp of last raw transition
  .debounce_ms        = 30,                                 // Debounce window (ms)
  .raw                = LOW,                                // Latest sampled raw level (filled by poll)
  .now_ms             = 0                                   // Latest sampled time (filled by poll)
};
inline ButtonDebounce ledButton {
  .lastStable         = LOW,                                // Debounced stable level
  .lastRaw            = LOW,                                // Last raw read level
  .lastChange_ms      = 0,                                  // Timestamp of last raw transition
  .debounce_ms        = 30,                                 // Debounce window (ms)
  .raw                = LOW,                                // Latest sampled raw level (filled by poll)
  .now_ms             = 0                                   // Latest sampled time (filled by poll)
};

// // // // // // // // // // // // // // // // // // // // // // // //
/*                         Spike parameters                          */
 
 
struct Spike {
  // --- LEDC PWM configuration
  int      ledc_Resolution;                                 // PWM resolution in bits: duty cycle range 0 - 1023   
  int      ledc_Max;                                        // Maximum duty count for current resolution (=(1<<res)-1)
  int      ledc_Freq  = 20000;                              // PWM frequency in Hz (20 kHz, above audible range to avoid coil whine)
  // --- Cached last duty values written to LEDC channels (used to skip redundant hardware writes)
  uint16_t led_r_last;                                      // Last PWM duty sent to red channel
  uint16_t led_g_last;                                      // Last PWM duty sent to green channel
  uint16_t led_b_last;                                      // Last PWM duty sent to blue channel
  // --- UI/host toggles
  bool     Buzzer_enable;                                   // Enables spike buzzer / spike indicator GPIO output 
  bool     LED_enable;                                      // Enables RGB LED Vm/spike visualization
}; 
inline Spike spike{
  .ledc_Resolution = 10,
  .ledc_Max        = (1 << 10) - 1,
  .ledc_Freq       = 20000,
  .led_r_last      = 0,
  .led_g_last      = 0,
  .led_b_last      = 0,
  .Buzzer_enable   = true,
  .LED_enable      = true,
};



/*                      RGB Vm LED colour palette                    */

struct LedRgb8 {
  uint8_t r;
  uint8_t g;
  uint8_t b;
};

// Explicit colour-to-RGB mapping.
// Independent of the order of the VmLedColour enumeration.

constexpr LedRgb8 getVmLedRgb(VmLedColour colour) {
  switch (colour) {

    // Red, orange and yellow
    case VmLedColour::Red:        return {255,   0,   0};
    case VmLedColour::Coral:      return {255,  96,  64};
    case VmLedColour::Peach:      return {255, 173, 128};
    case VmLedColour::Orange:     return {255,  55,   0};
    case VmLedColour::Amber:      return {255, 110,   0};
    case VmLedColour::Gold:       return {255, 160,  35};
    case VmLedColour::Yellow:     return {255, 180,   0};

    // Green and turquoise
    case VmLedColour::Chartreuse: return {200, 255,   0};
    case VmLedColour::Lime:       return {120, 255,   0};
    case VmLedColour::Green:      return {  0, 255,   0};
    case VmLedColour::Emerald:    return {  0, 255,  65};
    case VmLedColour::Mint:       return {100, 255, 150};
    case VmLedColour::Teal:       return {  0, 255, 150};
    case VmLedColour::Turquoise:  return {  0, 255, 220};

    // Blue and violet
    case VmLedColour::Cyan:       return {  0, 180, 255};
    case VmLedColour::IceBlue:    return {125, 220, 255};
    case VmLedColour::SkyBlue:    return {  0,  90, 255};
    case VmLedColour::Blue:       return {  0,   0, 255};
    case VmLedColour::Indigo:     return { 64,   0, 255};
    case VmLedColour::Violet:     return {110,   0, 255};
    case VmLedColour::Purple:     return {180,   0, 255};

    // Pink and pastel
    case VmLedColour::Lavender:   return {180, 150, 255};
    case VmLedColour::Magenta:    return {255,   0, 180};
    case VmLedColour::Rose:       return {255,   0,  75};
    case VmLedColour::Pink:       return {255,  40, 120};

    // White
    case VmLedColour::WarmWhite:  return {255, 200, 120};
    case VmLedColour::White:      return {255, 255, 255};
    case VmLedColour::CoolWhite:  return {170, 215, 255};
  }

  // Invalid or unimplemented colour.
  return {0, 0, 0};
}

// Resolve the user-selected colour at compile time.
inline constexpr LedRgb8 VM_LED_RGB =
    getVmLedRgb(VM_LED_COLOUR);

// Reject invalid or unimplemented colour selections.
static_assert(
  VM_LED_RGB.r != 0 ||
  VM_LED_RGB.g != 0 ||
  VM_LED_RGB.b != 0,
  "VM_LED_COLOUR has no valid RGB definition"
);



inline void setLedc(uint8_t pin, uint16_t value, uint16_t &last) {
  if (value != last) {
    last = value;
    ledcWrite(pin, value);
  }
}

// Map Vm to approximately uniform perceived lightness, then to linear PWM.
// Read live endpoints so parameter changes cannot leave a stale mapping gain.
// Colour scaling follows this transfer function; white spikes bypass it.
inline uint16_t vmLedDuty(float vm) {
  const float minimum = neuron.Vm_min;
  const float threshold = neuron.Vm_spike;
  const float span = threshold - minimum;
  const int maximum = spike.ledc_Max;
  if (!std::isfinite(vm) || !std::isfinite(minimum) ||
      !std::isfinite(threshold) || !std::isfinite(span) || span <= 0.0f ||
      maximum <= 0 || maximum > 65535) return 0;
  if (vm <= minimum) return 0;
  if (vm >= threshold) return static_cast<uint16_t>(maximum);

  const float x = (vm - minimum) / span;  // Desired L* / 100, in [0, 1].
  float light;
  if (x <= 0.08f) {
    light = x * (2700.0f / 24389.0f);
  } else {
    const float t = (100.0f * x + 16.0f) / 116.0f;
    light = t * t * t;  // Inverse CIE L*: no general power function needed.
  }
  const float duty = light * static_cast<float>(maximum);
  return static_cast<uint16_t>(duty + 0.5f);
}

inline uint16_t scaleLedChannel(uint16_t vmDuty, uint8_t channel255) {
  return (uint16_t)(((uint32_t)vmDuty * (uint32_t)channel255 + 127U) / 255U);
}



inline void setVmRgbLed(uint16_t vmDuty) {
  const uint16_t r = scaleLedChannel(vmDuty, VM_LED_RGB.r);
  const uint16_t g = scaleLedChannel(vmDuty, VM_LED_RGB.g);
  const uint16_t b = scaleLedChannel(vmDuty, VM_LED_RGB.b);

  setLedc(pins.gpio.led_r, r, spike.led_r_last);
  setLedc(pins.gpio.led_g, g, spike.led_g_last);
  setLedc(pins.gpio.led_b, b, spike.led_b_last);
}



inline void setSpikeRgbLedWhite() {
  setLedc(pins.gpio.led_r, spike.ledc_Max, spike.led_r_last);
  setLedc(pins.gpio.led_g, spike.ledc_Max, spike.led_g_last);
  setLedc(pins.gpio.led_b, spike.ledc_Max, spike.led_b_last);
}



// // // // // // // // // // // // // // // // // // // // // // // //
/*                    Buzzer / LED enable helpers                    */

inline void setBuzzerEnabled(bool enable) {
  spike.Buzzer_enable = enable;                             // Store the requested buzzer state
  if (!spike.Buzzer_enable) {                               // If we just disabled the buzzer:
    digitalWrite(pins.gpio.spike, LOW);                     // Force the buzzer GPIO LOW immediately (avoid stuck HIGH)
  }
}

inline void toggleBuzzerEnabled() {
  setBuzzerEnabled(!spike.Buzzer_enable);                   // Flip enable flag + apply hardware side-effect
}

inline void setLedEnabled(bool enable) {
  spike.LED_enable = enable;                                // Store the requested LED state
  if (!spike.LED_enable) {                                  // If we just disabled the RGB LEDs:
    ledcWrite(pins.gpio.led_r, 0);                          // Force Red PWM to 0
    ledcWrite(pins.gpio.led_g, 0);                          // Force Green PWM to 0
    ledcWrite(pins.gpio.led_b, 0);                          // Force Blue PWM to 0
    ledcWrite(pins.gpio.led_stim_r, 0);                     // Force stim Red OFF when LEDs disabled
    ledcWrite(pins.gpio.led_stim_g, 0);                     // Force stim Green OFF when LEDs disabled
    ledcWrite(pins.gpio.led_stim_b, 0);                     // Force stim Blue OFF when LEDs disabled
    spike.led_r_last = 0;                                   // Reset cached last duty (so re-enable resumes correctly)
    spike.led_g_last = 0;                                   // Reset cached last duty (so re-enable resumes correctly)
    spike.led_b_last = 0;                                   // Reset cached last duty (so re-enable resumes correctly)
  }
}

inline void toggleLedEnabled() {
  setLedEnabled(!spike.LED_enable);                         // Flip enable flag + apply hardware side-effect
}

// // // // // // // // // // // // // // // // // // // // // // // //
/*                        User buttons: Buzzer + LED toggles          */

inline void poll_ToggleButtons() {
  const uint32_t now = millis();                         // Sample time once (shared by both buttons)
  buzzerButton.raw = digitalRead(pins.gpio.buzzer_button); // Raw level for buzzer button (LOW released, HIGH pressed)
  ledButton.raw = digitalRead(pins.gpio.led_button);     // Raw level for LED button (LOW released, HIGH pressed)
  buzzerButton.now_ms = now;                             // Store timestamp for buzzer debounce logic
  ledButton.now_ms = now;                                // Store timestamp for LED debounce logic
}

inline bool debouncedRisingEdge(ButtonDebounce &btn) {

  if (btn.raw != btn.lastRaw) {                          // If raw input changed since last poll:
    btn.lastRaw = btn.raw;                               // Save the new raw level
    btn.lastChange_ms = btn.now_ms;                      // Restart debounce timer
  }

  if ((btn.now_ms - btn.lastChange_ms) < btn.debounce_ms) { // If not stable long enough:
    return false;                                        // Ignore until stable
  }

  if (btn.raw != btn.lastStable) {                       // If stable state differs from debounced state:
    btn.lastStable = btn.raw;                            // Commit the new stable state

    if (btn.lastStable == HIGH) {                        // INPUT_PULLDOWN: press is rising edge (LOW -> HIGH)
      return true;                                       // Emit a single press event
    }
  }

  return false;                                          // No press event
}

inline void update_ToggleButtons() {
  if (debouncedRisingEdge(buzzerButton)) {               // If buzzer button press detected:
    toggleBuzzerEnabled();                                 // Toggle buzzer enable + enforce hardware state
  }

  if (debouncedRisingEdge(ledButton)) {                  // If LED button press detected:
    toggleLedEnabled();                                    // Toggle LED enable + enforce hardware state
  }
}

// // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // 
/*                                  Stimulus RGB LED: intensity + polarity                               */

inline uint32_t ledcMaxDuty() {                                                             // Helper: compute max LEDC duty from resolution
  return (spike.ledc_Resolution >= 1 && spike.ledc_Resolution <= 16)                          // Guard against invalid resolution values
         ? ((1UL << spike.ledc_Resolution) - 1UL)                                             // Max duty = 2^res - 1
         : 255UL;                                                                             // Fallback (8-bit style) if resolution is unexpected
}

inline void update_StimulusStatusLED() {

  const uint32_t maxDuty = ledcMaxDuty();

  if (!spike.LED_enable) {
    ledcWrite(pins.gpio.led_stim_r, 0);
    ledcWrite(pins.gpio.led_stim_g, 0);
    ledcWrite(pins.gpio.led_stim_b, 0);
    return;
  }

  // Use the outgoing stimulus state, not stim.sign.
  // stim.state should be:
  //   > 0 during positive stimulus
  //   < 0 during negative stimulus
  //   = 0 when stimulus is inactive / between pulses
  const float signedStim = stim.state;

  if (fabsf(signedStim) < 0.5f) {
    ledcWrite(pins.gpio.led_stim_r, 0);
    ledcWrite(pins.gpio.led_stim_g, 0);
    ledcWrite(pins.gpio.led_stim_b, 0);
    return;
  }

  float mag = fabsf(signedStim);
  if (mag > 100.0f) mag = 100.0f;

  const uint32_t duty = (uint32_t)lroundf((mag / 100.0f) * (float)maxDuty);

  if (signedStim > 0.0f) {
    // Positive stimulus: red
    ledcWrite(pins.gpio.led_stim_r, duty / 10);
    ledcWrite(pins.gpio.led_stim_g, 0);
    ledcWrite(pins.gpio.led_stim_b, 0);
  } else {
    // Negative stimulus: blue
    ledcWrite(pins.gpio.led_stim_r, 0);
    ledcWrite(pins.gpio.led_stim_g, 0);
    ledcWrite(pins.gpio.led_stim_b, duty);
  }
}
