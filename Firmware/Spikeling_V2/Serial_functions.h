/** @file Serial_functions.h
 * @brief UART ASCII command dispatcher and solicited binary status responses.
 * Commands are serviced synchronously within a scheduled model update, before
 * physical inputs and the solver. Parameter ownership and values are separate;
 * releasing an override does not itself sample the physical control.
 * Malformed/unknown commands are silent. VC rejection may update command_ok;
 * read-only queries may update transport counters but not scientific state.
 * There is no general command acknowledgement or transaction spanning commands.
 */
#pragma once     

#include "General_settings.h"                              // Shared runtime and protocol state.
#include "Serial_validation.h"  // Supported command argument domains.
#include "Telemetry_transport.h"
#include "Transport_functions.h"
#include "SpikeIO_functions.h"
#include "Telemetry_protocol.h"  // Shared telemetry scales and protocol state.
#include "Indicator_functions.h"                           // LED and buzzer serial controls.
#include "Clamp_functions.h"                               // Current/voltage clamp mode transitions.
#include <SerialCommand.h>                                  // SerialCommand Library by Shyd (based on Steven Cogswell)  https://github.com/shyd/Arduino-SerialCommand
#include <math.h>                                        // Reject NaN and non-finite serial values
#include <errno.h>                                       // Detect numerical overflow while parsing
#include <limits.h>                                      // Bounds-check integer arguments
#include <stdlib.h>                                      // strtof / strtol are strict token parsers


inline SerialCommand SCmd;

// The PH and VC command families are integrated here; SerialFunctions() registers all handlers.





/* Parse an entire floating-point argument; never treat malformed tokens as zero.
   Input/output: next ASCII parameter and floating result, in the receiving command's units.
   Rejected commands preserve their previous settings; extra tokens are checked by callers. */
static inline bool parseFloatToken(const char *arg, float &out) {
  if (!arg || !*arg) return false;                     // Missing and empty arguments are invalid.
  errno = 0;                                          // Clear the previous numeric conversion status.
  char *end = nullptr;                                // Capture any unconsumed suffix.
  const float parsed = strtof(arg, &end);              // Convert a complete finite token using strtof syntax.
  if (errno == ERANGE || end == arg || *end || !isfinite(parsed)) return false; // Reject overflow, suffixes and NaN/Inf.
  out = parsed;                                       // Commit the checked result only after validation.
  return true;
}

// Read and validate one floating-point argument from the serial command.
static inline bool readNextFloat(float &out) {
  return parseFloatToken(SCmd.next(), out);
}

/* Parse one complete signed integer without atoi's silent zero-on-error behaviour.
   Input/output: command token and int; returns false on overflow or a non-integral token. */
static inline bool readNextInt(int &out) {
  char *arg = SCmd.next();                             // Receive exactly one ASCII argument.
  if (!arg || !*arg) return false;                      // Do not interpret missing arguments as zero.
  errno = 0;                                           // Clear conversion error status.
  char *end = nullptr;                                 // Detect trailing text or decimal fractions.
  const long parsed = strtol(arg, &end, 10);            // Convert signed base-ten integer.
  if (errno == ERANGE || end == arg || *end || parsed < INT_MIN || parsed > INT_MAX) return false; // Reject malformed/out-of-range input.
  out = static_cast<int>(parsed);                      // Commit only the validated integer.
  return true;
}






/* ================= Original validated module: Pharmacology_serial.h ================= */
/* SPDX-License-Identifier: GPL-3.0-or-later */
/* ========================================================================================================
  Spikeling V3 - Validated optional pharmacology serial commands
  ---------------------------------------------------------------------------------------------------------
  Integrated into this header after SCmd and the shared runtime declarations.
  All PH commands are silent: no diagnostic text is interleaved with binary samples.
  Only valid complete argument lists can change live settings; invalid commands do nothing.
  Syntax is documented in docs/SERIAL_COMMANDS.md; this module never changes legacy commands.
  (c) 2026 Open Source Neuro contributors. GPL-3.0-or-later.
  ====================================================================================================== */
#include <stdlib.h>
#include <string.h>
#include <errno.h>
/* Parse one complete strtof argument, rejecting NaN, infinity, suffixes and missing arguments.
   Input/output: float result; output: success. Called only inside the PH command dispatcher. */
inline bool pharmNextFloat(float &v) {
  char *arg = SCmd.next();
  if (!arg || !*arg) return false;
  errno = 0;
  char *end = nullptr;
  const float candidate = strtof(arg, &end);
  if (errno == ERANGE || end == arg || *end || !isfinite(candidate)) return false;
  v = candidate;
  return true;
}

/* Parse one signed decimal integer with complete-string validation and no wrap-around.
   Input/output: long; output success. Used for booleans, receptor/mode indices and site counts. */
inline bool pharmNextInt(long &v) {
  char *arg = SCmd.next();
  if (!arg || !*arg) return false;
  errno = 0;
  char *end = nullptr;
  const long candidate = strtol(arg, &end, 10);
  if (errno == ERANGE || end == arg || *end) return false;
  v = candidate;
  return true;
}

/* Parse uint32 seed without losing the low bits through float conversion.
   Input/output: 32-bit seed. Missing or out-of-range values leave the existing seed unchanged. */
inline bool pharmNextSeed(uint32_t &seed) {
  char *arg = SCmd.next();
  if (!arg || !*arg || *arg == '-') return false;
  errno = 0;
  char *end = nullptr;
  const unsigned long candidate = strtoul(arg, &end, 10);
  if (errno == ERANGE || end == arg || *end || candidate > 4294967295UL) return false;
  seed = (uint32_t)candidate;
  return true;
}

