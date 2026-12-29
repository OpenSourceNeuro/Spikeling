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
#include "Telemetry_protocol.h"  // Shared telemetry scales and protocol state.
#include "Hardware_settings.h"                                                        // External ADC configuration and DAC scaling constants.
#include "AnalogIO_functions.h" // Logical external ADC acquisition.
#include "Hardware_calibration.h" // ADC-side Current-In transfer constants.



// // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // //
/*                                 Current-In calibration parameters                                   */

// Expected external zero follows source voltage and receiver ADC reference.
// A fixed nominal zero avoids learning a sustained active command.
// V2 legacy compatibility heuristic, not electrical cable-presence detection.
// Measured unplugged 0..27 counts; measured full negative >=68 counts.
constexpr uint16_t current_in_loss_counts = 40U;
constexpr uint32_t current_in_loss_us = 20000U;
constexpr uint32_t current_in_loss_max_gap_us = 4000U;
struct V2CurrentInLossDetector {
  bool tracking = false;
  uint32_t first_us = 0;
  uint32_t last_us = 0;
  void reset() { tracking = false; }
  bool observeLow(uint32_t now) {
    if (!tracking || uint32_t(now - last_us) > current_in_loss_max_gap_us) {
      tracking = true;
      first_us = now;
    }
    last_us = now;
    return uint32_t(now - first_us) >= current_in_loss_us;
  }
};
inline V2CurrentInLossDetector current_in_loss;
constexpr float current_in_nominal_zero = hardware_calibration::current_in_nominal_zero_counts;
constexpr uint16_t current_in_stable_delta = hardware_calibration::current_in_stable_delta_counts;
constexpr uint32_t current_in_arm_us = 100000U;  // Require 100 ms of qualifying observations.
constexpr uint32_t current_in_poll_us = 2000U;  // Runtime zero acquisition uses wall time, independent of model speed.
constexpr uint32_t current_in_max_gap_us = 4000U;  // Reject blind gaps exceeding two acquisition periods.



// // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // //
/*                                        Clamp-mode transitions                                        */

/** @brief Switch between legacy-current CC and equivalent-circuit VC.
 * @param m Requested clamp mode.
 * @return True for an accepted transition (including an unchanged mode);
 *         false if initialising the VC backends fails.
 * @details Preserve internal Vm across the handover. On VC entry initialise
 *          both backends, inherit CC ownership for holding voltage and restart
 *          protocol time; on exit retain the independent CC current and owner.
 *          Clear transient spike-detector flags and reanchor the wall clock,
 *          without resetting the entire neuronal or synaptic history.
 *          A bounded initial command may differ from the actual initial Vm.
 */
inline bool setClampMode(ClampMode m) {
  if (clampMode == m) return true;  // Ignore a request for the already selected mode.
  // Reject an invalid initial Vm before changing clamp mode or shared state.
  if (m == ClampMode::VoltageClamp && !voltageClamp.reset(neuron.v)) return false;
  clampMode = m;                                                                      // Select the new membrane model before its next update.
  neuron.cc_cadence.reset();  // Do not mix partial CC integration intervals across clamp modes.

  // Re-anchor the wall-clock scheduler; elapsed setup, diagnostic or USB time is not model time.
  synchroniseModelClock();                                                            // Prevent catch-up iterations caused by the handover.

  // Clear transient pharmacological spike-detection state, not the entire channel or synaptic history.
  pharmacology.intrinsic.committed = false;                                           // Cancel an unfinished action-potential commitment.
  pharmacology.intrinsic.verified_event = false;                                      // Discard a previously latched verified spike event.
  pharmacology.intrinsic.armed = true;                                                // Allow subsequent verified spike detection.
  pharmacology.intrinsic.failed_passive = false;                                      // Clear the failed-upstroke/passive-event flag.
  patch.I_clamp = 0.0f;                                                               // Clear the previously reported clamp current (nA).

  // --- Enter voltage clamp ---
  if (clampMode == ClampMode::VoltageClamp) {
    patch.vc_hold_source = patch.cc_source;  // Preserve the existing CC-to-VC entry ownership policy.
    voltageClamp.source = vc::Source::HoldingPlusInput;                                       // Select the hardware command source on entry to VC.
    voltageClamp.tick = 0;                                                            // Restart the VC model-step counter.
    patch.v_step = 0.0f;                                                              // Remove any previously applied external voltage increment.
    patch.v_hold = constrain(neuron.v, vc::command_min, vc::command_max);             // Start near the current Vm, within the permitted VC command range.
    patch.v_cmd  = patch.v_hold;                                                      // Initially command the holding voltage; subsequent inputs may change it.
  } else {
    // --- Return to current clamp ---
    neuron.v = voltageClamp.sample().voltage_mV;                                      // Continue CC from the latest simulated VC voltage, not a pre-clamp value.
    // CC ownership and current command were retained independently during VC.
    patch.v_step = 0.0f;                                                              // Prevent the last voltage step from being retained for the next VC session.
  }
  return true;
}



// // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // //
/*                                   Physical patch potentiometer                                      */

/** @brief Update the physical patch command for the active clamp mode.
 * @details The same centre-detent knob maps to signed CC current (legacy units)
 *          or a VC holding potential around v_rest (mV), bounded to command limits.
 *          Host ownership preserves the host value and invalidates knob history;
 *          the next physical sample refreshes the filter with three ADC readings.
 *          External Current-In is decoded independently; it is not this knob.
 */
inline void update_PatchInput() {

  // --- Voltage clamp: physical knob to holding potential ---
  if (clampMode == ClampMode::VoltageClamp) {                                         // Select the voltage-command interpretation.
    if (patch.vc_hold_source != ControlSource::Physical) {
      patch.pot_filt.invalidate();
      return;  // Preserve host command.
    }

    const uint16_t pot_adc = samplePhysicalPot(AnalogInput::PatchPot, patch.pot_filt, timing.step_us);
    float pot_value = float((int32_t)pot_adc - (int32_t)pot_config::half_range);              // Centre the ADC code around 2048 (-2048 to +2047 counts).

    // Remove the central mapping dead zone, maintaining continuity at both boundaries.
    if (pot_value >= pot_config::deadzone_counts) {                                              // Positive displacement outside the neutral region.
      pot_value -= pot_config::deadzone_counts;                                                  // Subtract the positive dead-zone boundary.
    } else if (pot_value <= -pot_config::deadzone_counts) {                                      // Negative displacement outside the neutral region.
      pot_value += pot_config::deadzone_counts;                                                  // Add the negative dead-zone magnitude.
    } else {                                                                          // Position lies inside the neutral region.
      pot_value = 0.0f;                                                         // Select exactly zero displacement from the holding baseline.
    }

    const float denom = float(pot_config::half_range - pot_config::deadzone_counts);                                 // Nominal usable half-span after removing the mapping dead zone (counts).
    float frac = (denom > 1.0f) ? (pot_value / denom) : 0.0f;       // Normalise the displacement; avoid dividing by an invalid or tiny span.
    frac = constrain(frac, -1.0f, 1.0f);                                  // Bound the dimensionless knob position to [-1, +1].

    patch.v_hold = constrain(neuron.v_rest + frac * patch.v_cmd_span,
                             vc::command_min, vc::command_max);
    patch.v_cmd = patch.v_hold;
  }

  // --- Current clamp: physical knob to injected model current ---
  else{
    if (patch.cc_source != ControlSource::Physical) {
      patch.pot_filt.invalidate();
      return;  // Preserve host command.
    }

    const uint16_t pot_adc = samplePhysicalPot(AnalogInput::PatchPot, patch.pot_filt, timing.step_us);
    float pot_value = float((int32_t)pot_adc - (int32_t)pot_config::half_range);              // Centre the filtered reading around the nominal midpoint (counts).

    if (pot_value >= pot_config::deadzone_counts) {                                              // Positive displacement beyond the dead zone.
      patch.current_clamp = (pot_value - pot_config::deadzone_counts) * clamp_config::pot_scaling;       // Positive injected current in legacy model units.
    } else if (pot_value <= -pot_config::deadzone_counts) {                                      // Negative displacement beyond the dead zone.
      patch.current_clamp = (pot_value + pot_config::deadzone_counts) * clamp_config::pot_scaling;       // Negative injected current in legacy model units.
    } else {                                                                          // Physical knob within its neutral region.
      patch.current_clamp = 0.0f;                                                     // Command no injection from the knob.
    }
  }
}



// // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // //
/*                                 External Current-In zero calibration                                 */

