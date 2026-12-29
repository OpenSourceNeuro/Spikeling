/* SPDX-License-Identifier: GPL-3.0-or-later */
/* ========================================================================================================

  Spikeling V3.0 – General_settings.h
  ---------------------------------------------------------------------------------------------------------
    Project      : Spikeling
    Repository   : https://github.com/OpenSourceNeuro/Spikeling
    Website      : https://www.opensourceneuro.com/index.php/education/spikeling/
    File         : General_settings.h
    Board        : ESP32-S3-WROOM-1
    License      : GPL-3.0-or-later

  Description  :
    Shared neuronal model, wall-clock scheduling, serial startup configuration and runtime state for the
    clamp, noise, photodiode, synaptic, stimulus and axonal modules.

    These structures contain both configuration and mutable state. Their initialisers specify startup
    defaults; the relevant firmware functions and serial commands update them during operation.
    Hardware pin assignments and potentiometer filtering are defined in their dedicated headers.
  ---------------------------------------------------------------------------------------------------------
  Existing implementation and contributor attribution retained from the source firmware.
  ====================================================================================================== */

#pragma once



// // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // //
/*                                    Libraries and firmware modules                                    */

#include <cstdint>                                                                  // Fixed-width integer types for timing, hardware state and binary packets.
#include <Arduino.h>                                                                // Arduino clock, hardware API and constants.
#include <cmath>                                                                    // Standard mathematical functions.
#include "VoltageClamp_functions.h"                                                 // Passive and active voltage-clamp solvers, runtime state and diagnostic transport.
#include "Pharmacology_functions.h"                                                 // Intrinsic and synaptic pharmacology, including probabilistic release.
#include "STP_functions.h"                                                          // Independent event-driven short-term plasticity state and functions.
#include "Izhikevich_parameters.h"                                                  // Built-in neuronal presets and their model parameters.
#include "Noise_functions.h"                                                        // Self-contained Gaussian noise sampler.
#include "Transport_functions.h" // UART and scheduling bounds.
#include "Hardware_settings.h"                                                      // ADC/DAC configuration and physical pin/channel assignments.
#include "Potentiometer_functions.h"                                                // Physical knob filters and shared control-selection settings.
#include "Control_settings.h"                                                      // Explicit control ownership types.



// // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // //
/*                                             Model timing                                             */

// Wall-clock scheduling uses microseconds; integration uses neuron_config::dt_ms in milliseconds.
// The default 2,000 us wall-clock period targets 500 updates/s, while each update advances model time by 0.1 ms.

/** @brief Main-loop scheduling state, separate from model and protocol time.
 * @note The requested wall interval controls simulation speed, not the numerical
 *       integration interval. Actual execution can be slower under load.
 */
struct Timing {
  uint32_t    lastStep_us;                                                          // Wall-clock scheduling anchor for the model loop (us).
  uint32_t    step_us;                                                              // Requested wall-clock interval between model steps (us).
};

inline Timing timing{
  .lastStep_us                 = 0,                                                 // Initial scheduling anchor; synchronised before the main loop.
  .step_us                     = board_transport::default_step_us                                               // Default wall-clock period: 2 ms (target 500 model steps/s).
};

inline void synchroniseModelClock() {                                               // Re-anchor scheduling to the present wall-clock time.
  timing.lastStep_us = micros();                                           // Discard any elapsed startup or mode-transition time from the scheduling backlog.
}



// // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // //
/*                                          Serial startup configuration                                */

constexpr unsigned long BaudRate = board_transport::baud; // Physical UART bit rate (8N1).



// // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // //
/*                                          Neuron parameters                                           */

// The Izhikevich state and parameters are shared by the main model loop and the control handlers.
// The internal state v and rendered v_out are distinct. A mathematical CC reset
// or verified pharmacological event renders Vm_peak for one model step; Vm_spike
// is only a brightness-mapping endpoint. VC publishes its solved membrane state.