/* Reject trailing tokens to avoid accepting misspelt or partially transmitted commands.
   Called only after all expected arguments have been parsed into temporary variables. */
inline bool pharmNoMoreArgs() { return SCmd.next() == nullptr; }

/* Apply a change in the optional PH command family, leaving legacy commands unmodified.
   PH E 0|1: global enable. PH D index concentration: drug in predefined units.
   PH M 0|1: current/conductance. PH R syn 0|1|2: manual legacy/AMPA/GABA-A; 3: automatic polarity.
   PH N 0|1: NMDA; PH G value: E_GABA in mV; PH C 0|1: presyn CaV2.2.
   PH F syn fraction: CaV2.2 fraction; PH L syn 0|1: release mode.
   PH S syn N: sites 1..128; PH P syn p0: probability in (0,1]; PH Z seed: RNG.
   PH X: reset numerical pharmacology and synaptic states without changing user configuration.
   The syn argument is 1 or 2, not zero-based; every argument is checked before mutation.
   All commands remain silent to preserve uninterrupted binary sample packet parsing. */
inline void PharmSerialCommand() {
  char *operation = SCmd.next();
  if (!operation || !*operation || operation[1]) return;
  const char op = operation[0];
  float value;
  long a, b;
  uint32_t seed;
  switch (op) {
    case 'E':
      if (!pharmNextInt(a) || (a != 0 && a != 1) || !pharmNoMoreArgs()) return;
      if (a && !pharmacology.enabled) {
        pharmResetIntrinsic(neuron.v);                             // Initialise auxiliary states at current voltage.
        pharmAdoptLegacyCurrents(syn1.current, syn2.current);     // Adopt legacy tails in current mode; conductance mode starts at zero.
      }
      pharmacology.enabled = a == 1;
      return;
    case 'D':
      if (!pharmNextInt(a) || !pharmNextFloat(value) || !pharmNoMoreArgs()) return;
      if (a < 0 || a > 7) return;
      pharmSetDrug(uint8_t(a), value);                          // Concentration -> cached blockade, with range checking.
      return;
    case 'M':
      if (!pharmNextInt(a) || (a != 0 && a != 1) || !pharmNoMoreArgs()) return;
      if (pharmacology.mode != PharmSynapseMode(a)) {
        pharmacology.mode = PharmSynapseMode(a);
        if (a == 0) pharmacology.nmda_enabled = false;       // NMDA is unavailable in current-based mode.
        pharmResetSynapses();                                   // Explicit mode changes never reinterpret old activation.
      }
      return;
    case 'R':
      if (!pharmNextInt(a) || !pharmNextInt(b) || !pharmNoMoreArgs()) return;
      if (a < 1 || a > 2 || b < 0 || b > 3) return;             // Require Synapse 1/2 and a supported receptor or automatic-mode index.
      if (b == 3) {                                             // PH R synapse 3: return control to effective-gain polarity.
        pharmacology.syn[a-1].auto_receptor = true;              // Restore automatic identity tracking for this synapse.
        return;                                                 // The next model loop reads the latest knob/GUI gain before synchronising.
      }
      pharmacology.syn[a-1].auto_receptor = false;               // PH R synapse 0/1/2: legacy explicit receptor override.
      if (pharmacology.syn[a-1].receptor != PharmReceptor(b)) {   // Avoid unnecessary resets when manual identity is unchanged.
        pharmacology.syn[a-1].receptor = PharmReceptor(b);       // Commit the explicitly requested receptor identity.
        pharmResetSynapse(uint8_t(a-1));                       // Clear only this synapse's incompatible current/conductance tails.
      }
      return;
    case 'N':
      if (!pharmNextInt(a) || (a != 0 && a != 1) || !pharmNoMoreArgs()) return;
      if (a && pharmacology.mode != PharmSynapseMode::Conductance) return;
      pharmacology.nmda_enabled = a == 1;
      return;
    case 'G':
      if (!pharmNextFloat(value) || !pharmNoMoreArgs()) return;
      if (value < -110.0f || value > 30.0f) return;
      pharmacology.e_gaba = value;                              // Advanced shunting/depolarising GABA demonstrations.
      return;
    case 'C':
      if (!pharmNextInt(a) || (a != 0 && a != 1) || !pharmNoMoreArgs()) return;
      pharmacology.presyn_enabled = a == 1;
      return;
    case 'F':
      if (!pharmNextInt(a) || !pharmNextFloat(value) || !pharmNoMoreArgs()) return;
      if (a < 1 || a > 2 || value < 0.0f || value > 1.0f) return;
      pharmacology.syn[a-1].ntype_fraction = value;
      return;
    case 'L':
      if (!pharmNextInt(a) || !pharmNextInt(b) || !pharmNoMoreArgs()) return;
      if (a < 1 || a > 2 || b < 0 || b > 1) return;
      pharmacology.syn[a-1].release_mode = PharmReleaseMode(b);
      return;
    case 'S':
      if (!pharmNextInt(a) || !pharmNextInt(b) || !pharmNoMoreArgs()) return;
      if (a < 1 || a > 2 || b < 1 || b > 128) return;
      pharmacology.syn[a-1].sites = uint8_t(b);
      return;
    case 'P':
      if (!pharmNextInt(a) || !pharmNextFloat(value) || !pharmNoMoreArgs()) return;
      if (a < 1 || a > 2 || value <= 0.0f || value > 1.0f) return;
      pharmacology.syn[a-1].p0 = value;                          // Preserve baseline normalisation when future STP changes p.
      return;
    case 'Z':
      if (!pharmNextSeed(seed) || !pharmNoMoreArgs()) return;
      pharmSeed(seed);                                           // Seed command intentionally restarts BOTH RNG streams.
      return;
    case 'X':
      if (!pharmNoMoreArgs()) return;
      pharmResetIntrinsic(neuron.v);
      pharmResetSynapses();
      syn1.current = 0.0f; syn2.current = 0.0f;                 // Explicit reset also clears original current states.
      pharmSeed(pharmacology.seed);                            // Deterministic reset reruns same stochastic sequences.
      return;
    default: return;
  }
}



