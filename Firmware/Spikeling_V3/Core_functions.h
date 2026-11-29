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
  float norm = (neuron.v_out - neuron_config::Vm_min) * axon_config::Vm_range;
  norm = constrain(norm, 0.0f, 1.0f);
  const uint16_t dacVal = norm * dac_max + 0.5f;
  DAC.write(dacVal, pins.dac.axon_a);
}

inline void renderSpikeOutputs(bool indicateSpike) {
  neuron.v_out = indicateSpike ? neuron_config::Vm_peak : neuron.v;
  digitalWrite(pins.gpio.axon_d, indicateSpike ? HIGH : LOW);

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
  renderSpikeOutputs(verified);
}

// // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // 
/*                                          Noise Generator                                              */

inline void update_Noise() {
  float amp = 0.0f;  // Effective amplitude for this update.

  if (pot.use_noise_pot) {                           // Physical knob controls the noise amplitude.
    const uint16_t noise_raw = ADC2.read(pins.adc2.noise_pot);                      // Read the physical noise knob.
    const int16_t pot_value = (int16_t)noise.pot_filt.update(noise_raw, timing.step_us);      // Filter the ADC reading.

    if (pot_value <= pot_config::deadzone_counts) {             // Treat the bottom dead zone as zero amplitude.
      amp = 0.0f;
    } 
    else {
      amp = (pot_value - pot_config::deadzone_counts) * noise_config::pot_scaling;                         // Preserve the existing knob-to-amplitude mapping.
    }
  } 
  
  else if (noise.gui_amplitude_enabled) {
    const float knob_max_amp = (float(bits12) - float(pot_config::deadzone_counts)) * noise_config::pot_scaling; // Calculate the maximum amplitude available from the physical knob.
    amp = (noise.gui_amp / 100.0f) * knob_max_amp; // Interpret the GUI level as a percentage of that amplitude.

  }
  else {                                        // Legacy NO1 directly controls noise.current.
    return;                                         // Preserve that sample until another command.
  }

  const float newSigma = noise_config::sigma_per_amp * amp;                 // Preserve the existing amplitude-to-sigma mapping.

  if (newSigma <= 0.0f) {                      // Zero amplitude must produce exactly zero noise.
    noise.sigma = 0.0f;
    noise.current = 0.0f;
    return;                                         // Avoid drawing from a zero-variance distribution.
  }

  if ( noise.sigma <= 0.0f || fabsf(newSigma - noise.sigma) > noise_config::kSigmaUpdateEps) {                                               // Update distribution parameters when needed.
    noise.sigma = newSigma;                   // Store the accepted standard deviation.
    const float variance = noise.sigma * noise.sigma;           // Calculate its variance.
    noise.dist.variance = variance;                 // Configure the existing Gaussian generator.
    noise.dist.mean = noise_config::mean;                    // Preserve the configured mean, normally zero.
  }

  noise.current = noise.dist.random();               // Draw a fresh sample on every model loop.
}

// // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // 
/*                                              PhotoDiode                                               */

