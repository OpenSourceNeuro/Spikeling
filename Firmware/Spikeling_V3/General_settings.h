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
#include <Gaussian.h>                                                               // Gaussian random-number library by Ivan Seidel (https://github.com/ivanseidel/Gaussian).
#include "Hardware_settings.h"                                                      // ADC/DAC configuration and physical pin/channel assignments.
#include "Potentiometer_functions.h"                                                // Physical knob filters and shared control-selection settings.



// // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // //
/*                                             Model timing                                             */

// Wall-clock scheduling uses microseconds; numerical integration uses neuron.dt_ms in milliseconds.
// The default 2,000 us wall-clock period targets 500 updates/s, while each update advances model time by 0.1 ms.

struct Timing {
  uint32_t    lastStep_us;                                                          // Wall-clock scheduling anchor for the model loop (us).
  uint32_t    step_us;                                                              // Requested wall-clock interval between model steps (us).
};

inline Timing timing{
  .lastStep_us                 = 0,                                                 // Initial scheduling anchor; synchronised before the main loop.
  .step_us                     = 2000                                               // Default wall-clock period: 2 ms (target 500 model steps/s).
};

inline void synchroniseModelClock() {                                               // Re-anchor scheduling to the present wall-clock time.
  timing.lastStep_us = micros();                                           // Discard any elapsed startup or mode-transition time from the scheduling backlog.
}



// // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // //
/*                                          Serial startup configuration                                */

constexpr unsigned long BaudRate   = 500000;                                        // Serial API baud parameter; native USB Serial/JTAG does not use a UART baud rate.



// // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // //
/*                                          Neuron parameters                                           */

// The Izhikevich state and parameters are shared by the main model loop and the control handlers.
// The actual membrane state v, displayed v_out, spike-indication threshold and numerical reset peak are distinct.

struct NeuronModel {

  // --- Dynamical state ---
  float       v;                                                                    // Simulated membrane potential (mV).
  float       u;                                                                    // Izhikevich recovery variable, in model units; feeds back into the voltage equation.

  // --- Izhikevich model parameters ---
  float       a;                                                                    // Recovery-variable rate coefficient; smaller values give slower recovery.
  float       b;                                                                    // Sensitivity of the recovery variable to membrane voltage.
  float       c;                                                                    // Membrane potential after an Izhikevich spike reset (mV).
  float       d;                                                                    // Increment applied to the recovery variable after a spike (model units).
  float       v_rest;                                                               // Preset resting/reference voltage (mV); also used as the physical VC knob reference.

  // --- Output state ---
  float       v_out;                                                                // Output/display voltage (mV); may differ from v during spike indication.

  // --- Accumulated input and spike state ---
  float       total_current;                                                        // Sum of selected current inputs in legacy model units; VC solves its clamp current separately.

  // --- Selected neuronal preset ---
  int16_t     selected_model;                                                       // Built-in preset index (0 to 19), or -1 for a custom model.
  bool        custom_model;                                                         // True when a custom Izhikevich parameter set is selected.
};

constexpr IzhikevichModel  defaultModel  = IzhikevichModel::TonicSpiking;           // Select the built-in tonic-spiking preset at startup.
constexpr IzhikevichParams defaultParams = getIzhikevichParams(defaultModel);       // Resolve the selected preset parameters at compile time.

inline NeuronModel neuron = {
  .v                           = defaultParams.v_rest,                              // Initialise Vm at the selected preset reference voltage.
  .u                           = 0.0f,                                              // Initial recovery state; preserve the existing zero initialisation.
  .a                           = defaultParams.a,                                   // Recovery-variable rate coefficient; smaller values give slower recovery.
  .b                           = defaultParams.b,                                   // Sensitivity of the recovery variable to membrane voltage.
  .c                           = defaultParams.c,                                   // Membrane potential after an Izhikevich spike reset (mV).
  .d                           = defaultParams.d,                                   // Increment applied to the recovery variable after a spike (model units).
  .v_rest                      = defaultParams.v_rest,                              // Preset resting/reference voltage (mV); also used as the physical VC knob reference.
  .v_out                       = 0.0f,                                              // Initial output value; updated by the output routine.
  .total_current               = 0.0f,                                              // Sum of selected current inputs in legacy model units; VC solves its clamp current separately.
  .selected_model              = static_cast<int16_t>(defaultModel),                // Track the selected built-in preset.
  .custom_model                = false                                              // True when a custom Izhikevich parameter set is selected.
};



// // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // //
/*                                        Patch clamp parameters                                        */

// CC: command a current in legacy model units and observe Vm.
// VC: command a potential in mV; the passive or active equivalent-circuit backend reports clamp current in nA.
// The shared physical patch knob and external Current-In jack are interpreted according to clamp mode.

enum class ClampMode : uint8_t { CurrentClamp = 0, VoltageClamp = 1 };              // Protocol-compatible clamp-mode identifiers (VCM 0 / VCM 1).
inline ClampMode clampMode = ClampMode::CurrentClamp;                               // Start in current-clamp mode.