/* Return an on-demand binary receptor-status frame without corrupting normal AA 55 packets.
   Command: PHS ? or PHS2 ? (no other operands). AA 59 v1 uses XOR, no request ID.
   Status is interleaved with binary scientific samples.
   UART FIFO admission is capacity-checked; failed requests may be retried by GUI.
   This is read-only and does not change receptor configuration, membrane or drug state. */
inline void PharmStatusSerialCommand() {
  char *operation = SCmd.next();                           // Read the single diagnostic operation token.
  if (!operation || strcmp(operation, "?") != 0 || SCmd.next() != nullptr) return; // Reject malformed, missing and extra arguments.
  uint8_t frame[11];                                        // Allocate one small fixed-size status record on the stack.
  pharmEncodeReceptorStatus(frame, syn1.gain, syn2.gain, syn1.gain_source == ControlSource::Physical, syn2.gain_source == ControlSource::Physical); // Encode the last completed effective-gain sample.
  telemetry_transport::submitStatus(board_transport::port, frame);
}


/* ================= Original validated module: VoltageClamp_commands.h ================= */
/* SPDX-License-Identifier: GPL-3.0-or-later */
// Integrated VC handlers use the same SCmd token stream. Keep command lengths
// compatible with the configured SerialCommand library buffer; no text replies.
#include <cstdlib>

inline bool vcReadFloat(float& value) {
  char* token = SCmd.next();
  if (!token) return false;
  errno = 0;                                           // Clear numeric overflow status before conversion.
  char* end = nullptr;                                 // Detect invalid suffixes and incomplete numbers.
  const float candidate = strtof(token, &end);          // Parse the candidate without changing the caller's state.
  if (errno == ERANGE || end == token || *end != '\0' || !std::isfinite(candidate)) return false;
  value = candidate;                                   // Commit only a complete finite value.
  return true;
}
inline bool vcNoMoreArguments() { return SCmd.next() == nullptr; }
inline bool vcValidCommand(float value) {
  return vc::validCommand(value);
}
/**
 * @brief VCA 0|1 selects passive or active VC backend.
 * Selection success is reported internally through command_ok, not a text ACK.
 */
inline void VCActive() {
  float value;
  voltageClamp.command_ok = vcReadFloat(value) && (value == 0 || value == 1) &&
    vcNoMoreArguments() && voltageClamp.selectActive(value != 0);
}
/**
 * @brief Accept an absolute voltage in the supported VC command range (mV).
 * @param source Select direct or holding-plus-input command interpretation.
 * @return False on invalid voltage; otherwise commits host holding ownership.
 */
inline bool vcSetHolding(float value, vc::Source source) {
  if (!vcValidCommand(value)) return voltageClamp.command_ok = false;
  patch.vc_hold_source = ControlSource::Host;
  patch.v_hold = value;
  patch.v_cmd = value;
  patch.v_step = 0;
  voltageClamp.source = source;
  return voltageClamp.command_ok = true;
}
/**
 * @brief VCMD voltage: direct absolute VC command, valid only in VC.
 * The Current-In voltage increment is bypassed on this command path.
 */
inline void VCommand() {
  float value;
  voltageClamp.command_ok = clampMode == ClampMode::VoltageClamp && vcReadFloat(value) &&
                            vcNoMoreArguments() && vcSetHolding(value, vc::Source::Direct);
}
/**
 * @brief VCP Cm Rm Ra EL: capacitance (pF), resistances (MOhm), reversal (mV).
 * Validate a candidate parameter set before configuring the cell.
 */
inline void VCParameters() {
  auto p = voltageClamp.cell.parameters();
  voltageClamp.command_ok = vcReadFloat(p.capacitance_pF) && vcReadFloat(p.membrane_MOhm) &&
    vcReadFloat(p.access_MOhm) && vcReadFloat(p.reversal_mV) && vcNoMoreArguments() &&
    voltageClamp.cell.configure(p);
}
/**
 * @brief VCL Imin Imax: configure clamp-current limits in nA.
 */
inline void VCLimits() {
  auto p = voltageClamp.cell.parameters();
  voltageClamp.command_ok = vcReadFloat(p.minimum_nA) && vcReadFloat(p.maximum_nA) &&
                            vcNoMoreArguments() && voltageClamp.cell.configure(p);
}
/**
 * @brief VCI 0|1 selects finite-access or ideal clamp, respectively.
 */
inline void VCIdeal() {
  float value;
  voltageClamp.command_ok = vcReadFloat(value) && (value == 0 || value == 1) && vcNoMoreArguments();
  if (voltageClamp.command_ok) voltageClamp.mode = value ? vc::Mode::Ideal : vc::Mode::Access;
}
// Parse model-time durations in binary64 to preserve 0.1 ms alignment at long durations.
inline bool vcReadDuration(double& value) {
  const char* token = SCmd.next();
  if (!token) return false;
  errno = 0;
  char* end = nullptr;
  const double candidate = strtod(token, &end);
  if (errno == ERANGE || end == token || *end != '\0' || !std::isfinite(candidate)) return false;
  value = candidate;
  return true;
}
/**
 * @brief VSTEP target delay duration: target mV and model-time milliseconds.
 * Durations must align to integer model ticks; schedule relative to holding voltage.
 * Accepted only in VC; host holding ownership changes only on success.
 */