// Stable model identity: built-in firmware IDs or a single custom sentinel.
inline constexpr int16_t custom_model_id = -1;
static_assert(IzhikevichModelCount <= 32768u, "Preset IDs must fit int16_t");

/** @brief Live Izhikevich parameters, membrane/recovery state and output state.
 * @details Startup and preset application initialise v = v_rest, u = b*v and
 *          v_out = v. This makes the initial recovery derivative zero; it does
 *          not guarantee a stationary voltage for every preset or input.
 *          Current in this structure is expressed in legacy model units.
 */
struct NeuronModel {

  // --- Dynamical state ---
  float       v;                                                                    // Simulated membrane potential (mV).
  float       u;                                                                    // Izhikevich recovery variable, in model units; feeds back into the voltage equation.

  // --- Izhikevich model parameters ---
  float       a;                                                                    // Recovery-variable rate coefficient; smaller values give slower recovery.
  float       b;                                                                    // Sensitivity of the recovery variable to membrane voltage.
  float       c;                                                                    // Membrane potential after an Izhikevich spike reset (mV).
  float       d;                                                                    // Increment applied to the recovery variable after a spike (model units).
  float       v_rest;                                                               // Preset initial/reference voltage (mV); also used as the physical VC knob reference.

  // --- Output state ---
  float       v_out;                                                                // Output/display voltage (mV); may differ from v during spike indication.

  // --- Accumulated input (event flag is local to the main loop) ---
  float       total_current;                                                        // Sum of selected current inputs in legacy model units; VC solves its clamp current separately.

  // --- Selected neuronal preset ---
  int16_t selected_model;  // Built-in firmware ID, or custom_model_id.
  bool cc_numerical_fault;  // Latched special-preset solver fault; cleared by model selection.
  PresetCadence cc_cadence;  // Inhibition-induced reference-step accumulator.
  bool isCustomModel() const { return selected_model == custom_model_id; }
};

constexpr IzhikevichModel  defaultModel  = IzhikevichModel::TonicSpiking;           // Select the built-in tonic-spiking preset at startup.
constexpr IzhikevichParams defaultParams = getIzhikevichParams(defaultModel);       // Resolve the selected preset parameters at compile time.

inline NeuronModel neuron = {
  .v                           = defaultParams.v_rest,                              // Initialise Vm at the selected preset reference voltage.
  .u                           = initialRecovery(static_cast<int16_t>(defaultModel), defaultParams.b, defaultParams.v_rest),
  .a                           = defaultParams.a,                                   // Recovery-variable rate coefficient; smaller values give slower recovery.
  .b                           = defaultParams.b,                                   // Sensitivity of the recovery variable to membrane voltage.
  .c                           = defaultParams.c,                                   // Membrane potential after an Izhikevich spike reset (mV).
  .d                           = defaultParams.d,                                   // Increment applied to the recovery variable after a spike (model units).
  .v_rest                      = defaultParams.v_rest,                              // Preset initial/reference voltage (mV); also used as the physical VC knob reference.
  .v_out                       = defaultParams.v_rest,                              // Initialise rendered Vm to the same reference voltage.
  .total_current               = 0.0f,                                              // Sum of selected current inputs in legacy model units; VC solves its clamp current separately.
  .selected_model              = static_cast<int16_t>(defaultModel), // Startup built-in preset identity.
  .cc_numerical_fault          = false,
  .cc_cadence                  = {}
};



// // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // //
/*                                        Patch clamp parameters                                        */

// CC: command a current in legacy model units and observe Vm.
// VC: command a potential in mV; the passive or active equivalent-circuit backend reports clamp current in nA.
// The shared physical patch knob and external Current-In jack are interpreted according to clamp mode.

enum class ClampMode : uint8_t { CurrentClamp = 0, VoltageClamp = 1 };              // Protocol-compatible clamp-mode identifiers (VCM 0 / VCM 1).
inline ClampMode clampMode = ClampMode::CurrentClamp;                               // Start in current-clamp mode.

