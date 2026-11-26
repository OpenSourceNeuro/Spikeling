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
    Shared neuronal model, wall-clock scheduling, serial packet definitions and runtime state for the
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
  uint32_t    current_us;                                                           // Most recent wall-clock timestamp (us).
  uint32_t    lastStep_us;                                                          // Wall-clock scheduling anchor for the model loop (us).
  uint32_t    step_us;                                                              // Requested wall-clock interval between model steps (us).
};

inline Timing timing{
  .current_us                  = 0,                                                 // Initial timestamp; set from micros() during startup.
  .lastStep_us                 = 0,                                                 // Initial scheduling anchor; synchronised before the main loop.
  .step_us                     = 2000                                               // Default wall-clock period: 2 ms (target 500 model steps/s).
};

inline void synchroniseModelClock() {                                               // Re-anchor scheduling to the present wall-clock time.
  timing.current_us = micros();                                                     // Read the current microsecond timestamp.
  timing.lastStep_us = timing.current_us;                                           // Discard any elapsed startup or mode-transition time from the scheduling backlog.
}



// // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // //
/*                                          Serial parameters                                           */

// The legacy binary payload contains eight signed 16-bit fields (16 bytes), excluding the two-byte frame header.
// Voltage and current channels are quantised by multiplying by 100; stimulus and trigger are unscaled.
// CC currents use legacy model units; VC current channels use nA. The optional extended VC frame adds Vcmd.

const float V_SCALE     = 100.0f;                                                   // Voltage quantisation: 100 counts per mV (0.01 mV per count).
const float I_SCALE     = 100.0f;                                                   // Current quantisation: 100 counts per current unit (mode dependent).
const float SYN_V_SCALE = 100.0f;                                                   // Presynaptic Vm quantisation: 100 counts per mV.

struct SamplePacket {
  int16_t     v_q;                                                                  // Displayed Vm multiplied by V_SCALE; decoded range -327.68 to +327.67 mV.
  int16_t     stim_state;                                                           // Signed outgoing stimulus state, unscaled (zero when inactive).
  int16_t     Itot_q;                                                               // Total injected CC current or recorded VC clamp current, multiplied by I_SCALE.
  int16_t     syn1_vm_q;                                                            // Mapped presynaptic Vm for synapse 1, multiplied by SYN_V_SCALE.
  int16_t     Isyn1_q;                                                              // Synapse 1 current, multiplied by I_SCALE (CC model units or VC nA).
  int16_t     syn2_vm_q;                                                            // Mapped presynaptic Vm for synapse 2, multiplied by SYN_V_SCALE.
  int16_t     Isyn2_q;                                                              // Synapse 2 current, multiplied by I_SCALE (CC model units or VC nA).
  int16_t     trigger_q;                                                            // Unscaled stimulus trigger marker (normally 0 or 1).
};

static_assert(sizeof(SamplePacket) == 16,"SamplePacket must remain 16 bytes (protocol compatibility)");// Reject a payload layout incompatible with the GUI decoder.

constexpr unsigned long BaudRate   = 500000;                                        // Serial API baud parameter; native USB Serial/JTAG does not use a UART baud rate.
inline bool stream_voltage_command = false;                                         // GUI opt-in to the additional voltage-command field in VC telemetry.
inline SamplePacket pkt;                                                            // Reusable payload buffer filled before each normal telemetry transmission.



// // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // //
/*                                          Neuron parameters                                           */

// The Izhikevich state and parameters are shared by the main model loop and the control handlers.
// The actual membrane state v, displayed v_out, spike-indication threshold and numerical reset peak are distinct.

struct NeuronModel {

  // --- Dynamical state and model time ---
  float       v;                                                                    // Simulated membrane potential (mV).
  float       u;                                                                    // Izhikevich recovery variable, in model units; feeds back into the voltage equation.
  float       dt_ms;                                                                // Numerical integration interval per update (model ms), independent of wall-clock scheduling.

  // --- Izhikevich model parameters ---
  float       a;                                                                    // Recovery-variable rate coefficient; smaller values give slower recovery.
  float       b;                                                                    // Sensitivity of the recovery variable to membrane voltage.
  float       c;                                                                    // Membrane potential after an Izhikevich spike reset (mV).
  float       d;                                                                    // Increment applied to the recovery variable after a spike (model units).
  float       v_rest;                                                               // Preset resting/reference voltage (mV); also used as the physical VC knob reference.

  // --- Voltage limits and output state ---
  float       Vm_min;                                                               // Lower model voltage limit and lower endpoint of the analogue/LED mappings (mV).
  float       Vm_max;                                                               // Upper endpoint of analogue Vm and presynaptic voltage mappings (mV).
  float       Vm_spike;                                                             // Threshold for standard spike indication and Vm LED brightness saturation (mV).
  float       Vm_peak;                                                              // Numerical Izhikevich spike peak/reset threshold (mV).
  float       v_out;                                                                // Output/display voltage (mV); may differ from v during spike indication.

  // --- Accumulated input and spike state ---
  float       total_current;                                                        // Sum of selected current inputs in legacy model units; VC solves its clamp current separately.
  bool        spike;                                                                // Runtime spike-state flag used by the output logic.
  uint8_t     pin_spike;                                                            // ESP32 GPIO associated with the buzzer/spike indicator.

  // --- Selected neuronal preset ---
  int16_t     selected_model;                                                       // Built-in preset index (0 to 19), or -1 for a custom model.
  bool        custom_model;                                                         // True when a custom Izhikevich parameter set is selected.
};

constexpr IzhikevichModel  defaultModel  = IzhikevichModel::TonicSpiking;           // Select the built-in tonic-spiking preset at startup.
constexpr IzhikevichParams defaultParams = getIzhikevichParams(defaultModel);       // Resolve the selected preset parameters at compile time.

