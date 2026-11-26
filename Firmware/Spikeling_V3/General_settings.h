/* SPDX-License-Identifier: GPL-3.0-or-later */
/* ========================================================================================================

  Spikeling V3.0 – General_settings.h
  ---------------------------------------------------------------------------------------------------------
    Project      : Spikeling
    Repository   : https://github.com/OpenSourceNeuro/Spikeling
    File         : General_settings.h
    Board        : ESP32-S3-WROOM-1
    License      : GPL-3.0-or-later

  Description  :
    Shared model timing, protocol definitions, neuronal state and input parameters.
  ---------------------------------------------------------------------------------------------------------
  Existing implementation and contributor attribution retained from the source firmware.
  ====================================================================================================== */

#pragma once

// // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // //
/*                                   Libraries and firmware modules                                   */

#include <cstdint>
#include <Arduino.h>                                        // Arduino clock, types and hardware API.
#include <cmath>
#include "VoltageClamp_functions.h"                         // Passive / active VC solvers and guarded diagnostics
#include "Pharmacology_functions.h"                         // Intrinsic and synaptic pharmacology, including release
#include "STP_functions.h"                                  // Independent per-synapse event plasticity
#include "Izhikevich_parameters.h"
#include <Gaussian.h>                                       // Gaussian Library by Ivan Seidel                           https://github.com/ivanseidel/Gaussian
#include "Hardware_settings.h"                             // ADC/DAC configuration and physical pin mapping.
#include "Potentiometer_functions.h"                       // Per-input filter types and physical knob state.

// // // // // // // // // // // // // // // // // // // // // // // //
/*                              Timing                               */

struct Timing {
  uint32_t current_us;
  uint32_t lastStep_us;
  uint32_t step_us;
};
inline Timing timing{
 .current_us  =  0,
 .lastStep_us =  0,
 .step_us     = 2000
};

inline void synchroniseModelClock() {
  timing.current_us = micros();
  timing.lastStep_us = timing.current_us;
}

// // // // // // // // // // // // // // // // // // // // // // // //
/*                        Serial parameters                          */

const float V_SCALE     = 100.0f;                           // 2 decimal places for voltages
const float I_SCALE     = 100.0f;                           // 2 decimal places for currents
const float SYN_V_SCALE = 100.0f;                           // 2 decimal places for voltages

struct SamplePacket {                                     // This struct must remain exactly 16 bytes (8 × int16_t), enforced by the static_assert below.
  int16_t v_q;                                              // v_out * V_SCALE -- v_q: int16_t, v_out in mV*0.01 => [-327.68, +327.67] V
  int16_t stim_state;                                       // Stim_State
  int16_t Itot_q;                                           // I_Total * I_SCALE
  int16_t syn1_vm_q;                                        // Syn1_Vm * SYN_V_SCALE
  int16_t Isyn1_q;                                          // I_Synapse1 * I_SCALE
  int16_t syn2_vm_q;                                        // Syn2_Vm * SYN_V_SCALE
  int16_t Isyn2_q;                                          // I_Synapse2 * I_SCALE
  int16_t trigger_q;                                        // Trigger
};

static_assert(sizeof(SamplePacket) == 16,"SamplePacket must remain 16 bytes (protocol compatibility)");

constexpr unsigned long BaudRate   = 500000;
inline bool stream_voltage_command = false;               // Extended VC telemetry is enabled by the desktop client.
inline SamplePacket pkt;                                    // Reusable 16-byte sample packet buffer for streaming data over serial

// // // // // // // // // // // // // // // // // // // // // // // //
/*                         Neuron parameters                         */

struct NeuronModel {
  // Dynamic state
  float   v;                                                // Voltage in Izhikevich model
  float   u;                                                // Recovery variable in Izhikevich model
  // Integration step
  float   dt_ms;                                            // Default 0.1. This is the "intended" refresh rate of the model.
  // Izhikevich parameters
  float   a;                                                // Time scale of recovery variable u. Smaller a gives slower recovery
  float   b;                                                // Recovery variable associated with u. greater b coules it more strongly 
  float   c;                                                // After spike reset value
  float   d;                                                // After spike reset of recovery variable
  float   v_rest;                                           // Membrane resting potential
  // Display thresholds
  float   Vm_min;                                           // Minimum voltage value the v variable from Izhikevich can take
  float   Vm_max;                                           // Maximum voltage value 
  float   Vm_spike;                                         // Voltage value above which the neuron will spike
  float   Vm_peak;                                          // Voltage peak value from which the v variable will start its recovery
  float   v_out;                                            // Displayed voltage 
  // Accumulated current
  float   total_current;                                    // Sum of all applied current to the neuron (I_IC, I_PD, I_Synapse1, I_Synapse2, I_Stim, I_Noise) 
  // Spike 
  bool    spike;                                            // Boolean used for registrating spike events
  uint8_t pin_spike;                                        // Hardware pin used to signal spikes (buzzer, etc.)
  // Selected model tracking
  int16_t selected_model;     // 0..19 for built-in presets, -1 for custom
  bool    custom_model;       // true when using NE a b c d
};

