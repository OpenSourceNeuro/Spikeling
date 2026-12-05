/** @file Core_functions.h
 * @brief Shared input processing, current summation and axonal rendering.
 * @details Called from the scheduled model loop. Physical knob filtering uses
 *          wall-clock cadence; sensor averaging, adaptation and synaptic tails
 *          advance once per model tick. Incoming TTL counts are captured by
 *          SpikeIO_functions.h before this module processes them. The analogue
 *          presynaptic Vm channel is monitoring only, not a release trigger.
 */
#pragma once
   
#include "General_settings.h"                              // Shared neuronal and input state.
#include "Hardware_settings.h"                             // Board hardware and converter instances.
#include "AnalogIO_functions.h" // Logical external ADC acquisition.
#include "Indicator_functions.h"                           // LED and buzzer output helpers.
#include "Stimulus_functions.h"
#include "Telemetry_functions.h"
#include "SpikeIO_functions.h"
// Shared spike-output driver derived from Pharmacology_outputs.h.
// (c) 2026 Open Source Neuro contributors. GPL-3.0-or-later.
// A mathematical CC spike event (not a voltage-level test) drives the shared
// TTL, rendered Vm, RGB and buzzer outputs. VC never requests a spike event.
/** @brief Map rendered Vm (mV) to the axonal DAC's unsigned 8-bit code.
 * @note Saturates outside the configured voltage span and rounds to the
 *       nearest code. Does not change the internal neuronal voltage.
 */
inline void writeAxonVmOutput() {
  float norm = (neuron.v_out - neuron_config::Vm_min) * axon_config::Vm_range;
  norm = constrain(norm, 0.0f, 1.0f);
  const uint16_t dacVal = norm * dac_max + 0.5f;
  AnalogIO::write(AnalogOutput::AxonVm, dacVal);
}

/** @brief Render a completed numerical update and its optional CC spike.
 * @param indicateSpike True only for a mathematical reset/verified CC event.
 * @details A spike substitutes Vm_peak for the rendered voltage for this tick;
 *          internal Vm retains the post-reset state. TTL pulse separation is
 *          delegated to spike_io; LED/buzzer enables affect indicators only.
 *          VC callers pass false, including when a solver update is rejected.
 */
inline void renderSpikeOutputs(bool indicateSpike) {
  neuron.v_out = indicateSpike ? neuron_config::Vm_peak : neuron.v;
  spike_io::publishEvent(pins.gpio.axon_d, indicateSpike);

  if (spike.LED_enable) {
    if (indicateSpike) setSpikeRgbLedWhite();
    else setVmRgbLed(vmLedDuty(neuron.v_out));
  } else {
    clearIndicatorOutputs(); // Retry a failed darkness request even while disabled.
  }
  // Explicitly deassert the buzzer whenever it is disabled, even during a spike.
  digitalWrite(pins.gpio.spike, (indicateSpike && spike.Buzzer_enable) ? HIGH : LOW);
  writeAxonVmOutput();
}

// // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // 
/*                                          Noise Generator                                              */

/** @brief Resolve noise ownership and sample one injected current per tick.
 * @details Physical amplitude starts above the lower ADC dead zone. Host
 *          amplitude (0..100 percent) scales the same physical maximum.
 *          sigma_per_amp converts amplitude to a standard deviation in model
 *          current units. Invalidate the knob filter while host-owned; the
 *          next physical sample refreshes it rather than replaying old state.
 */