inline NeuronModel neuron = {
  .v                           = defaultParams.v_rest,                              // Initialise Vm at the selected preset reference voltage.
  .u                           = 0.0f,                                              // Initial recovery state; preserve the existing zero initialisation.
  .dt_ms                       = 0.1f,                                              // Advance model time by 0.1 ms per numerical update.
  .a                           = defaultParams.a,                                   // Recovery-variable rate coefficient; smaller values give slower recovery.
  .b                           = defaultParams.b,                                   // Sensitivity of the recovery variable to membrane voltage.
  .c                           = defaultParams.c,                                   // Membrane potential after an Izhikevich spike reset (mV).
  .d                           = defaultParams.d,                                   // Increment applied to the recovery variable after a spike (model units).
  .v_rest                      = defaultParams.v_rest,                              // Preset resting/reference voltage (mV); also used as the physical VC knob reference.
  .Vm_min                      = -110.0f,                                           // Lower model/mapping endpoint: -110 mV.
  .Vm_max                      = 100.0f,                                            // Upper analogue mapping endpoint: +100 mV.
  .Vm_spike                    = -30.0f,                                            // Standard spike indication threshold: -30 mV.
  .Vm_peak                     = 30.0f,                                             // Numerical reset threshold: +30 mV.
  .v_out                       = 0.0f,                                              // Initial output value; updated by the output routine.
  .total_current               = 0.0f,                                              // Sum of selected current inputs in legacy model units; VC solves its clamp current separately.
  .spike                       = false,                                             // Runtime spike-state flag used by the output logic.
  .pin_spike                   = pins.gpio.spike,                                   // ESP32 GPIO associated with the buzzer/spike indicator.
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
  uint8_t     pin;                                                                  // ADC1 channel for the external analogue Current-In signal.
  uint16_t    input_value_raw;                                                      // Latest raw external Current-In ADC sample (0 to 4095 counts).
  uint16_t    input_value;                                                          // Rounded IIR-filtered Current-In ADC reading (counts).
  float       input_value_f;                                                        // Floating-point IIR accumulator for Current-In (counts).
  float       alpha_in;                                                             // Dimensionless Current-In IIR coefficient (0 to 1).
  float       input_scaling;                                                        // CC conversion from dead-zone-adjusted Current-In counts to legacy current units.
  float       current_input;                                                        // External Current-In contribution in CC (model current units); zero in VC.

  // --- Physical patch potentiometer and mapping state ---
  uint8_t     pot_pin;                                                              // ADC1 channel for the front-panel patch command knob.
  PotFilter   pot_filt;                                                             // Independent median/IIR/deadband filter for the physical patch knob.
  float       pot_centered;                                                         // External Current-In reading relative to its learned zero (counts; not the patch knob).
  float       pot_value;                                                            // Centred physical patch knob value (counts); adjusted in place for the VC dead zone.
  float       pot_adj;                                                              // External Current-In counts after removal of the mapping dead zone.
  float       pot_scaling;                                                          // CC physical knob gain (legacy current units per adjusted ADC count).
  float       denom;                                                                // Effective VC knob half-range after the mapping dead zone (counts).
  float       frac;                                                                 // Normalised physical VC knob position, constrained to -1 to +1.

  // --- Current clamp and Current-In zero acquisition ---
  float       current_clamp;                                                        // CC command current from the physical knob or host (legacy model units).
  float       i_current;                                                            // External Current-In term selected for the total-current sum (zero in VC).
  float       current_in_zero;                                                      // Learned Current-In zero level (counts); slowly tracked only for stable near-zero input.
  bool        current_in_ready;                                                     // True once a valid near-midscale Current-In zero has been acquired.
  uint16_t    current_in_stable_count;                                              // Number of consecutive qualifying samples during Current-In arming.
  uint16_t    current_in_prev_value;                                                // Previous rounded filtered Current-In sample (counts), used to detect stability.
  float       current_in_candidate_zero;                                            // Candidate Current-In baseline during autozero acquisition (counts).

  // --- Voltage clamp command and current summation ---
  float       v_hold;                                                               // Baseline holding-potential command (mV).
  float       v_cmd;                                                                // Applied voltage command (mV), constrained to the VC range by the control/solver path.
  float       v_cmd_span;                                                           // Physical VC knob half-span around neuron.v_rest (mV).
  float       v_step;                                                               // Signed voltage increment derived from external Current-In (mV).
  float       v_step_max;                                                           // Maximum magnitude of the external Current-In voltage step (mV).
  float       i_command;                                                            // Primary CC command term for the current sum (legacy units; zero in VC).
  float       magnitude;                                                            // Magnitude of the mapped external Current-In voltage step before applying its sign (mV).

  // --- Legacy PI fields and recorded clamp current ---
  float       Kp;                                                                   // Legacy proportional gain; not the active equivalent-circuit solver coefficient.
  float       Ki;                                                                   // Legacy integral gain; not the active equivalent-circuit solver coefficient.
  float       e_int;                                                                // Legacy accumulated voltage error state, reset during mode transitions.
  float       I_clamp;                                                              // Recorded clamp current (nA), supplied by the current VC backend.
  float       I_min;                                                                // Legacy PI lower compliance field; distinct from the runtime VC solver limits.
  float       I_max;                                                                // Legacy PI upper compliance field; distinct from the runtime VC solver limits.

  // --- Current reported to GUI ---
  float       I_for_gui;                                                            // Telemetry current: total CC input in model units, or recorded VC clamp current in nA.
};