// Default neuron model preset
constexpr IzhikevichModel  defaultModel  = IzhikevichModel::TonicSpiking;
constexpr IzhikevichParams defaultParams = getIzhikevichParams(defaultModel);

inline NeuronModel neuron = {
  .v             = defaultParams.v_rest,                    // Start at resting potential
  .u             = 0.0f,
  .dt_ms         = 0.1f,
  .a             = defaultParams.a,
  .b             = defaultParams.b,
  .c             = defaultParams.c,
  .d             = defaultParams.d,
  .v_rest        = defaultParams.v_rest,
  .Vm_min        = -110.0f,
  .Vm_max        = 100.0f,
  .Vm_spike      = -30.0f,
  .Vm_peak       = 30.0f,
  .v_out         = 0.0f,
  .total_current = 0.0f,
  .spike         = false,  
  .pin_spike     = pins.gpio.spike,
  .selected_model = static_cast<int16_t>(defaultModel),
  .custom_model   = false
};

// // // // // // // // // // // // // // // // // // // // // // // //
/*                     Patch Clamp parameters                      */

// Clamp mode: "CurrentClamp" mimics classical I-clamp (command current, observe Vm).
// "VoltageClamp" selects the passive equivalent-circuit prototype in VoltageClamp.h.

enum class ClampMode : uint8_t { CurrentClamp = 0, VoltageClamp = 1 };
inline ClampMode clampMode = ClampMode::CurrentClamp;