inline void update_Noise() {
  float amp = 0.0f;  // Effective amplitude for this update.

  if (noise.source == ControlSource::Physical) {                           // Physical knob controls the noise amplitude.
    const int16_t pot_value = (int16_t)samplePhysicalPot(AnalogInput::NoisePot, noise.pot_filt, timing.step_us);

    if (pot_value <= pot_config::deadzone_counts) {             // Treat the bottom dead zone as zero amplitude.
      amp = 0.0f;
    } 
    else {
      amp = (pot_value - pot_config::deadzone_counts) * noise_config::pot_scaling;                         // Preserve the existing knob-to-amplitude mapping.
    }
  } 
  
  else {                                         // Host amplitude; same onboard Gaussian generator.
    noise.pot_filt.invalidate();
    const float knob_max_amp = (float(bits12) - float(pot_config::deadzone_counts)) * noise_config::pot_scaling; // Calculate the maximum amplitude available from the physical knob.
    amp = (noise.gui_amp / 100.0f) * knob_max_amp; // Interpret the GUI level as a percentage of that amplitude.

  }

  const float newSigma = noise_config::sigma_per_amp * amp;                         // Preserve the physical and host amplitude mapping.
  noise.sigma = (std::isfinite(newSigma) && newSigma > 0.0f) ? newSigma : 0.0f;      // Report the actual requested standard deviation.
  noise.current = noise.sampler.sample(noise.sigma, noise_config::mean);             // One Gaussian sample per model step; zero amplitude draws nothing.
}

// // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // 
/*                                              PhotoDiode                                               */

/** @brief Measure the startup optical baseline and prime the moving average.
 * @param nSamples Number of ADC observations; must be greater than zero.
 * @param sampleDelay_ms Wall-clock delay following each observation.
 * @pre External ADCs, DAC and stimulus PWM have been initialised.
 * @details Requests neutral analogue stimulus and zero optical PWM, waits
 *          50 ms, then averages raw counts. The default 200 observations at
 *          2 ms spacing include ambient illumination; no absolute darkness
 *          or optical power calibration is guaranteed. Resets light-current
 *          state and fills the ten-sample window with the rounded baseline.
 * @warning Blocking startup operation; do not call in the scheduled model loop.
 */