inline PatchClamp patch{
  .pin                         = pins.adc1.current_in,                              // ADC1 channel for the external analogue Current-In signal.
  .input_value_raw             = 0,                                                 // Latest raw external Current-In ADC sample (0 to 4095 counts).
  .input_value                 = 0,                                                 // Rounded IIR-filtered Current-In ADC reading (counts).
  .input_value_f               = 0.0f,                                              // Floating-point IIR accumulator for Current-In (counts).
  .alpha_in                    = 0.25f,                                             // IIR accepts 25% of the remaining input difference per update.
  .input_scaling               = 0.1f,                                              // Map each adjusted count to 0.1 legacy current units in CC.
  .current_input               = 0.0f,                                              // External Current-In contribution in CC (model current units); zero in VC.
  .pot_pin                     = pins.adc1.current_in_pot,                          // ADC1 channel for the front-panel patch command knob.
  .pot_centered                = 0.0f,                                              // External Current-In reading relative to its learned zero (counts; not the patch knob).
  .pot_value                   = 0.0f,                                              // Centred physical patch knob value (counts); adjusted in place for the VC dead zone.
  .pot_adj                     = 0.0f,                                              // External Current-In counts after removal of the mapping dead zone.
  .pot_scaling                 = 1.0f / (bits12/200.0f),                            // Preserve the existing physical knob-to-current gain.
  .denom                       = 0.0f,                                              // Effective VC knob half-range after the mapping dead zone (counts).
  .frac                        = 0.0f,                                              // Normalised physical VC knob position, constrained to -1 to +1.
  .current_clamp               = 0.0f,                                              // CC command current from the physical knob or host (legacy model units).
  .i_current                   = 0.0f,                                              // External Current-In term selected for the total-current sum (zero in VC).
  .current_in_zero             = 0.0f,                                              // Learned Current-In zero level (counts); slowly tracked only for stable near-zero input.
  .current_in_ready            = false,                                             // Keep external Current-In neutral until valid zero acquisition.
  .current_in_stable_count     = 0,                                                 // Number of consecutive qualifying samples during Current-In arming.
  .current_in_prev_value       = 0,                                                 // Previous rounded filtered Current-In sample (counts), used to detect stability.
  .current_in_candidate_zero   = 0.0f,                                              // Candidate Current-In baseline during autozero acquisition (counts).
  .v_hold                      = -70.0f,                                            // Initial holding voltage; VC entry reinitialises the command.
  .v_cmd                       = defaultParams.v_rest,                              // Initial command from the default neuronal preset.
  .v_cmd_span                  = 70.0f,                                             // Physical VC knob half-span around neuron.v_rest (mV).
  .v_step                      = 0.0f,                                              // Signed voltage increment derived from external Current-In (mV).
  .v_step_max                  = 70.0f,                                             // Maximum magnitude of the external Current-In voltage step (mV).
  .i_command                   = 0.0f,                                              // Primary CC command term for the current sum (legacy units; zero in VC).
  .magnitude                   = 0.0f,                                              // Magnitude of the mapped external Current-In voltage step before applying its sign (mV).
  .Kp                          = 7.5f,                                              // Legacy proportional gain; not the active equivalent-circuit solver coefficient.
  .Ki                          = 0.10f,                                             // Legacy integral gain; not the active equivalent-circuit solver coefficient.
  .e_int                       = 0.0f,                                              // Legacy accumulated voltage error state, reset during mode transitions.
  .I_clamp                     = 0.0f,                                              // Recorded clamp current (nA), supplied by the current VC backend.
  .I_min                       = -200.0f,                                           // Preserve legacy lower compliance default; not a new VC limit.
  .I_max                       = 300.0f,                                            // Preserve legacy upper compliance default; not a new VC limit.
  .I_for_gui                   = 0.0f                                               // Telemetry current: total CC input in model units, or recorded VC clamp current in nA.
};


  // --- Legacy PI controller state (retained for compatibility) ---
struct Integrator {
  float       e;                                                                    // Legacy voltage error (command minus measured voltage).
  float       p;                                                                    // Legacy proportional contribution to the PI output.
  float       i_hold;                                                               // Legacy held/candidate integral contribution.
  float       i_final;                                                              // Legacy final integral contribution.
  float       out_unsat_hold;                                                       // Legacy candidate unsaturated PI output.
  float       out_unsat;                                                            // Legacy unsaturated PI output.
  float       out_sat;                                                              // Legacy compliance-limited PI output.
  bool        saturated_high;                                                       // Legacy upper saturation flag.
  bool        saturated_low;                                                        // Legacy lower saturation flag.
  bool        allow_integrate;                                                      // Legacy anti-windup integration-permission flag.
};

inline Integrator pi {
  .e                           = 0.0f,                                              // Legacy voltage error (command minus measured voltage).
  .p                           = 0.0f,                                              // Legacy proportional contribution to the PI output.
  .i_hold                      = 0.0f,                                              // Legacy held/candidate integral contribution.
  .i_final                     = 0.0f,                                              // Legacy final integral contribution.
  .out_unsat_hold              = 0.0f,                                              // Legacy candidate unsaturated PI output.
  .out_unsat                   = 0.0f,                                              // Legacy unsaturated PI output.
  .out_sat                     = 0.0f,                                              // Legacy compliance-limited PI output.
  .saturated_high              = false,                                             // Legacy upper saturation flag.
  .saturated_low               = false,                                             // Legacy lower saturation flag.
  .allow_integrate             = false                                              // Legacy anti-windup integration-permission flag.
};

inline vc::Runtime voltageClamp;                                                    // Runtime for passive/active VC, commands, solver samples, limits and diagnostics.



// // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // //
/*                                           Noise parameters                                           */

