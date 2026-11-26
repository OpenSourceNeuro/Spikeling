/* SPDX-License-Identifier: GPL-3.0-or-later */
/* ========================================================================================================

  Spikeling V3.0 – Main Firmware
  ---------------------------------------------------------------------------------------------------------

  Open-source, spiking neuron simulator running an Izhikevich-style model.
    Project      : Spikeling
    Repository   : https://github.com/OpenSourceNeuro/Spikeling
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
  (c) 2025 Maxime Zimmermann and contributors.
  This is free software; you can redistribute it and/or modify it under the terms of the GNU General Public
  License as published by the Free Software Foundation; 
  ====================================================================================================== */



// // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // 
/*                                        Header import                                                  */ 

  //#include "WiFi_functions.h"                                                          
  #include "Core_functions.h"
  #include "Serial_functions.h"
  #include "User_settings.h"

  #if !ARDUINO_USB_CDC_ON_BOOT
  #error "Enable USB CDC On Boot"
  #endif
  #if CONFIG_FREERTOS_UNICORE || ARDUINO_RUNNING_CORE != 1
  #error "Big Spiky requires dual-core ESP32-S3 with Arduino running on core 1"
  #endif

// // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // 
/*                                             Setup                                                     */ 

void setup() {
  HardwareSettings();                                                                           // Initialise all components
  calibrate_PhotodiodeDark();                                                                   // Set dark baseline with stim outputs forced OFF
  calibrate_StimulusCurrentInZero();                                                             // Sample Current-In while stimulus outputs are still neutral
  SerialFunctions();                                                                            // Initialise Serial commands
  pharmSeed(pharmacology.seed);
  pharmResetIntrinsic(neuron.v);
  synchroniseModelClock();                                                                      // Calibration delays do not advance model time
  //setupWifiAP();
  //Mode_opening();
}



// // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // 
/*                                          Main Loop                                                    */ 

