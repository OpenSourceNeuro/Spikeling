/* SPDX-License-Identifier: GPL-3.0-or-later */
/* Spikeling V3.0 - Telemetry_protocol.h
   Shared wire-format declarations for the existing telemetry protocol.
   Existing implementation and contributor attribution retained.

   UART frame map (total bytes including the two-byte header):
   AA 55: 18, standard sample; AA 56: 20, extended VC sample.
   AA 57:  6, BST request ID and indicator flags.
   AA 58:  8, BOW request ID and ownership/context masks.
   AA 59: 11, PHS/PHS2 receptor status, XOR checksum, no request ID.
          Its encoder lives in Pharmacology_functions.h.
   AA 5A: 41, BNV group 0; AA 5B: 55, BNV group 1.
   AA 5C: 93, BDG cumulative acquisition diagnostics.
   Sample frames have no version byte, CRC, sequence number or timestamp.
   Status v1 frames except AA 59 have an echoed uint8 request ID and CRC-8/ATM.
   All multibyte fields are little-endian on the ESP32-S3; SamplePacket is
   copied using native layout, whereas numerical/status fields are explicitly
   encoded. Do not change field order, size or scale without updating clients.
   Headers and checksums support parsing, not guaranteed stream continuity. */
#pragma once

#include <cstdint>
#include <cmath>
#include <cstring>
#include <limits>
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

// Host stream-format negotiation state; reset by CON, not by a physical link event.
inline bool stream_voltage_command = false;                                         // GUI opt-in to the additional voltage-command field in VC telemetry.

// UART indicator-status v1: AA 57 | version | request ID | enable flags | CRC-8.
// Bit 0: LED enabled; bit 1: buzzer enabled. Other bits must be zero.
// CRC-8/ATM (polynomial 0x07, initial 0), over version, request ID and flags.
/**
 * @brief CRC-8/ATM, polynomial 0x07, initial 0, no reflection or final XOR.
 * @param data First covered byte (version for status frames).
 * @param size Covered byte count, excluding header and checksum.
 */
inline uint8_t indicatorStatusCRC(const uint8_t* data, size_t size) {
  uint8_t crc = 0;
  while (size--) {
    crc ^= *data++;
    for (uint8_t bit = 0; bit < 8; ++bit)
      crc = (crc & 0x80U) ? uint8_t((crc << 1) ^ 0x07U) : uint8_t(crc << 1);
  }
  return crc;
}
inline void encodeIndicatorStatus(uint8_t (&frame)[6], uint8_t request,
                                  bool led_enabled, bool buzzer_enabled) {
  frame[0] = 0xAA;
  frame[1] = 0x57;
  frame[2] = 1;
  frame[3] = request;
  frame[4] = uint8_t((led_enabled ? 1U : 0U) | (buzzer_enabled ? 2U : 0U));
  frame[5] = indicatorStatusCRC(frame + 2, 3);
}

// UART ownership status v1: AA 58 | version | request | host mask LE16 | context | CRC-8.
// Mask: noise, photo gain/decay/recovery, syn1 gain/decay, syn2 gain/decay,
// stimulus strength/frequency, CC patch, VC hold (bits 0..11). 1 = host.
// Context: bit0 VC mode, bit1 custom stimulus, bit2 active VC backend,
// bits3..4 VC command pathway (0 holding+input, 1 direct, 2 step).
// All remaining bits reserved. Context selections may be retained while inactive.
inline void encodeOwnershipStatus(uint8_t (&frame)[8], uint8_t request,
                                  uint16_t host_mask, uint8_t context) {
  frame[0] = 0xAA;
  frame[1] = 0x58;
  frame[2] = 1;
  frame[3] = request;
  frame[4] = uint8_t(host_mask & 0xFFU);
  frame[5] = uint8_t(host_mask >> 8);
  frame[6] = context;
  frame[7] = indicatorStatusCRC(frame + 2, 5);
}