// The physical noise knob or GUI amplitude control sets the standard deviation of a Gaussian current source.
// The legacy direct-sample serial command can instead hold a specified current value.

struct NoiseGenerator {
  uint8_t     pot_pin;                                                              // ADC2 channel for the physical noise amplitude knob.
  PotFilter   pot_filt;                                                             // Independent median/IIR/deadband filter for the noise knob.
  int16_t     pot_value;                                                            // Filtered unipolar noise knob ADC code (0 to 4095 counts).
  float       pot_scaling;                                                          // Noise amplitude units per ADC count above the low-end mapping dead zone.
  float       amp;                                                                  // Noise amplitude before conversion to Gaussian standard deviation.
  bool        gui_amplitude_enabled;                                                // Select GUI amplitude generation when physical knob control is disabled.
  float       gui_amp;                                                              // GUI amplitude as a percentage of the physical knob's maximum amplitude (0 to 100).
  float       current;                                                              // Generated Gaussian current sample, or held legacy direct sample (model units).
  float       mean;                                                                 // Gaussian mean (model current units).
  float       sigma;                                                                // Accepted Gaussian standard deviation (model current units).
  float       sigma_per_amp;                                                        // Conversion factor from amplitude to standard deviation.
  float       kSigmaUpdateEps;                                                      // Minimum change in sigma required for distribution reconfiguration.
  float       newSigma;                                                             // Requested standard deviation calculated from the current amplitude.
  float       var;                                                                  // Gaussian variance (square of sigma, in squared model current units).
  Gaussian    dist;                                                                 // Gaussian distribution/random-number generator object (mean and variance).
};

inline NoiseGenerator noise{
  .pot_pin                     = pins.adc2.noise_pot,                               // ADC2 channel for the physical noise amplitude knob.
  .pot_value                   = 0,                                                 // Filtered unipolar noise knob ADC code (0 to 4095 counts).
  .pot_scaling                 = 1.0f / (bits12/25.0f),                             // Noise amplitude units per ADC count above the low-end mapping dead zone.
  .amp                         = 0.0f,                                              // Noise amplitude before conversion to Gaussian standard deviation.
  .gui_amplitude_enabled       = false,                                             // Start with physical control selected by pot.use_noise_pot.
  .gui_amp                     = 0.0f,                                              // GUI amplitude as a percentage of the physical knob's maximum amplitude (0 to 100).
  .current                     = 0.0f,                                              // Generated Gaussian current sample, or held legacy direct sample (model units).
  .mean                        = 0.0f,                                              // Gaussian mean (model current units).
  .sigma                       = 0.0f,                                              // Accepted Gaussian standard deviation (model current units).
  .sigma_per_amp               = 0.5f,                                              // Standard deviation equals half the selected amplitude.
  .kSigmaUpdateEps             = 1e-3f,                                             // Minimum change in sigma required for distribution reconfiguration.
  .newSigma                    = 0.0f,                                              // Requested standard deviation calculated from the current amplitude.
  .var                         = 0.0f,                                              // Gaussian variance (square of sigma, in squared model current units).
  .dist                        = Gaussian(0.0f, 0.0f)                               // Initial zero-mean, zero-variance distribution; zero amplitude bypasses random draws.
};



// // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // //
/*                                        Photodiode parameters                                         */

// The light-sensor signal is averaged, corrected for its measured baseline and normalised.
// Signed gain and a dynamic adaptation multiplier convert this signal to injected model current.
// The physical gain knob has its own filter, separate from the photodiode sensor moving average.

struct Photodiode {

  // --- Hardware and gain control ---
  uint8_t     pin;                                                                  // ADC1 channel for the photodiode sensor signal.
  uint8_t     pot_pin;                                                              // ADC1 channel for the bipolar, centre-detent photodiode gain knob.
  PotFilter   pot_filt;                                                             // Independent filter for the physical gain knob (not the light sensor).
  int16_t     pot_value;                                                            // Filtered gain knob reading centred on ADC midscale (-2048 to +2047 counts).
  float       pot_scaling;                                                          // Signed gain units per ADC count outside the mapping dead zone.
  float       gain;                                                                 // Signed photodiode gain; positive/negative values produce opposite current polarities.
  float       amp;                                                                  // Dynamic dimensionless adaptation multiplier applied to light-driven current.

  // --- Gain knob readings and sensor moving average ---
  uint16_t    raw;                                                                  // Latest raw ADC reading of the photodiode gain knob (counts).
  uint16_t    adc;                                                                  // Filtered ADC code of the photodiode gain knob (counts).
  uint16_t    value;                                                                // Latest raw photodiode light-sensor ADC reading (counts).
  int         values[10] = {0};                                                     // Fixed-capacity ring buffer of light-sensor readings (10 samples).
  uint8_t     counter;                                                              // Index of the next light-sensor ring-buffer entry to replace.
  uint8_t     windowN;                                                              // Number of samples in the moving average (must not exceed 10).
  float       invWindowN;                                                           // Reciprocal of windowN used to calculate the mean.
  int32_t     sum;                                                                  // Running sum of the light-sensor samples in the active window (counts).
  float       average;                                                              // Moving-average sensor signal (counts).

  // --- Baseline, normalisation and current generation ---
  float       dark_counts;                                                          // Measured startup sensor baseline with stimulus outputs off (counts; ambient light may remain).
  float       full_counts;                                                          // Reference signal above baseline representing full light (counts).
  float       I_full;                                                               // Model current at normalised full light with gain and adaptation multiplier both equal to 1.
  float       eff;                                                                  // Non-negative sensor signal above dark_counts (counts).
  float       norm;                                                                 // Normalised sensor signal, limited to 0 to 1.
  float       denom;                                                                // Effective light normalisation denominator (counts), guarded against zero.
  float       current;                                                              // Photodiode-driven current (legacy model units), before any mode-specific conversion.