inline void VCStep() {
  float target;
  double delay_ms, duration_ms;
  uint64_t delay_ticks, duration_ticks;
  voltageClamp.command_ok = clampMode == ClampMode::VoltageClamp &&
    vcReadFloat(target) && vcReadDuration(delay_ms) && vcReadDuration(duration_ms) &&
    vcNoMoreArguments() &&
    vc::durationTicks(delay_ms, neuron_config::dt_us, delay_ticks) &&
    vc::durationTicks(duration_ms, neuron_config::dt_us, duration_ticks) &&
    voltageClamp.scheduleStep(patch.v_hold, target, delay_ticks, duration_ticks);
  if (voltageClamp.command_ok) patch.vc_hold_source = ControlSource::Host;
}


/**
 * @brief DT period_us: set nominal wall scheduling interval, 500..1000000 us.
 * Does not change neuron_config::dt_ms or directly reset the scheduler clock.
 */
inline void SetRefreshRate(){
  int val_us;
  if (readNextInt(val_us) && SCmd.next() == nullptr && board_transport::validStepPeriod(val_us)) {
    timing.step_us  = (uint32_t)(val_us);               // Guard against zero/negative periods and scheduler overflow.
  }
}


// Commit validated model parameters and identity through one path.
inline void applyNeuronParameters(float a, float b, float c, float d, float v_rest,
                                  int16_t model_id) {
  if (clampMode == ClampMode::VoltageClamp && !voltageClamp.reset(v_rest)) {
    voltageClamp.command_ok = false;
    return;
  }
  neuron.a = a;
  neuron.b = b;
  neuron.c = c;
  neuron.d = d;
  neuron.v_rest = v_rest;
  neuron.selected_model = model_id;

  // Reset dynamic state cleanly
  neuron.v = neuron.v_rest;
  neuron.u = initialRecovery(model_id, neuron.b, neuron.v);
  neuron.cc_numerical_fault = false;
  neuron.cc_cadence.reset();
  neuron.v_out = neuron.v;
  neuron.total_current = 0.0f;
  pharmResetIntrinsic(neuron.v);

  // Reset clamp-related state as well, otherwise an old V-clamp / current state
  // can make it look as if the model immediately reverted or became unstable.
  patch.I_clamp = 0.0f;

  if (clampMode == ClampMode::VoltageClamp) {
    patch.v_hold = constrain(neuron.v_rest, vc::command_min, vc::command_max);
    voltageClamp.source = vc::Source::HoldingPlusInput;
    patch.v_cmd  = patch.v_hold;
    patch.v_step = 0.0f;
  }
}

// Shared built-in selection for UART NEU and the physical mode button.
// Keep the existing validated state transition, including VC rejection.
inline void applyNeuronPreset(int idx) {
  if (idx < 0 || idx >= (int)IzhikevichModelCount) return;
  const IzhikevichParams &p =
    getIzhikevichParams(static_cast<IzhikevichModel>(idx));
  applyNeuronParameters(p.a, p.b, p.c, p.d, p.v_rest, static_cast<int16_t>(idx));
}

/**
 * @brief NEU index: select a validated built-in preset and reset model state.
 */
inline void NeuronPreset() {
  int idx;
  if (!readNextInt(idx) || SCmd.next() != nullptr) return;
  applyNeuronPreset(idx);
}

/**
 * @brief NE a b c d: validated custom CC parameters, retaining reference voltage.
 * Uses model identity -1; does not encode peripheral settings in this command.
 */
inline void NeuronCustom() {
  float a, b, c, d; 
  // Read required parameters
  if (!readNextFloat(a)) return;
  if (!readNextFloat(b)) return;
  if (!readNextFloat(c)) return;
  if (!readNextFloat(d) || SCmd.next() != nullptr) return;  // Reject partial and trailing parameters atomically.
  if (!serial_validation::neuron(a, b, c, d)) return;
  // Legacy NE carries four parameters only. Retain the current reference voltage.
  applyNeuronParameters(a, b, c, d, neuron.v_rest, custom_model_id);

}



/**
 * @brief FR1 modifier: signed period modifier -100..100, not frequency in Hz.
 */
inline void StimFre_on(){
  int val;
  if (!readNextInt(val) || SCmd.next() != nullptr ||
      !serial_validation::stimulus(val)) return;
  stim.freq = val;
  stim.frequency_source = ControlSource::Host;
}
inline void StimFre_off(){
  if (SCmd.next() != nullptr) return;                  // No-argument command: reject unexpected data without changing state.
  stim.frequency_source = ControlSource::Physical;
}



/**
 * @brief ST1 amplitude: signed percentage -100..100 for both built-in outputs.
 */
inline void StimStr_on(){
  int val;                                             // Parse before taking control from the hardware knob.
  if (readNextInt(val) && SCmd.next() == nullptr &&
      serial_validation::stimulus(val)) {
    stim.str_digital = val;                           // Preserve original digital stimulus command semantics.
    stim.str_analog = val;                            // Match the original analogue command value.
    stim.strength_source = ControlSource::Host;
  }
}
inline void StimStr_off(){
  if (SCmd.next() != nullptr) return;                  // No-argument command: reject unexpected data without changing state.
  stim.strength_source = ControlSource::Physical;
}