inline void calibrate_PhotodiodeBaseline(uint16_t nSamples = 200, uint16_t sampleDelay_ms = 2) {// Calibrate the photodiode "dark" baseline at boot.

  // Force stimulus outputs OFF during calibration
  ledcWrite(pins.gpio.stim_d, 0);                 // stim PWM off (stim LED / stim gate)
  DAC.write(stim_dac_zero, static_cast<int>(pins.dac.stim_a));// stim DAC off (no injected current output)

  delay(50);                                      // settle time for analog front-end

  uint32_t acc = 0;
  for (uint16_t i = 0; i < nSamples; i++) {
    acc += (uint16_t)ADC1.read(pins.adc1.pd);
    delay(sampleDelay_ms);
  }

  PD.dark_counts = (float)acc / (float)nSamples;

  // Prime the moving-average ring buffer so the first seconds after boot are stable.
  const int v = (int)lroundf(PD.dark_counts);
  PD.sum = 0;
  for (uint8_t k = 0; k < photodiode_config::window_size; k++) {
    PD.values[k] = v;
    PD.sum += v;
  }
  PD.counter = 0;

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
  
  const uint16_t value = ADC1.read(pins.adc1.pd);                                                               // Reads Photodiode value from 0 to ~400

  PD.sum -= PD.values[PD.counter];                                                            // Remove old sample
  PD.values[PD.counter] = value;                                                           // Store new sample
  PD.sum += value;                                                                         // Add new sample
  PD.counter++;                                                                               // Next ring-buffer slot
  if (PD.counter >= photodiode_config::window_size) {                                                             // Wrap at window length
    PD.counter = 0;
  }
  const float average = (float)PD.sum * photodiode_config::inv_window_size;                                                 // True mean of last windowN samples

  if (pot.use_photodiode_pot){                                                                // If the board Photodiode Gain is enabled:
    const uint16_t raw = ADC1.read(pins.adc1.pd_pot);                                                             // Read PD gain knob raw ADC (0..4095)
    const uint16_t adc = PD.pot_filt.update(raw, timing.step_us);                                                        // Filtered ADC (median + IIR + deadband)
    const int16_t pot_value = (int16_t)((int32_t)adc - (int32_t)pot_config::half_range);                        // Center to -2048..+2047
    
    if (pot_value >= pot_config::deadzone_counts){                                                            // If PD potentiometer value is above the offset:
        PD.gain = (pot_value - pot_config::deadzone_counts) * photodiode_config::pot_scaling;                                   // Generates gain value from the reading, subtracts the offset and scales it from parameters
    }else if (pot_value <= -pot_config::deadzone_counts){                                                     // If PD potentiometer value is below the offset:
      PD.gain = (pot_value + pot_config::deadzone_counts) * photodiode_config::pot_scaling;                                     // Generates gain value from the reading, add the offset and scales it from parameters
    }else{                                                                                      // If PD potentiometer value is within offset range:
      PD.gain = 0.0f;                                                                             // Set PD Gain to 0
    }
  } 
  const int polarity = (PD.gain >= 0.0f) ? 1 : -1;                                                   // Set Photodiode polarity (positive if gain above 0, negative if gain stricly below 0)

  // Map photodiode reading (counts) -> normalized light (0..1) -> injected current
  float eff = average - PD.dark_counts;                                                       // subtract dark baseline (counts)
  if (eff < 0.0f) eff = 0.0f;

  const float denom = (photodiode_config::full_counts > 1e-6f) ? photodiode_config::full_counts : 1.0f;                                // avoid divide-by-zero
  float norm = eff / denom;                                                                // 0..~1
  if (norm > 1.0f) norm = 1.0f;

  PD.current = (norm * photodiode_config::I_full) * PD.gain * PD.amp;                                      //// Generates Photodiode current, amplified by the PD_Gain readings

  if (PD.decay_enable){                                                                       // If the GUI Photodiode Decay is disabled 
    PD.decay = photodiode_config::default_decay;                                                                          // Set Photodiode Decay by default to 0.001
  }
  const float adaptationStep = spikeling_timing::modelStepRatio(neuron_config::dt_ms);
  if (PD.amp > photodiode_config::ampMin){
    PD.amp -= polarity * PD.decay * PD.current * adaptationStep;  // Euler increment per model-time interval.
    if (PD.amp < photodiode_config::ampMin){                                                                    // If Photodiode Amplification becomes lower than the minimum value:
      PD.amp = photodiode_config::ampMin;                                                                         // Then Photodiode Amplification remains at the minimum value
    }
  }
  if (PD.recovery_enable){                                                                    // If the GUI Photodiode Recovery is disabled:
    PD.recovery = photodiode_config::default_recovery;                                                                       // Set Photodiode Recovery by default to 0.025
  }
  if (PD.amp < 1.0f){                                                                         // If Photodiode Amplification is below 1:
    PD.amp = fminf(1.0f, PD.amp + PD.recovery * adaptationStep);  // Recovery must not overshoot unity.
  }
}

// // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // 
/*                                              Synapses                                                 */

