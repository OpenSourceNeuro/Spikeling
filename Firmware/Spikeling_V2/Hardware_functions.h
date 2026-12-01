/* SPDX-License-Identifier: GPL-3.0-or-later */
/* ========================================================================================================

  Spikeling V2 – Hardware functions
  ---------------------------------------------------------------------------------------------------------

    Project      : Spikeling
    Repository   : https://github.com/OpenSourceNeuro/Spikeling
    Website      : https://www.opensourceneuro.com/index.php/education/spikeling/
    File         : Hardware_functions.h
    Board        : ESP32-WROOM-32
    License      : GPL-3.0-or-later

  Description  :
    Initialises the physical Spikeling board at startup: serial setup (UART adaptation in M1F), GPIO directions,
    hardware PWM outputs, button debounce state, the random-number generator, SPI communication and
    the external ADCs and native ESP32 DAC outputs. Seeds the seven potentiometer filters using actual ADC readings.

  Note         :
    Hardware pin assignments are defined in Hardware_settings.h. PotFilter is implemented in
    Potentiometer_functions.h; its default parameters are in Model_settings.h (pot_config).
    setup() subsequently calibrates the photodiode and Current-In, registers serial commands,
    seeds/resets pharmacology, publishes initial Vm, starts digital edge acquisition and synchronises
    the model clock. Those operations are intentionally outside HardwareSettings().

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
#include <SPI.h>                                                                      // Shared SPI bus for external ADCs only.
#include "General_settings.h"                                                         // Provides shared model state, physical input state and serial configuration.
#include "Hardware_settings.h"                                                        // Provides the GPIO assignments, SPI converter instances and DAC constants.
#include "AnalogIO_functions.h" // Logical external ADC acquisition.
#include "ModeIndicator_functions.h" // Safe inactive mode-selection hardware.
#include "Indicator_functions.h"                                                      // Provides indicator state, PWM settings, cached output clearing and button debounce state.



// // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // //
/*                                Potentiometer filter initialisation                                 */

/**
 * @brief Configure and seed the seven physical potentiometer filters at startup.
 * @pre ADC1 and ADC2 are initialised on the shared SPI bus.
 * @details Each control has independent median, IIR low-pass and deadband history.
 *          The reference smoothing coefficient is 0.20; deadbands are in raw ADC counts
 *          (6 for centre-detent knobs, 2 for the smooth noise knob).
 *          A single real reading seeds each filter, avoiding a ramp from code zero.
 *          This does not calibrate electrical zero or select the control owner.
 *          Later host-to-physical handovers use samplePhysicalPot() to refresh stale
 *          filters from three new ADC samples (see Potentiometer_functions.h).
 * @note Runs once during startup; no model-time steps are advanced.
 */
