/* SPDX-License-Identifier: GPL-3.0-or-later */
// Spikeling_V2: PCB V2.0–V2.4 — V2-M1G compilation accepted; hardware acceptance pending.
// Derived from Firmware/Spikeling_V3 at d0414d929ed159027a60d3016fe23f8c4a1a94f5.
// V2 GPIO, converters, indicator startup and UART are adapted.
// Both targets compiled successfully at 83b79eb (Arduino-ESP32 3.3.12).
// Legacy 5 V board: compilation only; do not power or upload before electrical remediation.

/* ========================================================================================================

  Spikeling_V2 — Main firmware (PCB v2.0–v2.4)
  ---------------------------------------------------------------------------------------------------------

  Open-source spiking neuron simulator derived from the modern V3 firmware.
    Project      : Spikeling
    Repository   : https://github.com/OpenSourceNeuro/Spikeling
    Website      : https://www.opensourceneuro.com/index.php/education/spikeling/
    File         : Spikeling_V2.ino
    Target board : ESP32-WROOM-32 / ESP32 Dev Module
    Author       : Maxime Zimmermann
    License      : GPL-3.0-or-later (https://www.gnu.org/licenses/gpl-3.0.html)

  V2-H2 development status:
    V2 GPIO, analogue I/O, provisional calibration, indicators and UART are
    adapted. Physical preset cycling and the Charlieplex display driver are
    ported from the M3 implementation. Electrical acceptance remains pending.

  Scientific implementation:
    The V3 fixed 0.1 ms model tick, CC, pharmacology and VC solver logic,
    event processing and wire frame layouts are inherited. Measured
    calibration and hardware acceptance remain outstanding.
    See README.md for the intended hardware target and outstanding work.

  Toolchain:
    Arduino target: ESP32 Dev Module, not ESP32S3 Dev Module.
    Core 3.3.12 is the accepted M1G compile profile.
    Do not enable native USB CDC. Use the compile-check script for regression.
    Do not power original 5 V interfaces until electrically remediated.

  ---------------------------------------------------------------------------------------------------------
  November 2026
  This is free software; you can redistribute it and/or modify it under the terms of the GNU General Public
  License as published by the Free Software Foundation;
  ====================================================================================================== */


// // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // //
/*                                      User configuration                                               */

// The sketch selects PCB v2.0–v2.4. User_settings.h only exposes the optional
// physical buzzer button. Vm colour is fixed. Hardware acceptance remains pending.

  #include "User_settings.h"                                                          // Load user-configurable firmware settings.



// // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // //
/*                                       Firmware modules                                                */

  #include "General_settings.h"                                                      // Shared neuronal model, timing and input state.
  #include "Hardware_settings.h"                                                     // Physical pin mapping and ADC/DAC configuration.
  #include "Potentiometer_functions.h"                                               // Physical knob filtering and control state.
  #include "Indicator_functions.h"                                                   // Vm RGB, buzzer and optional physical buzzer button.
  #include "Hardware_functions.h"                                                    // Board initialisation and filter seeding.
  #include "Clamp_functions.h"                                                       // Current-clamp and voltage-clamp integration.
  #include "CurrentClamp_functions.h"                                                // Legacy numerical CC step and reset-event detection.
  #include "Core_functions.h"                                                        // Shared input processing and neuronal output rendering; includes telemetry and spike I/O.
  #include "Serial_functions.h"                                                       // ASCII commands, validation and solicited binary status responses.
  #include "ModeButton_functions.h" // Wall-clock debounce and physical preset cycling.
  //#include "WiFi_functions.h"                                                         // Dormant experimental Wi-Fi path; not equivalent to UART (disabled).


// // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // //
/*                                  Build configuration checks                                           */
  #include <esp_arduino_version.h>
  #if !defined(CONFIG_IDF_TARGET_ESP32) || !CONFIG_IDF_TARGET_ESP32
    #error "Select ESP32 Dev Module (original ESP32, not ESP32-S3)"
  #endif
  #if defined(ARDUINO_USB_CDC_ON_BOOT) && ARDUINO_USB_CDC_ON_BOOT
    #error "V2 requires UART0 Serial, not native USB CDC"
  #endif
  #if ESP_ARDUINO_VERSION != ESP_ARDUINO_VERSION_VAL(3,3,12)
    #error "V2 UART transport requires Arduino-ESP32 core 3.3.12 for initial acceptance"
  #endif
  #if defined(CORE_DEBUG_LEVEL) && CORE_DEBUG_LEVEL != 0
    #error "Select Core Debug Level: None to protect UART0 binary telemetry"
  #endif
  #if CONFIG_FREERTOS_UNICORE || ARDUINO_RUNNING_CORE != 1
    #error "Spikeling requires dual-core ESP32 with Arduino running on core 1"
  #endif


// // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // //
/*                                             Setup                                                     */

/**
 * @brief Initialise hardware, references and numerical/output state before scheduling.
 * @details UART and converters are configured first; the optical and electrical calibration
 *          routines run before edge acquisition. The optical reference assumes
 *          the intended ambient light, and Current-In assumes a neutral input.
 *          Noise and release RNGs have separate seeds. Initial Vm is published
 *          without generating an action potential. Incoming TTL acquisition starts
 *          only after calibration, and the final clock anchor excludes startup time.
 * @note Serial commands are registered here; processing occurs in scheduled loop updates.
 */
void setup() {
  HardwareSettings();                                                                 // Initialise the board hardware and firmware settings before taking input measurements.
  calibrate_PhotodiodeBaseline();  // Store the ambient optical reference with local stimulus outputs inactive.
  calibrate_CurrentInZero();                                                  // Measure the external Current-In zero offset while stimulus outputs remain neutral.
  SerialFunctions();                                                                  // Register supported serial commands; UART is already initialised.
  pharmSeed(pharmacology.seed);                                                       // Seed the pharmacology random-number generator with the configured seed.
  pharmResetIntrinsic(neuron.v);                                                      // Reset the intrinsic pharmacology model using the initial membrane voltage.
  renderSpikeOutputs(false);                                                         // Publish the initial Vm without a spike after calibration.
  mode_button::begin(); // Seed actual button level after calibration; no startup press.
  mode_indicator::refresh(neuron.selected_model); // Display the default preset after startup calibration.
  spike_io::beginInputs(syn1_config.pin_digital, syn2_config.pin_digital);  // Start edge acquisition after calibration.
  synchroniseModelClock();                                                            // Synchronise the model clock after calibration so startup delays do not count as model time.
  //setupWifiAP();                                                                      // Optional Wi-Fi access point initialisation; currently disabled.
}



// // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // //
/*                                          Main Loop                                                    */

/**
 * @brief Poll runtime input-zero calibration and execute at most one scheduled tick per call.
 * @details Scheduling uses unsigned elapsed microseconds; neuronal integration
 *          uses neuron_config::dt_ms. CC preserves the scheduled anchor and may
 *          catch up over successive loop calls. VC discards whole overdue wall
 *          periods and re-anchors to now. The mode at entry determines this
 *          scheduling decision; serial commands may change the backend for the
 *          tick itself. Skipped wall periods do not advance model time.
 * @note The loop is not a hard-real-time scheduler. Commands, ADC/SPI operations,
 *       event batches, numerical work and UART submission affect realised cadence.
 */