  // --- Adaptation dynamics and control selection ---
  float       decay;                                                                // Per-update coefficient for current-dependent reduction of the adaptation multiplier.
  float       ampMin;                                                               // Lower bound of the adaptation multiplier (dimensionless).
  float       recovery;                                                             // Per-update increment towards the reference adaptation multiplier of 1.
  int         polarity;                                                             // Sign derived from gain (+1 for non-negative gain, -1 otherwise).
  bool        decay_enable;                                                         // True selects the default decay coefficient; false retains the host override.
  bool        recovery_enable;                                                      // True selects the default recovery increment; false retains the host override.
};

inline Photodiode PD = {
  .pin                         = pins.adc1.pd,                                      // ADC1 channel for the photodiode sensor signal.
  .pot_pin                     = pins.adc1.pd_pot,                                  // ADC1 channel for the bipolar, centre-detent photodiode gain knob.
  .pot_value                   = 0,                                                 // Filtered gain knob reading centred on ADC midscale (-2048 to +2047 counts).
  .pot_scaling                 = 1 / (bits12/25.0f),                                // Signed gain units per ADC count outside the mapping dead zone.
  .gain                        = 0.0f,                                              // Signed photodiode gain; positive/negative values produce opposite current polarities.
  .amp                         = 1.0f,                                              // Start with unadapted sensitivity (multiplier 1).
  .raw                         = 0,                                                 // Latest raw ADC reading of the photodiode gain knob (counts).
  .adc                         = 0,                                                 // Filtered ADC code of the photodiode gain knob (counts).
  .value                       = 0,                                                 // Latest raw photodiode light-sensor ADC reading (counts).
  .counter                     = 0,                                                 // Index of the next light-sensor ring-buffer entry to replace.
  .windowN                     = 10,                                                // Average the most recent ten sensor samples.
  .invWindowN                  = 0.1f,                                              // Reciprocal of the ten-sample averaging window.
  .sum                         = 0,                                                 // Running sum of the light-sensor samples in the active window (counts).
  .average                     = 0.0f,                                              // Moving-average sensor signal (counts).
  .dark_counts                 = 0.0f,                                              // Replaced by the startup baseline measurement.
  .full_counts                 = 400.0f,                                            // Reference full-light signal: 400 counts above the baseline.
  .I_full                      = 10.0f,                                             // Full-light current scale: 10 legacy model units at unit gain and adaptation.
  .eff                         = 0.0f,                                              // Non-negative sensor signal above dark_counts (counts).
  .norm                        = 0.0f,                                              // Normalised sensor signal, limited to 0 to 1.
  .denom                       = 0.0f,                                              // Effective light normalisation denominator (counts), guarded against zero.
  .current                     = 0.0f,                                              // Photodiode-driven current (legacy model units), before any mode-specific conversion.
  .decay                       = 0.001f,                                            // Per-update coefficient for current-dependent reduction of the adaptation multiplier.
  .ampMin                      = 0.0f,                                              // Lower bound of the adaptation multiplier (dimensionless).
  .recovery                    = 0.025f,                                            // Per-update increment towards the reference adaptation multiplier of 1.
  .polarity                    = 1,                                                 // Sign derived from gain (+1 for non-negative gain, -1 otherwise).
  .decay_enable                = true,                                              // Use default adaptation decay; does not switch adaptation off.
  .recovery_enable             = true                                               // Use default recovery; does not switch recovery off.
};



// // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // //
/*                                          Synapse parameters                                          */

// Each synapse receives digital spike events and a separate analogue presynaptic Vm signal.
// The legacy current-based tail is incremented on rising edges after an STP update and decays every tick.
// Optional pharmacology uses the event and receptor state separately; analogue Vm is mapped for monitoring.

struct Synapse {

  // --- Hardware and physical gain knob ---
  uint8_t     pin_digital;                                                          // Digital input for presynaptic spike/trigger events.
  uint8_t     pin_analog;                                                           // ADC1 channel for the analogue presynaptic membrane-voltage signal.
  uint8_t     pot_pin;                                                              // ADC1 channel for the physical synaptic gain knob.
  uint16_t    pot_raw;                                                              // Raw gain knob ADC sample (counts).
  uint16_t    pot_raw_filter;                                                       // Filtered gain knob ADC code (counts).
  PotFilter   pot_filt;                                                             // Independent median/IIR/deadband filter for this synapse's gain knob.

  // --- Synaptic weight and short-term plasticity ---
  float       gain;                                                                 // Signed baseline synaptic event increment (legacy model current units).
  float       event_gain;                                                           // Signed gain after one STP event update, before optional pharmacological release; zero otherwise.
  STPState    stp;                                                                  // Independent short-term plasticity state retained across clamp modes.
  int16_t     pot_value;                                                            // Filtered gain knob value centred on midscale (-2048 to +2047 counts).
  float       pot_scaling;                                                          // Gain units per ADC count after dead-zone removal.

  // --- Digital event detection and current tail ---
  uint8_t     spikeState;                                                           // Current sampled digital input level (LOW/HIGH).
  uint8_t     lastSpikeState;                                                       // Previous sampled digital level, used for rising-edge detection.
  bool        risingEdge;                                                           // True for the model tick that detects a LOW-to-HIGH transition.
  float       current;                                                              // Legacy signed synaptic current tail (model units; not a calibrated uA measurement).
  float       decay;                                                                // Per-tick multiplicative tail decay factor; closer to 1 gives slower decay.
  float       defaultdecay;                                                         // Default per-tick factor restored when decay_enable is true.
  float       Vm;                                                                   // Mapped presynaptic membrane potential for monitoring (mV).
  uint16_t    Vm_input;                                                             // Raw presynaptic analogue ADC reading (counts).

