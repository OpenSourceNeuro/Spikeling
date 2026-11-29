/* SPDX-License-Identifier: GPL-3.0-or-later */
/* Spikeling V3.0 - Stimulus_functions.h
   Built-in and host-controlled optical/analogue stimuli.
   Existing implementation and contributor attribution retained. */

#pragma once

#include "General_settings.h"
#include "Hardware_settings.h"
#include "Indicator_functions.h"

// // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // // 
/*                            Stimulus - Determining Analog and Digital Values                           */

inline void update_StimulusOutput() {

  if (stim.custom_disable){                                                                   // If GUI "Custom Stimulus" is disabled:

    if (pot.use_stimstrength_pot) {                                                             // If GUI "Stimulus Strength" is disabled:                             
      const int strPot_raw = ADC2.read(static_cast<int>(pins.adc2.stim_str_pot));                                               // Read strength knob raw ADC (0..4095)
      const int strPot = (int)stim.strPot_filt.update((uint16_t)strPot_raw, timing.step_us);                      // Filtered (median + IIR + deadband)
      const int strPot_centered = strPot - pot_config::half_range;                                        // Center the potentiometer around 0
      
      if (strPot_centered >= pot_config::deadzone_counts) {                                                   // If the Stimulus Strength is above offset:
        const int strPot_adj = strPot_centered - pot_config::deadzone_counts;                                       // Remove the positive dead-zone
        stim.str_digital = (int16_t)lroundf(strPot_adj * stimulus_config::str_digitalMap);                 // Maps this value from -100 to 100 that will correspond to the digital (LED output) stimulus strength %
        stim.str_analog  = (int16_t)lroundf(strPot_adj * stimulus_config::str_analogMap);                  // Maps this value from 0 to 100 that will correspond to the analog (Input Current) stimulus strength %
      } else if (strPot_centered <= -pot_config::deadzone_counts) {                                           // If the Stimulus Strength is below offset:
        const int strPot_adj = strPot_centered + pot_config::deadzone_counts;                                       // Remove the negative dead-zone
        stim.str_digital = (int16_t)lroundf(strPot_adj * stimulus_config::str_digitalMap);                 // Maps this value from -100 to 100 that will correspond to the digital (LED output) stimulus strength %
        stim.str_analog  = (int16_t)lroundf(strPot_adj * stimulus_config::str_analogMap);                  // Maps this value from 0 to 100 that will correspond to the analog (Input Current) stimulus strength %
      } else {                                                                                    // If the Stimulus Strength is within offset range:
        stim.str_digital = 0;                                                                       // Set the stimulus digital output to 0
        stim.str_analog  = 0;                                                                       // Set the stimulus analog output to 0
      }
    }

    const int amp = constrain(abs(stim.str_analog), 0, 100);                         
    const int value_analog = (int)lroundf((float)amp * stimulus_config::current_scaling);                 // The stimulus analog output absolute value is proportional to the potentiometer reading and scaled to parameters
       
    int value_digital;  // Set in both light-output branches.
    if (stim.str_digital > 0) {                                                               // If the Stimulus Strength value is positive:
      value_digital = (int)(((int32_t)stim.str_digital*(int32_t)spike.ledc_Max+50)/100);   // Map 1..100 (%) -> 0..ledc_Max
    } else {                                                                                  // Otherwise
      value_digital = 0;                                                                   // Set the stimulus digital output to 0
    }

    if (pot.use_stimfrequency_pot) {                                                          // If GUI "Stimulus Frequency" is disabled:
      const int freqPot_raw = ADC2.read(static_cast<int>(pins.adc2.stim_freq_pot));                                           // Read frequency knob raw ADC (0..4095)
      const int freqPot = (int)stim.freqPot_filt.update((uint16_t)freqPot_raw, timing.step_us);                 // Filtered (median + IIR + deadband)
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
    }

    if (stim.steps < 2) {                                                                     // Prevent a zero/one-step period which would break steps/2 logic
      stim.steps = 2;                                                                           // Minimum viable period
    }

    const bool analogActive = (abs(stim.str_analog) >= stimulus_config::str_analog_min);
    const int signedDacStep = analogActive
                            ? ((stim.str_analog > 0) ? value_analog : -value_analog)
                            : 0;

    int pwm;
    int dac;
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

    stim.counter ++;                                                                          // Increment the Stimulus counter by 1
    
    if (stim.trigger_enable){                                                                 // If the Trigger flag is true:
      stim.trigger = 1;                                                                         // Set Trigger to 1
      stim.trigger_enable = false;                                                              // Disable the Trigger Flag
    } else {                                                                                  // If the Trigger flag is false:
      stim.trigger = 0;                                                                         // Set Trigger to 0 
    }

    if (stim.counter >= stim.steps){                                                          // If Stimulus counter has reached the stimulus duty cycle period:
      stim.counter = 0;                                                                         // Reset the void loop counter
      stim.trigger_enable = true;                                                               // Enable the Trigger flag
      const float steps_f = stimulus_config::dutyCycle + ((stim.freq*stimulus_config::dutyCycle)*0.01f) + stimulus_config::dutyCycle_Min;  // Define the stimulus duty cycle period proportional to the stimulus frequency potentiometer value
      stim.steps = (int)lroundf(steps_f);                                                  // Set stimulus steps value
      if (stim.steps < 2) stim.steps = 2;                                                       // Enforce minimum again after recompute
    }
  }
  
  else {                                                                                    // If GUI "Custom Stimulus"is enabled:
    stim.trigger = 0;                                                                         // Force Trigger to 0
    if (stim.serialTrigger_enable){                                                           // If Serial-Trigger flag is enabled:
      stim.trigger = 1;                                                                         // Set Trigger to 1
      stim.serialTrigger_enable = false;                                                        // Disable Serial-Trigger flag
    }

    const int cmd_in = stim.value_custom;                                                          // Snapshot current host command (signed)

    if (abs(cmd_in - stim.cmd_hold) > stimulus_config::cmd_deadband) {                               // Ignore small +/- chatter around the previous command
      stim.cmd_hold = cmd_in;                                                              // Update the held command
    }
  
    static spikeling_timing::StepAlpha custom_alpha;
  
    const float effective_alpha = custom_alpha.get(stimulus_config::cmd_alpha, spikeling_timing::modelStepRatio(neuron_config::dt_ms));
  
    stim.cmd_f += effective_alpha * (float(stim.cmd_hold) - stim.cmd_f);  // Preserve model-time waveform conditioning.
    const int cmd = (int)lroundf(stim.cmd_f);                                                      // Convert filtered float command back to integer. Final filtered custom command (signed)
    const int cmd_abs = (cmd >= 0) ? cmd : -cmd;                                    // Apply the same dead-zone concept for custom values near zero
    const bool custom_active = (cmd_abs >= stimulus_config::str_analog_min);                               // Reuse the existing analog-min threshold as dead-zone

    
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

    stim.state = custom_active ? (float)cmd : 0.0f;
  }
}