void loop() {

  //wifiLoop();                                                                         // Optional WebSocket service; disabled together with the Wi-Fi module.

/* ========================================================================================================================================================
  Wall-clock time (microseconds) determines when a step is executed; neuron_config::dt_ms (milliseconds) determines the numerical integration interval.
  Current clamp (CC) advances the anchor by one period; voltage clamp (VC) discards overdue periods to avoid bursts of input sampling.
  ====================================================================================================================================================== */

  poll_CurrentInCalibration();  // Runtime zero acquisition is independent of model cadence.
  const uint32_t current_us = micros();                                                       // Read the current microsecond timestamp from the ESP32 clock.

  const uint32_t elapsed_us = current_us - timing.lastStep_us;                 // Compute elapsed wall-clock time since the last scheduled model step; unsigned subtraction handles timer wraparound.

  if (elapsed_us >= timing.step_us) {                                                 // Execute one model step only when the configured wall-clock interval has elapsed.
    const bool wasVoltageClamp = clampMode == ClampMode::VoltageClamp;                  // Record the clamp mode before serial commands are processed in this step.

    if (wasVoltageClamp) {                                                            // Use the voltage-clamp scheduling policy if the step began in VC.
      telemetry_transport::noteVcSchedule(elapsed_us, timing.step_us);  // Count whole overdue wall periods, without replaying them.
      timing.lastStep_us = current_us;                                           // Resynchronise VC to the current time; do not replay overdue ADC, noise or synaptic updates in a burst.
    }
    else {                                                                            // Otherwise, use the current-clamp scheduling policy.
      timing.lastStep_us += timing.step_us;                                             // Advance the scheduled time by one interval to preserve the original CC cadence.
    }

    // Commands are serviced before inputs; changes in ownership, model and clamp mode
    // therefore affect this tick. Status replies snapshot the state at command handling,
    // not necessarily the state in the scientific packet at the end of the tick.
    SCmd.readSerial();                                                                // Read incoming serial data and process recognised commands from the host GUI.
    // Service the debounced physical press after UART commands, before inputs.
    // If both select in one tick, the physical press advances the latest model.
    if (mode_button::pressed()) {
      applyNeuronPreset(mode_button::nextPreset(neuron.selected_model));
    }
    mode_indicator::refresh(neuron.selected_model); // Reflect the successfully applied model identity.


    poll_ToggleButtons();                                                             // Sample optional buzzer button only when enabled.
    update_ToggleButtons();                                                           // Apply a recognised buzzer-button press.

    update_PatchInput();                                                              // Update the patch input as an injected current (CC) or command voltage (VC).

    update_Noise();                                                                   // Update the noise contribution to the model current.

    update_Photodiode();                                                              // Update the light-dependent current generated from the photodiode input.

    ++stpStepCount;                                                                   // Advance the shared CC/VC model-step counter used by short-term plasticity (STP) and events.

    // Atomically consume both pending TTL counts. Edges captured after this boundary
    // wait for a later tick; the batch shares one receiving model timestamp. Analogue
    // presynaptic Vm is acquired separately for monitoring.
    const auto incoming = spike_io::takeEvents();  // Snapshot both channels at one boundary.
    update_Synapse(syn1, syn1_config, 0, incoming.syn1);
    update_Synapse(syn2, syn2_config, 1, incoming.syn2);

    update_StimulusOutput();                                                          // Update the analogue and digital stimulus outputs.

    update_CurrentIn();                                                               // Decode the external Current-In signal as CC current or a VC voltage increment.


    update_AllCurrent();                                                              // Assemble the input current; VC separately resolves its voltage command.
    // Stimulus outputs are physical signals, not an automatic local injection.
    // update_AllCurrent selects legacy or pharmacological synaptic current, never both.



/* ===================================================================================================== */
/*                 Membrane model selection: voltage clamp, pharmacological CC or Izhikevich CC          */

    bool sample_ok = true;
    bool spike_event = false;  // Only an actual CC model reset or verified pharmacological spike can set this flag.
    float model_current = neuron.total_current;
    float model_dt = neuron_config::dt_ms;
    if (clampMode == ClampMode::VoltageClamp) {                                       // Select the voltage-clamp backend when VC mode is active.
      sample_ok = update_VoltageClamp();                                                     // Run the voltage-clamp update routine instead of the current-clamp equations.
    }
    else if (neuron.cc_numerical_fault) {
      sample_ok = false;  // Do not publish artificial CC data after divergence.
    }
    else if (!neuron.cc_cadence.advance(neuron.selected_model, neuron.total_current,
                                        neuron_config::dt_ms, model_current, model_dt)) {
      pharmacology.intrinsic.verified_event = false; // Held Vm; no new model spike on this sample tick.
    }
    else if (pharmacology.enabled) {                                                  // In current clamp, select the pharmacology-aware model if pharmacology is enabled.
      pharmStepIntrinsic(neuron.v, neuron.u, neuron.a, neuron.b, neuron.c, neuron.d,    // Advance the pharmacology-aware CC model; false selects non-VC operation.
                         model_dt, model_current, false, neuron_config::Vm_peak,
                         neuron.selected_model, &neuron.cc_numerical_fault);

      if (neuron.v <= neuron_config::Vm_min) {                                                // Check whether Vm has reached or fallen below its configured lower bound.
        neuron.v = neuron_config::Vm_min;                                                       // Limit Vm to the minimum allowed membrane voltage.
      }

      spike_event = pharmacology.intrinsic.verified_event;
    }
    else {
      spike_event = current_clamp::stepIzhikevich(
          neuron.v, neuron.u, neuron.a, neuron.b, neuron.c, neuron.d,
          model_current, model_dt,
          neuron_config::Vm_min, neuron_config::Vm_peak,
          neuron.selected_model, &neuron.cc_numerical_fault);
    }

    // Conventional CC publishes its reset event; pharmacological CC publishes its
    // verified event. The rendered peak is separate from the internal state.
    // In VC spike_event remains false, including during a rejected solver step.
    // The VC solver retains the last accepted membrane state on rejection, while
    // input/event processing and protocol time have already advanced.
    if (clampMode != ClampMode::VoltageClamp && neuron.cc_numerical_fault) {
      // Hold safe reference output, suppress spikes and omit invalid CC samples
      // until an explicit NEU/NE selection clears the latch. No auto-restart.
      neuron.v = neuron.v_rest;
      neuron.u = initialRecovery(neuron.selected_model, neuron.b, neuron.v);
      spike_event = false;
      sample_ok = false;
    }
    renderSpikeOutputs(spike_event);

    // A successful numerical tick attempts one sample submission, not guaranteed
    // host delivery. Rejected numerical ticks count as solver omissions, not UART failures.
    if (sample_ok) send_SamplePacket();  // Never transmit rejected solver output as a new sample.
    else telemetry_transport::noteSolverOmission();


  }
}