struct PatchClamp{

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
  float       current_in_candidate_zero;                                            // Candidate Current-In baseline during autozero acquisition (counts).

  // --- Voltage clamp command and current summation ---
  float       v_hold;                                                               // Baseline holding-potential command (mV).
  float       v_cmd;                                                                // Applied voltage command (mV), constrained to the VC range by the control/solver path.
  float       v_cmd_span;                                                           // Physical VC knob half-span around neuron.v_rest (mV).
  float       v_step;                                                               // Signed voltage increment derived from external Current-In (mV).

  // --- Recorded clamp current ---
  float       I_clamp;                                                              // Recorded clamp current (nA), supplied by the current VC backend.

};

inline PatchClamp patch{
  .input_value                 = 0,                                                 // Rounded IIR-filtered Current-In ADC reading (counts).
  .input_value_f               = 0.0f,                                              // Floating-point IIR accumulator for Current-In (counts).
  .current_input               = 0.0f,                                              // External Current-In contribution in CC (model current units); zero in VC.
  .current_clamp               = 0.0f,                                              // CC command current from the physical knob or host (legacy model units).
  .current_in_zero             = 0.0f,                                              // Acquired Current-In zero (counts); held fixed once the input is armed.
  .current_in_ready            = false,                                             // Keep external Current-In neutral until valid zero acquisition.
  .current_in_stable_count     = 0,                                                 // Number of consecutive qualifying samples during Current-In arming.
  .current_in_prev_value       = 0,                                                 // Previous rounded filtered Current-In sample (counts), used to detect stability.
  .current_in_candidate_zero   = 0.0f,                                              // Candidate Current-In baseline during autozero acquisition (counts).
  .v_hold                      = -70.0f,                                            // Initial holding voltage; VC entry reinitialises the command.
  .v_cmd                       = defaultParams.v_rest,                              // Initial command from the default neuronal preset.
  .v_cmd_span                  = 70.0f,                                             // Physical VC knob half-span around neuron.v_rest (mV).
  .v_step                      = 0.0f,                                              // Signed voltage increment derived from external Current-In (mV).
  .I_clamp                     = 0.0f,                                              // Recorded clamp current (nA), supplied by the current VC backend.
};



inline vc::Runtime voltageClamp;                                                    // Runtime for passive/active VC, commands, solver samples, limits and diagnostics.



// // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // //
/*                                           Noise parameters                                           */

// The physical noise knob or GUI amplitude control sets the standard deviation of a Gaussian current source.
// The legacy direct-sample serial command can instead hold a specified current value.

struct NoiseGenerator {
  PotFilter   pot_filt;                                                             // Independent median/IIR/deadband filter for the noise knob.
  bool        gui_amplitude_enabled;                                                // Select GUI amplitude generation when physical knob control is disabled.
  float       gui_amp;                                                              // GUI amplitude as a percentage of the physical knob's maximum amplitude (0 to 100).
  float       current;                                                              // Generated Gaussian current sample, or held legacy direct sample (model units).
  float       sigma;                                                                // Accepted Gaussian standard deviation (model current units).
  Gaussian    dist;                                                                 // Gaussian distribution/random-number generator object (mean and variance).
};

inline NoiseGenerator noise{
  .gui_amplitude_enabled       = false,                                             // Start with physical control selected by pot.use_noise_pot.
  .gui_amp                     = 0.0f,                                              // GUI amplitude as a percentage of the physical knob's maximum amplitude (0 to 100).
  .current                     = 0.0f,                                              // Generated Gaussian current sample, or held legacy direct sample (model units).
  .sigma                       = 0.0f,                                              // Accepted Gaussian standard deviation (model current units).
  .dist                        = Gaussian(0.0f, 0.0f)                               // Initial zero-mean, zero-variance distribution; zero amplitude bypasses random draws.
};



// // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // //
/*                                        Photodiode parameters                                         */

// The light-sensor signal is averaged, corrected for its measured baseline and normalised.
// Signed gain and a dynamic adaptation multiplier convert this signal to injected model current.
// The physical gain knob has its own filter, separate from the photodiode sensor moving average.

struct Photodiode {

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
  bool        decay_enable;                                                         // True selects the default decay coefficient; false retains the host override.
  bool        recovery_enable;                                                      // True selects the default recovery increment; false retains the host override.
};

