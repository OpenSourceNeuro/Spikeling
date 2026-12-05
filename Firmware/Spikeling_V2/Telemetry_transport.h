/* SPDX-License-Identifier: GPL-3.0-or-later */
#pragma once

#include <cstddef>
#include <cstdint>
#include <limits>

/** @file Telemetry_transport.h
 * @brief Application-level UART FIFO submission accounting, not host delivery confirmation.
 * Written only by the Arduino model loop and synchronous command handlers.
 * No sample counter is a sequence identifier. A short write may leave a partial
 * frame on the wire; the driver can also lose queued data without reporting it.
 * Counters are saturating lifetime totals; CON is not a reset. Differences are
 * meaningful only with comparable snapshots of the same boot, before saturation.
 */
namespace telemetry_transport {
/**
 * @brief Add without wrapping uint64 lifetime counters.
 */
inline void addSaturating(uint64_t& counter, uint64_t amount = 1) {
  const uint64_t limit = (std::numeric_limits<uint64_t>::max)();
  counter += amount > limit - counter ? limit - counter : amount;
}

struct FrameCounters {
  uint64_t full_return = 0;         // write() reported all requested bytes.
  uint64_t zero_return = 0;         // write() reported no bytes.
  uint64_t short_return = 0;        // write() reported a nonzero incomplete frame.
  uint64_t capacity_skipped = 0;    // Whole frame not submitted (capacity check).
};

struct Counters {
  FrameCounters samples;
  FrameCounters status;
  uint64_t solver_omitted = 0;      // Executed model ticks without a valid solver sample (not a transport write failure).
  uint64_t vc_periods_skipped = 0;  // Whole overdue wall periods discarded by VC scheduling (not model samples).
};

inline Counters counters;  // Lifetime since boot; CON does not reset these counters.

// Keep one write per frame. Never retry a fragment or flush the driver here.
// FIFO admission is not confirmation of wire transmission or host receipt.
/**
 * @brief Attempt one complete frame submission, optionally checking free capacity.
 * Capacity is advisory, not a reservation. The three write-return categories
 * are mutually exclusive for attempted writes; a skipped response is separate.
 * No retry, fragment repair, or driver flush is performed here.
 */
template <typename Port>
inline void submit(Port& port, const uint8_t* frame, size_t size,
                   FrameCounters& stats, bool check_capacity) {
  if (check_capacity) {
    const int available = port.availableForWrite();
    if (available < 0 || static_cast<size_t>(available) < size) {
      addSaturating(stats.capacity_skipped);
      return;
    }
  }
  const size_t written = port.write(frame, size);
  if (written == size) addSaturating(stats.full_return);
  else if (written == 0) addSaturating(stats.zero_return);
  else addSaturating(stats.short_return);
}

template <typename Port>
inline void submitSample(Port& port, const uint8_t* frame, size_t size) {
  // Skip whole frames rather than wait for FIFO space. In BDG v1 sample
  // capacity skips are included in the zero-admission field.
  submit(port, frame, size, counters.samples, true);
}

/**
 * @brief Submit an optional fixed-length status frame.
 * @param check_capacity Skip rather than write when reported space is too small.
 * All UART status frames use the capacity check.
 */
template <typename Port, size_t N>
inline void submitStatus(Port& port, const uint8_t (&frame)[N],
                         bool check_capacity = true) {
  submit(port, frame, N, counters.status, check_capacity);
}

// BDG v1 has no separate sample-capacity field. Preserve its size and order;
// expose all accepted model samples that admitted zero bytes (including
// capacity skips) in the sample-zero field. Keep raw counters separate here.
inline uint64_t sampleZeroAdmission() {
  uint64_t total = counters.samples.zero_return;
  addSaturating(total, counters.samples.capacity_skipped);
  return total;
}

inline void noteSolverOmission() {
  addSaturating(counters.solver_omitted);
}

/**
 * @brief Count overdue whole wall periods beyond the one executed update.
 * @param elapsed_us Elapsed unsigned wall-clock microseconds.
 * @param step_us Nominal scheduling period at the scheduling decision.
 * This does not advance numerical time or count lost host samples.
 */
inline void noteVcSchedule(uint32_t elapsed_us, uint32_t step_us) {
  if (!step_us) return;
  const uint32_t due = elapsed_us / step_us;
  if (due > 1) addSaturating(counters.vc_periods_skipped, due - 1);
}
} // namespace telemetry_transport