  // --- Presynaptic analogue Vm mapping and control selection ---
  float       analogOffsetLow;                                                      // Lower ADC endpoint for Vm mapping (counts).
  float       analogOffsetHigh;                                                     // Offset subtracted from bits12 to set the upper mapping endpoint (counts).
  bool        use_syn_pot;                                                          // True selects the physical gain knob; false retains the host-controlled gain.
  bool        decay_enable;                                                         // True selects the default decay factor; false retains the host override.
};

inline Synapse syn1 = {
  .pin_digital                 = pins.gpio.syn1_d,                                  // Digital input for presynaptic spike/trigger events.
  .pin_analog                  = pins.adc1.syn1_a,                                  // ADC1 channel for the analogue presynaptic membrane-voltage signal.
  .pot_pin                     = pins.adc1.syn1_pot,                                // ADC1 channel for the physical synaptic gain knob.
  .pot_raw                     = 0,                                                 // Raw gain knob ADC sample (counts).
  .pot_raw_filter              = 0,                                                 // Filtered gain knob ADC code (counts).
  .gain                        = 0,                                                 // Signed baseline synaptic event increment (legacy model current units).
  .event_gain                  = 0.0f,                                              // No event pending at startup.
  .pot_value                   = 0,                                                 // Filtered gain knob value centred on midscale (-2048 to +2047 counts).
  .pot_scaling                 = 1 / (bits12/50.0f),                                // Gain units per ADC count after dead-zone removal.
  .spikeState                  = LOW,                                               // Current sampled digital input level (LOW/HIGH).
  .lastSpikeState              = LOW,                                               // Previous sampled digital level, used for rising-edge detection.
  .risingEdge                  = false,                                             // True for the model tick that detects a LOW-to-HIGH transition.
  .current                     = 0.0f,                                              // Legacy signed synaptic current tail (model units; not a calibrated uA measurement).
  .decay                       = 0.995f,                                            // Synapse 1 retains 99.5% of its current tail per tick by default.
  .defaultdecay                = 0.995f,                                            // Default synapse 1 tail multiplier.
  .Vm                          = 0.0f,                                              // Mapped presynaptic membrane potential for monitoring (mV).
  .Vm_input                    = 0,                                                 // Raw presynaptic analogue ADC reading (counts).
  .analogOffsetLow             = 0.0f,                                              // Map from ADC code 0 at the lower endpoint.
  .analogOffsetHigh            = 0.0f,                                              // Map to ADC code 4095 at the upper endpoint.
  .use_syn_pot                 = true,                                              // True selects the physical gain knob; false retains the host-controlled gain.
  .decay_enable                = true                                               // True selects the default decay factor; false retains the host override.
};

