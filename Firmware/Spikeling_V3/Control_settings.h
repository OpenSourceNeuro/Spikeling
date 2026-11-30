// SPDX-License-Identifier: GPL-3.0-or-later
#pragma once
#include <cstdint>

/**
 * @file Control_settings.h
 * @brief Explicit parameter ownership and stimulus-mode types.
 *
 * Ownership is independent of numerical value: a host command of zero still
 * belongs to the host. Runtime values and default ownership are initialised in
 * General_settings.h; command handlers change ownership, and update functions
 * respect it. The status protocol in Serial_functions.h encodes these states
 * into explicit flags, not by copying the enum objects into a frame.
 */

/// Ownership for parameters with a physical potentiometer.
enum class ControlSource : uint8_t {
  Physical = 0,  ///< Use the corresponding physical input; refresh stale filter history on handover.
  Host = 1       ///< Use the host-supplied setting; physical movement does not override it.
};

/// Ownership for parameters without a corresponding physical knob.
// Default selects the configured firmware value; Host selects an explicit override.
enum class ParameterSource : uint8_t { Default = 0, Host = 1 };

/// Waveform selection is independent of the built-in strength/frequency owners.
// BuiltIn runs the onboard square wave; Custom uses the conditioned host waveform.
// Actual transitions reset waveform history via setStimulusMode(), not this enum.
enum class StimulusMode : uint8_t { BuiltIn = 0, Custom = 1 };