struct PatchClamp{
  // --- Direct Patch Stimulus (external Patch jack) 
  uint8_t  pin;                                             // ADC pin for the Patch jack (external analog input)
  uint16_t input_value_raw;                                 // Raw ADC reading (0..4095)
  uint16_t input_value;                                     // Filtered ADC reading;
  float    input_value_f;                                   // Filter accumulator (float) 
  float    alpha_in;                                        // IIR alpha for Current-In filtering (0..1)
  float    input_scaling;                                   // Conversion factor from ADC counts -> engineering units (e.g., a.u./count or mV/count)
  float    current_input;                                   // Current-In contribution to injected current (a.u.). Used in CurrentClamp; often 0 in VoltageClamp.
  // --- Shared patch potentiometer (ADC1) 
  uint8_t  pot_pin;                                         // ADC pin for the Patch knob (front-panel control)                           
  PotFilter pot_filt;                                       // Filter state for Patch knob ADC (median + IIR + deadband)
  float    pot_centered;                                    // Baseline-centered Current-In ADC reading (counts).
  float    pot_value;
  float    pot_adj;            
  float    pot_scaling;                                     // Current-clamp knob scaling (a.u. per count after deadzone) 
  float    denom;                                           // Effective half-range after deadzone removal (counts)
  float    frac;                                            // Normalized knob position in [-1..+1]
  // --- Current clamp command (I-clamp style)
  float    current_clamp;                                   // Command injected current (a.u.) from knob or host (I-clamp style)
  float    i_current;                                       // Final injected current
  float    current_in_zero;                                 // Baseline estimate of Current-In ADC (counts). Updated slowly when stimulus output is OFF.
  bool     current_in_ready;           // True only after Current-In has acquired a valid zero level
  uint16_t current_in_stable_count;    // Counts stable samples during autozero acquisition
  uint16_t current_in_prev_value;      // Previous filtered Current-In ADC value
  float    current_in_candidate_zero;  // Candidate zero during autozero acquisition
  // --- Voltage clamp command (V-clamp style)
  float    v_hold;                                          // Holding potential command (mV) (baseline)
  float    v_cmd;                                           // Total command voltage (mV): typically v_cmd = v_hold + v_step
  float    v_cmd_span;                                      // Knob span around v_rest: v_hold = v_rest + frac*v_cmd_span (mV)
  float    v_step;                                          // Voltage step added to hold during protocols (mV)
  float    v_step_max;                                      // Max |v_step| mapped from full-scale stimulus input (mV)
  float    i_command;                                       // Final command/injected current
  float    magnitude;
  // --- Legacy PI fields retained for now; unused by the passive VC backend
  float    Kp;                                              // Proportional gain (a.u. per mV error)
  float    Ki;                                              // Integral gain (a.u. per (mV*ms)) if dt is in ms
  float    e_int;                                           // Integrated voltage error (mV*ms)
  float    I_clamp;                                         // Recorded interval-average clamp current (nA) in passive VC
  float    I_min;                                           // Compliance min (a.u.): clamp cannot inject below this
  float    I_max;                                           // Compliance max (a.u.): clamp cannot inject above this
  // --- GUI output
  float    I_for_gui;                                       // Current value reported to the GUI 
};
inline PatchClamp patch{
  .pin                = pins.adc1.current_in,
  .input_value_raw    = 0,
  .input_value        = 0,   
  .input_value_f      = 0.0f,
  .alpha_in           = 0.25f,                     
  .input_scaling      = 0.1f,
  .current_input      = 0.0f,
  .pot_pin            = pins.adc1.current_in_pot,
  .pot_centered       = 0.0f, 
  .pot_value          = 0.0f,
  .pot_adj            = 0.0f,
  .pot_scaling        = 1.0f / (bits12/200.0f), 
  .denom              = 0.0f,
  .frac               = 0.0f,
  .current_clamp      = 0.0f,
  .i_current          = 0.0f,
  .current_in_zero           = 0.0f,
  .current_in_ready          = false,
  .current_in_stable_count   = 0,
  .current_in_prev_value     = 0,
  .current_in_candidate_zero = 0.0f,
  .v_hold             = -70.0f,
  .v_cmd              = defaultParams.v_rest,             
  .v_cmd_span         = 70.0f,                             
  .v_step             = 0.0f,
  .v_step_max         = 70.0f,  
  .i_command          = 0.0f,
  .magnitude          = 0.0f,   
  .Kp                 = 7.5f,                             
  .Ki                 = 0.10f,
  .e_int              = 0.0f,
  .I_clamp            = 0.0f,
  .I_min              = -200.0f,
  .I_max              = 300.0f,
  .I_for_gui          = 0.0f
};

struct Integrator {
  float e;                                                  // Error computation: Defined as command minus measured: e = v_cmd - v_meas
  float p;                                                  // Proportional term (instantaneous response): p = Kp * e
  float i_hold;                                             // Integral term I = Ki * e_int_candidate (Ki in [uA/(mV*ms)] so I is [uA])
  float i_final;
  float out_unsat_hold;                                     // Unsaturated PI output [uA]
  float out_unsat;
  float out_sat;                                            // Apply compliance (saturation) limits. This emulates the fact that the clamp amplifier cannot inject infinite current. I_min/I_max are the current compliance rails in [uA].
  bool  saturated_high;                                     // Anti-windup saturation high
  bool  saturated_low;                                      // Anti-windup saturation low
  bool  allow_integrate;
};
inline Integrator pi {
  .e                      = 0.0f,
  .p                      = 0.0f,
  .i_hold                 = 0.0f,
  .i_final                = 0.0f,
  .out_unsat_hold         = 0.0f,
  .out_unsat              = 0.0f,
  .out_sat                = 0.0f,
  .saturated_high         = false,
  .saturated_low          = false,
  .allow_integrate        = false
};

// Passive VC is independent of the Izhikevich state and shared input generators.
inline vc::Runtime voltageClamp;

// // // // // // // // // // // // // // // // // // // // // // // //
/*                         Noise parameters                          */

