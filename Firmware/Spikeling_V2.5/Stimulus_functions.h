/* SPDX-License-Identifier: GPL-3.0-or-later */
/* Spikeling V3.0 - Stimulus_functions.h
   Built-in and host-controlled optical/analogue stimuli.
   Existing implementation and contributor attribution retained. */
/** @file Stimulus_functions.h
 * @brief Produce the outgoing experimental stimulus and its cycle marker.
 * @details Built-in strength and period modifier have independent owners.
 *          Custom mode uses the host command instead and invalidates both
 *          physical filters. setStimulusMode() resets waveform history only
 *          on an actual mode transition; it preserves built-in settings.
 *          The optical output is unipolar PWM; the analogue output is bipolar
 *          about the nominal DAC midpoint. Neither output is a direct local
 *          injection into the numerical neuron.
 */

#pragma once

#include "General_settings.h"
#include "Hardware_settings.h"
#include "AnalogIO_functions.h" // Logical external ADC acquisition.
#include "Indicator_functions.h"

// // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // 
/*                            Stimulus - Determining Analog and Digital Values                           */

/** @brief Advance the active waveform by one model tick and write its outputs.
 * @pre External ADCs, DAC and optical PWM are initialised; serial handlers have run.
 * @details A cycle or host marker is stored in stim.trigger, independently
 *          of the active amplitude in stim.state (signed percent). The latter
 *          feeds telemetry and the separate stimulus-status RGB indicator.
 *          PWM and DAC requests are not measurements of delivered light or
 *          connector voltage. LED_enable does not gate experimental stimulus.
 * @note Runs once per executed model step (0.1 ms of model time); the actual
 *       wall-clock output interval depends on scheduling and board speed.
 */
