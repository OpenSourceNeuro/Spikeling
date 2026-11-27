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
      stim.strPot_raw = ADC2.read(stim.pin_strPot);                                               // Read strength knob raw ADC (0..4095)
      stim.strPot = (int)stim.strPot_filt.update((uint16_t)stim.strPot_raw, timing.step_us);                      // Filtered (median + IIR + deadband)
      stim.strPot_f = stim.strPot_filt.filt_f;                                                    // Keep float accumulator (debug / legacy)
      stim.strPot_centered = stim.strPot - pot.half_range;                                        // Center the potentiometer around 0
      
      if (stim.strPot_centered >= pot.deadzone_counts) {                                                   // If the Stimulus Strength is above offset:
        stim.strPot_adj  = stim.strPot_centered - pot.deadzone_counts;                                       // Remove the positive dead-zone
        stim.str_digital = (int16_t)lroundf(stim.strPot_adj * stim.str_digitalMap);                 // Maps this value from -100 to 100 that will correspond to the digital (LED output) stimulus strength %
        stim.str_analog  = (int16_t)lroundf(stim.strPot_adj * stim.str_analogMap);                  // Maps this value from 0 to 100 that will correspond to the analog (Input Current) stimulus strength %
      } else if (stim.strPot_centered <= -pot.deadzone_counts) {                                           // If the Stimulus Strength is below offset:
        stim.strPot_adj  = stim.strPot_centered + pot.deadzone_counts;                                       // Remove the negative dead-zone
        stim.str_digital = (int16_t)lroundf(stim.strPot_adj * stim.str_digitalMap);                 // Maps this value from -100 to 100 that will correspond to the digital (LED output) stimulus strength %
        stim.str_analog  = (int16_t)lroundf(stim.strPot_adj * stim.str_analogMap);                  // Maps this value from 0 to 100 that will correspond to the analog (Input Current) stimulus strength %
      } else {                                                                                    // If the Stimulus Strength is within offset range:
        stim.strPot_adj  = 0;                                                                       // Zero adjusted value in the dead-zone
        stim.str_digital = 0;                                                                       // Set the stimulus digital output to 0
        stim.str_analog  = 0;                                                                       // Set the stimulus analog output to 0
      }
    }

    stim.amp = constrain(abs(stim.str_analog), 0, 100);                         
    stim.value_analog = (int)lroundf((float)stim.amp * stim.current_scaling);                 // The stimulus analog output absolute value is proportional to the potentiometer reading and scaled to parameters
       
    if (stim.str_digital > 0) {                                                               // If the Stimulus Strength value is positive:
      stim.value_digital = (int)(((int32_t)stim.str_digital*(int32_t)spike.ledc_Max+50)/100);   // Map 1..100 (%) -> 0..ledc_Max
    } else {                                                                                  // Otherwise
      stim.value_digital = 0;                                                                   // Set the stimulus digital output to 0
    }

    if (pot.use_stimfrequency_pot) {                                                          // If GUI "Stimulus Frequency" is disabled:
      stim.freqPot_raw = ADC2.read(stim.pin_freqPot);                                           // Read frequency knob raw ADC (0..4095)
      stim.freqPot = (int)stim.freqPot_filt.update((uint16_t)stim.freqPot_raw, timing.step_us);                 // Filtered (median + IIR + deadband)
      stim.freqPot_f = stim.freqPot_filt.filt_f;                                                // Convert filtered float to an integer ADC count (0..4095)
      stim.freqPot_centered = stim.freqPot - pot.half_range;                                    // Center the potentiometer around 0

      stim.denom = float(pot.half_range - pot.deadzone_counts);                                          // Usable half-span outside dead-zone
      stim.freq_map_full = 100.0f / ((stim.denom > 1.0f) ? stim.denom : 1.0f);                  // Prevent divide-by-zero if offset is mis-set

      if (stim.freqPot_centered >= pot.deadzone_counts) {                                                // If the Stimulus Frequency is above offset:
        stim.freqPot_adj = stim.freqPot_centered - pot.deadzone_counts;                                    // Remove the positive dead-zone
        stim.freq = (int16_t)lroundf(-stim.freqPot_adj * stim.freq_map_full);                     // Maps this value from 100 to -100
      } else if (stim.freqPot_centered <= -pot.deadzone_counts) {                                        // If the Stimulus Frequency is below offset:
        stim.freqPot_adj = stim.freqPot_centered + pot.deadzone_counts;                                    // Remove the negative dead-zone
        stim.freq = (int16_t)lroundf(-stim.freqPot_adj * stim.freq_map_full);                     // Maps this value from 100 to -100
      } else {                                                                                  // If the Stimulus Frequency is within offset range:
        stim.freqPot_adj = 0;                                                                     // Zero adjusted value in the dead-zone
        stim.freq = 0;                                                                            // Zero frequency modifier in the dead-zone
      }
    }

    if (stim.steps < 2) {                                                                     // Prevent a zero/one-step period which would break steps/2 logic
      stim.steps = 2;                                                                           // Minimum viable period
    }

    const bool analogActive = (abs(stim.str_analog) >= stim.str_analog_min);
    const int signedDacStep = analogActive
                            ? ((stim.str_analog > 0) ? stim.value_analog : -stim.value_analog)
                            : 0;

    if (stim.counter < stim.steps/2) {
      stim.pwm = constrain(stim.value_digital, 0, spike.ledc_Max);
      stim.dac = (int)stim_dac_zero + signedDacStep;
      stim.state = analogActive ? stim.str_analog : 0;
    } else {
      stim.pwm = 0;
      stim.dac = stim_dac_zero;
      stim.state = 0;
    }

    stim.dacVal = (uint16_t)constrain(stim.dac, 0, dac_max);
    ledcWrite(stim.pin_stim_light, stim.pwm);
    DAC.write(stim.dacVal, stim.pin_stim_current);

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
      stim.steps_f = stim.dutyCycle + ((stim.freq*stim.dutyCycle)*0.01f) + stim.dutyCycle_Min;  // Define the stimulus duty cycle period proportional to the stimulus frequency potentiometer value
      stim.steps = (int)lroundf(stim.steps_f);                                                  // Set stimulus steps value
      if (stim.steps < 2) stim.steps = 2;                                                       // Enforce minimum again after recompute
    }
  }
  
  else {                                                                                    // If GUI "Custom Stimulus"is enabled:
    stim.trigger = 0;                                                                         // Force Trigger to 0
    if (stim.serialTrigger_enable){                                                           // If Serial-Trigger flag is enabled:
      stim.trigger = 1;                                                                         // Set Trigger to 1
      stim.serialTrigger_enable = false;                                                        // Disable Serial-Trigger flag
    }

    stim.cmd_in = stim.value_custom;                                                          // Snapshot current host command (signed)

    if (abs(stim.cmd_in - stim.cmd_hold) > stim.cmd_deadband) {                               // Ignore small +/- chatter around the previous command
      stim.cmd_hold = stim.cmd_in;                                                              // Update the held command
    }
  
    static spikeling_timing::StepAlpha custom_alpha;
  
    const float effective_alpha = custom_alpha.get(stim.cmd_alpha, spikeling_timing::modelStepRatio(neuron.dt_ms));
  
    stim.cmd_f += effective_alpha * (float(stim.cmd_hold) - stim.cmd_f);  // Preserve model-time waveform conditioning.
    stim.cmd = (int)lroundf(stim.cmd_f);                                                      // Convert filtered float command back to integer. Final filtered custom command (signed)
    stim.cmd_abs = (stim.cmd >= 0) ? stim.cmd : -stim.cmd;                                    // Apply the same dead-zone concept for custom values near zero
    stim.custom_active = (stim.cmd_abs >= stim.str_analog_min);                               // Reuse the existing analog-min threshold as dead-zone

    
    if (stim.custom_active && (stim.cmd > 0)) {                                               // LED output (stim LED): only positive command produces light, mapped to full PWM range
      int32_t cmd_pos = stim.cmd;                                                               // expected in 0..100
      if (cmd_pos > 100) cmd_pos = 100;                                                         // safety clamp

      // Map 0..100 (%) -> 0..ledc_Max (with rounding)
      stim.value_digital = (int)((cmd_pos * (int32_t)spike.ledc_Max + 50) / 100);
    } else {
      stim.value_digital = 0;                                                                   // negative or inactive => LED off
    }


    stim.value_analog = stim.custom_active
                      ? (int)lroundf((float)constrain(stim.cmd_abs, 0, 100) * stim.current_scaling)
                      : 0;

    const int signedDacStep = stim.custom_active
                            ? ((stim.cmd > 0) ? stim.value_analog : -stim.value_analog)
                            : 0;

    stim.pwm = constrain(stim.value_digital, 0, spike.ledc_Max);

    stim.dac = (int)stim_dac_zero + signedDacStep;

    stim.dacVal = (uint16_t)constrain(stim.dac, 0, dac_max);
    ledcWrite(stim.pin_stim_light, stim.pwm);
    DAC.write(stim.dacVal, stim.pin_stim_current);

    stim.state = stim.custom_active ? (float)stim.cmd : 0.0f;
  }
}