/** @brief Test whether an ADC code lies strictly inside the nominal zero window.
 * @param counts Raw or filtered ADC code, not a voltage or current.
 * @return True inside the nominal neutral window; not proof of electrical idle.
 */
inline bool isNearNominalCurrentInZero(float counts) {
  return fabsf(counts - current_in_nominal_zero) < clamp_config::current_in_deadzone_counts;                        // Accept only ADC values strictly within the nominal neutral dead zone.
}

/** @brief Attempt a startup Current-In neutral qualification (256 ADC observations).
 * @pre ADC initialised; stimulus idle; external input genuinely neutral.
 * @details Reject the entire attempt if any observation is outside the nominal
 *          neutral window. On success seed the model input filter and arm the
 *          input using the fixed nominal zero. On failure leave runtime calibration to the independent poll.
 *          Near-neutral values alone cannot establish electrical neutrality.
 */
inline void calibrate_CurrentInZero() {

  const int n = 256;                                                                  // Number of ADC samples in the startup zero estimate.
  uint32_t acc = 0;                                                                   // Accumulate the raw samples without overflowing a 16-bit value.

  for (int i = 0; i < n; i++) {                                                       // Acquire all samples before accepting a new zero reference.
    const uint16_t sample = AnalogIO::read(AnalogInput::CurrentIn);                                     // Read external Current-In, not the physical patch potentiometer.
    if (!isNearNominalCurrentInZero(sample)) return;                                  // Abort calibration on any out-of-window sample; runtime acquisition can still arm the input.
    acc += sample;                                                                    // Add the qualifying ADC sample to the running sum.
    delayMicroseconds(200);                                                           // Space startup samples by 200 us (51.2 ms nominal total waiting for 256 samples, plus acquisition overhead).
  }

  patch.current_in_candidate_zero = (float)acc / (float)n; // Observed neutral candidate, diagnostic only.
  patch.current_in_zero = current_in_nominal_zero;         // Never learn an active command as zero.
  patch.input_value_f = patch.current_in_candidate_zero;  // Seed filter from actual observations.
  patch.input_value = (uint16_t)lroundf(patch.input_value_f);
  patch.current_in_prev_value = patch.input_value;
  current_in_loss.reset();
  patch.current_in_ready = true;
}

/** @brief Suppress external input until its electrical zero has been acquired.
 * @details Does not clear the independent host/physical patch command. In VC,
 *          reset the external increment and retain the bounded holding voltage;
 *          the selected protocol command is resolved later by update_VoltageClamp().
 */
inline void neutralise_CurrentIn() {

  patch.current_input = 0.0f;                                                         // Suppress the external CC current contribution.

  if (clampMode == ClampMode::VoltageClamp) {
    patch.v_step = 0.0f;                                                              // Suppress external-input voltage increments during acquisition.
    patch.v_cmd  = constrain(patch.v_hold, vc::command_min, vc::command_max);         // Retain the bounded holding command.
  }
}



// // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // //
/*                                External Current-In runtime processing                                */

/** @brief Attempt runtime zero acquisition at a wall-clock cadence of 2 ms.
 * @details Called even between model steps, but returns without ADC access once
 *          armed. Raw and filtered codes must be near nominal neutral, with
 *          successive rounded filtered values within the calibrated stability threshold. Require >=100 ms
 *          of qualifying observations and restart after gaps exceeding 4 ms.
 *          Unsigned microsecond differences tolerate clock rollover. Candidate
 *          baseline smoothing is per qualifying observation, not model time.
 *          The candidate seeds the filter only, never the electrical zero.
 * @warning Near-neutral qualification is not proof of cable presence.
 */
