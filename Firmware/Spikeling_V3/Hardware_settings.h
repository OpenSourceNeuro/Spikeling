/* SPDX-License-Identifier: GPL-3.0-or-later */
/* ========================================================================================================

  Spikeling V3.0 – Hardware_settings.h
  ---------------------------------------------------------------------------------------------------------
    Project      : Spikeling
    Repository   : https://github.com/OpenSourceNeuro/Spikeling
    File         : Hardware_settings.h
    Board        : ESP32-S3-WROOM-1
    License      : GPL-3.0-or-later

  Description  :
    Board pin assignments, ADC/DAC resolution and SPI converter instances.
  ---------------------------------------------------------------------------------------------------------
  Existing implementation and contributor attribution retained from the source firmware.
  ====================================================================================================== */

#pragma once

// // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // //
/*                                   Libraries and firmware modules                                   */

#include <Arduino.h>
#include <cstdint>
#include <SPI.h>
#include <MCP_ADC.h>                                        // Microchip SPI ADC Library by Rob Tillaart                 https://github.com/RobTillaart/MCP_ADC
#include <MCP_DAC.h>                                        // Microchip SPI DAC Library by Rob Tillaart                 https://github.com/RobTillaart/MCP_DAC

// // // // // // // // // // // // // // // // // // // // // // // //
/*                       Hardware parameters                         */


constexpr int bits8      = 255;
constexpr int bits10     = 1023;
constexpr int bits12     = 4095;
constexpr int dac_bits   = 12;
constexpr uint16_t  dac_max    = 4095;
constexpr uint16_t stim_dac_zero = (dac_max + 1) / 2;        // 2048 = zero-current DAC code
constexpr uint16_t stim_dac_span = dac_max - stim_dac_zero;  // 2047 usable counts above/below zero
   
inline MCP3208 ADC1;                                        // First MCP3208 12-bit SPI ADC
inline MCP3208 ADC2;                                        // Second MCP3208 12-bit SPI ADC
inline MCP4922 DAC;                                         // MCP4922 12-bit SPI DAC

// // // // // // // // // // // // // // // // // // // // // // // //
/*                          Pin Definition                           */

struct SPI_pins {
  uint8_t sck;                                              // Clock
  uint8_t mosi;                                             // Data In
  uint8_t miso;                                             // Data Out
  uint8_t cs_adc1;                                          // Chip Selection 1
  uint8_t cs_adc2;                                          // Chip Selection 2
  uint8_t cs_dac;                                           // Chip Selection 3
};

struct MCP3208_pins {
  uint8_t syn1_a;                                           // ADC 1.0: Input Analog pin for Synapse 1
  uint8_t syn1_pot;                                         // ADC 1.1: Synapse 1 Gain potentiometer pin
  uint8_t syn2_a;                                           // ADC 1.2:Input Analog pin for Synapse 2
  uint8_t syn2_pot;                                         // ADC 1.3: Synapse 2 Gain potentiometer pin 
  uint8_t current_in;                                       // ADC 1.4: Input Analog pin for CurrentIn stimuli
  uint8_t current_in_pot;                                   // ADC 1.5: Inject Current potentiometer pin
  uint8_t pd;                                               // ADC 1.6:Photodiode reading pin
  uint8_t pd_pot;                                           // ADC 1.7: Photodiode Gain potentiometer pin
  uint8_t stim_freq_pot;                                    // ADC 2.0: Stimulus frequency potentiometer pin
  uint8_t stim_str_pot;                                     // ADC 2.1: Stimulus amplitude potentiometer pin
  uint8_t noise_pot;                                        // ADC 2.2: Noise generator potentiometer pin                                                   
};  

struct MCP4922_pins {
  uint8_t axon_a;                                           // OutputAnalog pin for the axon
  uint8_t stim_a;                                           // Output Analog pin for the stimulating Current Input pin
};

struct GPIO_pins {
  uint8_t syn1_d;                                           // Input Digital pin for Synapse 1
  uint8_t syn2_d;                                           // Input Digital pin for Synapse 2
  uint8_t axon_d;                                           // Output Digital pin for the axon
  uint8_t stim_d;                                           // Output Digital pin for the stimulating LED   
  uint8_t spike;                                            // Buzzer
  uint8_t led_r;                                            // Red Vm LED
  uint8_t led_g;                                            // Green Vm LED
  uint8_t led_b;                                            // Blue Vm LED
  uint8_t led_stim_r;                                       // Red Stimulus LED
  uint8_t led_stim_g;                                       // Green Stimulus LED
  uint8_t led_stim_b;                                       // Blue Stimulus LED
  uint8_t buzzer_button;                                    // Buzzer switch button
  uint8_t led_button;                                       // LED switch button
};

struct HardwarePins {
  SPI_pins        spi;                                      // ESP32 SPI + chip selects
  MCP3208_pins    adc1;                                     // MCP3208 #1 channels
  MCP3208_pins    adc2;                                     // MCP3208 #2 channels
  MCP4922_pins    dac;                                      // MCP4922 channels
  GPIO_pins       gpio;                                     // ESP32 GPIOs
};  

inline const HardwarePins pins = {
  .spi = {                                                // SPI pins (ESP32-S3) 
    .sck     = 12,                                          // GPIO 18
    .mosi    = 11,                                          // GPIO 32
    .miso    = 13,                                          // GPIO 33
    .cs_adc1 = 10,                                          // GPIO 0
    .cs_adc2 = 9,                                           // GPIO 4
    .cs_dac  = 3
  },
  .adc1 = {                                               // MCP3208 #1 (ADC1) channels 
    .syn1_a          = 1,                                   // CH0 
    .syn1_pot        = 0,                                   // CH1
    .syn2_a          = 3,                                   // CH2
    .syn2_pot        = 2,                                   // CH3
    .current_in      = 7,                                   // CH4
    .current_in_pot  = 6,                                   // CH5  
    .pd              = 5,                                   // CH6
    .pd_pot          = 4                                    // CH7
  },
  .adc2 = {                                               // MCP3208 #2 (ADC2) channels 
    .stim_freq_pot       = 1,//0,                              // CH0
    .stim_str_pot        = 2,//1,                              // CH1
    .noise_pot           = 0//2,                               // CH2
  },
  .dac = {                                                // MCP4922 (DAC) channels 
    .axon_a = 0,                                            // CH0
    .stim_a = 1                                             // CH1
  },
  .gpio = {                                               // ESP32-S3 GPIO pins 
    .syn1_d        = 38,                                    // GPIO 38
    .syn2_d        = 39,                                    // GPIO 39
    .axon_d        = 16,                                    // GPIO 16
    .stim_d        = 15,                                    // GPIO 15
    .spike         = 18,                                    // GPIO 18
    .led_r         = 21,                                    // GPIO 21
    .led_g         = 14,                                    // GPIO 14
    .led_b         = 47,                                    // GPIO 47
    .led_stim_r    = 5,                                     // GPIO 5
    .led_stim_g    = 7,                                     // GPIO 7
    .led_stim_b    = 6,                                     // GPIO 6
    .buzzer_button = 8,                                     // GPIO 8
    .led_button    = 17                                     // GPIO 17
  }
};
 
