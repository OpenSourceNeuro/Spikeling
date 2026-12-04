/* SPDX-License-Identifier: GPL-3.0-or-later */
#pragma once

#include <Arduino.h>
#include <driver/gpio.h>
#include "Hardware_settings.h"

// M3.2a: static one-of-twelve Charlieplex display. These four GPIOs are
// exclusively owned by this driver; GPIO2/5 boot straps are touched only
// after boot. Use IDF GPIO calls consistently for the Charlieplex lines:
// preloading the output latch must work while the pad is still an input.
// GPIO39 is input-only with an external pull-down; button processing is M3.3.
namespace mode_indicator {
inline constexpr int16_t offPreset = -1;
inline constexpr int16_t unknownPreset = -2;
inline int16_t displayedPreset = unknownPreset;
inline bool ready = false;

inline gpio_num_t line(uint8_t index) {
  return static_cast<gpio_num_t>(pins.mode.lines[index]);
}

// Break before make: attempt to disable every output even if one call fails.
// Pulls are disabled by begin() and direction changes do not enable them.
inline bool allOff() {
  bool ok = true;
  for (uint8_t i = 0; i < modeLineCount; ++i) {
    if (gpio_set_direction(line(i), GPIO_MODE_INPUT) != ESP_OK) ok = false;
  }
  displayedPreset = ok ? offPreset : unknownPreset;
  return ok;
}

inline void begin() {
  ready = false;
  displayedPreset = unknownPreset;
  gpio_config_t config{};
  for (uint8_t pin : pins.mode.lines) config.pin_bit_mask |= uint64_t(1) << pin;
  config.mode = GPIO_MODE_INPUT;
  config.pull_up_en = GPIO_PULLUP_DISABLE;
  config.pull_down_en = GPIO_PULLDOWN_DISABLE;
  config.intr_type = GPIO_INTR_DISABLE;
  const bool configured = gpio_config(&config) == ESP_OK;
  const bool blanked = allOff();
  ready = configured && blanked;
  pinMode(pins.gpio.mode_button, INPUT);
}

inline int16_t visiblePreset(int16_t id) {
  return id >= 0 && id < physicalPresetCount ? id : offPreset;
}

inline void showPreset(int16_t id) {
  if (!ready) return;
  const int16_t target = visiblePreset(id);
  if (target == displayedPreset) return;
  if (!allOff()) {
    ready = false;  // Do not energise another pair after a GPIO failure.
    return;
  }
  if (target == offPreset) return;

  const auto drive = modeLedMatrix[target];
  const auto source = line(drive.source);
  const auto sink = line(drive.sink);
  // All four lines are inputs here. Set both latches before enabling either
  // output. Enable the LOW sink first and the HIGH source last.
  if (gpio_set_level(source, 1) != ESP_OK ||
      gpio_set_level(sink, 0) != ESP_OK ||
      gpio_set_direction(sink, GPIO_MODE_OUTPUT) != ESP_OK ||
      gpio_set_direction(source, GPIO_MODE_OUTPUT) != ESP_OK) {
    ready = false;
    allOff();  // Best-effort blanking; no repeated retries in the model loop.
    return;
  }
  displayedPreset = target;
}

// Called after startup calibration and serial command processing. An
// unchanged display (including successive unrepresented presets) does not
// touch GPIOs. No PWM, timing delay or additional serial traffic.
inline void refresh(int16_t id) {
  showPreset(id);
}
} // namespace mode_indicator