/** @brief Shared physical patch control, external input and clamp output state.
 * @details CC and VC retain separate commands and owners; entering VC explicitly
 *          copies CC ownership into the holding-potential owner. The external
 *          jack has one learned ADC zero, independent of the patch potentiometer.
 *          Its decoded signal is a CC current OR a VC voltage increment.
 *          I_clamp is the solver's interval-mean current in nA, not the legacy
 *          CC current command. Runtime solver and step-protocol state live in vc::Runtime.
 */
struct PatchClamp{
  ControlSource cc_source;       // Physical knob or host CC current command.
  ControlSource vc_hold_source;  // Physical knob or host VC holding voltage.

  // --- External Current-In jack acquisition ---
  uint16_t    input_value;                                                          // Rounded IIR-filtered Current-In ADC reading (counts).
  float       input_value_f;                                                        // Floating-point IIR accumulator for Current-In (counts).
  float       current_input;                                                        // External Current-In contribution in CC (model current units); zero in VC.

  // --- Physical patch potentiometer filter ---
  PotFilter   pot_filt;                                                             // Independent median/IIR/deadband filter for the physical patch knob.

  // --- Current clamp and Current-In zero acquisition ---
  float       current_clamp;                                                        // CC command current from the physical knob or host (legacy model units).
  float       current_in_zero;                                                      // Acquired Current-In zero (counts); held fixed once the input is armed.
  bool        current_in_ready;                                                     // True once a valid near-midscale Current-In zero has been acquired.
  uint16_t    current_in_stable_count;                                              // Number of consecutive qualifying samples during Current-In arming.
  uint16_t    current_in_prev_value;                                                // Previous rounded filtered Current-In sample (counts), used to detect stability.
  float       current_in_candidate_zero;                                            // Candidate Current-In baseline during zero acquisition (counts).

  // --- Voltage clamp command and current summation ---
  float       v_hold;                                                               // Baseline holding-potential command (mV).
  float       v_cmd;                                                                // Applied voltage command (mV), constrained to the VC range by the control/solver path.
  float       v_cmd_span;                                                           // Physical VC knob half-span around neuron.v_rest (mV).
  float       v_step;                                                               // Signed voltage increment derived from external Current-In (mV).

  // --- Recorded clamp current ---
  float       I_clamp;                                                              // Recorded clamp current (nA), supplied by the current VC backend.

};

inline PatchClamp patch{
  .cc_source = ControlSource::Physical,
  .vc_hold_source = ControlSource::Physical,
  .input_value                 = 0,                                                 // Rounded IIR-filtered Current-In ADC reading (counts).
  .input_value_f               = 0.0f,                                              // Floating-point IIR accumulator for Current-In (counts).
  .current_input               = 0.0f,                                              // External Current-In contribution in CC (model current units); zero in VC.
  .current_clamp               = 0.0f,                                              // CC command current from the physical knob or host (legacy model units).
  .current_in_zero             = 0.0f,                                              // Acquired Current-In zero (counts); held fixed once the input is armed.
  .current_in_ready            = false,                                             // Keep external Current-In neutral until valid zero acquisition.
  .current_in_stable_count     = 0,                                                 // Number of consecutive qualifying samples during Current-In arming.
  .current_in_prev_value       = 0,                                                 // Previous rounded filtered Current-In sample (counts), used to detect stability.
  .current_in_candidate_zero   = 0.0f,                                              // Candidate Current-In baseline during zero acquisition (counts).
  .v_hold                      = -70.0f,                                            // Initial holding voltage; VC entry reinitialises the command.
  .v_cmd                       = defaultParams.v_rest,                              // Initial command from the default neuronal preset.
  .v_cmd_span                  = 70.0f,                                             // Physical VC knob half-span around neuron.v_rest (mV).
  .v_step                      = 0.0f,                                              // Signed voltage increment derived from external Current-In (mV).
  .I_clamp                     = 0.0f,                                              // Recorded clamp current (nA), supplied by the current VC backend.
};



