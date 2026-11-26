/* SPDX-License-Identifier: GPL-3.0-or-later */
/* Spikeling V3.0 - Timing_functions.h
   Reference-cadence coefficients for physical controls and model-time filters. */
#pragma once
#include <math.h>
#include <stdint.h>

namespace spikeling_timing {
constexpr uint32_t reference_wall_step_us = 2000;
constexpr float reference_model_step_ms = 0.1f;

inline float wallStepRatio(uint32_t step_us) {
  return step_us ? float(step_us) / float(reference_wall_step_us) : 1.0f;
}

inline float modelStepRatio(float dt_ms) {
  return (isfinite(dt_ms) && dt_ms > 0.0f) ? dt_ms / reference_model_step_ms : 1.0f;
}

// y[n] += alpha * (x[n] - y[n]). Preserve the same nominal time constant
// when the interval changes: alpha' = 1 - (1-alpha)^ratio.
// Cache both inputs: expensive logarithm/exponential work happens only when
// a coefficient or cadence changes. The original value is exact at ratio=1.
struct StepAlpha {
  float last_alpha = -1.0f;
  float last_ratio = -1.0f;
  float value = 0.0f;

  inline float get(float alpha, float ratio) {
    if (alpha == last_alpha && ratio == last_ratio) return value;
    last_alpha = alpha;
    last_ratio = ratio;
    if (!isfinite(alpha) || alpha <= 0.0f) value = 0.0f;
    else if (alpha >= 1.0f) value = 1.0f;
    else if (!isfinite(ratio) || ratio <= 0.0f || ratio == 1.0f) value = alpha;
    else value = -expm1f(ratio * log1pf(-alpha));
    return value;
  }
};
} // namespace spikeling_timing
