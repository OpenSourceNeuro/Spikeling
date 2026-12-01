/* SPDX-License-Identifier: GPL-3.0-or-later */
#pragma once

// User settings for PCB v2.0–v2.4.
// The sketch directory fixes the hardware revision; no revision selector.
// Most boards do not populate the physical buzzer button. Enable it only
// after confirming the fitted circuit is electrically suitable.
// On v2.0–v2.4 the original button supply is 5 V; firmware cannot protect
// the ESP32 against that overvoltage.
inline constexpr bool enablePhysicalBuzzerButton = false;

// Vm indicator behaviour is fixed: red Vm brightness and white spike flashes.
// The V3 colour-palette setting is intentionally not exposed on V2.
// Indicator_functions.h still requires adaptation before the build guard
// can be removed. GUI LED and buzzer control remain migration requirements.