struct NoiseGenerator {
  uint8_t   pot_pin;                                        // ADC pin for the Noise knob (front-panel control)
  PotFilter pot_filt;                                       // Filter state for Noise knob ADC (median + IIR + deadband)
  int16_t   pot_value;                                      // Raw ADC reading (0..4095)
  float     pot_scaling;                                    // Amplitude scale factor in (amp_units per ADC count after offset)
  float     amp;                                            // Noise amplitude in engineering units                   
  bool      gui_amplitude_enabled;                          // Generate noise from a GUI level instead of holding a legacy serial sample.
  float     gui_amp;                                        // GUI noise level; standard deviation is gui_amp * sigma_per_amp.
  float     current;                                        // Noise Input current. This is the value added into I_total.
  float     mean;                                           // Gaussian mean of the noise current (same units as current), typically 0.
  float     sigma;                                          // Gaussian standard deviation (same units as current)
  float     sigma_per_amp;                                  // Mapping from amplitude -> sigma. Example: 0.5 means sigma = amp/2.
  float     kSigmaUpdateEps;                                // Threshold for updating RNG parameters (sigma units). Prevents reconfiguring dist on tiny knob jitter.
  float     newSigma;                                       // Current Standard deviation
  float     var;                                            // Gaussian variance = sigma^2 (units: current^2)
  Gaussian  dist;                                           // Gaussian RNG/distribution object (mean, variance). 
};
inline NoiseGenerator noise{
  .pot_pin         = pins.adc2.noise_pot,
  .pot_value       = 0,
  .pot_scaling     = 1.0f / (bits12/25.0f),                            
  .amp             = 0.0f,
  .gui_amplitude_enabled = false,   // Start with the existing physical-knob control.
  .gui_amp               = 0.0f,    // GUI noise level: 0–100% of the physical knob's maximum amplitude.
  .current         = 0.0f,
  .mean            = 0.0f,                                     
  .sigma           = 0.0f,
  .sigma_per_amp   = 0.5f,
  .kSigmaUpdateEps = 1e-3f, 
  .newSigma        = 0.0f,
  .var             = 0.0f,
  .dist            = Gaussian(0.0f, 0.0f)                     
};

// // // // // // // // // // // // // // // // // // // // // // // //
/*                      PhotoDiode parameters                        */

struct Photodiode {
  // --- Hardware 
  uint8_t  pin;                                             // ADC pin for photodiode sensor input (raw light signal)
  uint8_t  pot_pin;                                         // ADC pin for photodiode gain pot (bipolar, centered)
  PotFilter pot_filt;                                       // Filter state for PD gain pot ADC (median + IIR + deadband)
  // --- Gain pot / control
  int16_t  pot_value;                                       // Raw ADC reading (0..4095)
  float    pot_scaling;                                     // Gain-units-per-count
  float    gain;                                            // Photodiode gain applied to averaged sensor signal (dimensionless)
  // --- Adaptive gain (photoreceptor-style adaptation)
  float    amp;                                             // Adaptive amplitude / gain state (dimensionless). Multiplies the photodiode-driven current
  // --- Raw readings + moving average (ring buffer)
  uint16_t raw;
  uint16_t adc;
  uint16_t value;                                           // Latest raw photodiode ADC reading
  int      values[10] = {0};                                // Ring buffer (fixed length = 10)
  uint8_t  counter;                                         // Ring-buffer index [0..windowN-1]
  uint8_t  windowN;                                         // Window length in samples (<= 10)
  float    invWindowN;                                      // 1.0f / windowN
  int32_t  sum;                                             // Sum of samples currently in ring buffer
  float    average;                                         // Moving-average photodiode reading
  // --- Current generation
    // --- Current generation (Option B: explicit normalization)
  float    dark_counts;                                     // Baseline (dark) ADC level in counts (measured at boot)
  float    full_counts;                                     // Counts above dark that correspond to "full light" (normalization denominator)
  float    I_full;                                          // Injected current at full light when gain=1 and amp=1 (model current units)
  float    eff;                                             // Effective light signal in ADC counts after removing the dark baseline.
  float    norm;                                            // Normalized light level in the range 0…1.
  float    denom;                                           // Normalization denominator
  float    current;                                         // Photodiode-driven injected current added into I_total
  // --- Adaptation dynamics
  float    decay;                                           // Decay rate for amp per tick
  float    ampMin;                                          // Minimum allowed amp (prevents gain collapsing to zero)
  float    recovery;                                        // Recovery rate pushing amp back toward 1.0
  int      polarity;                                        // Sign derived from gain (+1 if gain>=0 else -1)
  // --- Control flags
  bool     decay_enable;                                    // Photodiode Decay Flag
  bool     recovery_enable;                                 // Photodiode Recovery Flag
};
inline Photodiode PD = {
    .pin             = pins.adc1.pd,
    .pot_pin         = pins.adc1.pd_pot,
    .pot_value       = 0,
    .pot_scaling     = 1 / (bits12/25.0f),                      
    .gain            = 0.0f,
    .amp             = 1.0f,
    .raw             = 0,
    .adc             = 0,
    .value           = 0,
    .counter         = 0,
    .windowN         = 10,
    .invWindowN      = 0.1f,     
    .sum             = 0,
    .average         = 0.0f,
    .dark_counts     = 0.0f,                               // Will be calibrated in setup()
    .full_counts     = 400.0f,                             // Set to (bright_counts - dark_counts) for your "100% light" reference
    .I_full          = 10.0f,                              // Injected current at full light (gain=1, amp=1). Tune this.
    .eff             = 0.0f,
    .norm            = 0.0f,
    .denom           = 0.0f,
    .current         = 0.0f,
    .decay           = 0.001f,
    .ampMin          = 0.0f,                              
    .recovery        = 0.025f,
    .polarity        = 1,
    .decay_enable    = true,
    .recovery_enable = true
};

