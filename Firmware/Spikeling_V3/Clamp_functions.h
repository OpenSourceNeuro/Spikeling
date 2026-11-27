/* SPDX-License-Identifier: GPL-3.0-or-later */
/* ========================================================================================================

  Spikeling V3.0 – Clamp_functions.h
  ---------------------------------------------------------------------------------------------------------
    Project      : Spikeling
    Repository   : https://github.com/OpenSourceNeuro/Spikeling
    Website      : https://www.opensourceneuro.com/index.php/education/spikeling/
    File         : Clamp_functions.h
    Board        : ESP32-S3-WROOM-1
    License      : GPL-3.0-or-later

  Description  :
    Manages transitions between current clamp (CC) and voltage clamp (VC), interprets the physical
    patch potentiometer and external analogue Current-In signal, and advances the selected VC solver.
    Shared state and default parameters are declared in General_settings.h. The passive and active
    equivalent-circuit solvers and diagnostic runtime are defined in VoltageClamp_functions.h.

    Model time is expressed in milliseconds; scheduling and solver execution time use the ESP32 clock
    in microseconds. CC currents use legacy model units; the VC equivalent circuit uses mV, nA and uS.
  ---------------------------------------------------------------------------------------------------------
  Existing implementation and contributor attribution retained from the source firmware.
  ====================================================================================================== */

#pragma once



// // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // //
/*                                    Libraries and firmware modules                                    */

#include <Arduino.h>                                                                  // Arduino timing, constrain() and hardware interfaces.
#include <cstdint>                                                                    // Fixed-width integer types for ADC samples and counters.
#include <math.h>                                                                     // Absolute value, rounding and exponential functions.
#include "General_settings.h"                                                         // Shared clamp, neuronal, pharmacology, timing and protocol state.
#include "Hardware_settings.h"                                                        // External ADC configuration and DAC scaling constants.



// // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // //
/*                                 Current-In calibration parameters                                   */

// The external bipolar Current-In signal is centred around ADC midscale, not the patch knob position.
// A learned zero is accepted only near nominal midscale. Runtime acquisition also requires stability.
constexpr uint16_t current_in_nominal_zero  = (bits12 + 1) / 2;                       // Nominal zero: ADC code 2048 for the 12-bit converter.
constexpr uint16_t current_in_stable_delta  = 8;                                      // Maximum absolute change between successive filtered samples (ADC counts).
constexpr uint32_t current_in_arm_us = 100000U;  // Require 100 ms of qualifying observations.
constexpr uint32_t current_in_max_gap_us = 20000U;  // Reject long gaps without ADC observations.



// // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // //
/*                                        Clamp-mode transitions                                        */

