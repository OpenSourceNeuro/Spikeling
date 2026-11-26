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
    - Gaussian noise library

  Description  :
    This sketch configures the Spikeling hardware, runs the Izhikevich neuron model in real time, handles 
    all analog/digital IO (Vm, synapses, photodiode, stimulus, noise), and streams compact binary packets 
    to the host GUI for oscilloscope-style visualisation and control.

  Arduino IDE — Tools menu settings used for this build :
    Core / Board --------------------------------------------------------------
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
  #include "Core_functions.h"                                                        // Shared input processing, neuronal outputs and telemetry.
  #include "Serial_functions.h"                                                       // Provides serial command handling and communication with the host GUI.
  //#include "WiFi_functions.h"                                                         // Optional Wi-Fi support; disabled in this sketch.                                                   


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

void setup() {
  HardwareSettings();                                                                 // Initialise the board hardware and firmware settings before taking input measurements.
  calibrate_PhotodiodeDark();                                                         // Measure the photodiode dark baseline with the stimulus outputs forced off.
  calibrate_StimulusCurrentInZero();                                                  // Measure the stimulus current-input zero offset while stimulus outputs remain neutral.
  SerialFunctions();                                                                  // Initialise the serial interface and register supported serial commands.
  pharmSeed(pharmacology.seed);                                                       // Seed the pharmacology random-number generator with the configured seed.
  pharmResetIntrinsic(neuron.v);                                                      // Reset the intrinsic pharmacology model using the initial membrane voltage.
  synchroniseModelClock();                                                            // Synchronise the model clock after calibration so startup delays do not count as model time.
  //setupWifiAP();                                                                      // Optional Wi-Fi access point initialisation; currently disabled.
  //Mode_opening();                                                                     // Optional opening-mode routine; currently disabled.
}



// // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // 
/*                                          Main Loop                                                    */ 