inline void update_StimulusOutput() {

  if (stim.mode == StimulusMode::BuiltIn) {  // Built-in square-wave generator.

    if (stim.strength_source == ControlSource::Physical) {  // Read the physical strength knob only when it owns the parameter.
      const int strPot = samplePhysicalPot(AnalogInput::StimulusStrengthPot, stim.strPot_filt, timing.step_us);
      const int strPot_centered = strPot - pot_config::half_range;                                        // Center the potentiometer around 0
      
      if (strPot_centered >= pot_config::deadzone_counts) {                                                   // If the Stimulus Strength is above offset:
        const int strPot_adj = strPot_centered - pot_config::deadzone_counts;                                       // Remove the positive dead-zone
        stim.str_digital = (int16_t)lroundf(strPot_adj * stimulus_config::str_digitalMap);                 // Map to signed optical command (%); only positive active values emit light.
        stim.str_analog  = (int16_t)lroundf(strPot_adj * stimulus_config::str_analogMap);                  // Map to signed analogue command (%), not a measured current.
      } else if (strPot_centered <= -pot_config::deadzone_counts) {                                           // If the Stimulus Strength is below offset:
        const int strPot_adj = strPot_centered + pot_config::deadzone_counts;                                       // Remove the negative dead-zone
        stim.str_digital = (int16_t)lroundf(strPot_adj * stimulus_config::str_digitalMap);                 // Map to signed optical command (%); only positive active values emit light.
        stim.str_analog  = (int16_t)lroundf(strPot_adj * stimulus_config::str_analogMap);                  // Map to signed analogue command (%), not a measured current.
      } else {                                                                                    // If the Stimulus Strength is within offset range:
        stim.str_digital = 0;                                                                       // Set the stimulus digital output to 0
        stim.str_analog  = 0;                                                                       // Set the stimulus analog output to 0
      }
    } else {
      stim.strPot_filt.invalidate();
    }

    const int amp = constrain(abs(stim.str_analog), 0, 100);                         
    const int value_analog = (int)lroundf((float)amp * stimulus_config::current_scaling);                 // Convert absolute amplitude (%) to DAC displacement in counts.
       
    int value_digital;  // Set in both light-output branches.
    if (amp >= stimulus_config::str_analog_min && stim.str_digital > 0) {                                                               // If the Stimulus Strength value is positive:
      value_digital = (int)(((int32_t)stim.str_digital*(int32_t)spike.ledc_Max+50)/100);   // Map active positive percent to PWM duty, rounded to nearest code.
    } else {                                                                                  // Otherwise
      value_digital = 0;                                                                   // Set the stimulus digital output to 0
    }

    // The frequency knob actually controls a signed period modifier: a higher
    // raw knob code reduces the period. Host commands use the same modifier.
    if (stim.frequency_source == ControlSource::Physical) {  // Read the physical period modifier only when it owns the parameter.
      const int freqPot = samplePhysicalPot(AnalogInput::StimulusFrequencyPot, stim.freqPot_filt, timing.step_us);
      const int freqPot_centered = freqPot - pot_config::half_range;                                    // Center the potentiometer around 0

      const float denom = float(pot_config::half_range - pot_config::deadzone_counts);                                          // Usable half-span outside dead-zone
      const float freq_map_full = 100.0f / ((denom > 1.0f) ? denom : 1.0f);                  // Prevent divide-by-zero if offset is mis-set

      if (freqPot_centered >= pot_config::deadzone_counts) {                                                // If the Stimulus Frequency is above offset:
        const int freqPot_adj = freqPot_centered - pot_config::deadzone_counts;                                    // Remove the positive dead-zone
        stim.freq = (int16_t)lroundf(-freqPot_adj * freq_map_full);                     // Maps this value from 100 to -100
      } else if (freqPot_centered <= -pot_config::deadzone_counts) {                                        // If the Stimulus Frequency is below offset:
        const int freqPot_adj = freqPot_centered + pot_config::deadzone_counts;                                    // Remove the negative dead-zone
        stim.freq = (int16_t)lroundf(-freqPot_adj * freq_map_full);                     // Maps this value from 100 to -100
      } else {                                                                                  // If the Stimulus Frequency is within offset range:
        stim.freq = 0;                                                                            // Zero frequency modifier in the dead-zone
      }
    } else {
      stim.freqPot_filt.invalidate();
    }

    // Latch the requested period at cycle onset, including the first cycle.
    // P = round(510 + 5 * freq) model ticks (10..1010 for freq in -100..100).
    // Frequency changes do not truncate the current cycle; strength is read
    // each tick instead. The trigger denotes phase zero even at zero amplitude.
    if (stim.counter == 0) {
      const float steps_f = stimulus_config::dutyCycle +
          ((stim.freq * stimulus_config::dutyCycle) * 0.01f) + stimulus_config::dutyCycle_Min;
      stim.steps = (int)lroundf(steps_f);
      if (stim.steps < 2) stim.steps = 2;
      stim.trigger = 1;
    } else {
      stim.trigger = 0;
    }

    // Common activation threshold: |strength| >= 5 percent. The optical
    // request additionally requires positive polarity. Signed DAC displacement
    // uses a 2047-count span about code 2048 (full scale: codes 1 and 4095).
    const bool analogActive = (abs(stim.str_analog) >= stimulus_config::str_analog_min);
    const int signedDacStep = analogActive
                            ? ((stim.str_analog > 0) ? value_analog : -value_analog)
                            : 0;

    int pwm;
    int dac;
    // Integer division gives floor(P/2) active ticks; odd periods therefore
    // have one more inactive tick. Both phases advance even at zero strength.
    if (stim.counter < stim.steps/2) {
      pwm = constrain(value_digital, 0, spike.ledc_Max);
      dac = (int)stim_dac_zero + signedDacStep;
      stim.state = analogActive ? stim.str_analog : 0;
    } else {
      pwm = 0;
      dac = stim_dac_zero;
      stim.state = 0;
    }

    const uint16_t dacVal = (uint16_t)constrain(dac, 0, dac_max);
    ledcWrite(static_cast<int>(pins.gpio.stim_d), pwm);
    DAC.write(dacVal, static_cast<int>(pins.dac.stim_a));

    ++stim.counter;
    if (stim.counter >= stim.steps) stim.counter = 0;

  }
  
  else {  // Host-provided custom waveform.
    // No built-in cycle progresses during custom mode. A pending TR request
    // is a single flag, consumed on this update (multiple requests can merge).
    // It marks host timing, not a threshold crossing of the filtered output.
    stim.strPot_filt.invalidate();
    stim.freqPot_filt.invalidate();
    stim.trigger = 0;                                                                         // Force Trigger to 0
    if (stim.serialTrigger_enable){                                                           // If Serial-Trigger flag is enabled:
      stim.trigger = 1;                                                                         // Set Trigger to 1
      stim.serialTrigger_enable = false;                                                        // Disable Serial-Trigger flag
    }

    const int cmd_in = stim.value_custom;                                                          // Snapshot current host command (signed)

    if (abs(cmd_in - stim.cmd_hold) > stimulus_config::cmd_deadband) {                               // Update only if the difference from the held command exceeds 2 percentage points.
      stim.cmd_hold = cmd_in;                                                              // Update the held command
    }
  
    // The IIR uses model time: alpha=0.25 at the reference 0.1 ms tick.
    // Board speed changes wall-clock playback, not this model-time response.
    // Repeated SC1 commands preserve history; a mode transition clears it.
    static spikeling_timing::StepAlpha custom_alpha;
  
    const float effective_alpha = custom_alpha.get(stimulus_config::cmd_alpha, spikeling_timing::modelStepRatio(neuron_config::dt_ms));
  
    stim.cmd_f += effective_alpha * (float(stim.cmd_hold) - stim.cmd_f);  // Preserve model-time waveform conditioning.
    const int cmd = (int)lroundf(stim.cmd_f);                                                      // Convert filtered float command back to integer. Final filtered custom command (signed)
    const int cmd_abs = (cmd >= 0) ? cmd : -cmd;                                    // Take the magnitude of the rounded filtered command.
    const bool custom_active = (cmd_abs >= stimulus_config::str_analog_min);                               // Use the same 5 percent output threshold as the built-in generator.

    
    int value_digital;  // Set in both light-output branches.
    if (custom_active && (cmd > 0)) {                                               // LED output (stim LED): only positive command produces light, mapped to full PWM range
      int32_t cmd_pos = cmd;                                                               // expected in 0..100
      if (cmd_pos > 100) cmd_pos = 100;                                                         // safety clamp

      // Map 0..100 (%) -> 0..ledc_Max (with rounding)
      value_digital = (int)((cmd_pos * (int32_t)spike.ledc_Max + 50) / 100);
    } else {
      value_digital = 0;                                                                   // negative or inactive => LED off
    }


    const int value_analog = custom_active
                      ? (int)lroundf((float)constrain(cmd_abs, 0, 100) * stimulus_config::current_scaling)
                      : 0;

    const int signedDacStep = custom_active
                            ? ((cmd > 0) ? value_analog : -value_analog)
                            : 0;

    const int pwm = constrain(value_digital, 0, spike.ledc_Max);

    const int dac = (int)stim_dac_zero + signedDacStep;

    const uint16_t dacVal = (uint16_t)constrain(dac, 0, dac_max);
    ledcWrite(static_cast<int>(pins.gpio.stim_d), pwm);
    DAC.write(dacVal, static_cast<int>(pins.dac.stim_a));

    // Report conditioned, thresholded signed percent rather than raw SC1.
    stim.state = custom_active ? (float)cmd : 0.0f;
  }
}