// // // // // // // // // // // // // // // // // // // // // // // //
/*                        Synapse parameters                         */

struct Synapse {
  // --- Hardware
  uint8_t  pin_digital;                                     // Digital spike/trigger input (TTL) from presynaptic source
  uint8_t  pin_analog;                                      // Analog Vm input (ADC) from presynaptic source (optional, for display/monitoring)
  uint8_t  pot_pin;                                         // ADC pin for the Synapse knobs (front-panel control) 
  uint16_t pot_raw;
  uint16_t pot_raw_filter;
  PotFilter pot_filt;                                       // Filter state for Synapse gain pot ADC (median + IIR + deadband)
  // --- Gain (synaptic weight)
  float    gain;                                            // Synaptic event amplitude (current increment per spike). Sign can encode excitation/inhibition.
  float    event_gain;                                      // Signed event gain AFTER one STP update, BEFORE pharmacological release; zero on non-event ticks.
  STPState stp;                                             // Independent event-driven short-term plasticity state; retains history in both clamp modes.
  int16_t  pot_value;                                       // Raw ADC reading (0..4095)
  float    pot_scaling;                                     // Counts-per-gain-unit
  // --- State
  uint8_t  spikeState;                                      // Last read digital level 
  uint8_t  lastSpikeState;                                  // For edge detection of digital spike input
  bool     risingEdge;                                      // Edge detection bool
  float    current;                                         // Synaptic current state (uA). Decays exponentially each tick.
  float    decay;                                           // Per-tick decay factor in (0..1). Closer to 1 = slower decay.
  float    defaultdecay;
  float    Vm;                                              // Mapped presynaptic Vm in internal model units (mV)
  uint16_t Vm_input;                                        // Raw ADC reading (counts) for presynaptic Vm
  // --- ADC calibration for Vm mapping
  float analogOffsetLow;                                    // ADC count corresponding to "low" reference in mapfloat 
  float analogOffsetHigh;                                   // ADC count offset for high-end reference in mapfloat
  // --- Control flags
  bool  use_syn_pot;
  bool  decay_enable;                                       // Activate GUI decay input
};
inline Synapse syn1 = {
  .pin_digital      = pins.gpio.syn1_d,
  .pin_analog       = pins.adc1.syn1_a,
  .pot_pin          = pins.adc1.syn1_pot,
  .pot_raw          = 0,
  .pot_raw_filter   = 0,
  .gain             = 0,
  .event_gain       = 0.0f,                                // No presynaptic event pending at boot
  .pot_value        = 0,
  .pot_scaling       = 1 / (bits12/50.0f),
  .spikeState       = LOW,
  .lastSpikeState   = LOW,
  .risingEdge       = false,
  .current          = 0.0f,
  .decay            = 0.995f,
  .defaultdecay     = 0.995f,
  .Vm               = 0.0f,
  .Vm_input         = 0,
  .analogOffsetLow  = 0.0f,
  .analogOffsetHigh = 0.0f,
  .use_syn_pot      = true,
  .decay_enable     = true
};
inline Synapse syn2 = {
  .pin_digital      = pins.gpio.syn2_d,
  .pin_analog       = pins.adc1.syn2_a,
  .pot_pin          = pins.adc1.syn2_pot,
  .gain             = 0,
  .event_gain       = 0.0f,                                // No presynaptic event pending at boot
  .pot_value        = 0,
  .pot_scaling      = 1 / (bits12/50.0f),
  .spikeState       = LOW,
  .current          = 0.0f,
  .decay            = 0.990f,
  .defaultdecay     = 0.990f,
  .Vm               = 0.0f,
  .Vm_input         = 0, 
  .analogOffsetLow  = 0.0f,
  .analogOffsetHigh = 0.0f,
  .use_syn_pot      = true,
  .decay_enable     = true
};

