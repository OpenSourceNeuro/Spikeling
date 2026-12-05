/* SPDX-License-Identifier: GPL-3.0-or-later */
#pragma once

#include <Arduino.h>
#include "Hardware_settings.h"

// V2-M1E: initialise the mode-selection hardware without illuminating any
// Charlieplexed LED. The driver and shared preset-selection path are M3 work.
// GPIO2 and GPIO5 are boot straps; this routine runs only after boot.
// The mode switch has an external pull-down; GPIO39 has no internal pull.
namespace mode_indicator {
inline void allOff() {
  for (uint8_t pin : pins.mode.lines) pinMode(pin, INPUT);
}

inline void begin() {
  allOff();
  pinMode(pins.gpio.mode_button, INPUT);
}
} // namespace mode_indicator
