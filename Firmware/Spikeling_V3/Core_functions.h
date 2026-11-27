#pragma once  
   
#include "General_settings.h"                              // Shared neuronal and input state.
#include "Hardware_settings.h"                             // Board hardware and converter instances.
#include "Indicator_functions.h"                           // LED and buzzer output helpers.
#include "Stimulus_functions.h"
#include "Telemetry_functions.h"
// Hardware-level verified-spike outputs share the original GPIO/LED/DAC driver.

/* ================= Original validated module: Pharmacology_outputs.h ================= */
/* SPDX-License-Identifier: GPL-3.0-or-later */
/* ========================================================================================================
  Spikeling V3 - Verified-spike hardware outputs in optional pharmacology mode
  ---------------------------------------------------------------------------------------------------------
  Requires General_settings.h and Pharmacology_intrinsic.h. The unmodified legacy output path
  remains active when pharmacology is OFF. In the optional path ONLY verified APs activate outputs.
  (c) 2026 Open Source Neuro contributors. GPL-3.0-or-later.
  ====================================================================================================== */
/* Show a verified AP through the unchanged output pins, PWM calibration and 12-bit DAC mapping.
   Input: one-tick verified_event from the intrinsic model; called instead of update_Spike()
   only when pharmacology is enabled and current-clamp is active. Failed TTX upstrokes
   cannot activate TTL, spike LED or buzzer, nor generate the analogue +30 mV spike marker. */
// The rendering path is shared; spike detection remains backend-specific.
inline void writeAxonVmOutput() {
  axon.norm = (neuron.v_out - neuron.Vm_min) * axon.Vm_range;
  axon.norm = constrain(axon.norm, 0.0f, 1.0f);
  axon.dacVal = axon.norm * dac_max + 0.5f;
  DAC.write(axon.dacVal, axon.pin_analog);
}

inline void renderSpikeOutputs(bool indicateSpike) {
  neuron.v_out = indicateSpike ? neuron.Vm_peak : neuron.v;
  digitalWrite(axon.pin_digital, indicateSpike ? HIGH : LOW);

  if (spike.LED_enable) {
    if (indicateSpike) setSpikeRgbLedWhite();
    else setVmRgbLed(vmLedDuty(neuron.v_out));
  }
  // Explicitly deassert the buzzer whenever it is disabled, even during a spike.
  digitalWrite(pins.gpio.spike, (indicateSpike && spike.Buzzer_enable) ? HIGH : LOW);
  writeAxonVmOutput();
}

inline void pharmUpdateVerifiedSpikeOutput() {
  const bool verified = pharmacology.intrinsic.verified_event;
  neuron.spike = verified;
  renderSpikeOutputs(verified);
}

// // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // 
/*                                          Noise Generator                                              */

inline void update_Noise() {

  if (pot.use_noise_pot) {                           // Physical knob controls the noise amplitude.
    const uint16_t noise_raw = ADC2.read(noise.pot_pin);                      // Read the physical noise knob.
    noise.pot_value = (int16_t)noise.pot_filt.update(noise_raw, timing.step_us);      // Filter the ADC reading.

    if (noise.pot_value <= pot.deadzone_counts) {             // Treat the bottom dead zone as zero amplitude.
      noise.amp = 0.0f;
    } 
    else {
      noise.amp = (noise.pot_value - pot.deadzone_counts) * noise.pot_scaling;                         // Preserve the existing knob-to-amplitude mapping.
    }
  } 
  
  else if (noise.gui_amplitude_enabled) {
    const float knob_max_amp = (float(bits12) - float(pot.deadzone_counts)) * noise.pot_scaling; // Calculate the maximum amplitude available from the physical knob.
    noise.amp = (noise.gui_amp / 100.0f) * knob_max_amp; // Interpret the GUI level as a percentage of that amplitude.

  }
  else {                                        // Legacy NO1 directly controls noise.current.
    return;                                         // Preserve that sample until another command.
  }

  noise.newSigma = noise.sigma_per_amp * noise.amp;                 // Preserve the existing amplitude-to-sigma mapping.

  if (noise.newSigma <= 0.0f) {                      // Zero amplitude must produce exactly zero noise.
    noise.sigma = 0.0f;
    noise.var = 0.0f;
    noise.current = 0.0f;
    return;                                         // Avoid drawing from a zero-variance distribution.
  }

  if ( noise.sigma <= 0.0f || fabsf(noise.newSigma - noise.sigma) > noise.kSigmaUpdateEps) {                                               // Update distribution parameters when needed.
    noise.sigma = noise.newSigma;                   // Store the accepted standard deviation.
    noise.var = noise.sigma * noise.sigma;           // Calculate its variance.
    noise.dist.variance = noise.var;                 // Configure the existing Gaussian generator.
    noise.dist.mean = noise.mean;                    // Preserve the configured mean, normally zero.
  }

  noise.current = noise.dist.random();               // Draw a fresh sample on every model loop.
}

// // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // 
/*                                              PhotoDiode                                               */