/**
 * @brief SC1 amplitude: select custom mode and set its signed percent command.
 * Repeated commands in custom mode preserve waveform filter history.
 */
inline void StimCus_on(){
  int val;
  if (!readNextInt(val) || SCmd.next() != nullptr ||
      !serial_validation::stimulus(val)) return;
  setStimulusMode(StimulusMode::Custom);
  stim.value_custom = val;
}
inline void StimCus_off(){
  if (SCmd.next() != nullptr) return;                  // No-argument command: reject unexpected data without changing state.
  setStimulusMode(StimulusMode::BuiltIn);
}



/**
 * @brief TR: request one marker on the next custom waveform update.
 * Multiple pending requests can coalesce; ignored in built-in mode.
 */
inline void Serial_Trigger(){
  if (SCmd.next() != nullptr) return;                  // No-argument command: reject unexpected data without changing state.
  if (stim.mode == StimulusMode::Custom) stim.serialTrigger_enable = true;
}



/**
 * @brief PG1 gain: wire range -100..100, effective gain = 0.1 times argument.
 */
inline void PDGain_on(){
  float value;
  if (!readNextFloat(value) || SCmd.next() != nullptr ||
      !serial_validation::gain(value)) return;
  const float scaled = value * (0.1f);
  if (!isfinite(scaled)) return;
  PD.gain = scaled;
  PD.gain_source = ControlSource::Host;
}
inline void PDGain_off(){
  if (SCmd.next() != nullptr) return;                  // No-argument command: reject unexpected data without changing state.
  PD.gain_source = ControlSource::Physical;
}



/**
 * @brief PD1 coefficient: direct adaptation coefficient in [0,1].
 */
inline void PDDecay_on(){
  float value;
  if (!readNextFloat(value) || SCmd.next() != nullptr ||
      !serial_validation::unitCoefficient(value)) return;
  const float scaled = value * (1.0f);
  if (!isfinite(scaled)) return;
  PD.decay = scaled;
  PD.decay_source = ParameterSource::Host;
}
inline void PDDecay_off(){
  if (SCmd.next() != nullptr) return;                  // No-argument command: reject unexpected data without changing state.
  PD.decay_source = ParameterSource::Default;
}



/**
 * @brief PR1 increment: direct recovery coefficient in [0,1].
 */
inline void PDRecovery_on(){
  float value;
  if (!readNextFloat(value) || SCmd.next() != nullptr ||
      !serial_validation::unitCoefficient(value)) return;
  const float scaled = value * (1.0f);
  if (!isfinite(scaled)) return;
  PD.recovery = scaled;
  PD.recovery_source = ParameterSource::Host;
}
inline void PDRecovery_off(){
  if (SCmd.next() != nullptr) return;                  // No-argument command: reject unexpected data without changing state.
  PD.recovery_source = ParameterSource::Default;
}



/**
 * @brief PC1 value: host CC current (-100..100 legacy units) or VC holding mV.
 * VC uses HoldingPlusInput, unlike the direct VCMD command.
 */
inline void patch_on() {
  float val;
  if (clampMode == ClampMode::VoltageClamp) {
    voltageClamp.command_ok = vcReadFloat(val) && vcNoMoreArguments() &&
                              vcSetHolding(val, vc::Source::HoldingPlusInput);
    return;
  }
  // CC uses validated legacy current units; VC uses a holding voltage in mV.
  if (!readNextFloat(val) || SCmd.next() != nullptr ||
      !serial_validation::ccCurrent(val)) return; // Validate before taking ownership.
  patch.cc_source = ControlSource::Host;
  patch.current_clamp = val;
}
/**
 * @brief PC0: restore the physical owner for the active clamp mode.
 * In VC also restore the holding-plus-input command path.
 */
inline void patch_off() {
  if (SCmd.next() != nullptr) return;                  // No-argument command: reject unexpected data without changing state.
  if (clampMode == ClampMode::VoltageClamp) {
    patch.vc_hold_source = ControlSource::Physical;
    voltageClamp.source = vc::Source::HoldingPlusInput;
  } else {
    patch.cc_source = ControlSource::Physical;
  }
}
inline void VClampMode() {
  float value;
  voltageClamp.command_ok = vcReadFloat(value) && (value == 0 || value == 1) && vcNoMoreArguments();
  if (voltageClamp.command_ok)
    voltageClamp.command_ok = setClampMode(value ? ClampMode::VoltageClamp : ClampMode::CurrentClamp);
}
inline void VPID_set() {
  // Neither VC backend uses PI gains. Flag the obsolete command as rejected.
  voltageClamp.command_ok = false;
}
inline void VILIM_set() { VCLimits(); }  // VC current limits now have explicit nA units.
/**
 * @brief VSP span: physical VC command span in mV, greater than 0 through 190.
 */
inline void VSpan_set() {
  float value;
  voltageClamp.command_ok = vcReadFloat(value) && value > 0 && value <= 190 && vcNoMoreArguments();
  if (voltageClamp.command_ok) patch.v_cmd_span = value;
}
/**
 * @brief VRS: reset VC numerical state at the current internal voltage.
 * On success clear reported clamp current and select HoldingPlusInput.
 */
inline void VClampReset() {
  if (SCmd.next() != nullptr) return;                  // No-argument command: reject unexpected data without changing state.
  voltageClamp.command_ok = voltageClamp.reset(neuron.v);
  if (!voltageClamp.command_ok) return;
  patch.I_clamp = 0;
  voltageClamp.source = vc::Source::HoldingPlusInput;
}



