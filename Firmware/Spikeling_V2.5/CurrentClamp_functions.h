/* SPDX-License-Identifier: GPL-3.0-or-later */
#pragma once

#include "Izhikevich_parameters.h"

namespace current_clamp {
/** @brief Advance the conventional Izhikevich CC model by one fixed model tick.
 * @param v Internal membrane voltage (mV), updated in place.
 * @param u Recovery state (legacy model units), updated in place.
 * @param a Recovery rate coefficient per model ms.
 * @param b Voltage-to-recovery coupling coefficient.
 * @param c Post-spike voltage reset (mV).
 * @param d Post-spike recovery increment (model units).
 * @param current Summed injected current (legacy model units, inward positive).
 * @param dt_ms Numerical interval (ms), not the wall-clock board interval.
 * @param v_min Lower voltage bound (mV), applied after any reset.
 * @param v_peak Numerical reset criterion (mV), normally +30 mV.
 * @param model_id Stable built-in ID, or -1 for the conventional custom model.
 * @param numerical_fault Optional fault latch set on rejection of a special preset step.
 * @return True if the integrated voltage reached the reset criterion this tick.
 * @pre Caller supplies finite, validated model parameters and inputs.
 * @details Sequential Euler update: recovery uses the newly integrated voltage,
 *          before any reset. Preserve arithmetic order for trajectory parity.
 *          The returned event is captured before replacing v with c. Rendering,
 *          TTL, indicators, pharmacology and telemetry are handled by the caller.
 *          This helper has no upper state clamp beyond its spike-reset rule and
 *          rejects runaway state for the five corrected built-in presets.
 */
inline bool stepIzhikevich(float& v, float& u, float a, float b, float c, float d,
                           float current, float dt_ms, float v_min, float v_peak,
                           int16_t model_id = -1, bool* numerical_fault = nullptr) {
  if (usesClass1Voltage(model_id)) {
    v = v + dt_ms * (0.04 * v * v + 4.1*v + 108 - u + current);
  } else {
    v = v + dt_ms * (0.04 * v * v + 5*v + 140 - u + current);
  }
  if (usesAccommodationRecovery(model_id)) {
    u = u + dt_ms * (a * (b * (v + 65.0f)));
  } else {
    u = u + dt_ms * (a * (b*v - u));
  }
  if (!specialPresetStateValid(model_id, v, u)) {
    if (numerical_fault) *numerical_fault = true;
    return false;
  }
  const bool event = v >= v_peak;
  if (event) {
    v = c;
    u = u + d;
  }
  if (v <= v_min) v = v_min;
  return event;
}
} // namespace current_clamp
