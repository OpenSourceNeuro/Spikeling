/* SPDX-License-Identifier: GPL-3.0-or-later */
/** @file SpikeIO_functions.h
 * @brief Asynchronous synaptic GPIO edge counting and axonal TTL rendering.
 * Incoming rising-edge ISRs count independently of model cadence; the main
 * loop atomically consumes both pending counts at one receiving model boundary.
 * No individual edge timestamps or inter-channel ordering are preserved.
 * This is software interrupt capture, not a hardware pulse counter; missed
 * edges before ISR execution are not included in the overflow diagnostics.
 */
#pragma once
#include <Arduino.h>
#include <stdint.h>

namespace spike_io {
// Saturating per-channel pending counts; protect both channels with one lock.
// 8192 exceeds 5000 nominal sender steps during a 1 s receiver interval
// at 200 us sender cadence; this is sizing rationale, not a loss-free guarantee.
inline constexpr uint32_t max_pending = 8192;
inline constexpr uint32_t minimum_level_us = 10;
struct EdgeCounter {
  volatile uint32_t pending = 0;
  volatile uint32_t dropped = 0;
};
struct EventBatch { uint32_t syn1; uint32_t syn2; };
inline EdgeCounter incoming[2];
inline portMUX_TYPE edge_lock = portMUX_INITIALIZER_UNLOCKED;

/**
 * @brief Count one delivered GPIO rising-edge interrupt under the ISR lock.
 * When pending is full, increment the saturating uint32 overflow count instead.
 * No ADC, scientific state update, timestamp or serial write occurs in the ISR.
 */
inline void ARDUINO_ISR_ATTR captureEdge(void* arg) {
  auto* channel = static_cast<EdgeCounter*>(arg);
  portENTER_CRITICAL_ISR(&edge_lock);
  if (channel->pending < max_pending) channel->pending = channel->pending + 1U;
  else if (channel->dropped != UINT32_MAX) channel->dropped = channel->dropped + 1U;
  portEXIT_CRITICAL_ISR(&edge_lock);
}

/**
 * @brief Attach rising-edge handlers to the two synaptic TTL GPIOs after calibration.
 */
inline void beginInputs(uint8_t pin1, uint8_t pin2) {
  // Called once after calibration. An already-high input is not a new edge.
  attachInterruptArg(pin1, captureEdge, &incoming[0], RISING);
  attachInterruptArg(pin2, captureEdge, &incoming[1], RISING);
}

/**
 * @brief Atomically consume both pending counts and reset only pending state.
 * Edges arriving after this boundary belong to the next batch; all events within
 * one batch share the receiving model timestamp. Process each event separately.
 */
inline EventBatch takeEvents() {
  portENTER_CRITICAL(&edge_lock);
  const EventBatch batch{incoming[0].pending, incoming[1].pending};
  incoming[0].pending = 0;
  incoming[1].pending = 0;
  portEXIT_CRITICAL(&edge_lock);
  return batch;
}

// Read cumulative pending-counter overflow counts atomically for BDG (AA 5C).
// Does not clear either overflow count or consume pending events.
inline EventBatch droppedEvents() {
  portENTER_CRITICAL(&edge_lock);
  const EventBatch batch{incoming[0].dropped, incoming[1].dropped};
  portEXIT_CRITICAL(&edge_lock);
  return batch;
}

// Preserve the normal one-tick HIGH output. Consecutive events require a
// distinct LOW gap. Even during CC catch-up, guarantee a minimum HIGH/LOW time.
inline bool output_high = false;
inline uint32_t output_changed_us = 0;
/**
 * @brief Change the single axonal output while maintaining minimum dwell time.
 * Uses unsigned micros subtraction and may busy-wait for the remaining 10 us.
 * The cached level is the requested GPIO state, not measured electrical feedback.
 */
inline void setOutputLevel(uint8_t pin, bool high) {
  if (output_high == high) return;
  const uint32_t elapsed = static_cast<uint32_t>(micros()) - output_changed_us;
  if (elapsed < minimum_level_us)
    delayMicroseconds(minimum_level_us - elapsed);
  digitalWrite(pin, high ? HIGH : LOW);
  output_high = high;
  output_changed_us = static_cast<uint32_t>(micros());
}
/**
 * @brief Publish the mathematical spike flag as a distinct TTL rising edge.
 * Consecutive event ticks insert a LOW gap before the next HIGH; no-event ticks
 * request LOW. A normal HIGH spans a model update interval, not a fixed pulse width.
 */
inline void publishEvent(uint8_t pin, bool event) {
  if (event && output_high) setOutputLevel(pin, false);
  setOutputLevel(pin, event);
}
} // namespace spike_io
