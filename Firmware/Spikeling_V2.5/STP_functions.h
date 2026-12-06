/** @file STP_functions.h
 * @brief Event-driven, normalised short-term plasticity for two independent inputs.
 * @details Simplified Tsodyks-Markram-inspired utilisation/resource dynamics.
 *          Recovery is evaluated lazily at each incoming event in receiver
 *          model time. Multiple captured edges in one tick have zero elapsed
 *          model time between them. The multiplier acts on signed event gain,
 *          not on the current tail retention or stochastic release probability.
 */
#pragma once

// // // // // // // // // // // // // // // // // // // // // // // //
/*                 Short-term synaptic plasticity                 */

// Event-driven, simplified Tsodyks-Markram model for classroom use.
// The baseline synaptic gain and exponential current decay are unchanged.
// Mode 0: Off; 1: Facilitation; 2: Depression; 3: Combined STP.
// The first spike after a mode reset has multiplier 1.0 in every mode.

#include <stdint.h>
#include <math.h>

struct STPPreset {
  float U;                                                // Resting utilisation (dimensionless)
  float tauFac_ms;                                        // Facilitation recovery time constant, 0 disables facilitation
  float tauRec_ms;                                        // Resource recovery time constant, 0 disables depletion
};

struct STPState {
  uint8_t  mode = 0;                                      // Plasticity mode; zero keeps the original static synapse
  STPPreset parameters = {1.0f, 0.0f, 0.0f};              // Active parameters for this synapse, initially Off
  float    u = 0.0f;                                      // Transient synaptic utilisation at the most recent event
  float    x = 1.0f;                                      // Fraction of synaptic resources available at the most recent event
  uint32_t lastEventStep = 0;                             // Simulated integration-step index of the previous presynaptic event
  bool     hasEvent = false;                              // Distinguishes the first event from subsequent events
};

inline STPPreset STP_preset(uint8_t mode) {
  if (mode == 1) return {0.15f, 500.0f, 0.0f};           // Facilitation: increasing utilisation, no resource depletion
  if (mode == 2) return {0.40f, 0.0f, 800.0f};           // Depression: resource depletion, fixed utilisation
  if (mode == 3) return {0.25f, 500.0f, 600.0f};         // Combined: facilitation and depression compete
  return {1.0f, 0.0f, 0.0f};                             // Off: original gain, no additional plasticity
}

/** @brief Validate a complete mode configuration before resetting STP state.
 * @param state Target synapse's independent state.
 * @param mode 0 off, 1 facilitation, 2 depression, 3 combined.
 * @param parameters Utilisation U in [0.001,1]; active time constants 1..60000
 *                   model ms; inactive processes must use zero.
 * @note Invalid configurations leave state unchanged. Valid calls, including
 *       reapplying the same mode, restore full resources and baseline utilisation.
 *       Does not clear the synaptic current tail or the release RNG.
 */
inline void STP_setMode(STPState &state, uint8_t mode, const STPPreset &parameters) {
  if (mode > 3) return;                                   // Reject undefined modes
  const STPPreset defaults = STP_preset(mode);            // The mode determines which processes are active
  if (!(parameters.U >= 0.001f && parameters.U <= 1.0f)) return; // Keep utilisation positive for normalisation
  if (defaults.tauFac_ms == 0.0f ? parameters.tauFac_ms != 0.0f
      : !(parameters.tauFac_ms >= 1.0f && parameters.tauFac_ms <= 60000.0f)) return;
  if (defaults.tauRec_ms == 0.0f ? parameters.tauRec_ms != 0.0f
      : !(parameters.tauRec_ms >= 1.0f && parameters.tauRec_ms <= 60000.0f)) return;
  state.mode          = mode;                             // Store the selected mode
  state.parameters    = parameters;                       // Keep the configuration local to this synapse
  state.u             = parameters.U;                     // Restore resting utilisation
  state.x             = 1.0f;                             // Replenish synaptic resources
  state.lastEventStep = 0;                                // Clear the previous event's time
  state.hasEvent      = false;                            // The next spike is the baseline response
}

// Select a mode with its factory parameters.
inline void STP_setMode(STPState &state, uint8_t mode) {
  STP_setMode(state, mode, STP_preset(mode));                // Keep the original mode-only interface
}

/** @brief Advance STP for exactly one presynaptic event and return its gain scale.
 * @param state Mutable configuration and post-event utilisation/resources.
 * @param step Receiver's unsigned model-step index; subtraction handles one wrap.
 * @param dt_ms Fixed integration interval in model milliseconds.
 * @return (u/U)*x after recovery and before this event's depletion/facilitation;
 *         unity for the first event following reset or when disabled.
 * @details Recover u toward U and x toward one using exponential relaxation.
 *          Evaluate the response, then deplete x by u and increase u by
 *          U*(1-u) if the corresponding processes are enabled. These changes
 *          occur for every captured event, even if stochastic release fails.
 *          Off mode bypasses state advancement. Timing is ambiguous if more
 *          than a full uint32 step-counter cycle passes between events.
 */
inline float STP_spikeMultiplier(STPState &state, uint32_t step, float dt_ms) {
  if (state.mode == 0) return 1.0f;                       // Disabled mode is exactly equivalent to the original firmware

  const STPPreset &preset = state.parameters;              // Use this synapse's current configuration
  if (state.hasEvent) {                                   // Evaluate recovery since previous event (zero elapsed time within a batch).
    const uint32_t elapsedSteps = step - state.lastEventStep; // Unsigned subtraction also handles counter rollover
    const float elapsed_ms = (float)elapsedSteps * dt_ms;  // Use simulated model time, not the adjustable real-time loop delay
    if (preset.tauFac_ms > 0.0f) {                         // When facilitation is enabled:
      state.u = preset.U + (state.u - preset.U) * expf(-elapsed_ms / preset.tauFac_ms); // Utilisation relaxes to its resting level
    } else {
      state.u = preset.U;                                  // Without facilitation, the release fraction stays at baseline
    }
    if (preset.tauRec_ms > 0.0f) {                         // When resource depletion is enabled:
      state.x = 1.0f - (1.0f - state.x) * expf(-elapsed_ms / preset.tauRec_ms); // Available resources recover towards one
    } else {
      state.x = 1.0f;                                     // Without depression, available resources remain full
    }
  }

  const float multiplier = (state.u / preset.U) * state.x; // Normalise so the fully recovered first response equals the original gain
  if (preset.tauRec_ms > 0.0f) {                           // After this spike, release consumes a fraction of the resources
    state.x *= (1.0f - state.u);                          // The next spike has fewer resources unless enough time elapses
  }
  if (preset.tauFac_ms > 0.0f) {                           // After this spike, facilitation increases subsequent utilisation
    state.u += preset.U * (1.0f - state.u);               // Utilisation remains bounded by one
  }

  state.lastEventStep = step;                              // Remember when the event occurred in simulated time
  state.hasEvent      = true;                              // Later events will first recover the transient state
  return multiplier;                                       // This scales the next synaptic-current increment, not its decay
}

inline uint32_t stpStepCount = 0;                          // Shared integration-step clock for both independent synapses