inline void calibrate_PhotodiodeBaseline(uint16_t nSamples = 200, uint16_t sampleDelay_ms = 2) {

  // Force stimulus outputs OFF during calibration
  ledcWrite(pins.gpio.stim_d, 0);                 // stim PWM off (stim LED / stim gate)
  AnalogIO::write(AnalogOutput::Stimulus, stim_dac_zero); // Nominal electrical neutral.

  delay(50);                                      // settle time for analog front-end

  uint32_t acc = 0;
  for (uint16_t i = 0; i < nSamples; i++) {
    acc += (uint16_t)AnalogIO::read(AnalogInput::Photodiode);
    delay(sampleDelay_ms);
  }

  PD.dark_counts = (float)acc / (float)nSamples;

  // Seed the full moving-average window to avoid a zero-filled startup transient.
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



/** @brief Convert the optical sensor reading to signed model current.
 * @details Average the latest ten model samples (including primed startup
 *          history), subtract the fixed baseline, rectify and cap the result
 *          at full_counts. Multiply by I_full, the signed gain and the current
 *          sensitivity amp. Positive gain excites; negative gain inhibits.
 *          After computing current, reduce sensitivity in proportion to its
 *          magnitude and add linear recovery toward one. Both increments are
 *          scaled by modelStepRatio; this is a phenomenological adaptation
 *          rule, not an exponential recovery or a phototransduction model.
 *          Gain ownership is independent of decay/recovery overrides.
 */
inline void update_Photodiode() {
  
  const uint16_t value = AnalogIO::read(AnalogInput::Photodiode);                                                               // Raw 12-bit ADC code; board-specific normalisation after baseline subtraction.

  PD.sum -= PD.values[PD.counter];                                                            // Remove old sample
  PD.values[PD.counter] = value;                                                           // Store new sample
  PD.sum += value;                                                                         // Add new sample
  PD.counter++;                                                                               // Next ring-buffer slot
  if (PD.counter >= photodiode_config::window_size) {                                                             // Wrap at window length
    PD.counter = 0;
  }
  const float average = (float)PD.sum * photodiode_config::inv_window_size;                                                 // Mean of the fixed-size model-sample window (ADC counts).

  if (PD.gain_source == ControlSource::Physical) {  // Read physical photodiode gain only while the knob owns it.
    const uint16_t adc = samplePhysicalPot(AnalogInput::PhotodiodeGainPot, PD.pot_filt, timing.step_us);
    const int16_t pot_value = (int16_t)((int32_t)adc - (int32_t)pot_config::half_range);                        // Center to -2048..+2047
    
    if (pot_value >= pot_config::deadzone_counts){                                                            // If PD potentiometer value is above the offset:
        PD.gain = (pot_value - pot_config::deadzone_counts) * photodiode_config::pot_scaling;                                   // Generates gain value from the reading, subtracts the offset and scales it from parameters
    }else if (pot_value <= -pot_config::deadzone_counts){                                                     // If PD potentiometer value is below the offset:
      PD.gain = (pot_value + pot_config::deadzone_counts) * photodiode_config::pot_scaling;                                     // Generates gain value from the reading, add the offset and scales it from parameters
    }else{                                                                                      // If PD potentiometer value is within offset range:
      PD.gain = 0.0f;                                                                             // Set PD Gain to 0
    }
  } else {
    PD.pot_filt.invalidate();
  }
  const int polarity = (PD.gain >= 0.0f) ? 1 : -1;                                                   // Set Photodiode polarity (positive if gain above 0, negative if gain stricly below 0)

  // Map photodiode reading (counts) -> normalized light (0..1) -> injected current
  float eff = average - PD.dark_counts;                                                       // subtract dark baseline (counts)
  if (eff < 0.0f) eff = 0.0f;

  const float denom = (photodiode_config::full_counts > 1e-6f) ? photodiode_config::full_counts : 1.0f;                                // avoid divide-by-zero
  float norm = eff / denom;                                                                // 0..~1
  if (norm > 1.0f) norm = 1.0f;

  PD.current = (norm * photodiode_config::I_full) * PD.gain * PD.amp;                                      //// Generates Photodiode current, amplified by the PD_Gain readings

  if (PD.decay_source == ParameterSource::Default) {  // Use the configured default decay.
    PD.decay = photodiode_config::default_decay;                                                                          // Set Photodiode Decay by default to 0.001
  }
  const float adaptationStep = spikeling_timing::modelStepRatio(neuron_config::dt_ms);
  if (PD.amp > photodiode_config::ampMin){
    PD.amp -= polarity * PD.decay * PD.current * adaptationStep;  // Euler increment per model-time interval.
    if (PD.amp < photodiode_config::ampMin){                                                                    // If Photodiode Amplification becomes lower than the minimum value:
      PD.amp = photodiode_config::ampMin;                                                                         // Then Photodiode Amplification remains at the minimum value
    }
  }
  if (PD.recovery_source == ParameterSource::Default) {  // Use the configured default recovery.
    PD.recovery = photodiode_config::default_recovery;                                                                       // Set Photodiode Recovery by default to 0.025
  }
  if (PD.amp < 1.0f){                                                                         // If Photodiode Amplification is below 1:
    PD.amp = fminf(1.0f, PD.amp + PD.recovery * adaptationStep);  // Recovery must not overshoot unity.
  }
}

// // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // 
/*                                              Synapses                                                 */

/** @brief Process one channel's captured TTL batch, then advance its tails.
 * @param syn Mutable per-channel legacy current, gain and STP state.
 * @param config Wiring, scaling and default retention coefficient.
 * @param channel Zero-based pharmacology channel (0 or 1).
 * @param event_count Number of captured rising edges for this receiver tick.
 * @details Resolve gain first and synchronise automatic receptor identity.
 *          Each event advances STP and adds a separate signed increment to
 *          the legacy tail, even when pharmacology is enabled. The optional
 *          pharmacology path additionally evaluates release per event. All
 *          edges in a batch share one model timestamp; no sub-tick recovery
 *          is inferred. Apply retention and receptor kinetics once after the
 *          batch, including when it is empty. The analogue Vm sample is read
 *          for monitoring only and never determines event_count.
 * @note The legacy tail is retained in parallel, not summed with the optional
 *       effective current. Gain changes affect new events, not old legacy tails.
 */
inline void update_Synapse(Synapse &syn, const SynapseConfig &config,
                           uint8_t channel, uint32_t event_count) {
  if (syn.gain_source == ControlSource::Physical) {  // Read physical synaptic gain only while the knob owns it.
    const uint16_t pot_raw_filter = samplePhysicalPot(config.gain_input, syn.pot_filt, timing.step_us);
    const int16_t pot_value = (int16_t)((int32_t)pot_raw_filter - (int32_t)pot_config::half_range);           // Center to -2048..+2047
    
    if (pot_value >= pot_config::deadzone_counts){                                                           // If the Synaptic Gain is above offset:
      syn.gain = (pot_value - pot_config::deadzone_counts) * config.pot_scaling;                                  // Generates Synaptic Amplification 1 from the reading, substracts the offset and scales it from parameters
    }else if (pot_value <= -pot_config::deadzone_counts){                                                    // If the Synaptic Gain is below offset:
      syn.gain = (pot_value + pot_config::deadzone_counts) * config.pot_scaling;                                  // Generates Synaptic Amplification from the reading, adds the offset and scales it from parameters
    }else{                                                                                      // If the Synaptic Gain is within offset range:
      syn.gain = 0.0f;                                                                            // Set Synaptic Amplication to 0
    }
  } else {
    syn.pot_filt.invalidate();
  }
  // Update receptor identity before adding events (including polarity changes).
  pharmSyncReceptorFromGain(channel, syn.gain);
  for (uint32_t i = 0; i < event_count; ++i) {
    // All captured edges in this batch share the receiving model tick.
    const float event_gain = syn.gain * STP_spikeMultiplier(
        syn.stp, stpStepCount, neuron_config::dt_ms);
    syn.current += event_gain;
    if (pharmacology.enabled)
      pharmAccumulateSynapticEvent(channel, event_gain);
  }

  if (syn.decay_source == ParameterSource::Default) {  // Use this synapse's configured default decay.
    syn.decay = config.defaultdecay;                                                                   // Set Synpatic Decay to default value
  }
  
  syn.current *= syn.decay;                                                                   // Retain the configured fraction of this channel's tail per model tick.

  if (pharmacology.enabled)
    pharmAdvanceSynapse(channel, syn.decay, neuron.v, neuron_config::dt_ms);

  const uint16_t Vm_input = AnalogIO::read(config.vm_input);                                                   // Reads Synapse Vm input
  syn.Vm = mapfloat(Vm_input,
                    config.adc_low, config.adc_high, 
                    neuron_config::Vm_min,  neuron_config::Vm_max);                                           // Maps Synapse Vm to Spikeling Neuron range
}

// // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // 
/*                                         Total input current                                           */

/** @brief Assemble the shared inward-current contribution for the active solver.
 * @details CC includes both patch commands; VC handles Current-In as a voltage
 *          increment instead. Select either legacy or optional pharmacology
 *          synaptic current per channel, never both. All terms here use legacy
 *          model units; update_VoltageClamp() converts the shared input to nA
 *          and replaces pre-evaluated receptor currents with conductance terms
 *          in conductance mode. The reported VC clamp current is computed there.
 */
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
    i_current = patch.current_input;                                                      // Include external Current-In as an injected current in CC.
  }

/*           --  Sum all current sources into the neuron’s total injected current  --           */
  neuron.total_current = i_command                                                      // CC command; zero in either VC backend
                       + i_current                                                      // External Current-In injection (CC only)
                       + PD.current                                                           // Photodiode / light input contribution
                       + (pharmacology.enabled ? pharmacology.syn[0].effective_current : syn1.current)
                       + (pharmacology.enabled ? pharmacology.syn[1].effective_current : syn2.current)
                       + noise.current;                                                       // Noise injection contribution
}