// // // // // // // // // // // // // // // // // // // // // // // //
/*                        Stimuli parameters                         */

struct Stimulus {
  // --- Hardware
  int     pin_stim_light;                                   // PWM output pin driving the stimulus LED
  int     pin_stim_current;                                 // DAC output pin driving the stimulus-out analog (loopback to Current-In)
  int     pin_strPot;                                       // ADC pin for stimulus strength pot
  int     pin_freqPot;                                      // ADC pin for stimulus frequency pot
  PotFilter strPot_filt;                                     // Filter state for stimulus strength pot
  PotFilter freqPot_filt;                                    // Filter state for stimulus frequency pot
  // --- Strength pot acquisition + mapping
  int     strPot_raw;                                       // Raw ADC reading for strength pot (0..4095)
  int     strPot;                                           // Filtered ADC reading;
  float   strPot_f;                                         // Filter accumulator for strength ADC.
  int     strPot_centered;                                  //Centered strength pot counts: strPot - half_range (≈ -2048…+2047).
  int     strPot_adj;                                       //Dead-zone–adjusted strength value (centered with ±offset removed). 
  float   str_digitalMap;                                   // Scale: ADC-centered counts -> str_digital units (e.g., percent -100..+100)
  int16_t str_digital;                                      // Signed digital strength command (e.g., -100..+100). Negative -> LED off
  float   str_analogMap;                                    // Scale: ADC counts -> str_analog units (e.g., -100..+100 after offset)
  int16_t str_analog;                                       // Signed analog strength command (e.g., -100..+100). Sign used for polarity
  int     str_analog_min;                                   // Dead-zone threshold for analog polarity detection (prevents jitter)
  // --- Frequency pot acquisition + mapping
  int     freqPot_raw;                                      // Raw ADC reading for frequency pot (0..4095)
  int     freqPot;                                          // Filtered ADC reading;
  float   freqPot_f;                                        // Filter accumulator for frequency ADC.
  int     freqPot_centered;                                 // Centered frequency pot counts: freqPot - half_range.
  int     freqPot_adj;                                      // Dead-zone–adjusted centered frequency.
  int     freq;                                             // Signed frequency modifier (mapped units; used to compute steps/period)
  // --- Polarity
  float   sign;                                             // Stimulus polarity
  float   denom;
  float   freq_map_full;
  // Custom command conditioning (host/serial smoothing + deadband)
  int     cmd_in;                                           // Latest raw custom command (copy of value_custom)
  int     cmd_hold;                                         // Held command after deadband (prevents +/-1 LSB chatter)
  float   cmd_f;                                            // IIR filtered command (float accumulator)
  int     cmd;                                              // Final filtered command (rounded to int)
  int     cmd_abs;                                          // Absolute value of cmd (magnitude)
  bool    custom_active;                                    // True when cmd magnitude exceeds dead-zone threshold
  int     cmd_deadband;                                     // Deadband threshold in LSB (0 disables deadband)
  float   cmd_alpha;                                        // IIR alpha in [0..1] (1.0 disables smoothing)
  // -- Output amplitudes (pre-gating)
  int     value_digital;                                    // PWM amplitude command before duty-cycle gating (0..ledc_Max)
  int     value_analog;                                     // DAC amplitude command before duty-cycle gating (0..dac_max)
  int     value_custom;                                     // Custom stimulus command from host/serial (signed; sign = polarity)
  float   current_scaling;                                  // Scale factor mapping analog strength units -> DAC counts
  int     amp;
  // -- Duty-cycle waveform state (pot mode)
  int     counter;                                          // Tick counter within stimulus period
  int     steps;                                            // Period length in ticks (full period). ON phase uses steps/2.
  int     dutyCycle;                                        // Base period (ticks) before applying freq modifier
  int     dutyCycle_Min;                                    // Minimum allowed period (ticks)
  float   steps_f;                                          // Period length in float format
  float   state;                                            // “Stim active” indicator for telemetry (0 = OFF; nonzero = ON, may encode sign)
  int     trigger;                                          // One-tick pulse marking start of each stimulus period (for logging)
  int     pwm;                                              // Phase-gated PWM output actually written this tick
  int     dac;                                              // Phase-gated DAC output actually written this tick
  uint16_t dacVal;                                          // 12-bit DAC code [0..dac_max] (MCP4922 => 0..4095)
  // --- Control flags
  bool    custom_disable;                                   // true => custom stimulus ON  (host/serial uses value_custom) / false => custom stimulus OFF (pot mode)
  bool    trigger_enable;                                   // Internal “pending trigger” flag (can be replaced by (counter==0))
  bool    serialTrigger_enable;                             // Host-requested trigger pulse (used in custom mode)
};
inline Stimulus stim{
  .pin_stim_light       = pins.gpio.stim_d,
  .pin_stim_current     = pins.dac.stim_a,
  .pin_strPot           = pins.adc2.stim_str_pot,
  .pin_freqPot          = pins.adc2.stim_freq_pot,
  .strPot_raw           = 0,
  .strPot               = 0,
  .strPot_f             = bits12 * 0.5f,
  .strPot_centered      = 0,
  .strPot_adj           = 0,
  .str_digitalMap       = 100.0f / ((bits12 / 2) - pot.offset),
  .str_digital          = 0,
  .str_analogMap        = 100.0f / ((bits12 / 2) - pot.offset),
  .str_analog           = 0,
  .str_analog_min       = 5,
  .freqPot_raw          = 0,
  .freqPot              = 0,
  .freqPot_f            = bits12 * 0.5f,
  .freqPot_centered     = 0,
  .freqPot_adj          = 0,
  .freq                 = 0,           
  .sign                 = 0.0f,
  .denom                = 0.0f,
  .freq_map_full        = 0.0f,
  .cmd_in               = 0,
  .cmd_hold             = 0,
  .cmd_f                = 0.0f,
  .cmd                  = 0,
  .cmd_abs              = 0,
  .custom_active        = false,
  .cmd_deadband         = 2,          // Equivalent to kCmdDeadband
  .cmd_alpha            = 0.25f,      // Equivalent to kCmdAlpha
  .value_digital        = 0,                              
  .value_analog         = 0,                              
  .value_custom         = 0,
  .current_scaling      = (float)stim_dac_span / 100.0f,
  .amp                  = 0,                     
  .counter              = 0,                              
  .steps                = 0,                              
  .dutyCycle            = 500,                            
  .dutyCycle_Min        = 10,                             
  .steps_f              = 0.0f,
  .state                = 0.0f,                             
  .trigger              = 0,
  .pwm                  = 0,
  .dac                  = 0,
  .dacVal               = 0,
  .custom_disable       = true,
  .trigger_enable       = false,
  .serialTrigger_enable = false,
};