/* Set a GUI noise level while generating samples on the ESP32.
   NOA accepts levels from 0 to 100, matching the current GUI slider.
   Preserve the existing amplitude-to-standard-deviation scaling. */
inline void NoiseAmplitude_on() {
  float level;                                      // Receive the requested noise level.

  if (!readNextFloat(level)) return;                 // Reject missing, malformed or non-finite values.
  if (SCmd.next() != nullptr) return;                // Reject unexpected additional arguments.
  setNoiseHostAmplitude(level);                     // Validate range, then select onboard host-amplitude generation.
}


/* Return noise generation to the physical knob. */
inline void Noise_off() {
  if (SCmd.next() != nullptr) return;                // This command takes no arguments.

  selectPhysicalNoise();                            // Clear host amplitude and restore the physical knob.
}


/**
 * @brief SG11 gain: wire range -100..100, effective gain = 0.25 times argument.
 */
inline void Syn1Gain_on(){
  float value;
  if (!readNextFloat(value) || SCmd.next() != nullptr ||
      !serial_validation::gain(value)) return;
  const float scaled = value * (0.25f);
  if (!isfinite(scaled)) return;
  syn1.gain = scaled;
  syn1.gain_source = ControlSource::Host;
}
inline void Syn1Gain_off(){
  if (SCmd.next() != nullptr) return;                  // No-argument command: reject unexpected data without changing state.
  syn1.gain_source = ControlSource::Physical;
}



/**
 * @brief SD11 retention: wire range 0..1000, divided by 1000 per model tick.
 */
inline void Syn1Decay_on(){
  float value;
  if (!readNextFloat(value) || SCmd.next() != nullptr ||
      !serial_validation::retentionArgument(value)) return;
  const float scaled = value * (1.0f / 1000.0f);
  if (!isfinite(scaled)) return;
  syn1.decay = scaled;
  syn1.decay_source = ParameterSource::Host;
}
inline void Syn1Decay_off(){
  if (SCmd.next() != nullptr) return;                  // No-argument command: reject unexpected data without changing state.
  syn1.decay_source = ParameterSource::Default;
}



/**
 * @brief SG21 gain: same scaling as SG11, independent channel.
 */
inline void Syn2Gain_on(){
  float value;
  if (!readNextFloat(value) || SCmd.next() != nullptr ||
      !serial_validation::gain(value)) return;
  const float scaled = value * (0.25f);
  if (!isfinite(scaled)) return;
  syn2.gain = scaled;
  syn2.gain_source = ControlSource::Host;
}
inline void Syn2Gain_off(){
  if (SCmd.next() != nullptr) return;                  // No-argument command: reject unexpected data without changing state.
  syn2.gain_source = ControlSource::Physical;
}



/**
 * @brief SD21 retention: same scaling as SD11, independent channel.
 */
inline void Syn2Decay_on(){
  float value;
  if (!readNextFloat(value) || SCmd.next() != nullptr ||
      !serial_validation::retentionArgument(value)) return;
  const float scaled = value * (1.0f / 1000.0f);
  if (!isfinite(scaled)) return;
  syn2.decay = scaled;
  syn2.decay_source = ParameterSource::Host;
}
inline void Syn2Decay_off(){
  if (SCmd.next() != nullptr) return;                  // No-argument command: reject unexpected data without changing state.
  syn2.decay_source = ParameterSource::Default;
}



// // // // // // // // // // // // // // // // // // // // // // // //
//                      Short-term plasticity                       //
// Each command changes ONLY its selected synapse and clears that synapse's
// transient facilitation/depletion state. The existing current tail is retained.
// STP and pharmacology now share a single presynaptic event gain; the mode
// remains independent of PH E and the receiving clamp mode.
inline void SetSTPMode(Synapse &syn) {
  int mode;                                                                                     // 0 Off; 1 Facilitation; 2 Depression; 3 Combined
  if (!readNextInt(mode)) return;                                                               // Missing/invalid mode leaves state unchanged
  if (mode < 0 || mode > 3) return;                                                             // Reject undefined classroom presets
  const uint8_t stpMode = static_cast<uint8_t>(mode);                                            // Convert the validated mode
  const char *firstParameter = SCmd.next();                                                     // Optional U, facilitation ms, recovery ms
  if (firstParameter == nullptr) {
    STP_setMode(syn.stp, stpMode);                                                               // Mode-only commands still use the factory preset
    return;
  }
  if (stpMode == 0) return;                                                                     // Off takes no custom parameters
  STPPreset parameters;                                                                        // Parse the full configuration before applying it
  if (!parseFloatToken(firstParameter, parameters.U)
      || !readNextFloat(parameters.tauFac_ms) || !readNextFloat(parameters.tauRec_ms)
      || SCmd.next() != nullptr) return;
  STP_setMode(syn.stp, stpMode, parameters);                                                     // Validate ranges and preserve the current tail
}

inline void Syn1STPMode() {
  SetSTPMode(syn1);                                                                             // Configure independently of clamp mode
}
inline void Syn2STPMode() {
  SetSTPMode(syn2);                                                                             // Configure independently of clamp mode
}


inline void Buzzer_on(){
  if (SCmd.next() != nullptr) return;                  // No-argument command: reject unexpected data without changing state.
  setBuzzerEnabled(true);
}
inline void Buzzer_off(){
  if (SCmd.next() != nullptr) return;                  // No-argument command: reject unexpected data without changing state.
  setBuzzerEnabled(false);
}



