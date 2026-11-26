/* SPDX-License-Identifier: GPL-3.0-or-later */
/* ========================================================================================================

  Spikeling V3.0 – Hardware functions
  ---------------------------------------------------------------------------------------------------------

    Project      : Spikeling
    Repository   : https://github.com/OpenSourceNeuro/Spikeling
    Website      : https://www.opensourceneuro.com/index.php/education/spikeling/
    File         : Hardware_functions.h
    Board        : ESP32-S3-WROOM-1
    License      : GPL-3.0-or-later

  Description  :
    Initialises the physical Spikeling board at startup: native USB communication, GPIO directions,
    hardware PWM outputs, button debounce state, the random-number generator, SPI communication and
    the external ADC and DAC devices. Seeds the seven potentiometer filters using actual ADC readings.

  Note         :
    Hardware pin assignments are defined in Hardware_settings.h. Potentiometer filter algorithms and
    default filtering parameters are defined in Potentiometer_functions.h. The photodiode and Current-In
    calibrations are performed separately by setup() after HardwareSettings() returns.

  ---------------------------------------------------------------------------------------------------------
  Existing implementation and contributor attribution retained from the source firmware.
  This is free software; you can redistribute it and/or modify it under the terms of the GNU General Public
  License as published by the Free Software Foundation;
  ====================================================================================================== */

#pragma once                                                                          // Include this header only once per compilation unit.



// // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // //
/*                                   Libraries and firmware modules                                   */

#include <Arduino.h>                                                                  // Provides the Arduino GPIO, PWM, timing, serial and random-number functions.
#include <esp_system.h>                                                               // Provides access to the ESP32 hardware random-number generator (esp_random()).
#include <SPI.h>                                                                      // Provides the Serial Peripheral Interface used by the external ADC and DAC devices.
#include "General_settings.h"                                                         // Provides shared model state, physical input state and serial configuration.
#include "Hardware_settings.h"                                                        // Provides the GPIO assignments, SPI converter instances and DAC constants.
#include "Indicator_functions.h"                                                      // Provides the PWM settings and the state of the two physical button debouncers.



// // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // //
/*                                Potentiometer filter initialisation                                 */

// Each physical knob has an independent median, IIR low-pass and deadband filter.
// Initialise all seven filters after the SPI converters have been started.
// Seeding the filter history from a real ADC sample avoids an artificial ramp from zero at startup.
// This is not a zero-offset calibration: the physical knob position remains meaningful.

inline void init_PotFilters() {                                                       // Configure and seed the seven physical potentiometer filters.

  // --- Patch command potentiometer (bipolar, centre-detent) ---
  patch.pot_filt.alpha        = pot.alpha_pot;                                        // Apply the shared IIR smoothing coefficient (dimensionless, 0 to 1).
  patch.pot_filt.deadband     = pot.deadband_detent;                                  // Apply the centre-detent knob deadband (6 ADC counts by default).
  patch.pot_filt.reset(ADC1.read(patch.pot_pin));                                     // Seed the patch command filter with its current raw 12-bit ADC reading.

  // --- Noise amplitude potentiometer (unipolar, smooth) ---
  noise.pot_filt.alpha        = pot.alpha_pot;                                        // Apply the shared IIR smoothing coefficient (dimensionless, 0 to 1).
  noise.pot_filt.deadband     = pot.deadband_smooth;                                  // Apply the smooth-knob deadband (2 ADC counts by default).
  noise.pot_filt.reset(ADC2.read(noise.pot_pin));                                     // Seed the noise amplitude filter with its current raw 12-bit ADC reading.

  // --- Photodiode gain potentiometer (bipolar, centre-detent) ---
  PD.pot_filt.alpha           = pot.alpha_pot;                                        // Apply the shared IIR smoothing coefficient (dimensionless, 0 to 1).
  PD.pot_filt.deadband        = pot.deadband_detent;                                  // Apply the centre-detent knob deadband (6 ADC counts by default).
  PD.pot_filt.reset(ADC1.read(PD.pot_pin));                                           // Seed the photodiode gain filter with its current raw 12-bit ADC reading.

  // --- Synapse 1 gain potentiometer (bipolar, centre-detent) ---
  syn1.pot_filt.alpha         = pot.alpha_pot;                                        // Apply the shared IIR smoothing coefficient (dimensionless, 0 to 1).
  syn1.pot_filt.deadband      = pot.deadband_detent;                                  // Apply the centre-detent knob deadband (6 ADC counts by default).
  syn1.pot_filt.reset(ADC1.read(syn1.pot_pin));                                       // Seed the synapse 1 gain filter with its current raw 12-bit ADC reading.

  // --- Synapse 2 gain potentiometer (bipolar, centre-detent) ---
  syn2.pot_filt.alpha         = pot.alpha_pot;                                        // Apply the shared IIR smoothing coefficient (dimensionless, 0 to 1).
  syn2.pot_filt.deadband      = pot.deadband_detent;                                  // Apply the centre-detent knob deadband (6 ADC counts by default).
  syn2.pot_filt.reset(ADC1.read(syn2.pot_pin));                                       // Seed the synapse 2 gain filter with its current raw 12-bit ADC reading.

  // --- Stimulus strength potentiometer (bipolar, centre-detent) ---
  stim.strPot_filt.alpha      = pot.alpha_pot;                                        // Apply the shared IIR smoothing coefficient (dimensionless, 0 to 1).
  stim.strPot_filt.deadband   = pot.deadband_detent;                                  // Apply the centre-detent knob deadband (6 ADC counts by default).
  stim.strPot_filt.reset(ADC2.read(stim.pin_strPot));                                 // Seed the stimulus strength filter with its current raw 12-bit ADC reading.

  // --- Stimulus frequency potentiometer (centre-detent) ---
  stim.freqPot_filt.alpha     = pot.alpha_pot;                                        // Apply the shared IIR smoothing coefficient (dimensionless, 0 to 1).
  stim.freqPot_filt.deadband  = pot.deadband_detent;                                  // Apply the centre-detent knob deadband (6 ADC counts by default).
  stim.freqPot_filt.reset(ADC2.read(stim.pin_freqPot));                               // Seed the stimulus frequency filter with its current raw 12-bit ADC reading.
}


// // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // //
/*                                      Hardware initialisation                                       */

inline void HardwareSettings(){                                                       // Initialise physical hardware and communication before the model loop starts.

/*====================================================================================================*/
/*                                  Native USB serial communication                                   */

  vc::prepareDiagnosticUsb();                                                         // On guarded HWCDC builds, preallocate the TX buffer and set a zero TX timeout before Serial.begin().
  Serial.begin(BaudRate);                                                             // Start native USB serial for incoming commands and outgoing samples (500000 nominal baud).

/*====================================================================================================*/
/*                                GPIO direction and physical buttons                                 */

  pinMode(pins.gpio.spike,          OUTPUT);                                          // Configure the digital buzzer output used for action-potential feedback.
  pinMode(pins.gpio.axon_d,         OUTPUT);                                          // Configure the digital axonal spike output for connected instruments or neurons.
  pinMode(pins.gpio.stim_d,         OUTPUT);                                          // Configure the light-stimulus output; hardware PWM is attached below.

  pinMode(pins.gpio.led_r,          OUTPUT);                                          // Configure the red channel of the membrane-voltage RGB indicator.
  pinMode(pins.gpio.led_g,          OUTPUT);                                          // Configure the green channel of the membrane-voltage RGB indicator.
  pinMode(pins.gpio.led_b,          OUTPUT);                                          // Configure the blue channel of the membrane-voltage RGB indicator.

  pinMode(pins.gpio.led_stim_r,     OUTPUT);                                          // Configure the red channel of the stimulus-status RGB indicator.
  pinMode(pins.gpio.led_stim_g,     OUTPUT);                                          // Configure the green channel of the stimulus-status RGB indicator.
  pinMode(pins.gpio.led_stim_b,     OUTPUT);                                          // Configure the blue channel of the stimulus-status RGB indicator.

  pinMode(pins.gpio.syn1_d,         INPUT);                                           // Configure the digital presynaptic event input for synapse 1.
  pinMode(pins.gpio.syn2_d,         INPUT);                                           // Configure the digital presynaptic event input for synapse 2.

  pinMode(pins.gpio.buzzer_button,  INPUT_PULLDOWN);                                  // Configure the buzzer toggle button with internal pull-down (released LOW, pressed HIGH).
  pinMode(pins.gpio.led_button,     INPUT_PULLDOWN);                                  // Configure the LED toggle button with internal pull-down (released LOW, pressed HIGH).

/*====================================================================================================*/
/*                                     Hardware PWM configuration                                     */

  ledcAttach(pins.gpio.led_r, spike.ledc_Freq, spike.ledc_Resolution);                // Attach hardware PWM to the red membrane-voltage indicator channel.
  ledcAttach(pins.gpio.led_g, spike.ledc_Freq, spike.ledc_Resolution);                // Attach hardware PWM to the green membrane-voltage indicator channel.
  ledcAttach(pins.gpio.led_b, spike.ledc_Freq, spike.ledc_Resolution);                // Attach hardware PWM to the blue membrane-voltage indicator channel.

  ledcAttach(pins.gpio.led_stim_r, spike.ledc_Freq, spike.ledc_Resolution);           // Attach hardware PWM to the red stimulus-status indicator channel.
  ledcAttach(pins.gpio.led_stim_g, spike.ledc_Freq, spike.ledc_Resolution);           // Attach hardware PWM to the green stimulus-status indicator channel.
  ledcAttach(pins.gpio.led_stim_b, spike.ledc_Freq, spike.ledc_Resolution);           // Attach hardware PWM to the blue stimulus-status indicator channel.

  ledcAttach(pins.gpio.stim_d, spike.ledc_Freq, spike.ledc_Resolution);               // Attach hardware PWM to the light-stimulus output, independently of the RGB status indicator.

/*====================================================================================================*/
/*                               Initial digital and PWM output states                                */

  digitalWrite(pins.gpio.spike,      LOW);                                            // Keep the buzzer silent at startup.
  digitalWrite(pins.gpio.axon_d,     LOW);                                            // Keep the axonal output LOW to avoid reporting an unintended spike.

  ledcWrite(pins.gpio.led_r,          0);                                             // Set the red membrane-voltage LED PWM duty to zero.
  ledcWrite(pins.gpio.led_g,          0);                                             // Set the green membrane-voltage LED PWM duty to zero.
  ledcWrite(pins.gpio.led_b,          0);                                             // Set the blue membrane-voltage LED PWM duty to zero.

  ledcWrite(pins.gpio.led_stim_r,     0);                                             // Set the red stimulus-status LED PWM duty to zero.
  ledcWrite(pins.gpio.led_stim_g,     0);                                             // Set the green stimulus-status LED PWM duty to zero.
  ledcWrite(pins.gpio.led_stim_b,     0);                                             // Set the blue stimulus-status LED PWM duty to zero.

  ledcWrite(pins.gpio.stim_d,         0);                                             // Set the light-stimulus PWM duty to zero, disabling the light stimulus at startup.

/*====================================================================================================*/
/*                              Physical button debounce initialisation                               */

  // Initialise the raw and stable states from the actual button levels so startup does not
  // manufacture a rising-edge event if a button is already held down.

  buzzerButton.lastStable = buzzerButton.lastRaw = digitalRead(pins.gpio.buzzer_button); // Seed both buzzer-button debounce states with the current GPIO level.
  ledButton.lastStable    = ledButton.lastRaw    = digitalRead(pins.gpio.led_button);    // Seed both LED-button debounce states with the current GPIO level.

/*====================================================================================================*/
/*                               Random-number generator initialisation                               */

  randomSeed(esp_random());                                                           // Seed Arduino pseudo-random generation from the ESP32 hardware RNG; pharmacology is seeded separately in setup().

/*====================================================================================================*/
/*                           SPI bus and external converter initialisation                            */

  // Chip-select (CS) is active LOW for these converters. Set each CS HIGH before starting SPI.
  // The ADC/DAC library controls its own CS pin; the shared bus has no dedicated hardware CS.

  pinMode(pins.spi.cs_adc1, OUTPUT); digitalWrite(pins.spi.cs_adc1, HIGH);            // Configure and deselect the first MCP3208 ADC.
  pinMode(pins.spi.cs_adc2, OUTPUT); digitalWrite(pins.spi.cs_adc2, HIGH);            // Configure and deselect the second MCP3208 ADC.
  pinMode(pins.spi.cs_dac,  OUTPUT); digitalWrite(pins.spi.cs_dac,  HIGH);            // Configure and deselect the MCP4922 DAC.

  SPI.begin(pins.spi.sck, pins.spi.miso, pins.spi.mosi, -1);                          // Start the shared SPI bus using the configured SCK, MISO and MOSI pins; -1 disables hardware CS.

  ADC1.begin(pins.spi.cs_adc1);                                                       // Initialise the first external 12-bit ADC using its assigned chip-select pin.
  ADC2.begin(pins.spi.cs_adc2);                                                       // Initialise the second external 12-bit ADC using its assigned chip-select pin.
  DAC.begin(pins.spi.cs_dac);                                                         // Initialise the external dual-channel 12-bit DAC using its assigned chip-select pin.
  DAC.write(stim_dac_zero, stim.pin_stim_current);                                    // Set the analogue stimulus-current output to nominal zero current (DAC code 2048).

/*====================================================================================================*/
/*                                   Seed physical control filters                                    */

  init_PotFilters();                                                                  // Read all seven potentiometers now that SPI and the ADCs are ready; seed their filter histories.
}
