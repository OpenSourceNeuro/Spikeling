/* SPDX-License-Identifier: GPL-3.0-or-later */
/* ========================================================================================================

  Spikeling V3.0 – Potentiometer functions
  ---------------------------------------------------------------------------------------------------------

    Project      : Spikeling
    Repository   : https://github.com/OpenSourceNeuro/Spikeling
    Website      : https://www.opensourceneuro.com/index.php/education/spikeling/
    File         : Potentiometer_functions.h
    Board        : ESP32-S3-WROOM-1
    License      : GPL-3.0-or-later

  Description  :
    Defines the filtering algorithm and ADC sampling helper for the physical
    potentiometers. Each knob has independent filter state, combining median-of-three filtering,
    first-order IIR low-pass smoothing and an output deadband to reduce fluctuations in ADC readings.
    The resulting stable ADC count is converted into a physical control value by the calling module.

  Note         :
    Filter initialisation is performed in Hardware_functions.h. A filter reset seeds its history from
    the present ADC reading; it does not redefine the electrical midpoint or calibrate a zero offset.
    The physical mapping dead zone (pot_config::deadzone_counts) is separate from the filter deadband and is applied by the
    calling modules. Ownership lives in the runtime structures, not this
    module. GUI overrides stop physical sampling and invalidate the affected
    filter. The next physical update seeds it from a fresh median of three.

  ---------------------------------------------------------------------------------------------------------
  Existing implementation and contributor attribution retained from the source firmware.
  This is free software; you can redistribute it and/or modify it under the terms of the GNU General Public
  License as published by the Free Software Foundation;
  ====================================================================================================== */

#pragma once                                                                          // Include this header only once per compilation unit.



// // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // //
/*                                   Libraries and firmware modules                                   */

#include <cstdint>                                                                    // Provides fixed-width integer types for ADC samples and signed differences.
#include <math.h>                                                                     // Provides lroundf() for rounding the floating-point filter output.
#include "Hardware_settings.h"                                                        // Provides the ADC code range and hardware definitions.
#include "Model_settings.h"
#include "Timing_functions.h"



// // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // //
/*                                        Potentiometer filter                                        */

// Each instance processes a new raw ADC sample through three successive stages:
//   1. Median of the current sample and the two previous samples: suppress isolated outliers.
//   2. First-order IIR low-pass: smooth rapid fluctuations while following knob movement.
//   3. Output deadband: retain the last accepted value until the change reaches the threshold.
// All sample values and deadband thresholds are expressed in ADC counts (nominally 0 to 4095).

/** @brief Independent median, IIR and stable-output state for one knob.
 * @details All values are raw ADC counts, not currents, voltages or percent.
 *          The reference alpha applies at a nominal 2 ms wall-clock interval.
 *          Only the IIR coefficient is cadence compensated; median history
 *          and the output deadband remain sample-based. Actual scheduler
 *          jitter, skipped steps and catch-up are not measured by this filter.
 */
struct PotFilter {                                                                    // Independent filter configuration and state for one physical potentiometer.
  float    alpha        = 0.20f;                                                        // IIR smoothing coefficient (0 to 1); larger values follow changes more rapidly.
  uint16_t deadband     = 6;                                                            // Minimum change in ADC counts required to update the stable output.
  bool     initialized  = false;                                                        // Indicates whether the filter history has been seeded with a real sample.
  uint16_t raw_1        = 0;                                                            // Most recent previous raw ADC sample (n - 1).
  uint16_t raw_2        = 0;                                                            // Second most recent previous raw ADC sample (n - 2).
  float    filt_f       = 0.0f;                                                         // Floating-point IIR accumulator; retains fractional ADC counts between updates.
  uint16_t filt_u       = 0;                                                            // IIR output rounded to the nearest integer ADC count.
  uint16_t stable_u     = 0;                                                            // Last accepted output after applying the deadband (ADC counts).
  spikeling_timing::StepAlpha wall_alpha;  // Cached nominal wall-clock coefficient.

  // --- Median-of-three filter ---
  // Sort three local sample values using three pairwise comparisons. The middle value is
  // insensitive to one isolated extreme reading when the other two samples are consistent.
  static inline uint16_t median3(uint16_t a, uint16_t b, uint16_t c) {                  // Return the middle value of the three supplied samples.
    if (a > b) { uint16_t t = a; a = b; b = t; }                                        // Swap the first two samples if needed, so a <= b.
    if (b > c) { uint16_t t = b; b = c; c = t; }                                        // Swap the last two samples if needed, so b <= c.
    if (a > b) { uint16_t t = a; a = b; b = t; }                                        // Restore a <= b after the previous swap; a <= b <= c now holds.
    return b;                                                                           // Return the median, without modifying the original sample history.
  }