inline Photodiode PD = {
  .gain                        = 0.0f,                                              // Signed photodiode gain; positive/negative values produce opposite current polarities.
  .amp                         = 1.0f,                                              // Start with unadapted sensitivity (multiplier 1).
  .counter                     = 0,                                                 // Index of the next light-sensor ring-buffer entry to replace.
  .sum                         = 0,                                                 // Running sum of the light-sensor samples in the active window (counts).
  .dark_counts                 = 0.0f,                                              // Replaced by the startup baseline measurement.
  .current                     = 0.0f,                                              // Photodiode-driven current (legacy model units), before any mode-specific conversion.
  .decay                       = photodiode_config::default_decay,                                            // Per-update coefficient for current-dependent reduction of the adaptation multiplier.
  .recovery                    = photodiode_config::default_recovery,                                            // Per-update increment towards the reference adaptation multiplier of 1.
  .decay_enable                = true,                                              // Use default adaptation decay; does not switch adaptation off.
  .recovery_enable             = true                                               // Use default recovery; does not switch recovery off.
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
  float       event_gain;                                                           // Signed gain after one STP event update, before optional pharmacological release; zero otherwise.
  STPState    stp;                                                                  // Independent short-term plasticity state retained across clamp modes.

  // --- Digital event detection and current tail ---
  uint8_t     lastSpikeState;                                                       // Previous sampled digital level, used for rising-edge detection.
  bool        risingEdge;                                                           // True for the model tick that detects a LOW-to-HIGH transition.
  float       current;                                                              // Legacy signed synaptic current tail (model units; not a calibrated uA measurement).
  float       decay;                                                                // Per-tick multiplicative tail decay factor; closer to 1 gives slower decay.
  float       Vm;                                                                   // Mapped presynaptic membrane potential for monitoring (mV).

  // --- Control selection ---
  bool        use_syn_pot;                                                          // True selects the physical gain knob; false retains the host-controlled gain.
  bool        decay_enable;                                                         // True selects the default decay factor; false retains the host override.
};

inline Synapse syn1 = {
  .gain                        = 0,                                                 // Signed baseline synaptic event increment (legacy model current units).
  .event_gain                  = 0.0f,                                              // No event pending at startup.
  .lastSpikeState              = LOW,                                               // Previous sampled digital level, used for rising-edge detection.
  .risingEdge                  = false,                                             // True for the model tick that detects a LOW-to-HIGH transition.
  .current                     = 0.0f,                                              // Legacy signed synaptic current tail (model units; not a calibrated uA measurement).
  .decay                       = syn1_config.defaultdecay,                                            // Synapse 1 retains 99.5% of its current tail per tick by default.
  .Vm                          = 0.0f,                                              // Mapped presynaptic membrane potential for monitoring (mV).
  .use_syn_pot                 = true,                                              // True selects the physical gain knob; false retains the host-controlled gain.
  .decay_enable                = true                                               // True selects the default decay factor; false retains the host override.
};

inline Synapse syn2 = {
  .gain                        = 0,                                                 // Signed baseline synaptic event increment (legacy model current units).
  .event_gain                  = 0.0f,                                              // No event pending at startup.
  .current                     = 0.0f,                                              // Legacy signed synaptic current tail (model units; not a calibrated uA measurement).
  .decay                       = syn2_config.defaultdecay,                                            // Synapse 2 retains 99.0% of its current tail per tick by default.
  .Vm                          = 0.0f,                                              // Mapped presynaptic membrane potential for monitoring (mV).
  .use_syn_pot                 = true,                                              // True selects the physical gain knob; false retains the host-controlled gain.
  .decay_enable                = true                                               // True selects the default decay factor; false retains the host override.
};



// // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // //
/*                                         Stimulus parameters                                          */

// The built-in square-wave generator controls light PWM and the bipolar analogue stimulus output.
// Host custom stimuli bypass the built-in period generator but retain command conditioning and output mapping.
// The stimulus-status indicator uses the signed outgoing state, while the actual light PWM is unipolar.

struct Stimulus {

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
  bool        custom_disable;                                                       // True selects the built-in square-wave generator; false selects host custom mode.
  bool        trigger_enable;                                                       // Pending built-in trigger flag, consumed on the next update after period wrap.
  bool        serialTrigger_enable;                                                 // Pending host-requested trigger, consumed in custom mode.
};

inline Stimulus stim{
  .str_digital                 = 0,                                                 // Signed light-strength command; only positive values produce light PWM.
  .str_analog                  = 0,                                                 // Signed analogue stimulus strength (nominally -100 to +100 percent).
  .freq                        = 0,                                                 // Signed period modifier (nominally -100 to +100 percent; not a frequency in Hz).
  .cmd_hold                    = 0,                                                 // Held custom command after applying the input deadband.
  .cmd_f                       = 0.0f,                                              // Floating-point IIR accumulator for custom commands.
  .value_custom                = 0,                                                 // Host-provided signed custom stimulus command.
  .counter                     = 0,                                                 // Tick counter within the current built-in stimulus period.
  .steps                       = 0,                                                 // Initial period placeholder; generator enforces at least two ticks.
  .state                       = 0.0f,                                              // Signed outgoing stimulus state for telemetry and the RGB status indicator; zero when inactive.
  .trigger                     = 0,                                                 // Single-tick stimulus marker (0/1) for telemetry and recording.
  .custom_disable              = true,                                              // Start with built-in stimulus generation rather than host custom mode.
  .trigger_enable              = false,                                             // Pending built-in trigger flag, consumed on the next update after period wrap.
  .serialTrigger_enable        = false,                                             // Pending host-requested trigger, consumed in custom mode.
};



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
