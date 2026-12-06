#pragma once
#include <stdint.h>

/**
 * @file User_settings.h
 * @brief Compile-time user preference for the membrane-voltage RGB indicator.
 *
 * Choose a named palette entry in VM_LED_COLOUR below, then rebuild and upload
 * the firmware. Indicator_functions.h resolves it to relative 8-bit RGB weights
 * at compile time and applies membrane-voltage-dependent PWM brightness.
 * The hexadecimal labels describe relative RGB weights, not calibrated emitted colours.
 * White spike flashes, the stimulus RGB indicator, optical stimulus, Vm DAC output
 * and numerical neuronal model are independent of this preference.
 */

/// Named palette entries; keep the mapping in Indicator_functions.h consistent.
enum class VmLedColour : uint8_t {

  // Red, orange and yellow
  Red,                  // #FF0000
  Coral,                // #FF6040
  Peach,                // #FFAD80
  Orange,               // #FF3700
  Amber,                // #FF6E00
  Gold,                 // #FFA023
  Yellow,               // #FFB400

  // Green and turquoise
  Chartreuse,           // #C8FF00
  Lime,                 // #78FF00
  Green,                // #00FF00
  Emerald,              // #00FF41
  Mint,                 // #64FF96
  Teal,                 // #00FF96
  Turquoise,            // #00FFDC

  // Blue and violet
  Cyan,                 // #00B4FF
  IceBlue,              // #7DDCFF
  SkyBlue,              // #005AFF
  Blue,                 // #0000FF
  Indigo,               // #4000FF
  Violet,               // #6E00FF
  Purple,               // #B400FF

  // Pink and pastel
  Lavender,             // #B496FF
  Magenta,              // #FF00B4
  Rose,                 // #FF004B
  Pink,                 // #FF2878

  // White
  WarmWhite,            // #FFC878
  White,                // #FFFFFF
  CoolWhite             // #AAD7FF
};

// User-editable compile-time selection (default: Red). Change only the name after VmLedColour::.
inline constexpr VmLedColour VM_LED_COLOUR = VmLedColour::Red;
