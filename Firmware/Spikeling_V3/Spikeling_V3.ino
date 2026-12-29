/* SPDX-License-Identifier: GPL-3.0-or-later */
/* ========================================================================================================

  Spikeling V3.0 – Main Firmware
  ---------------------------------------------------------------------------------------------------------

  Open-source, spiking neuron simulator running an Izhikevich-style model.
    Project      : Spikeling
    Repository   : https://github.com/OpenSourceNeuro/Spikeling
    Website      : https://www.opensourceneuro.com/index.php/education/spikeling/
    File         : Spikeling_V3.ino
    Board        : ESP32-S3-WROOM-1
    Author       : Maxime Zimmermann
    License      : GPL-3.0-or-later (https://www.gnu.org/licenses/gpl-3.0.html)

  Libraries :
    - Arduino core for ESP32
    - MCP_ADC
    - MCP_DAC
    - SerialCommand

  Description  :
    This sketch configures Spikeling hardware and schedules a fixed 0.1 ms model tick independently
    of the requested wall-clock update period. Conventional CC uses the Izhikevich model; optional
    pharmacological CC and passive/active equivalent-circuit VC use separate numerical backends.
    Physical controls, electrical and optical input, asynchronous TTL events and stimulus outputs
    are integrated into the scheduled loop. USB carries ASCII commands and binary samples/status.
    See README.md in this directory for the module inventory, units and limitations.

  Arduino IDE — Tools menu settings used for this build :
    Core / Board --------------------------------------------------------------
      ESP32 Arduino core:              3.3.12 (enforced by the guarded HWCDC path)
      Tools > Arduino Runs On:        Core 1 (dual-core required)
      Tools > Board:                 ESP32S3 Dev Module
      Tools > USB Mode:              Hardware CDC and JTAG (wording may vary)
      Tools > USB CDC On Boot:       Enabled

    CPU / Flash / PSRAM ------------------------------------------------------
      Tools > CPU Frequency:         240MHz
      Tools > Flash Frequency:       80MHz
      Tools > Flash Mode:            QIO 80MHz
      Tools > Flash Size:            4MB
      Tools > PSRAM:                 Disabled

  ---------------------------------------------------------------------------------------------------------
  November 2026
  This is free software; you can redistribute it and/or modify it under the terms of the GNU General Public
  License as published by the Free Software Foundation;
  ====================================================================================================== */


// // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // //
/*                                      User configuration                                               */

// To customise the membrane-voltage (Vm) LED colour:
//    Open the User_settings.h tab in the Arduino IDE.
//    Replace the colour name after VmLedColour:: with any colour listed in the VmLedColour enumeration.
//    The selected colour determines the hue of the Vm indicator, while its brightness varies with the membrane voltage.
//    Action-potential flashes remain white.
//    The stimulus LED is unaffected by this setting.

  #include "User_settings.h"                                                          // Load user-configurable firmware settings.



// // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // //
/*                                       Firmware modules                                                */

  #include "General_settings.h"                                                      // Shared neuronal model, timing and input state.
  #include "Hardware_settings.h"                                                     // Physical pin mapping and ADC/DAC configuration.
  #include "Potentiometer_functions.h"                                               // Physical knob filtering and control state.
  #include "Indicator_functions.h"                                                   // RGB LEDs, buzzer and physical toggle buttons.
  #include "Hardware_functions.h"                                                    // Board initialisation and filter seeding.
  #include "Clamp_functions.h"                                                       // Current-clamp and voltage-clamp integration.
  #include "CurrentClamp_functions.h"                                                // Legacy numerical CC step and reset-event detection.
  #include "Core_functions.h"                                                        // Shared input processing and neuronal output rendering; includes telemetry and spike I/O.
  #include "Serial_functions.h"                                                       // ASCII commands, validation and solicited binary status responses.
  //#include "WiFi_functions.h"                                                         // Dormant experimental Wi-Fi path; not equivalent to USB (see FW-19 in README).


// // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // //
/*                                  Build configuration checks                                           */
  #if !ARDUINO_USB_CDC_ON_BOOT                                                        // Reject builds in which native USB CDC is not enabled at boot.
    #error "Enable USB CDC On Boot"                                                     // Stop compilation and tell the uploader which Arduino IDE setting to enable.
    #endif

  #if CONFIG_FREERTOS_UNICORE || ARDUINO_RUNNING_CORE != 1                            // Require two CPU cores and the Arduino application running on core 1.
    #error "Spikeling requires dual-core ESP32-S3 with Arduino running on core 1"       // Stop compilation if the core configuration is incompatible with this firmware.
    #endif


// // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // //
/*                                             Setup                                                     */

/**
 * @brief Initialise hardware, references and numerical/output state before scheduling.
 * @details USB and converters are configured first; the optical and electrical calibration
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
  SerialFunctions();                                                                  // Register supported serial commands; USB is already initialised.
  pharmSeed(pharmacology.seed);                                                       // Seed the pharmacology random-number generator with the configured seed.
  pharmResetIntrinsic(neuron.v);                                                      // Reset the intrinsic pharmacology model using the initial membrane voltage.
  renderSpikeOutputs(false);                                                         // Publish the initial Vm without a spike after calibration.
  spike_io::beginInputs(syn1_config.pin_digital, syn2_config.pin_digital);  // Start edge acquisition after calibration.
  synchroniseModelClock();                                                            // Synchronise the model clock after calibration so startup delays do not count as model time.
  //setupWifiAP();                                                                      // Optional Wi-Fi access point initialisation; currently disabled.
  //Mode_opening();                                                                     // Historical, disabled call; no active implementation in this sketch.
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
 *       event batches, numerical work and USB submission affect realised cadence.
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


    poll_ToggleButtons();                                                             // Sample the physical LED and buzzer toggle buttons and their timing state.
    update_ToggleButtons();                                                           // Update the LED and buzzer enable flags in response to recognised button presses.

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

    update_StimulusStatusLED();                                                       // Update the stimulus RGB LED to reflect stimulus intensity and polarity.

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
    // host delivery. Rejected numerical ticks count as solver omissions, not USB failures.
    if (sample_ok) send_SamplePacket();  // Never transmit rejected solver output as a new sample.
    else telemetry_transport::noteSolverOmission();


  }
}
