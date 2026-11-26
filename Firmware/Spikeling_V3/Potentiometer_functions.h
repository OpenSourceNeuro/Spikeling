/* SPDX-License-Identifier: GPL-3.0-or-later */
/* ========================================================================================================

  Spikeling V3.0 – Potentiometer_functions.h
  ---------------------------------------------------------------------------------------------------------
    Project      : Spikeling
    Repository   : https://github.com/OpenSourceNeuro/Spikeling
    File         : Potentiometer_functions.h
    Board        : ESP32-S3-WROOM-1
    License      : GPL-3.0-or-later

  Description  :
    Physical knob state and median, low-pass and deadband filtering.
  ---------------------------------------------------------------------------------------------------------
  Existing implementation and contributor attribution retained from the source firmware.
  ====================================================================================================== */

#pragma once

// // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // //
/*                                   Libraries and firmware modules                                   */

#include <cstdint>
#include <math.h>
#include "Hardware_settings.h"                             // ADC range and Arduino definitions.

// // // // // // // // // // // // // // // // // // // // // // // //
/*                           Potentiometer                           */

struct PotFilter {                                        // This struct filters raw ADC readings from potentiometers to reduce:- random ADC spikes / EMI (median-of-3) - mechanical jitter / detent bounce (IIR smoothing) - +/-1 LSB chatter when the knob is not moving (deadband)
  float    alpha        = 0.20f;                            // IIR coefficient (0..1): higher = faster response, lower = smoother
  uint16_t deadband     = 6;                                // Output deadband (ADC counts): ignores tiny changes around the stable value
  bool     initialized  = false;                            // One-time init flag (seeds the filter state on first use)
  uint16_t raw_1        = 0;                                // Previous raw ADC sample (t-1)
  uint16_t raw_2        = 0;                                // Previous raw ADC sample (t-2)
  float    filt_f       = 0.0f;                             // Filter accumulator (float) for IIR
  uint16_t filt_u       = 0;                                // Rounded filtered value (ADC counts)
  uint16_t stable_u     = 0;                                // Deadbanded/stable output (ADC counts)

  static inline uint16_t median3(uint16_t a, uint16_t b, uint16_t c) { // Returns the median of 3 values (robust spike rejection)
    if (a > b) { uint16_t t = a; a = b; b = t; }            // Sort a/b
    if (b > c) { uint16_t t = b; b = c; c = t; }            // Sort b/c
    if (a > b) { uint16_t t = a; a = b; b = t; }            // Sort a/b again (now b is the median)
    return b;                                               // Return the median value
  }

  inline void reset(uint16_t raw) {                       // Resets internal state to a known value (use at boot / mode changes)
    initialized = true;                                     // Mark the filter as initialized
    raw_1       = raw;                                      // Seed previous raw samples
    raw_2       = raw;                                      // Seed previous raw samples
    filt_f      = (float)raw;                               // Seed IIR accumulator
    filt_u      = raw;                                      // Seed rounded output
    stable_u    = raw;                                      // Seed stable (deadbanded) output
  }

  inline uint16_t update(uint16_t raw) {                  // Push a new raw ADC sample; returns the filtered stable value (0..4095)
    if (!initialized) {                                     // If this is the first ever sample:
      reset(raw);                                           // Seed the filter state from the first sample
      return stable_u;                                      // Return a stable value immediately
    }

    const uint16_t m = median3(raw, raw_1, raw_2);          // Median-of-3: rejects single-sample spikes

    raw_2 = raw_1;                                          // Shift history (t-2 <- t-1)
    raw_1 = raw;                                            // Shift history (t-1 <- t)

    filt_f += alpha * ((float)m - filt_f);                  // IIR low-pass: moves accumulator toward the median sample
    filt_u  = (uint16_t)lroundf(filt_f);                    // Round float accumulator back to integer ADC counts

    const int32_t d = (int32_t)filt_u - (int32_t)stable_u;  // Compute delta vs current stable output

    if (d >= (int32_t)deadband || d <= -(int32_t)deadband) {// If change exceeds deadband threshold:
      stable_u = filt_u;                                    // Accept the new value as the stable output
    }

    return stable_u;                                        // Return stable output (what you should use for mapping)
  }
};


struct Potentiometer {
  int      offset;                                          // Potentiometer zero offset to controle misreading
  int      half_range;                                      // Potentiometer 12bits half-range :2047
  float    alpha_pot;                                       // Default IIR alpha for all pot filters (0..1)
  uint16_t deadband_detent;                                 // Deadband (counts) for detent pots (patch, stim, syn, PD): kills +/-1 LSB chatter
  uint16_t deadband_smooth;                                 // Deadband (counts) for smooth pots (noise): keeps it responsive
  bool     use_patch_pot;                                   // Boolean used for enabling Patch potentiometer
  bool     use_noise_pot;                                   // Boolean used for enabling Noise potentiometer
  bool     use_photodiode_pot;                              // Boolean used for enabling Photodiode potentiometer
  bool     use_stimfrequency_pot;                           // Boolean used for enabling Stimulus Frequency potentiometer
  bool     use_stimstrength_pot;                            // Boolean used for enabling Stimulus Strength potentiometer
};
inline Potentiometer pot = {
  .offset                = bits12/15,
  .half_range            = (bits12 + 1) / 2,
  .alpha_pot             = 0.20f,
  .deadband_detent       = 6,                               // Detent pots: stable at each click
  .deadband_smooth       = 2,                               // Smooth pot (noise): more responsive
  .use_patch_pot         = true,
  .use_noise_pot         = true,
  .use_photodiode_pot    = true,
  .use_stimfrequency_pot = true,
  .use_stimstrength_pot  = true
};
