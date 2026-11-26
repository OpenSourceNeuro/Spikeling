#pragma once
#include <stdint.h>

enum class VmLedColour : uint8_t {
  Red,
  Orange,
  Amber,
  Yellow,
  Lime,
  Green,
  Cyan,
  SkyBlue,
  Blue,
  Violet,
  Magenta,
  Pink
};

// USER SETTING — choose the membrane-voltage LED colour.
//
// Choices: Red, Orange, Amber, Yellow, Lime, Green,
//          Cyan, SkyBlue, Blue, Violet, Magenta, Pink.
//
// Change only the colour name after VmLedColour::.
// Spike flashes remain white. The stimulus LED is unaffected.
// Compile and upload again after changing this setting.
inline constexpr VmLedColour VM_LED_COLOUR = VmLedColour::Violet;