inline Synapse syn2 = {
  .pin_digital                 = pins.gpio.syn2_d,                                  // Digital input for presynaptic spike/trigger events.
  .pin_analog                  = pins.adc1.syn2_a,                                  // ADC1 channel for the analogue presynaptic membrane-voltage signal.
  .pot_pin                     = pins.adc1.syn2_pot,                                // ADC1 channel for the physical synaptic gain knob.
  .gain                        = 0,                                                 // Signed baseline synaptic event increment (legacy model current units).
  .event_gain                  = 0.0f,                                              // No event pending at startup.
  .pot_value                   = 0,                                                 // Filtered gain knob value centred on midscale (-2048 to +2047 counts).
  .pot_scaling                 = 1 / (bits12/50.0f),                                // Gain units per ADC count after dead-zone removal.
  .spikeState                  = LOW,                                               // Current sampled digital input level (LOW/HIGH).
  .current                     = 0.0f,                                              // Legacy signed synaptic current tail (model units; not a calibrated uA measurement).
  .decay                       = 0.990f,                                            // Synapse 2 retains 99.0% of its current tail per tick by default.
  .defaultdecay                = 0.990f,                                            // Default synapse 2 tail multiplier (faster decay than synapse 1).
  .Vm                          = 0.0f,                                              // Mapped presynaptic membrane potential for monitoring (mV).
  .Vm_input                    = 0,                                                 // Raw presynaptic analogue ADC reading (counts).
  .analogOffsetLow             = 0.0f,                                              // Map from ADC code 0 at the lower endpoint.
  .analogOffsetHigh            = 0.0f,                                              // Map to ADC code 4095 at the upper endpoint.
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
  int         pin_stim_light;                                                       // ESP32 LEDC PWM output driving the light stimulus, not the RGB status indicator.
  int         pin_stim_current;                                                     // MCP4922 DAC channel for the analogue stimulus output (can be connected to Current-In).
  int         pin_strPot;                                                           // ADC2 channel for the stimulus strength knob.
  int         pin_freqPot;                                                          // ADC2 channel for the stimulus frequency knob.
  PotFilter   strPot_filt;                                                          // Independent median/IIR/deadband filter for the strength knob.
  PotFilter   freqPot_filt;                                                         // Independent median/IIR/deadband filter for the frequency knob.

  // --- Strength knob acquisition and output mapping ---
  int         strPot_raw;                                                           // Raw strength knob ADC reading (0 to 4095 counts).
  int         strPot;                                                               // Filtered strength knob ADC code (counts).
  float       strPot_f;                                                             // Copy of the strength filter's floating-point accumulator (counts).
  int         strPot_centered;                                                      // Strength knob code relative to midscale (-2048 to +2047 counts).
  int         strPot_adj;                                                           // Centred strength count after removal of the mapping dead zone.
  float       str_digitalMap;                                                       // Scale from adjusted ADC counts to signed light-strength command (%).
  int16_t     str_digital;                                                          // Signed light-strength command; only positive values produce light PWM.
  float       str_analogMap;                                                        // Scale from adjusted ADC counts to signed analogue-strength command (%).
  int16_t     str_analog;                                                           // Signed analogue stimulus strength (nominally -100 to +100 percent).
  int         str_analog_min;                                                       // Minimum absolute command magnitude for analogue activation (percentage points).

  // --- Frequency knob acquisition and period mapping ---
  int         freqPot_raw;                                                          // Raw frequency knob ADC reading (0 to 4095 counts).
  int         freqPot;                                                              // Filtered frequency knob ADC code (counts).
  float       freqPot_f;                                                            // Copy of the frequency filter's floating-point accumulator (counts).
  int         freqPot_centered;                                                     // Frequency knob code relative to midscale (counts).
  int         freqPot_adj;                                                          // Centred frequency count after removal of the mapping dead zone.
  int         freq;                                                                 // Signed period modifier (nominally -100 to +100 percent; not a frequency in Hz).
  float       sign;                                                                 // Retained stimulus polarity field; outgoing state is the status LED's reference.
  float       denom;                                                                // Usable frequency knob half-range outside the mapping dead zone (counts).
  float       freq_map_full;                                                        // Scale from adjusted knob counts to the magnitude of the period modifier.

  // --- Host custom command conditioning ---
  int         cmd_in;                                                               // Latest raw signed custom command, copied from value_custom.
  int         cmd_hold;                                                             // Held custom command after applying the input deadband.
  float       cmd_f;                                                                // Floating-point IIR accumulator for custom commands.
  int         cmd;                                                                  // Final rounded, filtered signed custom command.
  int         cmd_abs;                                                              // Absolute magnitude of the filtered custom command.
  bool        custom_active;                                                        // True when the filtered command magnitude reaches the analogue activation threshold.
  int         cmd_deadband;                                                         // Held-command threshold; a change must exceed this value to be accepted.
  float       cmd_alpha;                                                            // Custom-command IIR coefficient (0 to 1); 1 follows the held command immediately.

  // --- Output amplitudes before phase gating ---
  int         value_digital;                                                        // Non-negative light PWM amplitude command before output gating.
  int         value_analog;                                                         // Non-negative DAC offset magnitude before applying sign and midscale.
  int         value_custom;                                                         // Host-provided signed custom stimulus command.
  float       current_scaling;                                                      // DAC counts of offset from midscale per percentage point of stimulus magnitude.
  int         amp;                                                                  // Clamped absolute analogue strength in built-in mode (0 to 100).

  // --- Square-wave timing, telemetry and hardware output state ---
  int         counter;                                                              // Tick counter within the current built-in stimulus period.
  int         steps;                                                                // Full period in model updates; the active phase is counter < steps/2.
  int         dutyCycle;                                                            // Base period in ticks before applying the signed period modifier and additive minimum term.
  int         dutyCycle_Min;                                                        // Additive minimum-period term in ticks; the generator also enforces a two-tick minimum.
  float       steps_f;                                                              // Floating-point period calculation before rounding to an integer tick count.
  float       state;                                                                // Signed outgoing stimulus state for telemetry and the RGB status indicator; zero when inactive.
  int         trigger;                                                              // Single-tick stimulus marker (0/1) for telemetry and recording.
  int         pwm;                                                                  // Phase-gated light PWM duty actually written to the output.
  int         dac;                                                                  // Signed working DAC code after adding the midscale offset, before range limiting.
  uint16_t    dacVal;                                                               // Final constrained 12-bit DAC code (0 to 4095).

  // --- Control and trigger flags ---
  bool        custom_disable;                                                       // True selects the built-in square-wave generator; false selects host custom mode.
  bool        trigger_enable;                                                       // Pending built-in trigger flag, consumed on the next update after period wrap.
  bool        serialTrigger_enable;                                                 // Pending host-requested trigger, consumed in custom mode.
};

