/* SPDX-License-Identifier: GPL-3.0-or-later */
#pragma once

#include <cstdint>
#include "Hardware_settings.h"

/**
 * @file AnalogIO_functions.h
 * @brief Logical 12-bit analogue inputs for the original ESP32 V2 boards.
 *
 * The physical mapping is owned by Hardware_settings.h. This layer selects
 * the correct MCP3208 and channel; it does not normalise, filter, calibrate,
 * cache or convert raw counts into physical voltage or model units.
 * Calls are synchronous on the existing firmware execution path.
 * No ADC reads occur until a consumer explicitly requests one.
 */

enum class AnalogInput : uint8_t {
  PatchPot,
  Synapse1GainPot,
  Synapse2GainPot,
  PhotodiodeGainPot,
  StimulusStrengthPot,
  StimulusFrequencyPot,
  NoisePot,
  Synapse1Vm,
  Synapse2Vm,
  Photodiode,
  CurrentIn
};

namespace AnalogIO {

// SPI and chip selects must already be configured by HardwareSettings().
// Preserve the inherited startup order; bus setup remains in M1E.
inline void beginConverters() {
  ADC1.begin(pins.spi.cs_adc1);
  ADC2.begin(pins.spi.cs_adc2);
}

/**
 * @brief Read one raw 12-bit observation from the selected logical input.
 * @pre Both external ADCs have been initialised.
 * @return Raw MCP3208 code (0..4095) for any valid AnalogInput.
 * @note Callers use named enum values or immutable synapse configuration.
 *       An invalid cast to AnalogInput returns zero without an SPI read;
 *       it never aliases an unrelated hardware channel.
 */
inline uint16_t read(AnalogInput input) {
  switch (input) {
    // U2 / ADC1: front-panel potentiometers.
    case AnalogInput::PatchPot:             return ADC1.read(pins.adc1.current_in_pot);
    case AnalogInput::Synapse1GainPot:       return ADC1.read(pins.adc1.syn1_pot);
    case AnalogInput::Synapse2GainPot:       return ADC1.read(pins.adc1.syn2_pot);
    case AnalogInput::PhotodiodeGainPot:     return ADC1.read(pins.adc1.pd_pot);
    case AnalogInput::StimulusStrengthPot:   return ADC1.read(pins.adc1.stim_str_pot);
    case AnalogInput::StimulusFrequencyPot:  return ADC1.read(pins.adc1.stim_freq_pot);
    case AnalogInput::NoisePot:              return ADC1.read(pins.adc1.noise_pot);

    // U3 / ADC2: external analogue signals.
    case AnalogInput::Synapse1Vm:            return ADC2.read(pins.adc2.syn1_a);
    case AnalogInput::Synapse2Vm:            return ADC2.read(pins.adc2.syn2_a);
    case AnalogInput::Photodiode:            return ADC2.read(pins.adc2.pd);
    case AnalogInput::CurrentIn:             return ADC2.read(pins.adc2.current_in);
  }
  return 0;
}

} // namespace AnalogIO
