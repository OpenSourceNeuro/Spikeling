/* SPDX-License-Identifier: GPL-3.0-or-later */
/* Spikeling V3.0 - Telemetry_protocol.h
   Shared wire-format declarations for the existing telemetry protocol.
   Existing implementation and contributor attribution retained. */
#pragma once

#include <cstdint>
#include <cstddef>

// The legacy binary payload contains eight signed 16-bit fields (16 bytes), excluding the two-byte frame header.
// Voltage and current channels are quantised by multiplying by 100; stimulus and trigger are unscaled.
// CC currents use legacy model units; VC current channels use nA. The optional extended VC frame adds Vcmd.

const float V_SCALE     = 100.0f;                                                   // Voltage quantisation: 100 counts per mV (0.01 mV per count).
const float I_SCALE     = 100.0f;                                                   // Current quantisation: 100 counts per current unit (mode dependent).
const float SYN_V_SCALE = 100.0f;                                                   // Presynaptic Vm quantisation: 100 counts per mV.

struct SamplePacket {
  int16_t     v_q;                                                                  // Displayed Vm multiplied by V_SCALE; decoded range -327.68 to +327.67 mV.
  int16_t     stim_state;                                                           // Signed outgoing stimulus state, unscaled (zero when inactive).
  int16_t     Itot_q;                                                               // Total injected CC current or recorded VC clamp current, multiplied by I_SCALE.
  int16_t     syn1_vm_q;                                                            // Mapped presynaptic Vm for synapse 1, multiplied by SYN_V_SCALE.
  int16_t     Isyn1_q;                                                              // Synapse 1 current, multiplied by I_SCALE (CC model units or VC nA).
  int16_t     syn2_vm_q;                                                            // Mapped presynaptic Vm for synapse 2, multiplied by SYN_V_SCALE.
  int16_t     Isyn2_q;                                                              // Synapse 2 current, multiplied by I_SCALE (CC model units or VC nA).
  int16_t     trigger_q;                                                            // Unscaled stimulus trigger marker (normally 0 or 1).
};

static_assert(sizeof(SamplePacket) == 16,"SamplePacket must remain 16 bytes (protocol compatibility)");// Reject a payload layout incompatible with the GUI decoder.

// Enforce the existing byte offsets as well as the total payload size.
static_assert(offsetof(SamplePacket, v_q) == 0, "SamplePacket field offset changed");
static_assert(offsetof(SamplePacket, stim_state) == 2, "SamplePacket field offset changed");
static_assert(offsetof(SamplePacket, Itot_q) == 4, "SamplePacket field offset changed");
static_assert(offsetof(SamplePacket, syn1_vm_q) == 6, "SamplePacket field offset changed");
static_assert(offsetof(SamplePacket, Isyn1_q) == 8, "SamplePacket field offset changed");
static_assert(offsetof(SamplePacket, syn2_vm_q) == 10, "SamplePacket field offset changed");
static_assert(offsetof(SamplePacket, Isyn2_q) == 12, "SamplePacket field offset changed");
static_assert(offsetof(SamplePacket, trigger_q) == 14, "SamplePacket field offset changed");

// Connection-specific negotiation state; does not belong to the neuronal model.
inline bool stream_voltage_command = false;                                         // GUI opt-in to the additional voltage-command field in VC telemetry.
