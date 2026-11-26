/* SPDX-License-Identifier: GPL-3.0-or-later */
/* ========================================================================================================

  Spikeling V3.0 – Hardware_functions.h
  ---------------------------------------------------------------------------------------------------------
    Project      : Spikeling
    Repository   : https://github.com/OpenSourceNeuro/Spikeling
    File         : Hardware_functions.h
    Board        : ESP32-S3-WROOM-1
    License      : GPL-3.0-or-later

  Description  :
    Board startup, converter initialisation and physical knob filter seeding.
  ---------------------------------------------------------------------------------------------------------
  Existing implementation and contributor attribution retained from the source firmware.
  ====================================================================================================== */

#pragma once

// // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // //
/*                                   Libraries and firmware modules                                   */

#include <Arduino.h>
#include <esp_system.h>
#include <SPI.h>
#include "General_settings.h"                              // Shared runtime state and USB startup settings.
#include "Hardware_settings.h"                             // Physical hardware configuration.
#include "Indicator_functions.h"                           // PWM configuration and button state.

// // // // // // // // // // // // // // // // // // // // // // // //
/*                         Hardware Settings                         */

inline void init_PotFilters() {

  // --- Patch knob (bipolar detent) ---
  patch.pot_filt.alpha    = pot.alpha_pot;                  // Use global default smoothing
  patch.pot_filt.deadband = pot.deadband_detent;            // Use detent deadband
  patch.pot_filt.reset(ADC1.read(patch.pot_pin));           // Seed filter with a real reading

  // --- Noise knob (unipolar, smooth) ---
  noise.pot_filt.alpha    = pot.alpha_pot;                  // Same smoothing (tune if desired)
  noise.pot_filt.deadband = pot.deadband_smooth;            // Smaller deadband for smooth control
  noise.pot_filt.reset(ADC2.read(noise.pot_pin));           // Seed filter with a real reading

  // --- Photodiode gain knob (bipolar detent) ---
  PD.pot_filt.alpha       = pot.alpha_pot;                  // Use global default smoothing
  PD.pot_filt.deadband    = pot.deadband_detent;            // Use detent deadband
  PD.pot_filt.reset(ADC1.read(PD.pot_pin));                 // Seed filter with a real reading

  // --- Synapse gain knobs (bipolar detent) ---
  syn1.pot_filt.alpha     = pot.alpha_pot;                  // Use global default smoothing
  syn1.pot_filt.deadband  = pot.deadband_detent;            // Use detent deadband
  syn1.pot_filt.reset(ADC1.read(syn1.pot_pin));             // Seed filter with a real reading

  syn2.pot_filt.alpha     = pot.alpha_pot;                  // Use global default smoothing
  syn2.pot_filt.deadband  = pot.deadband_detent;            // Use detent deadband
  syn2.pot_filt.reset(ADC1.read(syn2.pot_pin));             // Seed filter with a real reading

  // --- Stimulus strength/frequency knobs (bipolar detent) ---
  stim.strPot_filt.alpha    = pot.alpha_pot;                // Use global default smoothing
  stim.strPot_filt.deadband = pot.deadband_detent;          // Use detent deadband
  stim.strPot_filt.reset(ADC2.read(stim.pin_strPot));       // Seed filter with a real reading

  stim.freqPot_filt.alpha    = pot.alpha_pot;               // Use global default smoothing
  stim.freqPot_filt.deadband = pot.deadband_detent;         // Use detent deadband
  stim.freqPot_filt.reset(ADC2.read(stim.pin_freqPot));     // Seed filter with a real reading
}


