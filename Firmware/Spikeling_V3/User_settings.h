#pragma once
#include <stdint.h>

// Choose the membrane-voltage LED colour. Spike flashes remain white. The stimulus LED is unaffected.
// Change only the colour name after VmLedColour::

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

// Select the membrane voltage LED colour. Choose any colour from the enumeration above.
inline constexpr VmLedColour VM_LED_COLOUR = VmLedColour::Red;
