/* SPDX-License-Identifier: GPL-3.0-or-later */
/* ========================================================================================================

  Spikeling V3.0 – Clamp_functions.h
  ---------------------------------------------------------------------------------------------------------
    Project      : Spikeling
    Repository   : https://github.com/OpenSourceNeuro/Spikeling
    File         : Clamp_functions.h
    Board        : ESP32-S3-WROOM-1
    License      : GPL-3.0-or-later

  Description  :
    Current/voltage clamp transitions, patch input, Current-In and solver integration.
  ---------------------------------------------------------------------------------------------------------
  Existing implementation and contributor attribution retained from the source firmware.
  ====================================================================================================== */

#pragma once

// // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // //
/*                                   Libraries and firmware modules                                   */

#include <Arduino.h>
#include <cstdint>
#include <math.h>
#include "General_settings.h"                              // Clamp state, model, timing and protocol scale.
#include "Hardware_settings.h"                             // ADC and DAC configuration.

// // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // //
/*                                 Current-In calibration parameters                                  */

constexpr uint16_t current_in_nominal_zero  = (bits12 + 1) / 2; // Midscale of the bipolar Current-In signal
constexpr uint16_t current_in_stable_delta  = 8;   // Max ADC-count movement considered stable
constexpr uint16_t current_in_arm_samples   = 50;  // 50 loops × 2 ms = ~100 ms with your current timing

// // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // 
/*                                        Setting PatchClamp mode                                        */

inline void setClampMode(ClampMode m) {
  if (clampMode == m) return;
  clampMode = m;
  // Boot/calibration/USB waits are wall time, never a backlog of model steps.
  // Re-anchor both handovers so the selected backend starts at its normal rate.
  synchroniseModelClock();
  voltageClamp.missed_wall_period = false;
  // A handover cannot carry a half-committed pharmacology AP into CC outputs.
  pharmacology.intrinsic.committed = false;
  pharmacology.intrinsic.verified_event = false;
  pharmacology.intrinsic.armed = true;
  pharmacology.intrinsic.failed_passive = false;

  // Reset PI state when entering/exiting voltage clamp
  patch.e_int   = 0.0f;
  patch.I_clamp = 0.0f;

  // On entry to V-clamp, start by holding the present Vm (avoids sudden jumps)
  if (clampMode == ClampMode::VoltageClamp) {
    voltageClamp.cc_pot_enabled = pot.use_patch_pot;
    voltageClamp.source = vc::Source::Hardware;
    voltageClamp.tick = 0;
    voltageClamp.flags = 0;
    vc::usb_tx_fault = false;
    voltageClamp.previous_loop_us = 0;
    voltageClamp.reset(neuron.v);
    patch.v_step = 0.0f;
    patch.v_hold = constrain(neuron.v, vc::command_min, vc::command_max);
    patch.v_cmd  = patch.v_hold;
  } else {
    // Continue from the presently simulated voltage, never an old pre-clamp Vm.
    vc::diagnosticUsbMode(false);
    voltageClamp.trace.stop();
    neuron.v = voltageClamp.sample().voltage_mV;
    voltageClamp.rearm_spike_output = neuron.v >= neuron.Vm_spike;
    voltageClamp.diagnostic = false;
    pot.use_patch_pot = voltageClamp.cc_pot_enabled;
    // Leaving V-clamp: clear step so it won't “stick” next time
    patch.v_step = 0.0f;
  }
}

// // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // 
/*                          PatchClamp control: Current-Clamp vs Voltage-Clamp                           */

