/* SPDX-License-Identifier: GPL-3.0-or-later */
/* Spikeling V3.0 - Telemetry_functions.h
   Binary samples and scientific VC1/VC2 diagnostic telemetry.
   Existing implementation and contributor attribution retained. */

#pragma once

#include "General_settings.h"
#include <string.h>
#include "Telemetry_protocol.h"  // Binary sample layout and negotiated VC extension.

inline SamplePacket pkt;                                                            // Reusable payload buffer filled before each normal telemetry transmission.

// // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // 
/*                                              Serial                                                   */

/*             ---- Quantize a scaled float to int16 with symmetric rounding ----              */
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



/*             ---- Bounded, allocation-free six-decimal VC2 formatter ----             */
/* This routine replaces only the ASCII diagnostic formatter in active VC.
   It does not alter membrane equations, numerical state, telemetry fields or
   transport. The original six decimal places and column order are retained.
   Use this only with the existing validated finite VC diagnostic values. */
struct VC2TextBuilder {
  char* next;                                                       // Next byte to write into the caller's bounded buffer.
  char* limit;                                                      // One byte past the reserved final newline/record space.
  bool good = true;                                                 // A false value rejects the entire record, never truncates it.

  /* Initialise a bounded writer; no heap allocation or Serial IO is performed. */
  VC2TextBuilder(char* first, size_t capacity): next(first), limit(first+capacity) {}

  /* Append an ASCII literal, checking buffer capacity for every byte. */
  void text(const char* words) {
    if (!good) return;                                              // Preserve the first formatting error.
    while (*words) {                                                // Copy the fixed VC2 prefix or column separator.
      if (next == limit) { good = false; return; }                  // Never overwrite the output buffer.
      *next++ = *words++;                                           // Advance output and input cursors.
    }
  }

  /* Append an unsigned decimal integer without printf's format interpreter. */
  void number(uint64_t value) {
    if (!good) return;                                              // Skip incomplete records.
    char reverse[20];                                               // 20 digits cover all unsigned 64-bit counters.
    unsigned length = 0;                                            // Number of significant decimal digits.
    do { reverse[length++] = char('0' + value%10); value /= 10; }  // Accumulate digits from least significant to most.
    while (value != 0);                                             // Zero is represented as exactly one digit.
    if (size_t(limit-next) < length) { good = false; return; }      // Require room for the complete integer.
    while (length) *next++ = reverse[--length];                      // Write digits in natural order.
  }

  /* Append a finite number with precisely six fractional decimal digits.
     Rounds to the active IEEE nearest/even mode, matching %.6f on ordinary
     finite VC2 values; tests compare the entire scientific numeric record. */
  void fixed6(double value) {
    if (!good) return;                                              // Preserve earlier failure.
    if (!std::isfinite(value) || std::fabs(value) > 1.0e12) {       // Reject invalid/unreasonably large diagnostic quantities.
      good = false; return;                                         // Never silently replace invalid model data with zeros.
    }
    if (std::signbit(value)) text("-");                              // Preserve negative values and the sign of negative zero.
    const double positive = std::fabs(value);                       // Work with nonnegative magnitude while formatting digits.
    uint64_t integer = static_cast<uint64_t>(positive);             // Extract whole-number part without an expensive printf call.
    uint32_t fraction = static_cast<uint32_t>(std::nearbyint(        // Round the displayed fractional part to six places.
        (positive - double(integer))*1000000.0));                  // Keep the complete scientific record at original precision.
    if (fraction >= 1000000U) { ++integer; fraction = 0; }           // Carry a rounded fraction of one to the integer field.
    number(integer);                                                // Write integral voltage, time, current or gate quantity.
    text(".");                                                      // Original VC2 protocol always includes a decimal point.
    if (!good || size_t(limit-next) < 6) { good = false; return; }  // Reserve exactly six digits before touching the buffer.
    for (int digit = 5; digit >= 0; --digit) {                       // Populate fixed-width fractional digits in reverse.
      next[digit] = char('0' + fraction%10);                         // Extract the units of the remaining scaled fraction.
      fraction /= 10;                                               // Advance to the next more-significant decimal digit.
    }
    next += 6;                                                      // Commit six fraction digits as a unit.
  }

  /* Return the complete record length, or zero when a field failed to format. */
  size_t length(char* start) const { return good ? size_t(next-start) : 0; }
};

/* Format one VC2 record while preserving the pre-existing column order, units,
   comma separators, six-decimal precision, flags, clock and gate fields.
   Inputs: current VC runtime/sample state; output: encoded length or 0 on error.
   Called only from active VC diagnostic telemetry, never the CC binary path. */
