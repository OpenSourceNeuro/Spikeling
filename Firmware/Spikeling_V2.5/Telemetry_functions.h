/* SPDX-License-Identifier: GPL-3.0-or-later */
/* Spikeling V2 - Telemetry_functions.h
   Binary scientific sample telemetry (CC and extended VC).
   One frame is offered per accepted solver sample; rejected VC ticks are
   counted by the main loop, not encoded as stale or synthetic samples.
   No sequence number, timestamp or sample checksum is included.
   Existing implementation and contributor attribution retained. */

#pragma once

#include "General_settings.h"
#include <string.h>
#include "Telemetry_transport.h"
#include "Transport_functions.h"
#include "Telemetry_protocol.h"  // Binary sample layout and negotiated VC extension.

static_assert(2 + sizeof(SamplePacket) + sizeof(int16_t) == board_transport::longest_sample_bytes,
              "UART throughput budget must match extended sample size");
static_assert(acquisition_frame_size == board_transport::longest_status_bytes,
              "UART admission limit must match acquisition status size");

inline SamplePacket pkt;                                                            // Reusable payload buffer filled before each normal telemetry transmission.

// // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // 
/*                                              Serial                                                   */

/*             ---- Quantize a scaled float to int16 with symmetric rounding ----              */
/**
 * @brief Quantise an already-scaled float to signed int16.
 * NaN maps to zero; infinities and out-of-range values saturate.
 * Halfway values round away from zero; no missing-data sentinel is emitted.
 */
inline int16_t q_round(float x) { 
  if (x != x) return 0;                                                                         // Handle NaN (NaN comparisons are false, so clamp would be skipped)                                                
/*                 ---- Saturate to int16 range *before* rounding/casting ----                 */
  if (x >  32767.0f) return  32767;
  if (x < -32768.0f) return -32768;   
/*                       ---- Symmetric rounding to nearest integer ----                       */       
  if (x >= 0.0f)
    return (int16_t)(x + 0.5f);
  else
    return (int16_t)(x - 0.5f);
}



/**
 * @brief Encode one accepted model sample and submit it once to UART.
 * Vm is rendered voltage, not necessarily the internal reset state.
 * Current channels use legacy units in CC and nA in VC; synaptic currents
 * in VC are scaled effective input values, not separate solver-averaged currents.
 * The optional Vcmd field is the applied command, not measured Vm.
 */
inline void send_SamplePacket() {
  pkt.v_q         = q_round(neuron.v_out * V_SCALE);                                            // Membrane Potential
  pkt.stim_state  = (int16_t)stim.state;                                                        // Stimulus State  
  const float I_for_gui = (clampMode == ClampMode::VoltageClamp)                                      // Depending on the Patch Clamp mode:
                  ? patch.I_clamp                                                                 // In VC: interval-average clamp current (nA), passive or active.
                  : neuron.total_current;                                                         // In CC: keep reporting the full injected current (command + syn + PD + noise).
  pkt.Itot_q      = q_round(I_for_gui * I_SCALE);                                         // Current In
  pkt.syn1_vm_q   = q_round(syn1.Vm * SYN_V_SCALE);                                             // Synapse 1 Membrane Potential
  pkt.Isyn1_q     = q_round((clampMode == ClampMode::VoltageClamp
                    ? (pharmacology.enabled ? pharmacology.syn[0].effective_current : syn1.current) * vc::Runtime::nA_per_legacy_unit
                    : (pharmacology.enabled ? pharmacology.syn[0].effective_current : syn1.current)) * I_SCALE);
  pkt.syn2_vm_q   = q_round(syn2.Vm * SYN_V_SCALE);                                             // Synapse 2 Membrane Potential
  pkt.Isyn2_q     = q_round((clampMode == ClampMode::VoltageClamp
                    ? (pharmacology.enabled ? pharmacology.syn[1].effective_current : syn2.current) * vc::Runtime::nA_per_legacy_unit
                    : (pharmacology.enabled ? pharmacology.syn[1].effective_current : syn2.current)) * I_SCALE);
  pkt.trigger_q   = (int16_t)stim.trigger;                                                      // Trigger

  // CC and legacy clients retain the original frame. The extended VC frame appends the applied setpoint.
  const bool extended = stream_voltage_command && clampMode == ClampMode::VoltageClamp;
  uint8_t frame[2 + sizeof(SamplePacket) + sizeof(int16_t)];                                   // Room for the optional command field.
  frame[0] = 0xAA;                                                                            // Start of the sample header.
  frame[1] = extended ? 0x56 : 0x55;                                                         // Distinguish extended VC from legacy samples.
  memcpy(frame + 2, &pkt, sizeof(pkt));                                                       // Preserve all eight existing channels.
  size_t frame_size = 2 + sizeof(pkt);                                                       // Legacy sample length in bytes.
  if (extended) {
    const int16_t command_q = q_round(patch.v_cmd * V_SCALE);                                 // Applied clamp setpoint in hundredths of a millivolt.
    memcpy(frame + frame_size, &command_q, sizeof(command_q));                                // Append in the same byte order as the sample.
    frame_size += sizeof(command_q);                                                         // Send the command with the same sample.
  }
  // Submit only if the UART FIFO can accept the complete frame. A capacity
  // skip is counted separately internally and folded into BDG sample zero.
  telemetry_transport::submitSample(board_transport::port, frame, frame_size);
  // wifiSendSamplePacket(pkt);
}
