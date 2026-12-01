/* SPDX-License-Identifier: GPL-3.0-or-later */
/** @file Noise_functions.h
 * @brief Hardware-independent Gaussian current sampler.
 * @details Xorshift32 supplies two open-interval uniform variates to a
 *          Box-Muller transform for each nonzero-amplitude sample. The caller
 *          selects the standard deviation in legacy model current units.
 *          No model or wall-clock timing is inferred inside this module.
 *          The noise stream is independent of the two release RNG streams.
 *          This is a discrete teaching-model noise source, not a measured
 *          current-noise spectrum or a diffusion model scaled by sqrt(dt).
 */
#pragma once

#include <cmath>
#include <cstdint>

namespace spikeling_noise {

// Portable Gaussian current sampler. Owns a PRNG stream independent of pharmacology.
class GaussianSampler {
 public:
  /** @brief Restart this sampler's pseudorandom sequence.
   * @param value Seed word; zero selects a fixed nonzero fallback.
   * @note Normal firmware startup seeds from the ESP32 hardware RNG.
   *       Identical nonzero seeds and draw sequences reproduce this stream
   *       on the same numerical implementation, not necessarily across libm.
   */
  void seed(uint32_t value) {
    state_ = value ? value : default_seed;
  }

  // Map the top 23 bits to exactly representable midpoints in (0, 1).
  // Neither zero nor one can reach the logarithm, even after float rounding.
  static float uniformOpen(uint32_t word) {
    return (static_cast<float>(word >> 9) + 0.5f) * (1.0f / 8388608.0f);
  }

  /** @brief Generate one Gaussian current sample using two PRNG words.
   * @param sigma Positive standard deviation (not variance), model current units.
   * @param mean Distribution centre in the same units; normally zero.
   * @return mean + sigma*z, or zero for invalid inputs or nonfinite output.
   * @note Nonpositive sigma or nonfinite arguments return zero without drawing,
   *       even if mean is nonzero. The sine partner is not cached. A finite
   *       positive sigma consumes two words regardless of output validity.
   */
  float sample(float sigma, float mean = 0.0f) {
    if (!std::isfinite(sigma) || sigma <= 0.0f || !std::isfinite(mean)) return 0.0f;
    const float u1 = uniformOpen(nextWord());
    const float u2 = uniformOpen(nextWord());
    constexpr float two_pi = 6.2831853071795864769f;
    const float z = std::sqrt(-2.0f * std::log(u1)) * std::cos(two_pi * u2);
    const float current = mean + sigma * z;
    return std::isfinite(current) ? current : 0.0f;
  }

 private:
  static constexpr uint32_t default_seed = 0xA341316Cu;
  uint32_t state_ = default_seed;

  // Xorshift32: nonzero state is maintained across draws.
  uint32_t nextWord() {
    uint32_t x = state_;
    x ^= x << 13;
    x ^= x >> 17;
    x ^= x << 5;
    state_ = x;
    return x;
  }
};

} // namespace spikeling_noise