void loop() {

  //wifiLoop();                                                                         // Optional WebSocket service; disabled together with the Wi-Fi module.

/* ========================================================================================================================================================
  Wall-clock time (microseconds) determines when a step is executed; model time (neuron.dt_ms, milliseconds) determines the numerical integration interval.
  Current clamp (CC) preserves the original cadence; voltage clamp (VC) skips overdue periods to avoid bursts of input sampling. 
  ====================================================================================================================================================== */

  timing.current_us = micros();                                                       // Read the current microsecond timestamp from the ESP32 clock.

  const uint32_t elapsed_us = timing.current_us - timing.lastStep_us;                 // Compute elapsed wall-clock time since the last scheduled model step; unsigned subtraction handles timer wraparound.

  if (elapsed_us >= timing.step_us) {                                                 // Execute one model step only when the configured wall-clock interval has elapsed.
    const bool wasVoltageClamp = clampMode == ClampMode::VoltageClamp;                  // Record the clamp mode before serial commands are processed in this step.
    voltageClamp.missed_wall_period = wasVoltageClamp && uint64_t(elapsed_us) >= 2ULL*timing.step_us; // Flag a missed wall-clock period in VC when at least two step intervals have elapsed.

    if (wasVoltageClamp) {                                                            // Use the voltage-clamp scheduling policy if the step began in VC.
      timing.lastStep_us = timing.current_us;                                           // Resynchronise VC to the current time; do not replay overdue ADC, noise or synaptic updates in a burst.
    } 
    else {                                                                            // Otherwise, use the current-clamp scheduling policy.
      timing.lastStep_us += timing.step_us;                                             // Advance the scheduled time by one interval to preserve the original CC cadence.
    }

    const uint32_t prototype_tick_started_us = micros();                              // Capture the wall-clock start time of this step for diagnostic timing.
    voltageClamp.trace.begin(prototype_tick_started_us, elapsed_us);                  // Begin the voltage-clamp diagnostic trace for this step, recording the elapsed interval.
    SCmd.readSerial();                                                                // Read incoming serial data and process recognised commands from the host GUI.

    if (voltageClamp.trace.capturing) {                                               // Record command-stage timing only when diagnostic trace capture is active.
      voltageClamp.trace.mark(vc::TraceStage::Command,micros());                        // Timestamp the completion of serial command processing.
    }
    
    poll_ToggleButtons();                                                             // Sample the physical LED and buzzer toggle buttons and their timing state.
    update_ToggleButtons();                                                           // Update the LED and buzzer enable flags in response to recognised button presses.
    
    update_PatchInput();                                                              // Update the patch input as an injected current (CC) or command voltage (VC).

    update_Noise();                                                                   // Update the noise contribution to the model current.

    update_Photodiode();                                                              // Update the light-dependent current generated from the photodiode input.

    ++stpStepCount;                                                                   // Advance the shared CC/VC model-step counter used by short-term plasticity (STP) and events.

    update_Synapse(syn1, syn1.defaultdecay);                                          // Update synapse 1 using its configured default decay parameter.
    pharmSyncReceptorFromGain(0, syn1.gain);                                          // Synchronise synapse 1 receptor polarity with its gain; clear incompatible tails only on polarity transitions.

    update_Synapse(syn2, syn2.defaultdecay);                                          // Update synapse 2 using its configured default decay parameter.
    pharmSyncReceptorFromGain(1, syn2.gain);                                          // Synchronise synapse 2 receptor polarity independently, without resetting STP or the random-number generator.
    
    if (voltageClamp.trace.capturing) {                                               // Record input-stage timing if diagnostic capture is active.
      voltageClamp.trace.mark(vc::TraceStage::Input,micros());                        // Timestamp completion of the input and receptor-synchronisation updates.
    }
    
    if (pharmacology.enabled) {                                                       // Advance the pharmacological synapse model only when pharmacology is enabled.
      const uint32_t audit_tick = (clampMode == ClampMode::VoltageClamp) ?              // The final argument of each pharmStepSynapse() call is event_gain / gain when gain is non-zero, or 1.0 when gain is zero to avoid division by zero.
                                voltageClamp.tick + 1U :                                // Use the next VC tick for VC2 sample alignment,
                                stpStepCount;                                           // or the shared model-step counter for CC events.

      pharmStepSynapse(0, syn1.risingEdge, syn1.event_gain, syn1.decay, neuron.v, neuron.dt_ms,  // Advance pharmacological synapse 1 using its rising-edge event, event gain, decay, Vm and step duration.
                      audit_tick, syn1.gain != 0.0f ? syn1.event_gain/syn1.gain : 1.0f); 
      pharmStepSynapse(1, syn2.risingEdge, syn2.event_gain, syn2.decay, neuron.v, neuron.dt_ms, // Advance pharmacological synapse 2 using its own rising-edge event, gain and decay.
                      audit_tick, syn2.gain != 0.0f ? syn2.event_gain/syn2.gain : 1.0f);
    }

    if (voltageClamp.trace.capturing) {                                               // Record pharmacological release-stage timing if diagnostic capture is active.
      voltageClamp.trace.mark(vc::TraceStage::Release,micros());                        // Timestamp completion of the optional pharmacological synapse updates.
    }

    update_StimulusOutput();                                                          // Update the analogue and digital stimulus outputs.
    
    update_StimulusCurrentIn();                                                       // Update the current contribution from the stimulus current input.

    update_StimulusStatusLED();                                                       // Update the stimulus RGB LED to reflect stimulus intensity and polarity.
                                                                 
    update_AllCurrent();                                                              // Update the model's total current from the individual input contributions.
    
    if (voltageClamp.trace.capturing) {                                               // Record stimulus-stage timing if diagnostic capture is active.
      voltageClamp.trace.mark(vc::TraceStage::Stimulus,micros());                       // Timestamp completion of the stimulus and total-current updates.
    }


/* ===================================================================================================== */
/*                 Membrane model selection: voltage clamp, pharmacological CC or Izhikevich CC          */

    if (clampMode == ClampMode::VoltageClamp) {                                       // Select the voltage-clamp backend when VC mode is active.
      update_PassiveVoltageClamp();                                                     // Run the voltage-clamp update routine instead of the current-clamp equations.
    } 
    else if (pharmacology.enabled) {                                                  // In current clamp, select the pharmacology-aware model if pharmacology is enabled.
      pharmStepIntrinsic(neuron.v, neuron.u, neuron.a, neuron.b, neuron.c, neuron.d,    // Advance the pharmacology-aware intrinsic model using the neuron state, model parameters, time step, total current and spike peak threshold. The call also passes false as its mode argument.
                         neuron.dt_ms, neuron.total_current, false, neuron.Vm_peak);

      if (neuron.v <= neuron.Vm_min) {                                                // Check whether Vm has reached or fallen below its configured lower bound.
        neuron.v = neuron.Vm_min;                                                       // Limit Vm to the minimum allowed membrane voltage.
      }

      if (voltageClamp.rearm_spike_output) {                                          // Check whether spike output is awaiting rearming.
        pharmacology.intrinsic.verified_event = false;                                  // Suppress the verified spike-event flag while spike output is awaiting rearming.
        if (neuron.v < neuron.Vm_spike) {                                               // Check whether Vm has fallen below the spike-output threshold.
          voltageClamp.rearm_spike_output = false;                                        // Rearm spike output once Vm is below that threshold.
        }
      }
    } 
    else {                                                                            // Otherwise, run the original Izhikevich current-clamp model.
      neuron.v = neuron.v + neuron.dt_ms*(0.04 * neuron.v * neuron.v + 5*neuron.v + 140 - neuron.u + neuron.total_current); // v is membrane voltage; u is the recovery variable. a and b control recovery dynamics, while c and d define the post-spike reset. Integrate membrane voltage v by an explicit Euler step using the total model current.
      neuron.u = neuron.u + neuron.dt_ms*(neuron.a * (neuron.b * neuron.v - neuron.u)); // Integrate recovery variable u by one Euler step using the newly updated v.
      if (neuron.v >= neuron.Vm_peak) {                                               // Detect when Vm reaches the model's spike peak threshold.
        neuron.v = neuron.c;                                                            // Reset the membrane voltage to the model reset parameter c.
        neuron.u = neuron.u + neuron.d;                                                 // Increase the recovery variable by the model reset increment d.
      }
      if (neuron.v <= neuron.Vm_min) {                                                // Check whether the updated Vm is below or at the configured lower limit.
        neuron.v = neuron.Vm_min;                                                       // Clamp the membrane voltage to that lower limit.
      }
    }

    if (voltageClamp.trace.capturing) {                                               // Record membrane-stage timing if diagnostic capture is active.
      voltageClamp.trace.mark(vc::TraceStage::Membrane,micros());                       // Timestamp completion of the selected membrane-model update.
    }

    if (pharmacology.enabled && clampMode == ClampMode::CurrentClamp) {               // Select verified spike-event output for pharmacology-enabled current clamp.
      pharmUpdateVerifiedSpikeOutput();                                               // Update the spike outputs using the pharmacology model's verified event state.
    }
    else update_Spike();                                                              // Otherwise, use the standard spike-output update routine.

    if (voltageClamp.trace.capturing) {                                               // Record output-stage timing if diagnostic capture is active.
      voltageClamp.trace.mark(vc::TraceStage::Output,micros());                         // Timestamp completion of the spike-output update.
    }

    send_SamplePacket();                                                              // Quantise the current sample and transmit it as a compact binary packet to the host GUI.
    
    if (voltageClamp.trace.capturing){                                                // Finalise the timing trace only if diagnostic capture is active.
      voltageClamp.trace.finish(static_cast<uint32_t>(voltageClamp.tick),voltageClamp.solve_us,micros(),timing.step_us); // Record the VC tick, solver duration, end timestamp and configured step period.
    }

    if (clampMode == ClampMode::VoltageClamp) {                                       // Update the previous-step duration only when voltage clamp is currently active.
      voltageClamp.previous_loop_us = micros() - prototype_tick_started_us;             // Measure the elapsed wall-clock duration since the recorded start of the step.
    }
  }
}