inline Stimulus stim{
  .pin_stim_light              = pins.gpio.stim_d,                                  // ESP32 LEDC PWM output driving the light stimulus, not the RGB status indicator.
  .pin_stim_current            = pins.dac.stim_a,                                   // MCP4922 DAC channel for the analogue stimulus output (can be connected to Current-In).
  .pin_strPot                  = pins.adc2.stim_str_pot,                            // ADC2 channel for the stimulus strength knob.
  .pin_freqPot                 = pins.adc2.stim_freq_pot,                           // ADC2 channel for the stimulus frequency knob.
  .strPot_raw                  = 0,                                                 // Raw strength knob ADC reading (0 to 4095 counts).
  .strPot                      = 0,                                                 // Filtered strength knob ADC code (counts).
  .strPot_f                    = bits12 * 0.5f,                                     // Initial mirrored accumulator near midscale; real filter seeded at startup.
  .strPot_centered             = 0,                                                 // Strength knob code relative to midscale (-2048 to +2047 counts).
  .strPot_adj                  = 0,                                                 // Centred strength count after removal of the mapping dead zone.
  .str_digitalMap              = 100.0f / ((bits12 / 2) - pot.offset),              // Scale from adjusted ADC counts to signed light-strength command (%).
  .str_digital                 = 0,                                                 // Signed light-strength command; only positive values produce light PWM.
  .str_analogMap               = 100.0f / ((bits12 / 2) - pot.offset),              // Scale from adjusted ADC counts to signed analogue-strength command (%).
  .str_analog                  = 0,                                                 // Signed analogue stimulus strength (nominally -100 to +100 percent).
  .str_analog_min              = 5,                                                 // Activate analogue stimulus for magnitude at least 5 percentage points.
  .freqPot_raw                 = 0,                                                 // Raw frequency knob ADC reading (0 to 4095 counts).
  .freqPot                     = 0,                                                 // Filtered frequency knob ADC code (counts).
  .freqPot_f                   = bits12 * 0.5f,                                     // Initial mirrored accumulator near midscale; real filter seeded at startup.
  .freqPot_centered            = 0,                                                 // Frequency knob code relative to midscale (counts).
  .freqPot_adj                 = 0,                                                 // Centred frequency count after removal of the mapping dead zone.
  .freq                        = 0,                                                 // Signed period modifier (nominally -100 to +100 percent; not a frequency in Hz).
  .sign                        = 0.0f,                                              // Retained stimulus polarity field; outgoing state is the status LED's reference.
  .denom                       = 0.0f,                                              // Usable frequency knob half-range outside the mapping dead zone (counts).
  .freq_map_full               = 0.0f,                                              // Scale from adjusted knob counts to the magnitude of the period modifier.
  .cmd_in                      = 0,                                                 // Latest raw signed custom command, copied from value_custom.
  .cmd_hold                    = 0,                                                 // Held custom command after applying the input deadband.
  .cmd_f                       = 0.0f,                                              // Floating-point IIR accumulator for custom commands.
  .cmd                         = 0,                                                 // Final rounded, filtered signed custom command.
  .cmd_abs                     = 0,                                                 // Absolute magnitude of the filtered custom command.
  .custom_active               = false,                                             // True when the filtered command magnitude reaches the analogue activation threshold.
  .cmd_deadband                = 2,                                                 // Update the held command only when its difference exceeds 2 units.
  .cmd_alpha                   = 0.25f,                                             // Move 25% of the remaining difference towards the held command per update.
  .value_digital               = 0,                                                 // Non-negative light PWM amplitude command before output gating.
  .value_analog                = 0,                                                 // Non-negative DAC offset magnitude before applying sign and midscale.
  .value_custom                = 0,                                                 // Host-provided signed custom stimulus command.
  .current_scaling             = (float)stim_dac_span / 100.0f,                     // Convert 100% magnitude to the configured symmetric DAC span (2047 counts).
  .amp                         = 0,                                                 // Clamped absolute analogue strength in built-in mode (0 to 100).
  .counter                     = 0,                                                 // Tick counter within the current built-in stimulus period.
  .steps                       = 0,                                                 // Initial period placeholder; generator enforces at least two ticks.
  .dutyCycle                   = 500,                                               // Base period of 500 model updates before modifier and additive minimum.
  .dutyCycle_Min               = 10,                                                // Add 10 model updates to the calculated base period.
  .steps_f                     = 0.0f,                                              // Floating-point period calculation before rounding to an integer tick count.
  .state                       = 0.0f,                                              // Signed outgoing stimulus state for telemetry and the RGB status indicator; zero when inactive.
  .trigger                     = 0,                                                 // Single-tick stimulus marker (0/1) for telemetry and recording.
  .pwm                         = 0,                                                 // Phase-gated light PWM duty actually written to the output.
  .dac                         = 0,                                                 // Signed working DAC code after adding the midscale offset, before range limiting.
  .dacVal                      = 0,                                                 // Initial storage only; hardware startup writes stim_dac_zero (midscale).
  .custom_disable              = true,                                              // Start with built-in stimulus generation rather than host custom mode.
  .trigger_enable              = false,                                             // Pending built-in trigger flag, consumed on the next update after period wrap.
  .serialTrigger_enable        = false,                                             // Pending host-requested trigger, consumed in custom mode.
};



// // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // //
/*                                           Axon parameters                                            */

// The axon exports an independent digital spike signal and an analogue representation of displayed Vm.

struct Axon {
  uint8_t     pin_digital;                                                          // ESP32 GPIO for the digital axonal spike output.
  uint8_t     pin_analog;                                                           // MCP4922 DAC channel for the analogue Vm output.
  float       Vm;                                                                   // Stored analogue-output representation field; distinct from the neuron model state.
  float       Vm_range;                                                             // Reciprocal of the configured analogue voltage span (1/mV), computed at initialisation.
  float       norm;                                                                 // Normalised displayed Vm used to calculate the DAC code (nominally 0 to 1).
  uint16_t    dacVal;                                                               // Quantised analogue Vm DAC code (0 to 4095).
};

inline Axon axon{
  .pin_digital                 = pins.gpio.axon_d,                                  // ESP32 GPIO for the digital axonal spike output.
  .pin_analog                  = pins.dac.axon_a,                                   // MCP4922 DAC channel for the analogue Vm output.
  .Vm                          = 0.0f,                                              // Stored analogue-output representation field; distinct from the neuron model state.
  .Vm_range                    = 1.0f / (neuron.Vm_max - neuron.Vm_min),            // Initial mapping gain from the voltage endpoints; not recomputed by this declaration.
  .norm                        = 0.0f,                                              // Normalised displayed Vm used to calculate the DAC code (nominally 0 to 1).
  .dacVal                      = 0                                                  // Quantised analogue Vm DAC code (0 to 4095).
};



// // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // //
/*                                         Linear range mapping                                         */

// Map x from an input interval to an output interval using floating-point linear interpolation.
// The function does not clamp the result or guard against identical input endpoints; callers must supply a valid span.

inline float mapfloat(float x, float in_min, float in_max, float out_min, float out_max)
{
  return (float)(x - in_min) * (out_max - out_min) / (float)(in_max - in_min) + out_min;// Scale the relative input position and add the lower output endpoint.
}