inline size_t formatActiveVC2(char* line, size_t capacity) {
  VC2TextBuilder out(line,capacity);                                // Allocate a bounded on-stack ASCII writer.
  const auto& value = voltageClamp.sample();                        // Read the current active membrane sample once.
  const auto& gates = voltageClamp.active_cell.gates();             // Read the active HH gating states once.
  out.text("VC2,");                                                 // Retain the original active diagnostic record identifier.
  out.number(static_cast<unsigned long>(voltageClamp.tick));       // Sequence as previously encoded on ESP32's 32-bit unsigned long.
  out.text(","); out.fixed6(double(voltageClamp.tick)*neuron_config::dt_ms); // Simulated model time [ms].
  out.text(","); out.fixed6(double(patch.v_cmd));                  // Imposed voltage command [mV].
  out.text(","); out.fixed6(double(value.voltage_mV));            // Membrane voltage [mV].
  out.text(","); out.fixed6(double(value.clamp_nA));              // Clamp current [nA].
  out.text(","); out.fixed6(double(value.capacitive_nA));         // Capacitive current [nA].
  out.text(","); out.fixed6(double(value.leak_nA));               // Leak current [nA].
  out.text(","); out.fixed6(double(value.input_nA));              // Externally imposed current [nA].
  out.text(","); out.number(unsigned(voltageClamp.flags));        // Unchanged diagnostic and deadline flags.
  out.text(","); out.number(static_cast<unsigned long>(voltageClamp.solve_us)); // Solver duration [us].
  out.text(","); out.number(static_cast<unsigned long>(voltageClamp.previous_loop_us)); // Previous loop duration [us].
  out.text(","); out.fixed6(double(value.sodium_nA));            // Sodium ionic current [nA].
  out.text(","); out.fixed6(double(value.potassium_nA));         // Potassium ionic current [nA].
  out.text(","); out.fixed6(double(value.receptor_nA));          // Effective receptor current [nA].
  out.text(","); out.fixed6(gates.m);                            // HH sodium activation state.
  out.text(","); out.fixed6(gates.h);                            // HH sodium inactivation state.
  out.text(","); out.fixed6(gates.n);                            // HH potassium activation state.
  out.text("\n");                                                 // Preserve newline-terminated CSV framing.
  return out.length(line);                                         // Return zero rather than transmitting any partial record.
}

inline void send_SamplePacket() {
  if (clampMode == ClampMode::VoltageClamp && voltageClamp.diagnostic) {
    // Explicitly selected diagnostic protocol: interval-end state, mean currents.
    const auto& value = voltageClamp.sample();
    if (voltageClamp.active) {
      char line[320];
      const size_t size = formatActiveVC2(line,sizeof(line));       // Produce the same 18 fields without floating-point printf parsing.
      if (voltageClamp.trace.capturing) voltageClamp.trace.mark(vc::TraceStage::Format,micros());
      if (size > 0 && size <= sizeof(line)) {
        bool capacity_skip;
        const size_t written = vc::writeDiagnosticUsb(reinterpret_cast<const uint8_t*>(line),size,capacity_skip);
        if (capacity_skip) voltageClamp.trace.capacitySkipped(size);
        else voltageClamp.trace.transmitted(size,written);
      } else voltageClamp.trace.transmitted(0,0,true);
      if (voltageClamp.trace.capturing) voltageClamp.trace.mark(vc::TraceStage::Write,micros());
      return;
    }
    // Passive VC diagnostic: one bounded USB record, not eleven potentially
    // blocking Serial.print calls from inside the 2-ms model loop.
    // The CSV field layout and scientific units remain identical to VC1.
    char line[208];
    const int size = snprintf(line, sizeof(line),
      "VC1,%lu,%.6f,%.6f,%.6f,%.6f,%.6f,%.6f,%.6f,%u,%lu,%lu\n",
      static_cast<unsigned long>(voltageClamp.tick),
      double(voltageClamp.tick)*neuron_config::dt_ms, double(patch.v_cmd),
      double(value.voltage_mV), double(value.clamp_nA),
      double(value.capacitive_nA), double(value.leak_nA),
      double(value.input_nA), unsigned(voltageClamp.flags),
      static_cast<unsigned long>(voltageClamp.solve_us),
      static_cast<unsigned long>(voltageClamp.previous_loop_us));
    if (size > 0 && size < int(sizeof(line))) {
#if VC_GUARDED_HWCDC
      bool capacity_skip;
      const size_t written = vc::writeDiagnosticUsb(
        reinterpret_cast<const uint8_t*>(line), size, capacity_skip);
      if (capacity_skip) voltageClamp.trace.capacitySkipped(size);
      else voltageClamp.trace.transmitted(size, written);
#else
      // Non-HWCDC builds retain a single legacy write; not protected from
      // backpressure and not validated as an ESP32-S3 diagnostic configuration.
      Serial.write(reinterpret_cast<const uint8_t*>(line),size);
#endif
    } else {
      vc::usb_tx_fault = true;
      voltageClamp.trace.transmitted(0,0,true);
    }
    return;
  }
  pkt.v_q         = q_round(neuron.v_out * V_SCALE);                                            // Membrane Potential
  pkt.stim_state  = (int16_t)stim.state;                                                        // Stimulus State  
  const float I_for_gui = (clampMode == ClampMode::VoltageClamp)                                      // Depending on the Patch Clamp mode:
                  ? patch.I_clamp                                                                 // In VC: interval-average passive clamp current (nA).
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
#if VC_GUARDED_HWCDC
  // HWCDC 3.3.12 re-arms TX from write(), including when the queue is full.
  // Checking only queue space can prevent that recovery after the host closes.
  // TX timeout is zero; either queue the small frame or drop it this tick.
  if (Serial.write(frame, frame_size) != frame_size) vc::usb_tx_fault = true;
#else
  Serial.write(frame, frame_size);                                                            // Send a complete frame on other transports.
#endif
  // wifiSendSamplePacket(pkt);
}