// Owns both VC backends, command-source selection and model-tick protocol time.
// A rejected solver update is counted but does not publish a new scientific sample.
inline vc::Runtime voltageClamp;                                                    // Runtime for passive/active VC, commands, solver samples, limits and diagnostics.



// // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // //
/*                                           Noise parameters                                           */

// The physical noise knob or GUI amplitude control sets the standard deviation of a Gaussian current source.

struct NoiseGenerator {
  PotFilter   pot_filt;                                                             // Independent median/IIR/deadband filter for the noise knob.
  ControlSource source;                                                            // Physical knob or host amplitude.
  float       gui_amp;                                                              // GUI amplitude as a percentage of the physical knob's maximum amplitude (0 to 100).
  float       current;                                                              // Generated Gaussian current sample (model units).
  float       sigma;                                                                // Accepted Gaussian standard deviation (model current units).
  spikeling_noise::GaussianSampler sampler;                                         // Independent pseudorandom stream for Gaussian current.
};

inline NoiseGenerator noise{
  .source                      = ControlSource::Physical,                            // Start in physical knob control.
  .gui_amp                     = 0.0f,                                              // GUI amplitude as a percentage of the physical knob's maximum amplitude (0 to 100).
  .current                     = 0.0f,                                              // Generated Gaussian current sample (model units).
  .sigma                       = 0.0f,                                              // Accepted Gaussian standard deviation (model current units).
  .sampler                     = {}                                                   // Seeded from the ESP32 hardware RNG during setup.
};

// Shared noise ownership transitions; validate before changing any state.
inline bool setNoiseHostAmplitude(float level) {
  if (!std::isfinite(level) || level < 0.0f || level > 100.0f) return false;
  noise.gui_amp = level;
  noise.source = ControlSource::Host;
  return true;
}

inline void selectPhysicalNoise() {
  noise.gui_amp = 0.0f;
  noise.source = ControlSource::Physical;
}



// // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // //
/*                                        Photodiode parameters                                         */

// The light-sensor signal is averaged, corrected for its measured baseline and normalised.
// Signed gain and a dynamic adaptation multiplier convert this signal to injected model current.
// The physical gain knob has its own filter, separate from the photodiode sensor moving average.

struct Photodiode {
  ControlSource gain_source;  // Physical gain knob or host override.

  // --- Hardware and gain control ---
  PotFilter   pot_filt;                                                             // Independent filter for the physical gain knob (not the light sensor).
  float       gain;                                                                 // Signed photodiode gain; positive/negative values produce opposite current polarities.
  float       amp;                                                                  // Dynamic dimensionless adaptation multiplier applied to light-driven current.

  // --- Sensor moving-average history and configuration ---
  int         values[photodiode_config::window_size] = {0};                                                     // Ring buffer sized by photodiode_config::window_size.
  uint8_t     counter;                                                              // Index of the next light-sensor ring-buffer entry to replace.
  int32_t     sum;                                                                  // Running sum of the light-sensor samples in the active window (counts).

  // --- Baseline, normalisation and current generation ---
  float       dark_counts;                                                          // Measured startup sensor baseline with stimulus outputs off (counts; ambient light may remain).
  float       current;                                                              // Photodiode-driven current (legacy model units), before any mode-specific conversion.

  // --- Adaptation dynamics and control selection ---
  float       decay;                                                                // Per-update coefficient for current-dependent reduction of the adaptation multiplier.
  float       recovery;                                                             // Per-update increment towards the reference adaptation multiplier of 1.
  ParameterSource decay_source;  // Firmware default or host decay override.
  ParameterSource recovery_source;  // Firmware default or host recovery override.
};