inline void HardwareSettings(){

  delay(500);                                               // Give USB/Serial a moment after reset (ESP32-S3 can enumerate slowly)
  vc::prepareDiagnosticUsb();                               // Preallocate CDC TX storage before interrupts own it.
  Serial.begin(BaudRate);                                   // Start UART for CLI + streaming at the configured baud rate
  delay(500);                                               // Extra settle time so the host opens the port before first prints



  pinMode(pins.gpio.spike,         OUTPUT);                 // Buzzer / spike digital output pin (TTL gate for buzzer / spike pulse)
  pinMode(pins.gpio.axon_d,        OUTPUT);                 // Axon digital output (TTL spike output to BNC / header)
  pinMode(pins.gpio.stim_d,        OUTPUT);                 // Stimulus digital output (TTL stim gate / square-wave output)

  pinMode(pins.gpio.led_r,         OUTPUT);                 // RGB LED (neuron state) - Red channel GPIO
  pinMode(pins.gpio.led_g,         OUTPUT);                 // RGB LED (neuron state) - Green channel GPIO
  pinMode(pins.gpio.led_b,         OUTPUT);                 // RGB LED (neuron state) - Blue channel GPIO

  pinMode(pins.gpio.led_stim_r,    OUTPUT);                 // Stimulus LED RGB - Red channel GPIO
  pinMode(pins.gpio.led_stim_g,    OUTPUT);                 // Stimulus LED RGB - Green channel GPIO
  pinMode(pins.gpio.led_stim_b,    OUTPUT);                 // Stimulus LED RGB - Blue channel GPIO
  
  pinMode(pins.gpio.syn1_d,        INPUT);                  // Synapse 1 digital input (external trigger / synapse gate)
  pinMode(pins.gpio.syn2_d,        INPUT);                  // Synapse 2 digital input (external trigger / synapse gate)

  pinMode(pins.gpio.buzzer_button, INPUT_PULLDOWN);         // User button: toggle buzzer enable (released=LOW, pressed=HIGH)
  pinMode(pins.gpio.led_button,    INPUT_PULLDOWN);         // User button: toggle LED enable (released=LOW, pressed=HIGH)



  ledcAttach(pins.gpio.led_r, spike.ledc_Freq, spike.ledc_Resolution); // Attach LEDC PWM to neuron RGB Red pin (hardware PWM)
  ledcAttach(pins.gpio.led_g, spike.ledc_Freq, spike.ledc_Resolution); // Attach LEDC PWM to neuron RGB Green pin
  ledcAttach(pins.gpio.led_b, spike.ledc_Freq, spike.ledc_Resolution); // Attach LEDC PWM to neuron RGB Blue pin

  ledcAttach(pins.gpio.led_stim_r, spike.ledc_Freq, spike.ledc_Resolution); // Attach LEDC PWM to stimulus LED Red channel
  ledcAttach(pins.gpio.led_stim_g, spike.ledc_Freq, spike.ledc_Resolution); // Attach LEDC PWM to stimulus LED Green channel
  ledcAttach(pins.gpio.led_stim_b, spike.ledc_Freq, spike.ledc_Resolution); // Attach LEDC PWM to stimulus LED Blue channel
  
  ledcAttach(pins.gpio.stim_d, spike.ledc_Freq, spike.ledc_Resolution); // Attach LEDC PWM to stim TTL pin (for analog-ish PWM output)


  digitalWrite(pins.gpio.spike,      LOW);                  // Force buzzer/spike output LOW at boot (avoid accidental beep)
  digitalWrite(pins.gpio.axon_d,     LOW);                  // Force axon TTL LOW at boot (avoid false spike on connected devices)
  digitalWrite(pins.gpio.stim_d,     LOW);                  // Force stim TTL LOW at boot (avoid unintended stimulus)

  digitalWrite(pins.gpio.led_r,      LOW);                  // Force RGB neuron LED channels LOW before PWM attach
  digitalWrite(pins.gpio.led_g,      LOW);                  // Force RGB neuron LED channels LOW before PWM attach
  digitalWrite(pins.gpio.led_b,      LOW);                  // Force RGB neuron LED channels LOW before PWM attach

  digitalWrite(pins.gpio.led_stim_r, LOW);                  // Force RGB stim LED channels LOW (if used as plain GPIO)
  digitalWrite(pins.gpio.led_stim_g, LOW);                  // Force RGB stim LED channels LOW (if used as plain GPIO)
  digitalWrite(pins.gpio.led_stim_b, LOW);                  // Force RGB stim LED channels LOW (if used as plain GPIO)

  ledcWrite(pins.gpio.led_r,         0);                    // Start PWM duty at 0 (LED fully off)
  ledcWrite(pins.gpio.led_g,         0);                    // Start PWM duty at 0 (LED fully off)
  ledcWrite(pins.gpio.led_b,         0);                    // Start PWM duty at 0 (LED fully off)

  ledcWrite(pins.gpio.led_stim_r,    0);                    // Start stimulus LED Red OFF (0 duty)
  ledcWrite(pins.gpio.led_stim_g,    0);                    // Start stimulus LED Green OFF (0 duty)
  ledcWrite(pins.gpio.led_stim_b,    0);                    // Start stimulus LED Blue OFF (0 duty)

  ledcWrite(pins.gpio.stim_d,        0);                    // Start stim PWM duty at 0 (no stimulus output)



  buzzerButton.lastStable = buzzerButton.lastRaw = digitalRead(pins.gpio.buzzer_button); // Seed debouncer with current level (prevents boot toggle)
  ledButton.lastStable    = ledButton.lastRaw    = digitalRead(pins.gpio.led_button);    // Seed debouncer with current level (prevents boot toggle)


  randomSeed(esp_random());                                 // Seed pseudo-RNG using ESP32-S3 hardware RNG (used for noise, etc.)
  

  // Put all SPI chip-selects in a safe inactive state
  pinMode(pins.spi.cs_adc1, OUTPUT); digitalWrite(pins.spi.cs_adc1, HIGH);
  pinMode(pins.spi.cs_adc2, OUTPUT); digitalWrite(pins.spi.cs_adc2, HIGH);
  pinMode(pins.spi.cs_dac,  OUTPUT); digitalWrite(pins.spi.cs_dac,  HIGH);
  // Start SPI 
  SPI.begin(pins.spi.sck, pins.spi.miso, pins.spi.mosi, -1);// Start SPI bus (explicit SCK/MISO/MOSI; no HW CS pin used here)
  // Initialise devices (library-specific)
  ADC1.begin(pins.spi.cs_adc1);                             // Initialize external ADC #1 with its chip-select pin
  ADC2.begin(pins.spi.cs_adc2);                             // Initialize external ADC #2 with its chip-select pin
  DAC.begin(pins.spi.cs_dac);                               // Initialize external DAC with its chip-select pin
  DAC.write(stim_dac_zero, stim.pin_stim_current);          // zero-current output at boot

  init_PotFilters();                                        // Seed all pot filters so first readings are stable (reduces startup jitter)
}