inline void poll_CurrentInCalibration() {
  if (patch.current_in_ready) return;
  static bool polled = false;
  static uint32_t last_poll_us = 0;
  static uint32_t started_us = 0;
  static uint32_t last_good_us = 0;
  const uint32_t now = micros();
  if (polled && uint32_t(now - last_poll_us) < current_in_poll_us) return;
  polled = true;
  last_poll_us = now;
  const uint16_t raw = AnalogIO::read(AnalogInput::CurrentIn);
  // This is a wall-clock acquisition filter, not an extra model-time update.
  patch.input_value_f += clamp_config::alpha_in * (float(raw) - patch.input_value_f);
  patch.input_value = (uint16_t)lroundf(patch.input_value_f);
  const int32_t delta = int32_t(patch.input_value) - int32_t(patch.current_in_prev_value);
  patch.current_in_prev_value = patch.input_value;
  if (delta < -int32_t(current_in_stable_delta) || delta > int32_t(current_in_stable_delta) ||
      !isNearNominalCurrentInZero(raw) || !isNearNominalCurrentInZero(patch.input_value)) {
    patch.current_in_stable_count = 0;
    return;
  }
  if (!patch.current_in_stable_count || uint32_t(now - last_good_us) > current_in_max_gap_us) {
    started_us = now;
    patch.current_in_stable_count = 0;
    patch.current_in_candidate_zero = float(patch.input_value);
  } else {
    patch.current_in_candidate_zero += 0.05f * (float(patch.input_value) - patch.current_in_candidate_zero);
  }
  last_good_us = now;
  if (patch.current_in_stable_count < UINT16_MAX) ++patch.current_in_stable_count;
  if (patch.current_in_stable_count >= 2U && uint32_t(now - started_us) >= current_in_arm_us) {
    patch.current_in_zero = current_in_nominal_zero;
    patch.input_value_f = patch.current_in_candidate_zero;
    patch.input_value = (uint16_t)lroundf(patch.input_value_f);
    patch.current_in_prev_value = patch.input_value;
    current_in_loss.reset();
    patch.current_in_ready = true;
  }
}

/** @brief Decode the armed external Current-In signal once per model tick.
 * @details Filter the ADC code in model time and remove the dead zone about the
 *          fixed nominal zero. In CC, publish a signed current in legacy units.
 *          In VC, publish a signed voltage increment (mV) and clear the direct
 *          current path to avoid counting the input twice. Before arming, publish
 *          neutral external input. The final VC command source is resolved later.
 */
inline void update_CurrentIn() {
  if (!patch.current_in_ready) {
    neutralise_CurrentIn();
    return;
  }
  // Once armed, the normal input signal is sampled and filtered only on model steps.
  const uint16_t input_value_raw = AnalogIO::read(AnalogInput::CurrentIn);
  static spikeling_timing::StepAlpha input_alpha;
  // Reuse the normal raw observation. Never feed suspected loss into the filter.
  if (input_value_raw <= current_in_loss_counts) {
    if (current_in_loss.observeLow(micros())) {
      patch.current_in_ready = false;
      patch.current_in_stable_count = 0;
      patch.current_in_zero = 0.0f;
      patch.current_in_candidate_zero = 0.0f;
      patch.input_value_f = float(input_value_raw);
      patch.input_value = input_value_raw;
      patch.current_in_prev_value = input_value_raw;
      current_in_loss.reset();
    }
    neutralise_CurrentIn(); // CC input zero; VC holding command retained.
    return;
  }
  current_in_loss.reset();
  const float effective_alpha = input_alpha.get(clamp_config::alpha_in,
      spikeling_timing::modelStepRatio(neuron_config::dt_ms));
  patch.input_value_f += effective_alpha * (float(input_value_raw) - patch.input_value_f);
  patch.input_value = (uint16_t)lroundf(patch.input_value_f);
  patch.current_in_prev_value = patch.input_value;

  // --- Normal bipolar decoding using the fixed nominal electrical zero ---
  // Keep the accepted zero fixed while armed. A stable external DC command is
  // indistinguishable from baseline drift without an independent idle reference.
  // Do not use the mapping dead zone as permission to recalibrate during an experiment.
  const float current_in_centered = float(patch.input_value) - patch.current_in_zero;              // Express the filtered external input relative to the learned zero (counts).

  // Remove the mapping dead zone around the electrical zero, preserving the sign of the input.
  float current_in_adjusted;  // Assigned in every dead-zone branch.
  if (current_in_centered >= clamp_config::current_in_deadzone_counts) {
    current_in_adjusted = current_in_centered - clamp_config::current_in_deadzone_counts;                                  // Positive external-input displacement beyond the dead zone (counts).
  } else if (current_in_centered <= -clamp_config::current_in_deadzone_counts) {
    current_in_adjusted = current_in_centered + clamp_config::current_in_deadzone_counts;                                  // Negative external-input displacement beyond the dead zone (counts).
  } else {
    current_in_adjusted = 0.0f;                                                             // Treat the learned-zero region as exactly neutral.
  }

  float currentInSign = 0.0f;                                                         // Determine polarity separately from magnitude; zero denotes no external command.

  if (current_in_adjusted > 0.0f) {
    currentInSign = +1.0f;                                                            // Positive displacement from the learned baseline.
  } else if (current_in_adjusted < 0.0f) {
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

    float magnitude =                                                                 // Convert the absolute adjusted ADC displacement into a voltage increment (mV).
      (fabsf(current_in_adjusted) / hardware_calibration::current_in_span_counts) * clamp_config::v_step_max; // ADC displacement, not the 8-bit DAC span.

    magnitude = constrain(magnitude, 0.0f, clamp_config::v_step_max);             // Limit the magnitude to the configured maximum step (70 mV by default).

    patch.v_step = currentInSign * magnitude;                                   // Restore the external-input polarity to the voltage increment.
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
    patch.current_input = current_in_adjusted * clamp_config::input_scaling;                        // Convert signed adjusted ADC counts to legacy current units (revision-specific provisional gain).
  }
}



// // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // //
/*                                 Voltage-clamp solver integration                                    */

/** @brief Resolve the command and advance the selected passive/active VC solver.
 * @pre The model loop has prepared total_current and receptor state for this tick.
 * @return True when a new solver sample is available; false on rejected integration.
 * @details Convert legacy current using the explicit teaching scale (0.01 nA/unit).
 *          In conductance mode replace pre-evaluated receptor current by sum(g)
 *          and sum(gE); NMDA magnesium unblock is evaluated at the prior Vm and
 *          held for this interval. On success publish internal membrane voltage
 *          and mean clamp current, relax recovery and selected CC pharmacology
 *          states, but do not generate a CC reset/spike. On failure retain the
 *          last published membrane/recovery state; the protocol tick still advances
 *          and the caller omits scientific telemetry for this iteration.
 */
inline bool update_VoltageClamp() {
  patch.v_cmd = voltageClamp.command(patch.v_cmd, patch.v_hold);                      // Resolve the runtime command source/protocol for this model interval.
  vc::Inputs input;                                                                   // Prepare the equivalent-circuit solver input bundle.
  input.inward_nA = neuron.total_current * vc::Runtime::nA_per_legacy_unit;           // Convert summed legacy input current to the VC inward-current convention (nA).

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

  // Failed solver steps preserve the last valid membrane state. Do not publish it as a new sample.
  if (!voltageClamp.advance(patch.v_cmd, neuron_config::dt_ms, input,
      pharmacology.enabled ? 1-pharmacology.block[0] : 1,
      pharmacology.enabled ? 1-pharmacology.block[1] : 1)) return false;

  // --- Publish solver state ---
  const auto& sample = voltageClamp.sample();                                         // Read the selected solver's sample without copying its structure.
  neuron.v = sample.voltage_mV;                                                       // Transfer the simulated membrane voltage (mV), not merely the command voltage.
  // VC solves a different circuit. Synchronise the dormant CC state by
  // stable relaxation, including for negative-a demonstration presets.
  neuron.u += neuron_config::dt_ms * fabsf(neuron.a) * (neuron.b * neuron.v - neuron.u);
  patch.I_clamp = sample.clamp_nA;                                                    // Publish interval-averaged clamp current in nA for output and telemetry.

  // --- Maintain selected intrinsic pharmacology states for the return to CC ---
  if (pharmacology.enabled) {
    auto& state = pharmacology.intrinsic;                                             // Access the shared CC intrinsic state by reference.
    state.s_sk *= expf(-neuron_config::dt_ms/120);                                            // Relax SK activation exponentially towards zero (120 ms time constant).
    state.h_na += (pharmSigmoid(-(neuron.v+55)/6)-state.h_na)*                        // Relax sodium availability towards its Vm-dependent sigmoid target.
                  (-expm1f(-neuron_config::dt_ms/(neuron.v<=-62?2:9)));                       // Use the exact exponential update fraction with a 2 or 9 ms time constant.
    state.h_a += (pharmSigmoid(-(neuron.v+78)/6)-state.h_a)*                          // Relax A-type channel availability towards its Vm-dependent sigmoid target.
                 (-expm1f(-neuron_config::dt_ms/(neuron.v>=-78?35:80)));                      // Use the exact exponential update fraction with a 35 or 80 ms time constant.
  }
  return true;
}