inline Photodiode PD = {
  .gain_source = ControlSource::Physical,
  .gain                        = 0.0f,                                              // Signed photodiode gain; positive/negative values produce opposite current polarities.
  .amp                         = 1.0f,                                              // Start with unadapted sensitivity (multiplier 1).
  .counter                     = 0,                                                 // Index of the next light-sensor ring-buffer entry to replace.
  .sum                         = 0,                                                 // Running sum of the light-sensor samples in the active window (counts).
  .dark_counts                 = 0.0f,                                              // Replaced by the startup baseline measurement.
  .current                     = 0.0f,                                              // Photodiode-driven current (legacy model units), before any mode-specific conversion.
  .decay                       = photodiode_config::default_decay,                                            // Per-update coefficient for current-dependent reduction of the adaptation multiplier.
  .recovery                    = photodiode_config::default_recovery,                                            // Per-update increment towards the reference adaptation multiplier of 1.
  .decay_source = ParameterSource::Default,  // Use configured default decay.
  .recovery_source = ParameterSource::Default  // Use configured default recovery.
};



// // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // //
/*                                          Synapse parameters                                          */

// Each synapse receives digital spike events and a separate analogue presynaptic Vm signal.
// The legacy current-based tail is incremented on rising edges after an STP update and decays every tick.
// Optional pharmacology uses the event and receptor state separately; analogue Vm is mapped for monitoring.

struct Synapse {

  // --- Physical gain knob filter ---
  PotFilter   pot_filt;                                                             // Independent median/IIR/deadband filter for this synapse's gain knob.

  // --- Synaptic weight and short-term plasticity ---
  float       gain;                                                                 // Signed baseline synaptic event increment (legacy model current units).
  STPState    stp;                                                                  // Independent short-term plasticity state retained across clamp modes.

  // --- Digital event detection and current tail ---
  float       current;                                                              // Legacy signed synaptic current tail (model units; not a calibrated uA measurement).
  float       decay;                                                                // Per-tick multiplicative tail decay factor; closer to 1 gives slower decay.
  float       Vm;                                                                   // Mapped presynaptic membrane potential for monitoring (mV).

  // --- Control selection ---
  ControlSource gain_source;  // Physical gain knob or host override.
  ParameterSource decay_source;  // Firmware default or host decay override.
};

inline Synapse syn1 = {
  .gain                        = 0,                                                 // Signed baseline synaptic event increment (legacy model current units).
  .current                     = 0.0f,                                              // Legacy signed synaptic current tail (model units; not a calibrated uA measurement).
  .decay                       = syn1_config.defaultdecay,                                            // Synapse 1 retains 99.5% of its current tail per tick by default.
  .Vm                          = 0.0f,                                              // Mapped presynaptic membrane potential for monitoring (mV).
  .gain_source = ControlSource::Physical,  // Physical gain knob at startup.
  .decay_source = ParameterSource::Default  // Use configured default decay.
};

inline Synapse syn2 = {
  .gain                        = 0,                                                 // Signed baseline synaptic event increment (legacy model current units).
  .current                     = 0.0f,                                              // Legacy signed synaptic current tail (model units; not a calibrated uA measurement).
  .decay                       = syn2_config.defaultdecay,                                            // Synapse 2 retains 99.0% of its current tail per tick by default.
  .Vm                          = 0.0f,                                              // Mapped presynaptic membrane potential for monitoring (mV).
  .gain_source = ControlSource::Physical,  // Physical gain knob at startup.
  .decay_source = ParameterSource::Default  // Use configured default decay.
};



// // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // //
/*                                         Stimulus parameters                                          */

// The built-in square-wave generator controls light PWM and the bipolar analogue stimulus output.
// Host custom stimuli bypass the built-in period generator but retain command conditioning and output mapping.
// The stimulus-status indicator uses the signed outgoing state, while the actual light PWM is unipolar.

struct Stimulus {
  ControlSource strength_source;  // Physical knob or host strength.
  ControlSource frequency_source; // Physical knob or host period modifier.