// // // // // // // // // // // // // // // // // // // // // // // //
/*                         Axon parameters                           */

struct Axon {
  // --- Hardware
  uint8_t  pin_digital;                                     // TTL "spike out" pin (axon digital output)
  uint8_t  pin_analog;                                      // DAC "Vm out" pin (axon analog output) 
  // --- Output state
  float    Vm;                                              // Store the *analog output representation*
  // --- DAC mapping helpers
  float    Vm_range;                                        // Precomputed 1/(Vm_max - Vm_min) for mapping v_out -> normalized [0..1]
  float    norm;                                            // Working variable: normalized v_out in [0..1] before quantization
  uint16_t dacVal;                                          // Quantized 12-bit DAC code written to pin_analog (0..dac_max)
}; 
inline Axon axon{
  .pin_digital  = pins.gpio.axon_d,
  .pin_analog   = pins.dac.axon_a,
  .Vm           = 0.0f,
  .Vm_range     = 1.0f / (neuron.Vm_max - neuron.Vm_min),
  .norm         = 0.0f,
  .dacVal       = 0
};

// // // // // // // // // // // // // // // // // // // // // // // //
/*                          mapfloat helper                          */

inline float mapfloat(float x, float in_min, float in_max, float out_min, float out_max)
{
  return (float)(x - in_min) * (out_max - out_min) / (float)(in_max - in_min) + out_min;
}