// CC controls injected model current; VC controls an absolute voltage and measures the clamp current.
// Preserve continuity of Vm across the handover and prevent a pending spike or timing backlog from
// being carried into the newly selected mode. This function does not reset the full neuronal state.
inline void setClampMode(ClampMode m) {
  if (clampMode == m) return;                                                         // Ignore a request for the already selected mode.
  clampMode = m;                                                                      // Select the new membrane model before its next update.

  // Re-anchor the wall-clock scheduler; elapsed setup, diagnostic or USB time is not model time.
  synchroniseModelClock();                                                            // Prevent catch-up iterations caused by the handover.
  voltageClamp.missed_wall_period = false;                                            // Clear the previous scheduling-overrun indication.

  // Clear transient pharmacological spike-detection state, not the entire channel or synaptic history.
  pharmacology.intrinsic.committed = false;                                           // Cancel an unfinished action-potential commitment.
  pharmacology.intrinsic.verified_event = false;                                      // Discard a previously latched verified spike event.
  pharmacology.intrinsic.armed = true;                                                // Allow subsequent valid spike detection, subject to output rearming.
  pharmacology.intrinsic.failed_passive = false;                                      // Clear the failed-upstroke/passive-event flag.
  patch.I_clamp = 0.0f;                                                               // Clear the previously reported clamp current (nA).

  // --- Enter voltage clamp ---
  if (clampMode == ClampMode::VoltageClamp) {
    voltageClamp.cc_pot_enabled = pot.use_patch_pot;                                  // Remember whether CC used the physical knob or a host override.
    voltageClamp.source = vc::Source::Hardware;                                       // Select the hardware command source on entry to VC.
    voltageClamp.tick = 0;                                                            // Restart the VC model-step counter.
    voltageClamp.flags = 0;                                                           // Clear previous VC diagnostic flags.
    vc::usb_tx_fault = false;                                                         // Clear the latched USB transmission fault.
    voltageClamp.previous_loop_us = 0;                                                // Clear the preceding VC loop-duration measurement.
    voltageClamp.reset(neuron.v);                                                     // Initialise VC solver state from the current simulated Vm (mV).
    patch.v_step = 0.0f;                                                              // Remove any previously applied external voltage increment.
    patch.v_hold = constrain(neuron.v, vc::command_min, vc::command_max);             // Start near the current Vm, within the permitted VC command range.
    patch.v_cmd  = patch.v_hold;                                                      // Initially command the holding voltage; subsequent inputs may change it.
  } else {
    // --- Return to current clamp ---
    vc::diagnosticUsbMode(false);                                                     // Leave guarded diagnostic streaming mode.
    voltageClamp.trace.stop();                                                        // Stop any ongoing VC timing trace.
    neuron.v = voltageClamp.sample().voltage_mV;                                      // Continue CC from the latest simulated VC voltage, not a pre-clamp value.
    voltageClamp.rearm_spike_output = neuron.v >= neuron.Vm_spike;                    // Suppress inherited spike indications until Vm falls below the output threshold, if needed.
    voltageClamp.diagnostic = false;                                                  // Disable the VC diagnostic telemetry format.
    pot.use_patch_pot = voltageClamp.cc_pot_enabled;                                  // Restore the physical/GUI control selection saved when entering VC.
    patch.v_step = 0.0f;                                                              // Prevent the last voltage step from being retained for the next VC session.
  }
}



// // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // //
/*                                   Physical patch potentiometer                                      */

// The same centre-detent potentiometer has two interpretations: a signed CC injection command or
// a VC holding potential relative to v_rest. When host control is selected, preserve its command.
// The external Current-In connector is acquired and decoded separately below.
inline void update_PatchInput() {

  // --- Voltage clamp: physical knob to holding potential ---
  if (clampMode == ClampMode::VoltageClamp) {                                         // Select the voltage-command interpretation.
    if (!pot.use_patch_pot) return;                                                   // Do not overwrite a GUI-controlled holding command.

    const uint16_t pot_raw = ADC1.read(patch.pot_pin);                                // Acquire the raw 12-bit patch knob sample (0 to 4095 counts).
    const uint16_t pot_adc = patch.pot_filt.update(pot_raw, timing.step_us);                          // Apply median, IIR low-pass and temporal deadband filtering.
    patch.pot_value = float((int32_t)pot_adc - (int32_t)pot.half_range);              // Centre the ADC code around 2048 (-2048 to +2047 counts).

    // Remove the central mapping dead zone, maintaining continuity at both boundaries.
    if (patch.pot_value >= pot.deadzone_counts) {                                              // Positive displacement outside the neutral region.
      patch.pot_value -= pot.deadzone_counts;                                                  // Subtract the positive dead-zone boundary.
    } else if (patch.pot_value <= -pot.deadzone_counts) {                                      // Negative displacement outside the neutral region.
      patch.pot_value += pot.deadzone_counts;                                                  // Add the negative dead-zone magnitude.
    } else {                                                                          // Position lies inside the neutral region.
      patch.pot_value = 0.0f;                                                         // Select exactly zero displacement from the holding baseline.
    }

    patch.denom = float(pot.half_range - pot.deadzone_counts);                                 // Nominal usable half-span after removing the mapping dead zone (counts).
    patch.frac = (patch.denom > 1.0f) ? (patch.pot_value / patch.denom) : 0.0f;       // Normalise the displacement; avoid dividing by an invalid or tiny span.
    patch.frac = constrain(patch.frac, -1.0f, 1.0f);                                  // Bound the dimensionless knob position to [-1, +1].

    patch.v_hold = neuron.v_rest + patch.frac * patch.v_cmd_span;                     // Map the knob to a holding voltage around the preset resting potential (mV).
    patch.v_cmd = constrain(patch.v_hold, vc::command_min, vc::command_max);          // Limit the command independently of the neuronal display/spike thresholds.
  }

  // --- Current clamp: physical knob to injected model current ---
  else{
    if (!pot.use_patch_pot) return;                                                   // Preserve the host's current command when the physical knob is disabled.

    const uint16_t pot_raw = ADC1.read(patch.pot_pin);                                // Acquire the raw 12-bit patch knob sample.
    const uint16_t pot_adc = patch.pot_filt.update(pot_raw, timing.step_us);                          // Apply the same independent physical-knob filter.
    patch.pot_value = float((int32_t)pot_adc - (int32_t)pot.half_range);              // Centre the filtered reading around the nominal midpoint (counts).

    if (patch.pot_value >= pot.deadzone_counts) {                                              // Positive displacement beyond the dead zone.
      patch.current_clamp = (patch.pot_value - pot.deadzone_counts) * patch.pot_scaling;       // Positive injected current in legacy model units.
    } else if (patch.pot_value <= -pot.deadzone_counts) {                                      // Negative displacement beyond the dead zone.
      patch.current_clamp = (patch.pot_value + pot.deadzone_counts) * patch.pot_scaling;       // Negative injected current in legacy model units.
    } else {                                                                          // Physical knob within its neutral region.
      patch.current_clamp = 0.0f;                                                     // Command no injection from the knob.
    }
  }
}



// // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // //
/*                                 External Current-In zero calibration                                 */

inline bool isNearNominalCurrentInZero(float counts) {
  return fabsf(counts - current_in_nominal_zero) < patch.current_in_deadzone_counts;                        // Accept only ADC values strictly within the nominal midscale dead zone.
}

// Perform a startup zero measurement with the stimulus output idle. Do not adopt a large external
// command or out-of-range disconnected input as zero. Near-midscale values alone do not establish
// that an external source is absent; the measurement assumes a genuinely neutral input.
inline void calibrate_CurrentInZero() {

  const int n = 256;                                                                  // Number of ADC samples in the startup zero estimate.
  uint32_t acc = 0;                                                                   // Accumulate the raw samples without overflowing a 16-bit value.

  for (int i = 0; i < n; i++) {                                                       // Acquire all samples before accepting a new zero reference.
    const uint16_t sample = ADC1.read(patch.pin);                                     // Read external Current-In, not the physical patch potentiometer.
    if (!isNearNominalCurrentInZero(sample)) return;                                  // Abort calibration on any out-of-window sample; runtime acquisition can still arm the input.
    acc += sample;                                                                    // Add the qualifying ADC sample to the running sum.
    delayMicroseconds(200);                                                           // Space startup samples by 200 us (51.2 ms nominal total waiting for 256 samples, plus acquisition overhead).
  }

  patch.current_in_zero = (float)acc / (float)n;                                      // Adopt the mean ADC code as the learned electrical zero.
  patch.input_value_f   = patch.current_in_zero;                                      // Seed the external-input IIR accumulator at the learned baseline.
  patch.input_value     = (uint16_t)lroundf(patch.current_in_zero);                   // Initialise the rounded filtered ADC code.
  patch.current_in_prev_value = patch.input_value;                                    // Seed the previous reading for subsequent stability checks.
  patch.current_in_ready = true;                                                      // Permit normal bipolar decoding of the external input.
}

// While no valid external-input zero exists, suppress its effect in either clamp mode.
inline void neutralise_CurrentIn() {

  patch.current_in_centered  = 0.0f;                                                         // Clear the external-input displacement relative to zero (not the knob position).
  patch.current_in_adjusted       = 0.0f;                                                         // Clear the external-input displacement after dead-zone removal.
  patch.current_input = 0.0f;                                                         // Suppress the external CC current contribution.

  if (clampMode == ClampMode::VoltageClamp) {
    patch.v_step = 0.0f;                                                              // Suppress external-input voltage increments during acquisition.
    patch.v_cmd  = constrain(patch.v_hold, vc::command_min, vc::command_max);         // Retain the bounded holding command.
  }
}



// // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // //
/*                                External Current-In runtime processing                                */