  // --- Filter reset ---
  // Initialise all stages to the same measured value to avoid an artificial startup ramp.
  // The raw reading is preserved; no electrical zero or midpoint is established here.
  inline void reset(uint16_t raw) {                                                     // Seed the filter using a measured raw ADC count.
    initialized = true;                                                                 // Mark the filter history as valid.
    raw_1       = raw;                                                                  // Seed the most recent previous raw sample.
    raw_2       = raw;                                                                  // Seed the second most recent previous raw sample.
    filt_f      = (float)raw;                                                           // Set the floating-point IIR accumulator to the measured value.
    filt_u      = raw;                                                                  // Set the rounded IIR output to the same measured value.
    stable_u    = raw;                                                                  // Set the initial stable output without waiting for a deadband crossing.
  }

  /** @brief Mark history stale when physical sampling is suspended.
   * @note Does not alter the stored output, ownership or applied host value;
   *       samplePhysicalPot() replaces all stages on the next physical read.
   */
  inline void invalidate() { initialized = false; }

  // --- Filter update ---
  /** @brief Update the three filter stages with one ADC observation.
   * @param raw New raw ADC code (0..4095 for the external ADCs).
   * @param step_us Nominal wall-clock scheduling period in microseconds.
   * @return Stable output code, held if the rounded change is too small.
   * @details alpha_eff = 1 - (1 - alpha)^(step_us / 2000).
   *          This preserves the nominal IIR time constant, not the delay
   *          of the complete nonlinear median/deadband cascade.
   * @note Direct uninitialised use seeds from raw; use samplePhysicalPot()
   *       for the median-of-three ownership handover policy.
   */
  inline uint16_t update(uint16_t raw, uint32_t step_us = spikeling_timing::reference_wall_step_us) {                                                // Process one new ADC sample and return the stable filtered count.
    if (!initialized) {                                                                   // Handle the first sample if the filter has not already been seeded.
      reset(raw);                                                                           // Initialise all filter stages to the measured value.
      return stable_u;                                                                      // Return the initial value immediately, without applying the normal update.
    }

    // Stage 1: reject isolated ADC outliers and advance the raw sample history.
    const uint16_t m = median3(raw, raw_1, raw_2);                                        // Select the median of the current and two preceding raw samples.

    raw_2 = raw_1;                                                                        // Move the previous sample into the older history slot (n - 2 on the next update).
    raw_1 = raw;                                                                          // Store the current raw sample for the next update.

    // Stage 2: smooth the median using a first-order IIR low-pass filter.
    // y[n] = y[n-1] + alpha * (m[n] - y[n-1]); alpha = 0.20 moves 20% towards the median per update.
    // The IIR coefficient is compensated using the nominal wall-clock step interval; the median and deadband remain sample-based.
    const float effective_alpha = wall_alpha.get(alpha, spikeling_timing::wallStepRatio(step_us));
    filt_f += effective_alpha * ((float)m - filt_f);
    filt_u  = (uint16_t)lroundf(filt_f);                                                  // Round to the nearest ADC count for the deadband comparison.

    // Stage 3: hold the previous accepted output until a sufficiently large change occurs.
    const int32_t d = (int32_t)filt_u - (int32_t)stable_u;                                // Compute a signed difference, avoiding unsigned wraparound for decreasing values.

    if (d >= (int32_t)deadband || d <= -(int32_t)deadband) {                              // Accept changes at or beyond the threshold in either direction.
      stable_u = filt_u;                                                                    // Replace the accepted output with the current rounded IIR value.
    }

    return stable_u;                                                                      // Return the accepted count; below-threshold changes retain the previous value.
  }
};

/** @brief Sample an active physical knob and refresh stale filter history.
 * @tparam ADC Converter type exposing read(channel).
 * @param adc Initialised external ADC on the shared SPI bus.
 * @param channel External ADC channel index (not an ESP32 GPIO number).
 * @param filter Independent state belonging to this control.
 * @param step_us Nominal wall-clock model scheduling period, in microseconds.
 * @return Stable raw ADC count for conversion by the caller.
 * @details Ordinary updates read once. An invalidated filter reads three
 *          times in succession and seeds every stage from their median,
 *          bypassing the normal smoothing and deadband for that update.
 *          These are not three separate model ticks. No sampling occurs here
 *          unless the caller invokes the helper; ownership is checked outside.
 */
template <typename ADC>
inline uint16_t samplePhysicalPot(ADC& adc, int channel, PotFilter& filter, uint32_t step_us) {
  const uint16_t raw = adc.read(channel);
  if (!filter.initialized) {
    const uint16_t second = adc.read(channel);
    const uint16_t third = adc.read(channel);
    filter.reset(PotFilter::median3(raw, second, third));
    return filter.stable_u;
  }
  return filter.update(raw, step_us);
}




// // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // //
/*                        Shared potentiometer settings and control selection                         */

// The mapping dead zone and midpoint are distinct from the per-knob temporal filtering above.
// Bipolar controls subtract the midpoint before applying the central dead zone. Noise uses a
// unipolar mapping with a dead zone at the bottom of the range. Current-In has its own independent dead-zone threshold.
// Neither threshold is a measured startup zero correction.

// Physical control ownership is stored in each functional module.