inline void LED_on(){
  if (SCmd.next() != nullptr) return;                  // No-argument command: reject unexpected data without changing state.
  setLedEnabled(true);
}
inline void LED_off(){
  if (SCmd.next() != nullptr) return;                  // No-argument command: reject unexpected data without changing state.
  setLedEnabled(false);
}



/**
 * @brief CON: initialise stream format negotiation, not a board/model reset.
 */
inline void Connected() {
  if (SCmd.next() != nullptr) return;                       // Reject unexpected command arguments.

  stream_voltage_command = false;                          // Reset VC stream negotiation only; model, owners and counters are preserved.
}



inline void Unrecognized(const char *cmd) {
  (void)cmd;                                     // Unknown commands are ignored: never interleave ASCII with binary data.
}



inline void StreamVoltageCommand(){
  if (SCmd.next() != nullptr) return;                 // Accept only a no-argument request.
  stream_voltage_command = true;                     // Include the applied setpoint in normal VC samples.
}

// Read-only UART indicator status. No unsolicited frames are sent to older clients.
inline void IndicatorStatusCommand() {
  int request;
  if (!readNextInt(request) || request < 0 || request > 255 || SCmd.next() != nullptr) return;
  uint8_t frame[6];
  encodeIndicatorStatus(frame, static_cast<uint8_t>(request), spike.LED_enable, spike.Buzzer_enable);
  // All binary status frames use the same capacity-checked UART FIFO.
  // Skip the entire optional response if the queue has insufficient space.
  telemetry_transport::submitStatus(board_transport::port, frame);
}

// Read-only UART ownership snapshot. No changes to controls or scientific state.
inline void OwnershipStatusCommand() {
  int request;
  if (!readNextInt(request) || request < 0 || request > 255 || SCmd.next() != nullptr) return;
  uint16_t mask = 0;
  if (noise.source == ControlSource::Host) mask |= (1U << 0);  // noise
  if (PD.gain_source == ControlSource::Host) mask |= (1U << 1);  // photo_gain
  if (PD.decay_source == ParameterSource::Host) mask |= (1U << 2);  // photo_decay
  if (PD.recovery_source == ParameterSource::Host) mask |= (1U << 3);  // photo_recovery
  if (syn1.gain_source == ControlSource::Host) mask |= (1U << 4);  // syn1_gain
  if (syn1.decay_source == ParameterSource::Host) mask |= (1U << 5);  // syn1_decay
  if (syn2.gain_source == ControlSource::Host) mask |= (1U << 6);  // syn2_gain
  if (syn2.decay_source == ParameterSource::Host) mask |= (1U << 7);  // syn2_decay
  if (stim.strength_source == ControlSource::Host) mask |= (1U << 8);  // stim_strength
  if (stim.frequency_source == ControlSource::Host) mask |= (1U << 9);  // stim_frequency
  if (patch.cc_source == ControlSource::Host) mask |= (1U << 10);  // cc_patch
  if (patch.vc_hold_source == ControlSource::Host) mask |= (1U << 11);  // vc_hold
  uint8_t context = 0;
  if (clampMode == ClampMode::VoltageClamp) context |= 1U;
  if (stim.mode == StimulusMode::Custom) context |= 2U;
  if (voltageClamp.active) context |= 4U;
  if (voltageClamp.source == vc::Source::Direct) context |= 8U;
  else if (voltageClamp.source == vc::Source::Step) context |= 16U;
  uint8_t frame[8];
  encodeOwnershipStatus(frame, static_cast<uint8_t>(request), mask, context);
  telemetry_transport::submitStatus(board_transport::port, frame);
}

// Read-only numerical status. BNV <id> <group> returns one independent snapshot.
// These are stored runtime values, not a simultaneous physical ADC acquisition.
// Nonfinite fields or invalid model identity suppress the entire response.
inline void NumericalStatusCommand() {
  int request, group;
  if (!readNextInt(request) || request < 0 || request > 255 ||
      !readNextInt(group) || group < 0 || group > 1 || SCmd.next() != nullptr) return;
  if (group == 0) {
    uint8_t frame[41];
    const float values[9] = {
      noise.sigma, // noise_sigma
      noise.gui_amp, // noise_gui_amp
      PD.gain, // photo_gain
      PD.decay, // photo_decay
      PD.recovery, // photo_recovery
      syn1.gain, // syn1_gain
      syn1.decay, // syn1_decay
      syn2.gain, // syn2_gain
      syn2.decay, // syn2_decay
    };
    if (!encodePeripheralNumerical(frame, static_cast<uint8_t>(request), values)) return;
    telemetry_transport::submitStatus(board_transport::port, frame);
  } else {
    uint8_t frame[55];
    const float values[11] = {
      static_cast<float>(stim.str_analog), // stim_strength_analog
      static_cast<float>(stim.str_digital), // stim_strength_digital
      static_cast<float>(stim.freq), // stim_period_modifier
      static_cast<float>(patch.current_clamp), // cc_patch_current
      static_cast<float>(patch.v_hold), // vc_hold_mV
      static_cast<float>(patch.v_cmd_span), // vc_span_mV
      static_cast<float>(neuron.a), // a
      static_cast<float>(neuron.b), // b
      static_cast<float>(neuron.c), // c
      static_cast<float>(neuron.d), // d
      static_cast<float>(neuron.v_rest), // v_rest
    };
    if (!timing.step_us || neuron.selected_model < -1 ||
        neuron.selected_model >= static_cast<int>(IzhikevichModelCount)) return;
    if (!encodeModelNumerical(frame, static_cast<uint8_t>(request), values,
                              timing.step_us, neuron.selected_model)) return;
    telemetry_transport::submitStatus(board_transport::port, frame);
  }
}