inline void update_PatchInput() {

/*   -- In VoltageClamp mode, the patch knob defines a command voltage (v_cmd), selects the VC solver --   */
  if (clampMode == ClampMode::VoltageClamp) {                                                 // If we are in Voltage Clamp mode:
    if (!pot.use_patch_pot) return;                                                             // If GUI is overriding v_cmd, don't read the pot
    
    const uint16_t pot_raw = ADC1.read(patch.pot_pin);                                           // Read Patch knob raw ADC (0..4095)
    const uint16_t pot_adc = patch.pot_filt.update(pot_raw);                                     // Filtered ADC (median + IIR + deadband)
    patch.pot_value = float((int32_t)pot_adc - (int32_t)pot.half_range);                          // Center to -2048..+2047 (float for legacy math)

    if (patch.pot_value >= pot.offset) {                                                        // If centered is positive beyond the deadzone, 
      patch.pot_value -= pot.offset;                                                              // shift it down by offset.
    } else if (patch.pot_value <= -pot.offset) {                                                // If centered is negative beyond the deadzone, 
      patch.pot_value += pot.offset;                                                              // shift it up by offset.
    } else {                                                                                    // Otherwise it’s inside the deadzone,
      patch.pot_value = 0.0f;                                                                     // treat as exactly zero.
    } 

    patch.denom = float(pot.half_range - pot.offset);                                           // Compute the maximum magnitude possible AFTER applying the deadzone.
    patch.frac = (patch.denom > 1.0f) ? (patch.pot_value / patch.denom) : 0.0f;                 // Normalise to a fraction in [-1..+1] (unless denom is invalid/small).
    patch.frac = constrain(patch.frac, -1.0f, 1.0f);                                            // Safety clamp (numerical stability + ensures predictable mapping).

    patch.v_hold = neuron.v_rest + patch.frac * patch.v_cmd_span;                               // Map the normalised knob position to an absolute command voltage.
    patch.v_cmd = constrain(patch.v_hold, vc::command_min, vc::command_max);                    // VC range is independent of the spike-display peak
  } 

/*          -- In CurrentClamp mode, the patch knob directly injects current (I-clamp style) --          */
  else{                                                                                         // If we are in Current Clamp mode:
    if (!pot.use_patch_pot) return;                                                               // If GUI/serial is overriding the clamp, don't read the pot

    const uint16_t pot_raw = ADC1.read(patch.pot_pin);                                           // Read Patch knob raw ADC (0..4095)
    const uint16_t pot_adc = patch.pot_filt.update(pot_raw);                                     // Filtered ADC (median + IIR + deadband)
    patch.pot_value = float((int32_t)pot_adc - (int32_t)pot.half_range);                          // Center to -2048..+2047 (float for legacy math)

    if (patch.pot_value >= pot.offset) {                                                          // If centered is positive beyond the deadzone, 
      patch.current_clamp = (patch.pot_value - pot.offset) * patch.pot_scaling;                     // Subtract the dead-zone edge and scale to engineering units.
    } else if (patch.pot_value <= -pot.offset) {                                                  // If centered is negative beyond the deadzone, 
      patch.current_clamp = (patch.pot_value + pot.offset) * patch.pot_scaling;                     // Add the dead-zone edge and scale to engineering units.
    } else {                                                                                      // Otherwise it’s inside the deadzone,
      patch.current_clamp = 0.0f;                                                                   // treat as exactly zero.
    } 
  }
}

// // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // 
/*                                    Stimulus - Applying Analog Values                                  */
 

inline bool isNearNominalCurrentInZero(float counts) {
  return fabsf(counts - current_in_nominal_zero) < pot.offset;
}

inline void calibrate_StimulusCurrentInZero() {

  const int n = 256;
  uint32_t acc = 0;

  // The stimulus output is still idle here. A disconnected jack or an
  // external source already driving Current-In must not set its zero.
  for (int i = 0; i < n; i++) {
    const uint16_t sample = ADC1.read(patch.pin);
    if (!isNearNominalCurrentInZero(sample)) return;
    acc += sample;
    delayMicroseconds(200);
  }

  patch.current_in_zero = (float)acc / (float)n;
  patch.input_value_f   = patch.current_in_zero;
  patch.input_value     = (uint16_t)lroundf(patch.current_in_zero);
  patch.current_in_prev_value = patch.input_value;
  patch.current_in_ready = true;
}

inline void neutralise_StimulusCurrentIn() {

  patch.pot_centered  = 0.0f;
  patch.pot_adj       = 0.0f;
  patch.current_input = 0.0f;

  if (clampMode == ClampMode::VoltageClamp) {
    patch.v_step = 0.0f;
    patch.v_cmd  = constrain(patch.v_hold, vc::command_min, vc::command_max);
  }
}

