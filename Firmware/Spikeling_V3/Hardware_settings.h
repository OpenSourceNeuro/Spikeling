/* SPDX-License-Identifier: GPL-3.0-or-later */
/* ========================================================================================================

  Spikeling V3.0 – Hardware settings
  ---------------------------------------------------------------------------------------------------------

    Project      : Spikeling
    Repository   : https://github.com/OpenSourceNeuro/Spikeling
    Website      : https://www.opensourceneuro.com/index.php/education/spikeling/
    File         : Hardware_settings.h
    Board        : ESP32-S3-WROOM-1
    License      : GPL-3.0-or-later

  Description
    Defines the board-specific hardware configuration, including the digital resolution of the signals,
    the external analogue-to-digital (ADC) and digital-to-analogue (DAC) converters, the SPI bus and the
    correspondence between firmware signal names and physical GPIO pins or converter channels.
    Hardware initialisation is performed separately in Hardware_functions.h.

  Note
    These assignments describe the current firmware hardware mapping. They should only be changed when
    adapting the firmware to a different PCB or hardware revision. User preferences, such as the membrane-
    voltage LED colour, are located in User_settings.h.

  ---------------------------------------------------------------------------------------------------------
  Existing implementation and contributor attribution retained from the source firmware.
  This is free software; you can redistribute it and/or modify it under the terms of the GNU General Public
  License as published by the Free Software Foundation;
  ====================================================================================================== */

#pragma once                                                                          // Include this header only once per compilation unit.


// // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // //
/*                                   Libraries and firmware modules                                   */

#include <Arduino.h>                                                                  // Provides the Arduino hardware interface and ESP32 board definitions.
#include <cstdint>                                                                    // Provides fixed-width integer types, including uint8_t and uint16_t.
#include <SPI.h>                                                                      // Provides the Serial Peripheral Interface (SPI) used by the external converters.
#include <MCP_ADC.h>                                                                  // Microchip ADC library by Rob Tillaart: https://github.com/RobTillaart/MCP_ADC
#include <MCP_DAC.h>                                                                  // Microchip DAC library by Rob Tillaart: https://github.com/RobTillaart/MCP_DAC


// // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // //
/*                                        Hardware parameters                                         */


/*====================================================================================================*/
/*                              Digital resolution and converter limits                               */

constexpr int bits8      = 255;                                                       // Maximum unsigned 8-bit code (2^8 - 1); 256 possible levels including zero.
constexpr int bits10     = 1023;                                                      // Maximum unsigned 10-bit code (2^10 - 1); 1024 possible levels including zero.
constexpr int bits12     = 4095;                                                      // Maximum unsigned 12-bit code (2^12 - 1); 4096 possible levels including zero.
constexpr int dac_bits   = 12;                                                        // Resolution of the MCP4922 digital-to-analogue converter, in bits.
constexpr uint16_t  dac_max    = 4095;                                                // Maximum MCP4922 output code (12-bit full scale).
constexpr uint16_t stim_dac_zero = (dac_max + 1) / 2;                                 // Midscale DAC code (2048), representing nominal zero injected stimulus current.
constexpr uint16_t stim_dac_span = dac_max - stim_dac_zero;                           // Symmetric stimulus amplitude limit of 2047 counts on either side of midscale.


/*====================================================================================================*/
/*                                    External analogue converters                                    */

inline MCP3208 ADC1;                                                                  // First external 12-bit, eight-channel SPI ADC: synapses, patch input and photodiode.
inline MCP3208 ADC2;                                                                  // Second external 12-bit, eight-channel SPI ADC: stimulus and noise potentiometers.
inline MCP4922 DAC;                                                                   // External dual-channel 12-bit SPI DAC: analogue Vm and stimulus-current outputs.



// // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // //
/*                                           Pin definition                                           */

// The structures below identify signals by function. The numerical assignments are defined in pins.

/*====================================================================================================*/
/*                                              SPI bus                                               */