inline void update_Synapse(Synapse &syn, const SynapseConfig &config) {
  
  const uint8_t spikeState = digitalRead(config.pin_digital);                                              // Reads Synapse digital spike input
  if (spikeState == HIGH && syn.lastSpikeState == LOW) {
    syn.risingEdge = true;
  } else {
    syn.risingEdge = false;
  }
  syn.lastSpikeState = spikeState;

  if (syn.use_syn_pot){                                                                       // If the board Synapse Gain is enabled:
    const uint16_t pot_raw = ADC1.read(config.pot_pin);                                                       // Read Syn gain knob raw ADC (0..4095)
    const uint16_t pot_raw_filter = syn.pot_filt.update(pot_raw, timing.step_us);                                      // Filtered ADC (median + IIR + deadband)
    const int16_t pot_value = (int16_t)((int32_t)pot_raw_filter - (int32_t)pot_config::half_range);           // Center to -2048..+2047
    
    if (pot_value >= pot_config::deadzone_counts){                                                           // If the Synaptic Gain is above offset:
      syn.gain = (pot_value - pot_config::deadzone_counts) * config.pot_scaling;                                  // Generates Synaptic Amplification 1 from the reading, substracts the offset and scales it from parameters
    }else if (pot_value <= -pot_config::deadzone_counts){                                                    // If the Synaptic Gain is below offset:
      syn.gain = (pot_value + pot_config::deadzone_counts) * config.pot_scaling;                                  // Generates Synaptic Amplification from the reading, adds the offset and scales it from parameters
    }else{                                                                                      // If the Synaptic Gain is within offset range:
      syn.gain = 0.0f;                                                                            // Set Synaptic Amplication to 0
    }
  }
  if (syn.risingEdge == true){                                                                // If Spike on Synapse is detected
    syn.event_gain = syn.gain * STP_spikeMultiplier(syn.stp, stpStepCount, neuron_config::dt_ms);        // One STP event update shared by legacy CC/VC and optional pharmacological release
    syn.current += syn.event_gain;                                                              // Preserve the original current-based synaptic tail, including polarity and decay
  } else {
    syn.event_gain = 0.0f;                                                                      // Never reuse a previous event gain on a tick without an incoming spike
  }
  
  if (syn.decay_enable == true){                                                              // If the GUI Synaptic Decay 1 is disabled: 
    syn.decay = config.defaultdecay;                                                                   // Set Synpatic Decay to default value
  }
  
  syn.current *= syn.decay;                                                                   // Decrement Synaptic 1 current towards zero

  const uint16_t Vm_input = ADC1.read(config.pin_analog);                                                   // Reads Synapse Vm input
  syn.Vm = mapfloat(Vm_input,
                    config.analogOffsetLow, bits12 - config.analogOffsetHigh, 
                    neuron_config::Vm_min,  neuron_config::Vm_max);                                           // Maps Synapse Vm to Spikeling Neuron range
}

// // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // 
/*                                         Total input current                                           */

inline void update_AllCurrent() {                                                         

/*              --  Select the “primary command current” based on clamp mode  --              */
  float i_command;
  float i_current;
  if (clampMode == ClampMode::VoltageClamp) {                                                 // If we are in voltage clamp mode
    i_command = 0.0f;                                                                     // VC consumes shared inputs before computing clamp current.
    i_current = 0.0f;                                                                     // Current-In is a VC voltage command, not a second injected current.
  }
/*                               --  Current-In contribution  --                               */
  else{                                                                                       // If we are in current clamp mode
    i_command = patch.current_clamp;                                                      // The command is simply the current from the clamp pot 
    i_current = patch.current_input;                                                      // Include current_input (StimOut->current_input loopback generates patch.current)
  }

/*           --  Sum all current sources into the neuron’s total injected current  --           */
  neuron.total_current = i_command                                                      // CC command; zero in passive VC
                       + i_current                                                      // External Current-In injection (CC only)
                       + PD.current                                                           // Photodiode / light input contribution
                       + (pharmacology.enabled ? pharmacology.syn[0].effective_current : syn1.current)
                       + (pharmacology.enabled ? pharmacology.syn[1].effective_current : syn2.current)
                       + noise.current;                                                       // Noise injection contribution
}

// // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // 
/*                                       Spike and Axon output                                           */

inline void update_Spike() {
  if (voltageClamp.rearm_spike_output && neuron.v < neuron_config::Vm_spike)
    voltageClamp.rearm_spike_output = false;
  const bool indicateSpike = clampMode != ClampMode::VoltageClamp &&
                             !voltageClamp.rearm_spike_output &&
                             neuron.v >= neuron_config::Vm_spike;
  renderSpikeOutputs(indicateSpike);
}