inline void init_PotFilters() {

  // --- Patch command potentiometer (bipolar, centre-detent) ---
  patch.pot_filt.alpha        = pot_config::alpha_pot;                                        // Apply the reference IIR coefficient (dimensionless; compensated for nominal wall-clock step interval).
  patch.pot_filt.deadband     = pot_config::deadband_detent;                                  // Apply the centre-detent knob deadband (6 ADC counts by default).
  patch.pot_filt.reset(AnalogIO::read(AnalogInput::PatchPot));                                     // Seed the patch command filter with its current raw 12-bit ADC reading.

  // --- Noise amplitude potentiometer (unipolar, smooth) ---
  noise.pot_filt.alpha        = pot_config::alpha_pot;                                        // Apply the reference IIR coefficient (dimensionless; compensated for nominal wall-clock step interval).
  noise.pot_filt.deadband     = pot_config::deadband_smooth;                                  // Apply the smooth-knob deadband (2 ADC counts by default).
  noise.pot_filt.reset(AnalogIO::read(AnalogInput::NoisePot));                                     // Seed the noise amplitude filter with its current raw 12-bit ADC reading.

  // --- Photodiode gain potentiometer (bipolar, centre-detent) ---
  PD.pot_filt.alpha           = pot_config::alpha_pot;                                        // Apply the reference IIR coefficient (dimensionless; compensated for nominal wall-clock step interval).
  PD.pot_filt.deadband        = pot_config::deadband_detent;                                  // Apply the centre-detent knob deadband (6 ADC counts by default).
  PD.pot_filt.reset(AnalogIO::read(AnalogInput::PhotodiodeGainPot));                                           // Seed the photodiode gain filter with its current raw 12-bit ADC reading.

  // --- Synapse 1 gain potentiometer (bipolar, centre-detent) ---
  syn1.pot_filt.alpha         = pot_config::alpha_pot;                                        // Apply the reference IIR coefficient (dimensionless; compensated for nominal wall-clock step interval).
  syn1.pot_filt.deadband      = pot_config::deadband_detent;                                  // Apply the centre-detent knob deadband (6 ADC counts by default).
  syn1.pot_filt.reset(AnalogIO::read(syn1_config.gain_input));                                       // Seed the synapse 1 gain filter with its current raw 12-bit ADC reading.

  // --- Synapse 2 gain potentiometer (bipolar, centre-detent) ---
  syn2.pot_filt.alpha         = pot_config::alpha_pot;                                        // Apply the reference IIR coefficient (dimensionless; compensated for nominal wall-clock step interval).
  syn2.pot_filt.deadband      = pot_config::deadband_detent;                                  // Apply the centre-detent knob deadband (6 ADC counts by default).
  syn2.pot_filt.reset(AnalogIO::read(syn2_config.gain_input));                                       // Seed the synapse 2 gain filter with its current raw 12-bit ADC reading.

  // --- Stimulus strength potentiometer (bipolar, centre-detent) ---
  stim.strPot_filt.alpha      = pot_config::alpha_pot;                                        // Apply the reference IIR coefficient (dimensionless; compensated for nominal wall-clock step interval).
  stim.strPot_filt.deadband   = pot_config::deadband_detent;                                  // Apply the centre-detent knob deadband (6 ADC counts by default).
  stim.strPot_filt.reset(AnalogIO::read(AnalogInput::StimulusStrengthPot));                                 // Seed the stimulus strength filter with its current raw 12-bit ADC reading.

  // --- Stimulus frequency potentiometer (centre-detent) ---
  stim.freqPot_filt.alpha     = pot_config::alpha_pot;                                        // Apply the reference IIR coefficient (dimensionless; compensated for nominal wall-clock step interval).
  stim.freqPot_filt.deadband  = pot_config::deadband_detent;                                  // Apply the centre-detent knob deadband (6 ADC counts by default).
  stim.freqPot_filt.reset(AnalogIO::read(AnalogInput::StimulusFrequencyPot));                               // Seed the stimulus frequency filter with its current raw 12-bit ADC reading.
}


// // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // //
/*                                      Hardware initialisation                                       */

// PWM startup diagnostics: one bit per physical output, independent of GPIO numbering.
// HardwareSettings() clears both masks before attempting attachment and zero writes.
// A set bit records a failed startup operation; these masks are not part of the USB protocol.
// API success (including a confirmed cached duty) does not verify physical light or voltage output.
// The masks describe startup attempts, not the success of all later runtime writes.
namespace hardware_pwm {
  enum Channel : uint8_t {
    VmPower = 1U << 0,
    LightStimulus = 1U << 6
  };
  inline volatile uint8_t attach_fault_mask = 0;
  inline volatile uint8_t zero_fault_mask = 0;

  /// Latch a failure bit without clearing earlier failures. Called during startup.
  inline void recordResult(volatile uint8_t &mask, Channel channel, bool success) {
    if (!success) mask = uint8_t(mask | uint8_t(channel));
  }

  /// Attach a GPIO to LEDC using the shared carrier frequency (Hz) and resolution (bits).
  inline void attach(uint8_t pin, Channel channel) {
    recordResult(attach_fault_mask, channel,
                 ledcAttach(pin, spike.ledc_Freq, spike.ledc_Resolution));
  }

  /// Record a successful startup zero only if attachment also succeeded.
  inline void recordZero(Channel channel, bool confirmed) {
    // An unsuccessful attachment cannot establish a valid PWM zero.
    recordResult(zero_fault_mask, channel,
                 confirmed && !(attach_fault_mask & uint8_t(channel)));
  }
}