void loop() {

  //wifiLoop();                                                                                   // Keep websocket responsive

  timing.current_us = micros();

  const uint32_t elapsed_us = timing.current_us - timing.lastStep_us;
  if (elapsed_us >= timing.step_us) {
    const bool wasVoltageClamp = clampMode == ClampMode::VoltageClamp;
    voltageClamp.missed_wall_period = wasVoltageClamp &&
      uint64_t(elapsed_us) >= 2ULL*timing.step_us;
    if (wasVoltageClamp) {
      // A late VC tick advances once. Never replay old wall time as an ADC/noise/
      // synapse burst after USB backpressure or another scheduling pause.
      timing.lastStep_us = timing.current_us;
    } else {
      timing.lastStep_us += timing.step_us;                                                     // Original CC cadence between handovers
    }

    const uint32_t prototype_tick_started_us = micros();
    voltageClamp.trace.begin(prototype_tick_started_us, elapsed_us);
    SCmd.readSerial();                                                                          // Reads Serial for external commands
    if (voltageClamp.trace.capturing) voltageClamp.trace.mark(vc::TraceStage::Command,micros());
    
    poll_ToggleButtons();                                                                       // Read buzzer/LED toggle buttons (raw + time)
    update_ToggleButtons();                                                                     // Toggle buzzer/LED enable flags when pressed
    
    update_PatchInput();                                                                        // Sets Voltage membrane clamp value or inject Current      

    update_Noise();                                                                             // Sets Noise current level

    update_Photodiode();                                                                        // Sets Light generated current

    ++stpStepCount;                                                                              // Advance model-time event clock once per shared CC/VC integration step
    update_Synapse(syn1, syn1.defaultdecay);                                                    // Sets Synapse 1 current

    update_Synapse(syn2, syn2.defaultdecay);                                                    // Sets Synapse 2 current
    pharmSyncReceptorFromGain(0, syn1.gain);                                                    // Derive Synapse 1 receptor from physical knob or GUI gain; clear incompatible tails only on polarity transitions.
    pharmSyncReceptorFromGain(1, syn2.gain);                                                    // Derive Synapse 2 receptor independently, without touching STP or RNG.
    if (voltageClamp.trace.capturing) voltageClamp.trace.mark(vc::TraceStage::Input,micros());
    if (pharmacology.enabled) {
      const uint32_t audit_tick = (clampMode == ClampMode::VoltageClamp) ? voltageClamp.tick + 1U : stpStepCount; // Preserve VC2 sample alignment and use the shared model-step counter for CC events.
      pharmStepSynapse(0, syn1.risingEdge, syn1.event_gain, syn1.decay, neuron.v, neuron.dt_ms, audit_tick, syn1.gain != 0.0f ? syn1.event_gain/syn1.gain : 1.0f);
      pharmStepSynapse(1, syn2.risingEdge, syn2.event_gain, syn2.decay, neuron.v, neuron.dt_ms, audit_tick, syn2.gain != 0.0f ? syn2.event_gain/syn2.gain : 1.0f);
    }
    if (voltageClamp.trace.capturing) voltageClamp.trace.mark(vc::TraceStage::Release,micros());

    update_StimulusOutput();                                                                    // Determines Analog and Digital Values
    
    update_StimulusCurrentIn();                                                                 // Computes the dynamic Stimulus current 

    update_StimulusStatusLED();                                                                 // Mirror stimulus on RGB LED (intensity + polarity)

    // Shared inputs advance once; the selected membrane backend advances below.
                                                                 
    update_AllCurrent();                                                                        // Apply all current to the model
    if (voltageClamp.trace.capturing) voltageClamp.trace.mark(vc::TraceStage::Stimulus,micros());



/*                         Selected membrane backend: passive VC or original Izhikevich CC                 */

    if (clampMode == ClampMode::VoltageClamp) {
      update_PassiveVoltageClamp();
    } else if (pharmacology.enabled) {
      pharmStepIntrinsic(neuron.v, neuron.u, neuron.a, neuron.b, neuron.c, neuron.d,
                         neuron.dt_ms, neuron.total_current, false, neuron.Vm_peak);
      if (neuron.v <= neuron.Vm_min) neuron.v = neuron.Vm_min;
      if (voltageClamp.rearm_spike_output) {
        pharmacology.intrinsic.verified_event = false;
        if (neuron.v < neuron.Vm_spike) voltageClamp.rearm_spike_output = false;
      }
    } else {
      // Original CC equations, sequential update order and spike reset.
      neuron.v = neuron.v + neuron.dt_ms*(0.04 * neuron.v * neuron.v + 5*neuron.v + 140 - neuron.u + neuron.total_current);
      neuron.u = neuron.u + neuron.dt_ms*(neuron.a * (neuron.b * neuron.v - neuron.u));
      if (neuron.v >= neuron.Vm_peak) {
        neuron.v = neuron.c;
        neuron.u = neuron.u + neuron.d;
      }
      if (neuron.v <= neuron.Vm_min) neuron.v = neuron.Vm_min;
    }

    if (voltageClamp.trace.capturing) voltageClamp.trace.mark(vc::TraceStage::Membrane,micros());
    if (pharmacology.enabled && clampMode == ClampMode::CurrentClamp)
      pharmUpdateVerifiedSpikeOutput();
    else update_Spike();
    if (voltageClamp.trace.capturing) voltageClamp.trace.mark(vc::TraceStage::Output,micros());

    send_SamplePacket();                                                                        // Quantize the current state data and send it as a compact binary frame.
    if (voltageClamp.trace.capturing)
      voltageClamp.trace.finish(static_cast<uint32_t>(voltageClamp.tick),voltageClamp.solve_us,
                                micros(),timing.step_us);
    if (clampMode == ClampMode::VoltageClamp)
      voltageClamp.previous_loop_us = micros() - prototype_tick_started_us;
  }
}