  // --- Hardware and independent physical knob filters ---
  PotFilter   strPot_filt;                                                          // Independent median/IIR/deadband filter for the strength knob.
  PotFilter   freqPot_filt;                                                         // Independent median/IIR/deadband filter for the frequency knob.

  // --- Retained strength commands ---
  int16_t     str_digital;                                                          // Signed light-strength command; only positive values produce light PWM.
  int16_t     str_analog;                                                           // Signed analogue stimulus strength (nominally -100 to +100 percent).

  // --- Retained period modifier ---
  int         freq;                                                                 // Signed period modifier (nominally -100 to +100 percent; not a frequency in Hz).

  // --- Host custom command conditioning ---
  int         cmd_hold;                                                             // Held custom command after applying the input deadband.
  float       cmd_f;                                                                // Floating-point IIR accumulator for custom commands.

  // --- Host stimulus command ---
  int         value_custom;                                                         // Host-provided signed custom stimulus command.

  // --- Square-wave timing and telemetry state ---
  int         counter;                                                              // Tick counter within the current built-in stimulus period.
  int         steps;                                                                // Full period in model updates; the active phase is counter < steps/2.
  float       state;                                                                // Signed outgoing stimulus state for telemetry and the RGB status indicator; zero when inactive.
  int         trigger;                                                              // Single-tick stimulus marker (0/1) for telemetry and recording.

  // --- Control and trigger flags ---
  StimulusMode mode;  // Built-in square wave or host-provided waveform.
  bool        serialTrigger_enable;                                                 // Pending host-requested trigger, consumed in custom mode.
};

inline Stimulus stim{
  .strength_source = ControlSource::Physical,
  .frequency_source = ControlSource::Physical,
  .str_digital                 = 0,                                                 // Signed light-strength command; only positive values produce light PWM.
  .str_analog                  = 0,                                                 // Signed analogue stimulus strength (nominally -100 to +100 percent).
  .freq                        = 0,                                                 // Signed period modifier (nominally -100 to +100 percent; not a frequency in Hz).
  .cmd_hold                    = 0,                                                 // Held custom command after applying the input deadband.
  .cmd_f                       = 0.0f,                                              // Floating-point IIR accumulator for custom commands.
  .value_custom                = 0,                                                 // Host-provided signed custom stimulus command.
  .counter                     = 0,                                                 // Tick counter within the current built-in stimulus period.
  .steps                       = 0,                                                 // Period is latched at the start of each built-in cycle.
  .state                       = 0.0f,                                              // Signed outgoing stimulus state for telemetry and the RGB status indicator; zero when inactive.
  .trigger                     = 0,                                                 // Single-tick stimulus marker (0/1) for telemetry and recording.
  .mode = StimulusMode::BuiltIn,  // Start with the built-in square wave.
  .serialTrigger_enable        = false,                                             // Pending host-requested trigger, consumed in custom mode.
};

// Reset waveform-local history only on an actual mode transition. Physical
// filters, strength/frequency commands and their ownership are retained.
inline void setStimulusMode(StimulusMode mode) {
  if (stim.mode == mode) return;
  stim.mode = mode;
  stim.counter = 0;
  stim.steps = 0;
  stim.cmd_hold = 0;
  stim.cmd_f = 0.0f;
  stim.value_custom = 0;
  stim.state = 0.0f;
  stim.trigger = 0;
  stim.serialTrigger_enable = false;
}




// // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // //

// Axonal output configuration is defined in Model_settings.h; output pins remain in Hardware_settings.h.





// // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // //
/*                                         Linear range mapping                                         */

// Map x from an input interval to an output interval using floating-point linear interpolation.
// The function does not clamp the result or guard against identical input endpoints; callers must supply a valid span.

inline float mapfloat(float x, float in_min, float in_max, float out_min, float out_max)
{
  return (float)(x - in_min) * (out_max - out_min) / (float)(in_max - in_min) + out_min;// Scale the relative input position and add the lower output endpoint.
}