inline void update_StimulusCurrentIn() {

  patch.input_value_raw = ADC1.read(patch.pin);

  patch.input_value_f += patch.alpha_in * (float(patch.input_value_raw) - patch.input_value_f);
  patch.input_value = (uint16_t)lroundf(patch.input_value_f);

  const int32_t input_delta =
    (int32_t)patch.input_value - (int32_t)patch.current_in_prev_value;

  const bool input_stable =
    (input_delta >= -(int32_t)current_in_stable_delta) &&
    (input_delta <=  (int32_t)current_in_stable_delta);

  patch.current_in_prev_value = patch.input_value;

  // ------------------------------------------------------------------
  // Autozero / hot-plug arming phase
  // ------------------------------------------------------------------
  // While Current-In is not ready, do not inject any current.
  // Wait for a stable baseline near midscale. Check the raw ADC as well so
  // filter settling after a hot-plug or stimulus edge cannot qualify.
  if (!patch.current_in_ready) {

    if (input_stable && isNearNominalCurrentInZero(patch.input_value_raw) &&
        isNearNominalCurrentInZero(patch.input_value)) {

      if (patch.current_in_stable_count == 0) {
        patch.current_in_candidate_zero = (float)patch.input_value;
      } else {
        patch.current_in_candidate_zero =
          0.95f * patch.current_in_candidate_zero +
          0.05f * (float)patch.input_value;
      }

      patch.current_in_stable_count++;

      if (patch.current_in_stable_count >= current_in_arm_samples) {
        patch.current_in_zero = patch.current_in_candidate_zero;
        patch.input_value_f   = patch.current_in_zero;
        patch.input_value     = (uint16_t)lroundf(patch.current_in_zero);

        patch.current_in_ready = true;
      }

    } else {
      patch.current_in_stable_count   = 0;
      patch.current_in_candidate_zero = (float)patch.input_value;
    }

    neutralise_StimulusCurrentIn();
    return;
  }

  // ------------------------------------------------------------------
  // Normal bipolar decoding phase
  // ------------------------------------------------------------------

  patch.pot_centered = float(patch.input_value) - patch.current_in_zero;

  // Track slow drift only on a settled input near both nominal and learned
  // zero. A filtered stimulus edge can pass through the dead zone.
  if (input_stable && isNearNominalCurrentInZero(patch.input_value_raw) &&
      fabsf(float(patch.input_value_raw) - patch.current_in_zero) < pot.offset &&
      fabsf(patch.pot_centered) < pot.offset) {
    patch.current_in_zero =
      0.995f * patch.current_in_zero +
      0.005f * float(patch.input_value);

    patch.pot_centered = float(patch.input_value) - patch.current_in_zero;
  }

  if (patch.pot_centered >= pot.offset) {
    patch.pot_adj = patch.pot_centered - pot.offset;
  } else if (patch.pot_centered <= -pot.offset) {
    patch.pot_adj = patch.pot_centered + pot.offset;
  } else {
    patch.pot_adj = 0.0f;
  }

  float currentInSign = 0.0f;

  if (patch.pot_adj > 0.0f) {
    currentInSign = +1.0f;
  } else if (patch.pot_adj < 0.0f) {
    currentInSign = -1.0f;
  }

  // ------------------------------------------------------------------
  // Voltage clamp interpretation
  // ------------------------------------------------------------------
  if (clampMode == ClampMode::VoltageClamp) {

    if (currentInSign == 0.0f) {
    patch.v_step = 0.0f;
    patch.v_cmd = constrain(
        patch.v_hold,
        vc::command_min,
        vc::command_max
    );
    patch.current_input = 0.0f;
    return;
}

    patch.magnitude =
      (fabsf(patch.pot_adj) / (float)stim_dac_span) * patch.v_step_max;

    patch.magnitude = constrain(patch.magnitude, 0.0f, patch.v_step_max);

    patch.v_step = currentInSign * patch.magnitude;
    patch.v_cmd  = constrain(patch.v_hold + patch.v_step,
                             vc::command_min,
                             vc::command_max);

    patch.current_input = 0.0f;
    return;
  }

  // ------------------------------------------------------------------
  // Current clamp interpretation
  // ------------------------------------------------------------------
  if (currentInSign == 0.0f) {
    patch.current_input = 0.0f;
  } else {
    patch.current_input = patch.pot_adj * patch.input_scaling;
  }
}