// Numerical snapshots, version 1. Explicit little-endian IEEE-754 float32.
// AA 5A | version | request | 9 floats | CRC-8 (41 bytes)
// AA 5B | version | request | 11 floats | step_us LE32 | model ID LE16 | CRC-8 (55 bytes)
// Snapshot groups are independent, not an atomic cross-group capture.
// Group 0 order: noise sigma, GUI noise amplitude, PD gain/decay/recovery,
// syn1 gain/retention, syn2 gain/retention. Group 1 order: analogue and optical
// strength, period modifier, CC patch current, VC hold/span (mV), a/b/c/d,
// reference Vm (mV), nominal wall step (us), signed model ID (-1 custom).
inline void numericalPutU32(uint8_t* dest, uint32_t value) {
  for (unsigned i = 0; i < 4; ++i) dest[i] = uint8_t(value >> (8U*i));
}
/**
 * @brief Encode a finite IEEE-754 binary32 as four little-endian bytes.
 * @return False for nonfinite input; callers must discard incomplete frames.
 */
inline bool numericalPutFloat(uint8_t* dest, float value) {
  static_assert(sizeof(float) == 4 && std::numeric_limits<float>::is_iec559,
                "Numerical telemetry requires IEEE-754 binary32");
  if (!std::isfinite(value)) return false;
  uint32_t bits;
  std::memcpy(&bits, &value, sizeof(bits));
  numericalPutU32(dest, bits);
  return true;
}
inline bool encodePeripheralNumerical(uint8_t (&frame)[41], uint8_t request,
                                      const float (&values)[9]) {
  frame[0]=0xAA; frame[1]=0x5A; frame[2]=1; frame[3]=request;
  for (unsigned i=0; i<9; ++i)
    if (!numericalPutFloat(frame+4+4*i, values[i])) return false;
  frame[40]=indicatorStatusCRC(frame+2, 38);
  return true;
}
inline bool encodeModelNumerical(uint8_t (&frame)[55], uint8_t request,
                                 const float (&values)[11], uint32_t step_us, int16_t model_id) {
  frame[0]=0xAA; frame[1]=0x5B; frame[2]=1; frame[3]=request;
  for (unsigned i=0; i<11; ++i)
    if (!numericalPutFloat(frame+4+4*i, values[i])) return false;
  numericalPutU32(frame+48, step_us);
  const uint16_t id=static_cast<uint16_t>(model_id);
  frame[52]=uint8_t(id); frame[53]=uint8_t(id>>8);
  frame[54]=indicatorStatusCRC(frame+2, 52);
  return true;
}

// Optional acquisition diagnostics v1: AA 5C | version | request | 11 LE64
// cumulative counters | CRC-8/ATM (over version, request and counters).
// Counter order is fixed by AcquisitionStatusCommand: sample full/zero/short,
// status full/zero/short/capacity skipped, solver omitted, VC wall periods
// skipped, syn1 overflow, syn2 overflow. Snapshot precedes its own submission.
// V2 sample zero includes capacity skips (no bytes admitted); other fields unchanged.
// TTL counters originate
// as saturating uint32_t values; they are zero-extended on the wire.
inline constexpr size_t acquisition_counter_count = 11;
inline constexpr size_t acquisition_frame_size = 5 + 8 * acquisition_counter_count;
/**
 * @brief Encode eleven cumulative counters, not eleven sampled measurements.
 * @param request Echo the host request ID unchanged.
 * @param values Fixed-order counters; no boot identifier or sample index.
 */
inline void encodeAcquisitionStatus(uint8_t (&frame)[acquisition_frame_size],
                                    uint8_t request,
                                    const uint64_t (&values)[acquisition_counter_count]) {
  frame[0] = 0xAA; frame[1] = 0x5C; frame[2] = 1; frame[3] = request;
  for (size_t i = 0; i < acquisition_counter_count; ++i)
    for (unsigned byte = 0; byte < 8; ++byte)
      frame[4 + 8*i + byte] = uint8_t(values[i] >> (8U*byte));
  frame[acquisition_frame_size - 1] = indicatorStatusCRC(frame + 2, acquisition_frame_size - 3);
}