inline void calibrate_PhotodiodeBaseline(uint16_t nSamples = 200, uint16_t sampleDelay_ms = 2) {// Calibrate the photodiode "dark" baseline at boot.

  // Force stimulus outputs OFF during calibration
  ledcWrite(pins.gpio.stim_d, 0);                 // stim PWM off (stim LED / stim gate)
  DAC.write(stim_dac_zero, stim.pin_stim_current);// stim DAC off (no injected current output)

  delay(50);                                      // settle time for analog front-end

  uint32_t acc = 0;
  for (uint16_t i = 0; i < nSamples; i++) {
    acc += (uint16_t)ADC1.read(PD.pin);
    delay(sampleDelay_ms);
  }

  PD.dark_counts = (float)acc / (float)nSamples;

  // Prime the moving-average ring buffer so the first seconds after boot are stable.
  const int v = (int)lroundf(PD.dark_counts);
  PD.sum = 0;
  for (uint8_t k = 0; k < PD.windowN; k++) {
    PD.values[k] = v;
    PD.sum += v;
  }
  PD.counter = 0;
  PD.value   = (uint16_t)v;
  PD.average = PD.dark_counts;

  // Start from a neutral PD state
  PD.gain    = 0.0f;
  PD.amp     = 1.0f;
  PD.current = 0.0f;
}

// Compatibility with existing sketches and diagnostic tools.
inline void calibrate_PhotodiodeDark(uint16_t nSamples = 200, uint16_t sampleDelay_ms = 2) {
  calibrate_PhotodiodeBaseline(nSamples, sampleDelay_ms);
}



inline void update_Photodiode() {
  
  PD.value = ADC1.read(PD.pin);                                                               // Reads Photodiode value from 0 to ~400

  PD.sum -= PD.values[PD.counter];                                                            // Remove old sample
  PD.values[PD.counter] = PD.value;                                                           // Store new sample
  PD.sum += PD.value;                                                                         // Add new sample
  PD.counter++;                                                                               // Next ring-buffer slot
  if (PD.counter >= PD.windowN) {                                                             // Wrap at window length
    PD.counter = 0;
  }
  PD.average = (float)PD.sum * PD.invWindowN;                                                 // True mean of last windowN samples

  if (pot.use_photodiode_pot){                                                                // If the board Photodiode Gain is enabled:
    PD.raw = ADC1.read(PD.pot_pin);                                                             // Read PD gain knob raw ADC (0..4095)
    PD.adc = PD.pot_filt.update(PD.raw, timing.step_us);                                                        // Filtered ADC (median + IIR + deadband)
    PD.pot_value = (int16_t)((int32_t)PD.adc - (int32_t)pot.half_range);                        // Center to -2048..+2047
    
    if (PD.pot_value >= pot.deadzone_counts){                                                            // If PD potentiometer value is above the offset:
        PD.gain = (PD.pot_value - pot.deadzone_counts) * PD.pot_scaling;                                   // Generates gain value from the reading, subtracts the offset and scales it from parameters
    }else if (PD.pot_value <= -pot.deadzone_counts){                                                     // If PD potentiometer value is below the offset:
      PD.gain = (PD.pot_value + pot.deadzone_counts) * PD.pot_scaling;                                     // Generates gain value from the reading, add the offset and scales it from parameters
    }else{                                                                                      // If PD potentiometer value is within offset range:
      PD.gain = 0.0f;                                                                             // Set PD Gain to 0
    }
  } 
  PD.polarity = (PD.gain >= 0.0f) ? 1 : -1;                                                   // Set Photodiode polarity (positive if gain above 0, negative if gain stricly below 0)

  // Map photodiode reading (counts) -> normalized light (0..1) -> injected current
  PD.eff = PD.average - PD.dark_counts;                                                       // subtract dark baseline (counts)
  if (PD.eff < 0.0f) PD.eff = 0.0f;

  PD.denom = (PD.full_counts > 1e-6f) ? PD.full_counts : 1.0f;                                // avoid divide-by-zero
  PD.norm = PD.eff / PD.denom;                                                                // 0..~1
  if (PD.norm > 1.0f) PD.norm = 1.0f;

  PD.current = (PD.norm * PD.I_full) * PD.gain * PD.amp;                                      //// Generates Photodiode current, amplified by the PD_Gain readings

  if (PD.decay_enable){                                                                       // If the GUI Photodiode Decay is disabled 
    PD.decay = 0.001f;                                                                          // Set Photodiode Decay by default to 0.001
  }
  const float adaptationStep = spikeling_timing::modelStepRatio(neuron.dt_ms);
  if (PD.amp > PD.ampMin){
    PD.amp -= PD.polarity * PD.decay * PD.current * adaptationStep;  // Euler increment per model-time interval.
    if (PD.amp < PD.ampMin){                                                                    // If Photodiode Amplification becomes lower than the minimum value:
      PD.amp = PD.ampMin;                                                                         // Then Photodiode Amplification remains at the minimum value
    }
  }
  if (PD.recovery_enable){                                                                    // If the GUI Photodiode Recovery is disabled:
    PD.recovery = 0.025f;                                                                       // Set Photodiode Recovery by default to 0.025
  }
  if (PD.amp < 1.0f){                                                                         // If Photodiode Amplification is below 1:
    PD.amp = fminf(1.0f, PD.amp + PD.recovery * adaptationStep);  // Recovery must not overshoot unity.
  }
}

// // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // 
/*                                              Synapses                                                 */

inline void update_Synapse(Synapse &syn, float defaultDecay) {
  
  syn.spikeState = digitalRead(syn.pin_digital);                                              // Reads Synapse digital spike input
  if (syn.spikeState == HIGH && syn.lastSpikeState == LOW) {
    syn.risingEdge = true;
  } else {
    syn.risingEdge = false;
  }
  syn.lastSpikeState = syn.spikeState;

  if (syn.use_syn_pot){                                                                       // If the board Synapse Gain is enabled:
    syn.pot_raw = ADC1.read(syn.pot_pin);                                                       // Read Syn gain knob raw ADC (0..4095)
    syn.pot_raw_filter = syn.pot_filt.update(syn.pot_raw, timing.step_us);                                      // Filtered ADC (median + IIR + deadband)
    syn.pot_value = (int16_t)((int32_t)syn.pot_raw_filter - (int32_t)pot.half_range);           // Center to -2048..+2047
    
    if (syn.pot_value >= pot.deadzone_counts){                                                           // If the Synaptic Gain is above offset:
      syn.gain = (syn.pot_value - pot.deadzone_counts) * syn.pot_scaling;                                  // Generates Synaptic Amplification 1 from the reading, substracts the offset and scales it from parameters
    }else if (syn.pot_value <= -pot.deadzone_counts){                                                    // If the Synaptic Gain is below offset:
      syn.gain = (syn.pot_value + pot.deadzone_counts) * syn.pot_scaling;                                  // Generates Synaptic Amplification from the reading, adds the offset and scales it from parameters
    }else{                                                                                      // If the Synaptic Gain is within offset range:
      syn.gain = 0.0f;                                                                            // Set Synaptic Amplication to 0
    }
  }
  if (syn.risingEdge == true){                                                                // If Spike on Synapse is detected
    syn.event_gain = syn.gain * STP_spikeMultiplier(syn.stp, stpStepCount, neuron.dt_ms);        // One STP event update shared by legacy CC/VC and optional pharmacological release
    syn.current += syn.event_gain;                                                              // Preserve the original current-based synaptic tail, including polarity and decay
  } else {
    syn.event_gain = 0.0f;                                                                      // Never reuse a previous event gain on a tick without an incoming spike
  }
  
  if (syn.decay_enable == true){                                                              // If the GUI Synaptic Decay 1 is disabled: 
    syn.decay = defaultDecay;                                                                   // Set Synpatic Decay to default value
  }
  
  syn.current *= syn.decay;                                                                   // Decrement Synaptic 1 current towards zero

  syn.Vm_input = ADC1.read(syn.pin_analog);                                                   // Reads Synapse Vm input
  syn.Vm = mapfloat(syn.Vm_input,
                    syn.analogOffsetLow, bits12 - syn.analogOffsetHigh, 
                    neuron.Vm_min,  neuron.Vm_max);                                           // Maps Synapse Vm to Spikeling Neuron range
}

// // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // 
/*                                         Total input current                                           */

inline void update_AllCurrent() {                                                         

/*              --  Select the “primary command current” based on clamp mode  --              */
  if (clampMode == ClampMode::VoltageClamp) {                                                 // If we are in voltage clamp mode
    patch.i_command = 0.0f;                                                                     // VC consumes shared inputs before computing clamp current.
    patch.i_current = 0.0f;                                                                     // Current-In is a VC voltage command, not a second injected current.
  }
/*                               --  Current-In contribution  --                               */
  else{                                                                                       // If we are in current clamp mode
    patch.i_command = patch.current_clamp;                                                      // The command is simply the current from the clamp pot 
    patch.i_current = patch.current_input;                                                      // Include current_input (StimOut->current_input loopback generates patch.current)
  }

/*           --  Sum all current sources into the neuron’s total injected current  --           */
  neuron.total_current = patch.i_command                                                      // CC command; zero in passive VC
                       + patch.i_current                                                      // External Current-In injection (CC only)
                       + PD.current                                                           // Photodiode / light input contribution
                       + (pharmacology.enabled ? pharmacology.syn[0].effective_current : syn1.current)
                       + (pharmacology.enabled ? pharmacology.syn[1].effective_current : syn2.current)
                       + noise.current;                                                       // Noise injection contribution
}

// // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // 
/*                                       Spike and Axon output                                           */

inline void update_Spike() {
  if (voltageClamp.rearm_spike_output && neuron.v < neuron.Vm_spike)
    voltageClamp.rearm_spike_output = false;
  const bool indicateSpike = clampMode != ClampMode::VoltageClamp &&
                             !voltageClamp.rearm_spike_output &&
                             neuron.v >= neuron.Vm_spike;
  renderSpikeOutputs(indicateSpike);
}