inline void update_PassiveVoltageClamp() {
  patch.v_cmd = voltageClamp.command(patch.v_cmd, patch.v_hold);
  vc::Inputs input;
  input.inward_nA = neuron.total_current * vc::Runtime::nA_per_legacy_unit;
  const uint32_t started = micros();
  if (pharmacology.enabled && pharmacology.mode == PharmSynapseMode::Conductance) {
    // Replace the pre-evaluated receptor currents with sum(g) and sum(gE), so
    // an imposed voltage has the proper driving force without double counting.
    input.inward_nA -= (pharmacology.syn[0].effective_current +
                       pharmacology.syn[1].effective_current)*vc::Runtime::nA_per_legacy_unit;
    for (unsigned i=0;i<2;++i) {
      const auto& s = pharmacology.syn[i];
      const bool ampa = s.receptor == PharmReceptor::AMPA;
      const bool gaba = s.receptor == PharmReceptor::GABAA;
      if (!ampa && !gaba) continue;
      const float scale = vc::Runtime::nA_per_legacy_unit;
      const float g = s.conductance*(1-pharmacology.block[ampa?4:5])*scale;
      input.conductance_uS += g;
      input.conductance_E_nA += g*(ampa?pharmacology.e_ampa:pharmacology.e_gaba);
      if (ampa && pharmacology.nmda_enabled) {
        const float gn = pharmNMDA_Norm*fmaxf(0,s.nmda_decay-s.nmda_rise)*
          (1-pharmacology.block[6])*pharmNMDAUnblocked(neuron.v)*scale;
        input.conductance_uS += gn;
        input.conductance_E_nA += gn*pharmacology.e_nmda;
      }
    }
  }
  bool ok;
  if (voltageClamp.active) {
    voltageClamp.active_cell.configure(voltageClamp.cell.parameters());
    ok = voltageClamp.active_cell.step(patch.v_cmd, neuron.dt_ms, input, voltageClamp.mode,
      pharmacology.enabled ? 1-pharmacology.block[0] : 1,
      pharmacology.enabled ? 1-pharmacology.block[1] : 1);
  } else ok = voltageClamp.cell.step(patch.v_cmd, neuron.dt_ms, input, voltageClamp.mode);
  voltageClamp.solve_us = micros() - started;
  voltageClamp.flags = voltageClamp.command_ok ? 0 : vc::RejectedCommand;
  if (vc::usb_tx_fault) voltageClamp.flags |= vc::TransportFault;
  if (!ok) voltageClamp.flags |= vc::SolverFault;
  const auto& sample = voltageClamp.sample();
  neuron.v = sample.voltage_mV;
  // Retain the original recovery relaxation, without generating Izhikevich spikes in VC.
  neuron.u += neuron.dt_ms * neuron.a * (neuron.b * neuron.v - neuron.u);
  neuron.spike = false;
  patch.I_clamp = sample.clamp_nA;
  if (sample.saturated_fraction > 0) voltageClamp.flags |= vc::Compliance;
  if (neuron.v < neuron.Vm_min || neuron.v > neuron.Vm_max) voltageClamp.flags |= vc::DisplayRange;
  if (sample.clamp_nA*I_SCALE > 32767 || sample.clamp_nA*I_SCALE < -32768)
    voltageClamp.flags |= vc::PacketRange;
  // SK and A-current blockade require additional channels; never invent their
  // effects in a Na/K-only backend. Settings remain intact for CC.
  if (pharmacology.enabled && (!voltageClamp.active ||
      pharmacology.block[2] > 0 || pharmacology.block[3] > 0))
    voltageClamp.flags |= vc::UnsupportedPharmacology;
  if (pharmacology.enabled) {
    auto& state = pharmacology.intrinsic;
    state.s_sk *= expf(-neuron.dt_ms/120);
    state.h_na += (pharmSigmoid(-(neuron.v+55)/6)-state.h_na)*
                  (-expm1f(-neuron.dt_ms/(neuron.v<=-62?2:9)));
    state.h_a += (pharmSigmoid(-(neuron.v+78)/6)-state.h_a)*
                 (-expm1f(-neuron.dt_ms/(neuron.v>=-78?35:80)));
  }
  if (voltageClamp.previous_loop_us >= timing.step_us || voltageClamp.missed_wall_period)
    voltageClamp.flags |= vc::LoopDeadline;
  ++voltageClamp.tick;
}