struct SPI_pins {                                                                     // ESP32-S3 GPIO numbers for the shared converter SPI bus.
  uint8_t sck;                                                                          // Serial clock (SCK), generated by the ESP32-S3.
  uint8_t mosi;                                                                         // Master Out, Slave In: data from the ESP32-S3 to the converters.
  uint8_t miso;                                                                         // Master In, Slave Out: data returned by the converters to the ESP32-S3.
  uint8_t cs_adc1;                                                                      // Active-low chip-select output for ADC1.
  uint8_t cs_adc2;                                                                      // Active-low chip-select output for ADC2.
  uint8_t cs_dac;                                                                       // Active-low chip-select output for the DAC.
};

/*====================================================================================================*/
/*                            Analogue-to-digital converter (ADC) channels                            */

struct MCP3208_pins {                                                                 // Logical analogue input channels; each ADC has its own channel numbers (0 to 7).
  uint8_t syn1_a;                                                                       // Analogue membrane-voltage input from presynaptic neuron 1 (ADC1).
  uint8_t syn1_pot;                                                                     // Synapse 1 gain potentiometer input (ADC1).
  uint8_t syn2_a;                                                                       // Analogue membrane-voltage input from presynaptic neuron 2 (ADC1).
  uint8_t syn2_pot;                                                                     // Synapse 2 gain potentiometer input (ADC1).
  uint8_t current_in;                                                                   // External analogue Current-In signal for the patch-clamp input (ADC1).
  uint8_t current_in_pot;                                                               // Patch-clamp potentiometer: injected-current or holding-voltage control (ADC1).
  uint8_t pd;                                                                           // Photodiode analogue signal (ADC1).
  uint8_t pd_pot;                                                                       // Photodiode gain potentiometer input (ADC1).
  uint8_t stim_freq_pot;                                                                // Stimulus frequency potentiometer input (ADC2).
  uint8_t stim_str_pot;                                                                 // Stimulus strength potentiometer input (ADC2).
  uint8_t noise_pot;                                                                    // Noise amplitude potentiometer input (ADC2).
};

/*====================================================================================================*/
/*                            Digital-to-analogue converter (DAC) channels                            */

struct MCP4922_pins {                                                                 // Logical output channel identifiers for the dual-channel MCP4922.
  uint8_t axon_a;                                                                       // Analogue axonal output representing the simulated membrane voltage (Vm).
  uint8_t stim_a;                                                                       // Analogue stimulus-current output; separate from the external Current-In input.
};

/*====================================================================================================*/
/*                              General-purpose input/output (GPIO) pins                              */

struct GPIO_pins {                                                                    // Direct ESP32-S3 GPIO signal assignments, independent of the external ADC/DAC.
  uint8_t syn1_d;                                                                       // Digital input for presynaptic spike events on synapse 1.
  uint8_t syn2_d;                                                                       // Digital input for presynaptic spike events on synapse 2.
  uint8_t axon_d;                                                                       // Digital axonal spike output for connected instruments or Spikeling boards.
  uint8_t stim_d;                                                                       // PWM output for the light stimulus LED (not the RGB stimulus-status indicator).
  uint8_t spike;                                                                        // Digital output driving the spike buzzer.
  uint8_t led_r;                                                                        // Red PWM channel of the membrane-voltage / spike RGB indicator.
  uint8_t led_g;                                                                        // Green PWM channel of the membrane-voltage / spike RGB indicator.
  uint8_t led_b;                                                                        // Blue PWM channel of the membrane-voltage / spike RGB indicator.
  uint8_t led_stim_r;                                                                   // Red PWM channel of the stimulus-status RGB indicator.
  uint8_t led_stim_g;                                                                   // Green PWM channel of the stimulus-status RGB indicator.
  uint8_t led_stim_b;                                                                   // Blue PWM channel of the stimulus-status RGB indicator.
  uint8_t buzzer_button;                                                                // Physical push-button input for toggling the buzzer.
  uint8_t led_button;                                                                   // Physical push-button input for toggling the RGB indicators.
};

/*====================================================================================================*/
/*                                     Hardware mapping structure                                     */

struct HardwarePins {                                                                 // Groups all board assignments into one hardware configuration.
  SPI_pins        spi;                                                                  // ESP32-S3 SPI bus GPIOs and converter chip-select outputs.
  MCP3208_pins    adc1;                                                                 // Channel assignments for the first MCP3208 converter.
  MCP3208_pins    adc2;                                                                 // Channel assignments for the second MCP3208 converter.
  MCP4922_pins    dac;                                                                  // Output channel assignments for the MCP4922 converter.
  GPIO_pins       gpio;                                                                 // Direct ESP32-S3 digital and PWM pin assignments.
};



// // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // //
/*                                     Spikeling hardware mapping                                     */

// GPIO numbers refer to the ESP32-S3; ADC and DAC channel indices refer to the external converter.
// ADC1 and ADC2 share a structure type; only the members explicitly assigned below are used for each device.
// Unspecified aggregate members are zero-initialised and must not be interpreted as additional active channels.

inline const HardwarePins pins = {                                                    // Shared, read-only hardware mapping used by the rest of the firmware.
  .spi = {                                                                              // Shared SPI bus and active-low chip-select signals (ESP32-S3 GPIO numbers).
    .sck     = 12,                                                                        // GPIO 12: SPI serial clock (SCK).
    .mosi    = 11,                                                                        // GPIO 11: SPI data from ESP32-S3 to converters (MOSI).
    .miso    = 13,                                                                        // GPIO 13: SPI data from converters to ESP32-S3 (MISO).
    .cs_adc1 = 10,                                                                        // GPIO 10: chip select for ADC1.
    .cs_adc2 = 9,                                                                         // GPIO 9: chip select for ADC2.
    .cs_dac  = 3                                                                          // GPIO 3: chip select for the MCP4922 DAC.
  },

  .adc1 = {                                                                             // First MCP3208: analogue signals and associated front-panel controls.
    .syn1_a          = 1,                                                                 // CH1: analogue input for synapse 1.
    .syn1_pot        = 0,                                                                 // CH0: synapse 1 gain potentiometer.
    .syn2_a          = 3,                                                                 // CH3: analogue input for synapse 2.
    .syn2_pot        = 2,                                                                 // CH2: synapse 2 gain potentiometer.
    .current_in      = 7,                                                                 // CH7: external analogue Current-In input.
    .current_in_pot  = 6,                                                                 // CH6: patch-clamp command potentiometer.
    .pd              = 5,                                                                 // CH5: photodiode signal.
    .pd_pot          = 4                                                                  // CH4: photodiode gain potentiometer.
  },

  .adc2 = {                                                                             // Second MCP3208: stimulus and noise controls.
    .stim_freq_pot       = 1,                                                             // CH1: stimulus frequency potentiometer.
    .stim_str_pot        = 2,                                                             // CH2: stimulus strength potentiometer.
    .noise_pot           = 0                                                              // CH0: noise amplitude potentiometer.
  },

  .dac = {                                                                              // MCP4922: analogue output channel indices.
    .axon_a = 0,                                                                          // CH0: analogue axonal membrane-voltage output.
    .stim_a = 1                                                                           // CH1: analogue stimulus-current output.
  },

  .gpio = {                                                                             // Direct ESP32-S3 GPIO assignments.
    .syn1_d        = 38,                                                                  // GPIO 38: digital spike input for synapse 1.
    .syn2_d        = 39,                                                                  // GPIO 39: digital spike input for synapse 2.
    .axon_d        = 16,                                                                  // GPIO 16: digital axonal spike output.
    .stim_d        = 15,                                                                  // GPIO 15: light stimulus PWM output.
    .spike         = 18,                                                                  // GPIO 18: spike buzzer output.
    .led_r         = 21,                                                                  // GPIO 21: membrane-voltage RGB indicator, red channel.
    .led_g         = 14,                                                                  // GPIO 14: membrane-voltage RGB indicator, green channel.
    .led_b         = 47,                                                                  // GPIO 47: membrane-voltage RGB indicator, blue channel.
    .led_stim_r    = 5,                                                                   // GPIO 5: stimulus-status RGB indicator, red channel.
    .led_stim_g    = 7,                                                                   // GPIO 7: stimulus-status RGB indicator, green channel.
    .led_stim_b    = 6,                                                                   // GPIO 6: stimulus-status RGB indicator, blue channel.
    .buzzer_button = 8,                                                                   // GPIO 8: buzzer toggle button (active HIGH with internal pull-down).
    .led_button    = 17                                                                   // GPIO 17: RGB indicator toggle button (active HIGH with internal pull-down).
  }
};