/**
 * @brief Initialise board peripherals before scientific acquisition starts.
 * @details Order matters: prepare serial before opening it (M1F); configure GPIO and PWM,
 *          request inactive outputs, seed button state and the independent noise PRNG,
 *          then initialise SPI/converters and physical knob filters.
 * @note Uses wall-clock startup operations only. The analogue stimulus DAC is set to
 *       its nominal neutral code; the initial analogue Vm is published later by setup().
 *       Digital synaptic interrupts are registered by setup() after calibration, not here.
 * @warning Do not initialise converters before SPI is ready. Serial adaptation is pending.
 *          GPIO/LEDC success is not a measurement of the electrical output.
 */
inline void HardwareSettings(){

/*====================================================================================================*/
/*                                  Native USB serial communication                                   */

  vc::prepareUsbTransport();                                                         // On guarded HWCDC builds, set the 4096-byte TX buffer and zero TX timeout before Serial.begin().
  Serial.begin(BaudRate);                                                             // Start native USB for commands and samples (500000 nominal baud; not a USB throughput limit).

/*====================================================================================================*/
/*                                GPIO direction and physical buttons                                 */

  // Establish inactive states as early as possible after boot.
  pinMode(pins.gpio.spike, OUTPUT);
  digitalWrite(pins.gpio.spike, LOW);
  pinMode(pins.gpio.axon_d, OUTPUT);
  digitalWrite(pins.gpio.axon_d, LOW);
  pinMode(pins.gpio.stim_d, OUTPUT);
  digitalWrite(pins.gpio.stim_d, LOW);
  initVmIndicatorPins();

  // Original ESP32 GPIO34/35 and GPIO39 are input-only with no internal pulls.
  // Synaptic TTL inputs may float when disconnected; verify on hardware.
  pinMode(pins.gpio.syn1_d, INPUT);
  pinMode(pins.gpio.syn2_d, INPUT);
  mode_indicator::begin(); // All four Charlieplex lines Hi-Z; mode input only.
  init_ToggleButtons();    // Optional buzzer switch, external pull-down.

  // Two LEDC outputs, same 20 kHz / 10-bit carrier as V3.
  // Green/blue cathodes are ordinary digital GPIOs, not PWM channels.
  hardware_pwm::attach_fault_mask = 0;
  hardware_pwm::zero_fault_mask = 0;
  hardware_pwm::attach(pins.gpio.led_common_anode, hardware_pwm::VmPower);
  hardware_pwm::attach(pins.gpio.stim_d, hardware_pwm::LightStimulus);

  clearIndicatorOutputs();
  hardware_pwm::recordZero(hardware_pwm::VmPower, spike.led_power_last == 0U);
  hardware_pwm::recordZero(hardware_pwm::LightStimulus, ledcWrite(pins.gpio.stim_d, 0));

/*====================================================================================================*/
/*                               Random-number generator initialisation                               */

  noise.sampler.seed(esp_random());                                                  // Seed the independent Gaussian noise PRNG; pharmacology is seeded separately in setup().

/*====================================================================================================*/
/*                           SPI bus and external converter initialisation                            */

  // Chip-select (CS) is active LOW for these converters. Set each CS HIGH before starting SPI.
  // The ADC library controls its own CS pin; native DACs do not use SPI.

  pinMode(pins.spi.cs_adc1, OUTPUT); digitalWrite(pins.spi.cs_adc1, HIGH);            // Configure and deselect the first MCP3208 ADC.
  pinMode(pins.spi.cs_adc2, OUTPUT); digitalWrite(pins.spi.cs_adc2, HIGH);            // Configure and deselect the second MCP3208 ADC.

  SPI.begin(pins.spi.sck, pins.spi.miso, pins.spi.mosi, -1);                          // Start the shared SPI bus using the configured SCK, MISO and MOSI pins; -1 disables hardware CS.

  AnalogIO::beginConverters();                                                       // Initialise both MCP3208 converters after shared SPI setup.
  AnalogIO::beginOutputs();                                                          // Native stimulus DAC, nominal neutral code 128.

/*====================================================================================================*/
/*                                   Seed physical control filters                                    */

  init_PotFilters();                                                                  // Seed the physical knob filters after converter startup; no ownership changes.
}