// BDG <id>: opt-in cumulative acquisition diagnostics, not a sample sequence.
// Transport counts are read on the model loop; both ISR overflow counts are
// captured under their shared lock. Snapshot precedes submission of this reply.
// A missing response does not imply a failed numerical sample. Counters survive
// CON and saturate; neither equal nor monotonic values prove continuity or same boot.
inline void AcquisitionStatusCommand() {
  int request;
  if (!readNextInt(request) || request < 0 || request > 255 || SCmd.next() != nullptr) return;
  const auto& c = telemetry_transport::counters;
  const auto dropped = spike_io::droppedEvents();
  const uint64_t values[acquisition_counter_count] = {
    c.samples.full_return, telemetry_transport::sampleZeroAdmission(), c.samples.short_return,
    c.status.full_return, c.status.zero_return, c.status.short_return,
    c.status.capacity_skipped, c.solver_omitted, c.vc_periods_skipped,
    dropped.syn1, dropped.syn2
  };
  uint8_t frame[acquisition_frame_size];
  encodeAcquisitionStatus(frame, static_cast<uint8_t>(request), values);
  telemetry_transport::submitStatus(board_transport::port, frame);
}

/**
 * @brief Register the case-sensitive command vocabulary once during setup.
 * Keep identifiers and argument semantics compatible with the GUI.
 * Suffix 0 restores physical/default ownership for paired overrides;
 * not every command ending in 0 or 1 is an ownership command.
 */
inline void SerialFunctions(){
  SCmd.addCommand("DT",SetRefreshRate);
  SCmd.addCommand("NEU", NeuronPreset); 
  SCmd.addCommand("NE", NeuronCustom); 
  SCmd.addCommand("FR1",StimFre_on);
  SCmd.addCommand("FR0",StimFre_off);
  SCmd.addCommand("ST1",StimStr_on);
  SCmd.addCommand("ST0",StimStr_off);
  SCmd.addCommand("SC1",StimCus_on);
  SCmd.addCommand("SC0",StimCus_off);
  SCmd.addCommand("TR",Serial_Trigger);
  SCmd.addCommand("PG1",PDGain_on);
  SCmd.addCommand("PG0",PDGain_off);
  SCmd.addCommand("PD1",PDDecay_on);
  SCmd.addCommand("PD0",PDDecay_off);
  SCmd.addCommand("PR1",PDRecovery_on);
  SCmd.addCommand("PR0",PDRecovery_off);
  SCmd.addCommand("PC1",patch_on);
  SCmd.addCommand("PC0",patch_off);
  SCmd.addCommand("VCMD",VCommand);        // Absolute Vcmd; ignores Current-In voltage steps.
  SCmd.addCommand("VCA",VCActive);
  SCmd.addCommand("VCP",VCParameters);     // Cm[pF] Rm[MOhm] Rs[MOhm] EL[mV]
  SCmd.addCommand("VCL",VCLimits);         // Imin[nA] Imax[nA]
  SCmd.addCommand("VCI",VCIdeal);          // 0=finite access (default), 1=ideal
  SCmd.addCommand("VSTEP",VCStep);        // absolute target[mV] delay[ms] duration[ms]
  SCmd.addCommand("VCM",VClampMode);        // 0=current clamp, 1=voltage clamp
  SCmd.addCommand("PH",PharmSerialCommand);
  SCmd.addCommand("PHS",PharmStatusSerialCommand); // Read-only 11-byte framed receptor/gain status query for GUI target availability.
  SCmd.addCommand("PHS2",PharmStatusSerialCommand); // Alias for the same AA 59 response; older firmware may ignore it.
  SCmd.addCommand("VPID",VPID_set);         
  SCmd.addCommand("VIL",VILIM_set);        
  SCmd.addCommand("VSP",VSpan_set);         
  SCmd.addCommand("VRS",VClampReset);       
  SCmd.addCommand("NOA", NoiseAmplitude_on);   // GUI level; generate samples on the ESP32.
  SCmd.addCommand("NO0", Noise_off);           // Return to physical-knob control.
  SCmd.addCommand("STP1",Syn1STPMode);                                                       // Per-channel STP mode, valid in CC and VC
  SCmd.addCommand("STP2",Syn2STPMode);                                                       // Mode selection resets only the targeted transient state
  SCmd.addCommand("SG11",Syn1Gain_on);
  SCmd.addCommand("SG10",Syn1Gain_off);
  SCmd.addCommand("SD11",Syn1Decay_on);
  SCmd.addCommand("SD10",Syn1Decay_off);
  SCmd.addCommand("SG21",Syn2Gain_on);
  SCmd.addCommand("SG20",Syn2Gain_off);
  SCmd.addCommand("SD21",Syn2Decay_on);
  SCmd.addCommand("SD20",Syn2Decay_off);
  SCmd.addCommand("BZ1",Buzzer_on);
  SCmd.addCommand("BZ0",Buzzer_off);
  SCmd.addCommand("LED1",LED_on);
  SCmd.addCommand("LED0",LED_off);
  SCmd.addCommand("CON",Connected);
  SCmd.addCommand("BST",IndicatorStatusCommand);
  SCmd.addCommand("BOW",OwnershipStatusCommand);
  SCmd.addCommand("BNV",NumericalStatusCommand);
  SCmd.addCommand("BDG",AcquisitionStatusCommand); // Optional read-only diagnostics.
  SCmd.addCommand("VCSTRM",StreamVoltageCommand); // Opt in to the extended voltage-clamp sample frame.
  SCmd.setDefaultHandler(Unrecognized);
}