// Current-In is the analogue input connector; a physical loopback from Stimulus-Out is one possible
// source. In CC its decoded value is an injected current, whereas in VC it adds a voltage step to
// the holding command. It must not be counted as both a voltage step and an injected current.
inline void update_CurrentIn() {

  // --- Acquire and filter the external analogue input ---
  patch.input_value_raw = ADC1.read(patch.pin);                                       // Acquire a raw 12-bit ADC sample from Current-In.

  static spikeling_timing::StepAlpha input_alpha;

  const float effective_alpha = input_alpha.get(patch.alpha_in, spikeling_timing::modelStepRatio(neuron.dt_ms));

  patch.input_value_f += effective_alpha * (float(patch.input_value_raw) - patch.input_value_f);
  patch.input_value = (uint16_t)lroundf(patch.input_value_f);                         // Round the smoothed signal to integer ADC counts.

  const int32_t input_delta =                                                         // Measure signed sample-to-sample change using a sufficiently wide integer type.
    (int32_t)patch.input_value - (int32_t)patch.current_in_prev_value;

  const bool input_stable =                                                           // Stability here concerns the filtered sample change, not absolute voltage or raw noise.
    (input_delta >= -(int32_t)current_in_stable_delta) &&                             // No more than 8 ADC counts of negative movement by default.
    (input_delta <=  (int32_t)current_in_stable_delta);                               // No more than 8 ADC counts of positive movement by default.

  patch.current_in_prev_value = patch.input_value;                                    // Save this filtered sample for the next update's stability test.

  // --- Acquire a valid zero after unsuccessful startup calibration ---
  // Require stable observations spanning 100 ms, with raw and filtered values near nominal midscale.
  // Checking the raw value as well reduces false arming while the IIR passes through midscale.
  // This is an acquisition gate, not a general cable-disconnect detector once the input is armed.
  if (!patch.current_in_ready) {
    // Keep the Phase 1 PatchClamp layout and use the existing count as a sequence marker.
    static uint32_t started_us = 0U;
    static uint32_t last_us = 0U;
    static uint32_t acquisition_step_us = 0U;

    if (input_stable && isNearNominalCurrentInZero(patch.input_value_raw) &&          // Require bounded filtered movement and a raw near-zero reading.
        isNearNominalCurrentInZero(patch.input_value)) {                              // The filtered signal must also be within the nominal dead zone.

      const uint32_t now_us = micros();  // Timestamp only an eligible observation.
      const uint32_t step_us = timing.step_us;
      // Bound before doubling, to avoid overflow. Allow jitter but not long blind gaps.
      const uint32_t gap_limit_us = step_us >= current_in_max_gap_us / 2U
          ? current_in_max_gap_us : (step_us <= 2000U ? 4000U : 2U * step_us);
      if (patch.current_in_stable_count == 0 ||
          acquisition_step_us != step_us || uint32_t(now_us - last_us) > gap_limit_us) {
        patch.current_in_stable_count = 0;
        started_us = now_us;
        acquisition_step_us = step_us;
        patch.current_in_candidate_zero = (float)patch.input_value;                   // Seed the provisional zero directly from the filtered reading.
      } else {
        // Cache against the configured cadence, NOT the jittering measured interval.
        // At the reference 2 ms cadence the original 0.05 coefficient is retained.
        static spikeling_timing::StepAlpha candidate_alpha;
        const float weight = candidate_alpha.get(0.05f, spikeling_timing::wallStepRatio(step_us));
        patch.current_in_candidate_zero = (1.0f - weight) * patch.current_in_candidate_zero +
                                           weight * float(patch.input_value);
      }

      last_us = now_us;  // Update after every qualifying observation.
      if (patch.current_in_stable_count < UINT16_MAX) ++patch.current_in_stable_count;

      if (patch.current_in_stable_count >= 2U && uint32_t(now_us - started_us) >= current_in_arm_us) {
        patch.current_in_zero = patch.current_in_candidate_zero;                      // Commit the provisional zero as the electrical reference.
        patch.input_value_f   = patch.current_in_zero;                                // Re-anchor the IIR accumulator to the accepted zero.
        patch.input_value     = (uint16_t)lroundf(patch.current_in_zero);             // Seed the rounded filtered ADC code at the new baseline.

        patch.current_in_ready = true;                                                // Enable normal decoding on subsequent model updates.
      }

    } else {
      patch.current_in_stable_count   = 0;                                            // Break the consecutive-sample requirement on any failure.
      patch.current_in_candidate_zero = (float)patch.input_value;                     // Reset the provisional estimate while waiting for the next qualifying sample.
    }

    neutralise_CurrentIn();                                                   // Keep Current-In neutral even on the update that first arms the input.
    return;                                                                           // Begin normal decoding only on a later update.
  }

  // --- Normal bipolar decoding and slow zero-drift tracking ---
  patch.current_in_centered = float(patch.input_value) - patch.current_in_zero;              // Express the filtered external input relative to the learned zero (counts).

  // Adapt the baseline only if the input is settled and both raw and filtered values remain near zero.
  // This reduces the risk of learning a stimulus transition as a new electrical offset.
  if (input_stable && isNearNominalCurrentInZero(patch.input_value_raw) &&            // Require stable filtered movement and proximity to nominal midscale.
      fabsf(float(patch.input_value_raw) - patch.current_in_zero) < patch.current_in_deadzone_counts &&     // Require the raw input to be close to the learned zero too.
      fabsf(patch.current_in_centered) < patch.current_in_deadzone_counts) {                                       // Require the filtered input to be inside the learned-zero dead zone.
    static spikeling_timing::StepAlpha drift_alpha;
    const float drift = drift_alpha.get(0.005f, spikeling_timing::wallStepRatio(timing.step_us));
    patch.current_in_zero = (1.0f - drift) * patch.current_in_zero + drift * float(patch.input_value);

    patch.current_in_centered = float(patch.input_value) - patch.current_in_zero;            // Recalculate displacement using the updated baseline.
  }

  // Remove the mapping dead zone around the electrical zero, preserving the sign of the input.
  if (patch.current_in_centered >= patch.current_in_deadzone_counts) {
    patch.current_in_adjusted = patch.current_in_centered - patch.current_in_deadzone_counts;                                  // Positive external-input displacement beyond the dead zone (counts).
  } else if (patch.current_in_centered <= -patch.current_in_deadzone_counts) {
    patch.current_in_adjusted = patch.current_in_centered + patch.current_in_deadzone_counts;                                  // Negative external-input displacement beyond the dead zone (counts).
  } else {
    patch.current_in_adjusted = 0.0f;                                                             // Treat the learned-zero region as exactly neutral.
  }

  float currentInSign = 0.0f;                                                         // Determine polarity separately from magnitude; zero denotes no external command.

  if (patch.current_in_adjusted > 0.0f) {
    currentInSign = +1.0f;                                                            // Positive displacement from the learned baseline.
  } else if (patch.current_in_adjusted < 0.0f) {
    currentInSign = -1.0f;                                                            // Negative displacement from the learned baseline.
  }

  // --- Voltage clamp: decode Current-In as an increment to the holding potential ---
  if (clampMode == ClampMode::VoltageClamp) {

    if (currentInSign == 0.0f) {                                                      // No external command beyond the electrical dead zone.
      patch.v_step = 0.0f;                                                            // Remove the external voltage increment (mV).
      patch.v_cmd = constrain(                                                        // Return to the holding command within solver limits.
          patch.v_hold,
          vc::command_min,
          vc::command_max
      );
      patch.current_input = 0.0f;                                                     // Current-In must not also inject a legacy current in VC.
      return;                                                                         // No further input decoding is required.
    }

    patch.magnitude =                                                                 // Convert the absolute adjusted ADC displacement into a voltage increment (mV).
      (fabsf(patch.current_in_adjusted) / (float)stim_dac_span) * patch.v_step_max;               // Use the configured 2047-count stimulus span as the normalisation reference.

    patch.magnitude = constrain(patch.magnitude, 0.0f, patch.v_step_max);             // Limit the magnitude to the configured maximum step (70 mV by default).

    patch.v_step = currentInSign * patch.magnitude;                                   // Restore the external-input polarity to the voltage increment.
    patch.v_cmd  = constrain(patch.v_hold + patch.v_step,                             // Add the step to the holding voltage and enforce the independent VC command limits.
                             vc::command_min,
                             vc::command_max);

    patch.current_input = 0.0f;                                                       // Disable the direct external CC injection path in VC.
    return;                                                                           // Finish the voltage-command interpretation.
  }

  // --- Current clamp: decode Current-In as an injected model current ---
  if (currentInSign == 0.0f) {
    patch.current_input = 0.0f;                                                       // No external current within the electrical dead zone.
  } else {
    patch.current_input = patch.current_in_adjusted * patch.input_scaling;                        // Convert signed adjusted ADC counts to legacy current units (0.1 unit/count by default).
  }
}



// // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // //
/*                                 Voltage-clamp solver integration                                    */

// update_VoltageClamp() dispatches both passive and active VC.
// The model loop prepares the shared input currents before calling this function. The selected solver
// integrates one numerical interval and returns membrane voltage and interval-averaged clamp current.
// No Izhikevich action potential is generated here; recovery and selected pharmacology states evolve
// so that a later return to CC does not simply restore their pre-clamp values.
inline void update_VoltageClamp() {
  patch.v_cmd = voltageClamp.command(patch.v_cmd, patch.v_hold);                      // Resolve the runtime command source/protocol for this model interval.
  vc::Inputs input;                                                                   // Prepare the equivalent-circuit solver input bundle.
  input.inward_nA = neuron.total_current * vc::Runtime::nA_per_legacy_unit;           // Convert summed legacy input current to the VC inward-current convention (nA).
  const uint32_t started = micros();                                                  // Begin timing the input preparation and solver call (wall-clock microseconds).

  // --- Pharmacological conductance-mode synaptic input ---
  // Remove the receptor currents evaluated at the previous Vm from the summed legacy current.
  // Instead supply sum(g) and sum(gE) so the circuit solver can evaluate g(E - Vm) at its voltage
  // without double-counting synaptic current. The NMDA voltage-dependent factor is evaluated here.
  if (pharmacology.enabled && pharmacology.mode == PharmSynapseMode::Conductance) {
    input.inward_nA -= (pharmacology.syn[0].effective_current +                       // Remove synapse 1's pre-evaluated effective current.
                       pharmacology.syn[1].effective_current)*vc::Runtime::nA_per_legacy_unit;  // Remove synapse 2 too, converting the sum into nA.
    for (unsigned i=0;i<2;++i) {                                                      // Accumulate conductance contributions from both independent synapses.
      const auto& s = pharmacology.syn[i];                                            // Read the current receptor and conductance state without copying it.
      const bool ampa = s.receptor == PharmReceptor::AMPA;                            // Identify the excitatory AMPA receptor branch.
      const bool gaba = s.receptor == PharmReceptor::GABAA;                           // Identify the GABA-A receptor branch (usually inhibitory).
      if (!ampa && !gaba) continue;                                                   // Skip a receptor state outside these supported conductance branches.
      const float scale = vc::Runtime::nA_per_legacy_unit;                            // Use the runtime legacy-to-VC conversion factor for conductance scaling.
      const float g = s.conductance*(1-pharmacology.block[ampa?4:5])*scale;           // Apply AMPA or GABA-A blockade and convert to solver conductance (uS).
      input.conductance_uS += g;                                                      // Add to total synaptic conductance (uS).
      input.conductance_E_nA += g*(ampa?pharmacology.e_ampa:pharmacology.e_gaba);     // Add g times the receptor reversal potential (uS*mV = nA).
      if (ampa && pharmacology.nmda_enabled) {                                        // Add NMDA only on the excitatory branch when explicitly enabled.
        const float gn = pharmNMDA_Norm*fmaxf(0,s.nmda_decay-s.nmda_rise)*            // Compute non-negative normalised NMDA conductance from its kinetic states.
          (1-pharmacology.block[6])*pharmNMDAUnblocked(neuron.v)*scale;               // Apply NMDA blockade, the Vm-dependent magnesium-unblock factor and solver scaling.
        input.conductance_uS += gn;                                                   // Add NMDA conductance to the circuit's total conductance.
        input.conductance_E_nA += gn*pharmacology.e_nmda;                             // Add NMDA conductance times its reversal potential (nA).
      }
    }
  }

  // --- Advance the selected equivalent-circuit solver ---
  bool ok;                                                                            // Capture the solver's success/failure result for diagnostics.
  if (voltageClamp.active) {                                                          // Use the active Na/K membrane backend when selected.
    voltageClamp.active_cell.configure(voltageClamp.cell.parameters());               // Keep the active backend configured from the shared circuit parameters.
    ok = voltageClamp.active_cell.step(patch.v_cmd, neuron.dt_ms, input, voltageClamp.mode,  // Integrate one model step with the selected access/ideal clamp mode.
      pharmacology.enabled ? 1-pharmacology.block[0] : 1,                             // Sodium channel availability: unblocked fraction, or full availability without pharmacology.
      pharmacology.enabled ? 1-pharmacology.block[1] : 1);                            // Potassium channel availability: unblocked fraction, or full availability without pharmacology.
  } else ok = voltageClamp.cell.step(patch.v_cmd, neuron.dt_ms, input, voltageClamp.mode);  // Advance the passive circuit with the same command, input and model dt.
  voltageClamp.solve_us = micros() - started;                                         // Measure input preparation plus solver time, not the complete firmware iteration.

  // --- Publish solver state and diagnostic flags ---
  voltageClamp.flags = voltageClamp.command_ok ? 0 : vc::RejectedCommand;             // Rebuild per-step flags, starting with the last command's validity.
  if (vc::usb_tx_fault) voltageClamp.flags |= vc::TransportFault;                     // Report a latched USB transport fault without changing membrane state.
  if (!ok) voltageClamp.flags |= vc::SolverFault;                                     // Report a solver failure; the runtime sample is still obtained below.
  const auto& sample = voltageClamp.sample();                                         // Read the selected solver's sample without copying its structure.
  neuron.v = sample.voltage_mV;                                                       // Transfer the simulated membrane voltage (mV), not merely the command voltage.
  neuron.u += neuron.dt_ms * neuron.a * (neuron.b * neuron.v - neuron.u);             // Relax Izhikevich recovery towards b*Vm over one model step without generating a CC spike.
  neuron.spike = false;                                                               // Suppress the standard neuronal spike flag during VC.
  patch.I_clamp = sample.clamp_nA;                                                    // Publish interval-averaged clamp current in nA for output and telemetry.
  if (sample.saturated_fraction > 0) voltageClamp.flags |= vc::Compliance;            // Flag any portion of the interval limited by current compliance.
  if (neuron.v < neuron.Vm_min || neuron.v > neuron.Vm_max) voltageClamp.flags |= vc::DisplayRange;  // Report Vm beyond the normal analogue/display mapping range.
  if (sample.clamp_nA*I_SCALE > 32767 || sample.clamp_nA*I_SCALE < -32768)            // Test the scaled clamp current against signed 16-bit packet bounds before quantisation.
    voltageClamp.flags |= vc::PacketRange;                                            // Flag a value outside the legacy binary current-field representation.

  // Passive VC does not model intrinsic channel blockade; the active VC backend supports Na and K,
  // not the additional SK and A-type channels used by the pharmacological CC model.
  if (pharmacology.enabled && (!voltageClamp.active ||                                // Pharmacology enabled with passive VC is flagged as unsupported by this check.
      pharmacology.block[2] > 0 || pharmacology.block[3] > 0))                        // Also flag non-zero SK or A-type blockade in active VC.
    voltageClamp.flags |= vc::UnsupportedPharmacology;                                // Report the limitation without altering the configured drug settings.

  // --- Maintain selected intrinsic pharmacology states for the return to CC ---
  if (pharmacology.enabled) {
    auto& state = pharmacology.intrinsic;                                             // Access the shared CC intrinsic state by reference.
    state.s_sk *= expf(-neuron.dt_ms/120);                                            // Relax SK activation exponentially towards zero (120 ms time constant).
    state.h_na += (pharmSigmoid(-(neuron.v+55)/6)-state.h_na)*                        // Relax sodium availability towards its Vm-dependent sigmoid target.
                  (-expm1f(-neuron.dt_ms/(neuron.v<=-62?2:9)));                       // Use the exact exponential update fraction with a 2 or 9 ms time constant.
    state.h_a += (pharmSigmoid(-(neuron.v+78)/6)-state.h_a)*                          // Relax A-type channel availability towards its Vm-dependent sigmoid target.
                 (-expm1f(-neuron.dt_ms/(neuron.v>=-78?35:80)));                      // Use the exact exponential update fraction with a 35 or 80 ms time constant.
  }
  if (voltageClamp.previous_loop_us >= timing.step_us || voltageClamp.missed_wall_period)  // Check previous full-loop execution time or a missed wall-clock scheduling period.
    voltageClamp.flags |= vc::LoopDeadline;                                           // Mark a timing overrun in the diagnostic flags.
  ++voltageClamp.tick;                                                                // Advance the VC interval counter once per solver update, including flagged updates.
}
