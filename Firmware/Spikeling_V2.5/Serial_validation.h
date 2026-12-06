#pragma once

/** @file Serial_validation.h
 * @brief Shared USB argument-domain predicates, in original wire units.
 * These are supported exploration limits, not physiological validity or a
 * guarantee of stable trajectories. Syntax, arity and ownership changes are
 * handled by Serial_functions.h; these pure predicates do not mutate state.
 * Keep the board-bound neuron CSV validator and GUI ranges in sync.
 */
#include <cmath>

namespace serial_validation {
/**
 * @brief Test a finite float against inclusive bounds.
 */
inline bool inRange(float value, float minimum, float maximum) {
  return std::isfinite(value) && value >= minimum && value <= maximum;
}
inline bool stimulus(int value) { return value >= -100 && value <= 100; }
inline bool gain(float value) { return inRange(value, -100.0f, 100.0f); }
inline bool ccCurrent(float value) { return inRange(value, -100.0f, 100.0f); }
inline bool unitCoefficient(float value) { return inRange(value, 0.0f, 1.0f); }
// SD11/SD21 carry thousandths of the per-step retention coefficient.
inline bool retentionArgument(float value) { return inRange(value, 0.0f, 1000.0f); }
/**
 * @brief Validate all four custom Izhikevich arguments together.
 * The reset voltage c is in mV; a, b and d use model parameter units.
 * The reference voltage is not part of the four-argument NE command.
 */
inline bool neuron(float a, float b, float c, float d) {
  return inRange(a, 0.0f, 1.0f) && inRange(b, -2.0f, 2.0f) &&
         inRange(c, -100.0f, 29.0f) && inRange(d, -100.0f, 100.0f);
}
}  // namespace serial_validation
