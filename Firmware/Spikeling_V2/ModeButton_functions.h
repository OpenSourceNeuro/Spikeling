/* SPDX-License-Identifier: GPL-3.0-or-later */
#pragma once

#include <Arduino.h>
#include <cstdint>
#include "Hardware_settings.h"

namespace mode_button {
inline constexpr uint32_t debounce_ms = 30U;

// Wall-clock debounce: one event per stable LOW -> HIGH transition.
// A held button at startup is treated as an already-consumed press.
struct Debouncer {
  bool raw = false;
  bool stable = false;
  uint32_t changed_ms = 0;

  void seed(bool level, uint32_t now) {
    raw = stable = level;
    changed_ms = now;
  }

  bool update(bool level, uint32_t now) {
    if (level != raw) {
      raw = level;
      changed_ms = now;
    }
    if (raw == stable || uint32_t(now - changed_ms) < debounce_ms) return false;
    stable = raw;
    return stable;  // A debounced release re-arms, but never selects a preset.
  }
};

inline Debouncer button;

// GPIO39 is configured INPUT by mode_indicator::begin(); external pull-down.
inline void begin() {
  button.seed(digitalRead(pins.gpio.mode_button) == HIGH, uint32_t(millis()));
}

inline bool pressed() {
  return button.update(digitalRead(pins.gpio.mode_button) == HIGH,
                       uint32_t(millis()));
}

// Use the authoritative model identity, not a second counter. GUI-only and
// custom presets enter the physical cycle at zero on the next press.
inline constexpr int16_t nextPreset(int16_t current) {
  return current >= 0 && current < physicalPresetCount - 1 ? current + 1 : 0;
}
} // namespace mode_button
