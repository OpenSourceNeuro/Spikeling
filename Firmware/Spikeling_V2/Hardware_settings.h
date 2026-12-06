/* SPDX-License-Identifier: GPL-3.0-or-later */
/*
 * Spikeling — hardware settings for PCB v2.0–v2.4
 * Board: ESP32-WROOM-32 (original ESP32, not ESP32-S3).
 * Repository: https://github.com/OpenSourceNeuro/Spikeling
 * V3 source baseline: d0414d929ed159027a60d3016fe23f8c4a1a94f5
 *
 * V2-M1G: board definitions compiled; measured electrical acceptance pending.
 * Mapping source: V2.2c netlist (representative of v2.0–v2.4, as confirmed by the maintainer).
 * RGB drive follows the archived working firmware and maintainer observations,
 * not the conflicting RGB symbol pin names. Actual LED wiring remains unverified.
 * GPIO numbers are ESP32 GPIOs, not DevKitC header pad numbers.
 * No MCP4922, stimulus RGB, or physical LED toggle exists on this board.
 */

#pragma once

#include <Arduino.h>
#include <cstdint>
#include <SPI.h>
#include <MCP_ADC.h>

// Converter limits are code limits, not electrical or model-unit calibration.
constexpr uint8_t adc_bits = 12;
constexpr uint8_t dac_bits = 8;
constexpr int bits12 = (1 << adc_bits) - 1;    // 4095
constexpr uint16_t dac_max = (1 << dac_bits) - 1;  // 255
constexpr uint16_t stim_dac_zero = (dac_max + 1) / 2;  // 128
constexpr uint16_t stim_dac_span = dac_max - stim_dac_zero;  // 127; symmetric codes 1..255

// Nominal rail/reference from the schematic, not a measured transfer function.
// In particular, the ESP32 DAC output range is not necessarily 0..3.3 V.
constexpr uint16_t adc_reference_mV = 5000;
constexpr uint16_t esp32_supply_nominal_mV = 3300;
constexpr bool legacy_5v_interface = adc_reference_mV == 5000;
// For 5 V boards, SPI levels and button voltages are outside guaranteed
// ESP32/MCP3208 specifications. Firmware cannot correct overvoltage.
// Revision-specific signal scaling will be defined in M1D.

inline MCP3208 ADC1;  // U2: front-panel potentiometers.
inline MCP3208 ADC2;  // U3: external analogue signals.

struct SPI_pins {
  uint8_t sck;
  uint8_t mosi;
  uint8_t miso;
  uint8_t cs_adc1;
  uint8_t cs_adc2;
};

// Deliberately separate channel types. No unused channel is aliased to CH0.
// ADC1 (U2) CH7 is unused; ADC2 (U3) CH4..7 are unused.
struct ADC1_channels {
  uint8_t current_in_pot;
  uint8_t syn1_pot;
  uint8_t syn2_pot;
  uint8_t pd_pot;
  uint8_t stim_str_pot;
  uint8_t stim_freq_pot;
  uint8_t noise_pot;
};

struct ADC2_channels {
  uint8_t syn1_a;
  uint8_t syn2_a;
  uint8_t pd;
  uint8_t current_in;
};

// These are native ESP32 DAC GPIOs, not external DAC channel indices.
// M1D will replace inherited MCP4922 calls with internal DAC writes.
struct InternalDAC_pins {
  uint8_t axon_a;
  uint8_t stim_a;
};

struct GPIO_pins {
  uint8_t syn1_d;
  uint8_t syn2_d;
  uint8_t axon_d;
  uint8_t stim_d;
  uint8_t spike;
  uint8_t led_common_anode;  // Legacy PWM power, active HIGH (observed behaviour).
  uint8_t led_green_cathode; // Legacy digital control, active LOW.
  uint8_t led_blue_cathode;  // Legacy digital control, active LOW.
  uint8_t mode_button;      // Active HIGH, external 10 kOhm pull-down.
  uint8_t buzzer_button;    // Active HIGH, optional; external 10 kOhm pull-down.
};

constexpr uint8_t physicalPresetCount = 12;
constexpr uint8_t modeLineCount = 4;
struct ModeIndicatorPins {
  uint8_t lines[modeLineCount];  // CP1, CP2, CP3, CP4.
};
struct ModeLedDrive {
  uint8_t source;  // Index into pins.mode.lines; drive HIGH.
  uint8_t sink;    // Index into pins.mode.lines; drive LOW.
};

struct HardwarePins {
  SPI_pins spi;
  ADC1_channels adc1;
  ADC2_channels adc2;
  InternalDAC_pins dac;
  GPIO_pins gpio;
  ModeIndicatorPins mode;
};

inline constexpr HardwarePins pins = {
  .spi = {
    .sck = 18,
    .mosi = 32,
    .miso = 33,
    .cs_adc1 = 0,
    .cs_adc2 = 4
  },
  .adc1 = {
    .current_in_pot = 0, // RV3: patch current/holding control.
    .syn1_pot = 1,      // RV1.
    .syn2_pot = 2,      // RV2.
    .pd_pot = 3,        // RV5.
    .stim_str_pot = 4,  // RV6.
    .stim_freq_pot = 5, // RV7.
    .noise_pot = 6      // RV4.
  },
  .adc2 = {
    .syn1_a = 0,       // J2 ring: presynaptic Vm 1.
    .syn2_a = 1,       // J3 ring: presynaptic Vm 2.
    .pd = 2,           // SFH 203 P / R10 sense node.
    .current_in = 3    // J4 ring: external Current-In.
  },
  .dac = {
    .axon_a = 25,      // DAC1, J1 ring.
    .stim_a = 26       // DAC2, J5 ring.
  },
  .gpio = {
    .syn1_d = 35,      // J2 tip; input-only, no internal pulls.
    .syn2_d = 34,      // J3 tip; input-only, no internal pulls.
    .axon_d = 15,      // J1 tip; direct output, logical spike HIGH.
    .stim_d = 22,      // J5 tip via resistor; optical PWM.
    .spike = 13,       // Buzzer output; legacy drive.
    .led_common_anode = 27,
    .led_green_cathode = 14,
    .led_blue_cathode = 12,
    .mode_button = 39, // SW1, external pull-down; INPUT only.
    .buzzer_button = 36 // SW2; disabled by default.
  },
  .mode = {
    .lines = {2, 5, 19, 21}
  }
};

// D2..D13, preset indices 0..11. Values are CP line indices, not GPIOs.
// The two unselected lines must be high-impedance. Driver sequencing
// (all lines Hi-Z before enabling source/sink) belongs to the indicator phase.
inline constexpr ModeLedDrive modeLedMatrix[physicalPresetCount] = {
  {0, 1}, // D2
  {1, 0}, // D3
  {1, 2}, // D4
  {2, 1}, // D5
  {2, 3}, // D6
  {3, 2}, // D7
  {0, 2}, // D8
  {2, 0}, // D9
  {1, 3}, // D10
  {3, 1}, // D11
  {0, 3}, // D12
  {3, 0}  // D13
};

// Verify the complete directed matrix: four lines, 12 distinct ordered pairs.
constexpr bool validModeLedMatrix() {
  bool seen[modeLineCount][modeLineCount] = {};
  for (const auto& led : modeLedMatrix) {
    if (led.source >= modeLineCount || led.sink >= modeLineCount ||
        led.source == led.sink || seen[led.source][led.sink]) return false;
    seen[led.source][led.sink] = true;
  }
  return true;
}

template <unsigned N>
constexpr bool uniqueChannels(const uint8_t (&channels)[N], uint8_t limit) {
  for (unsigned i = 0; i < N; ++i) {
    if (channels[i] >= limit) return false;
    for (unsigned j = i + 1; j < N; ++j) {
      if (channels[i] == channels[j]) return false;
    }
  }
  return true;
}

constexpr uint8_t adc1UsedChannels[] = {
  pins.adc1.current_in_pot, pins.adc1.syn1_pot, pins.adc1.syn2_pot,
  pins.adc1.pd_pot, pins.adc1.stim_str_pot, pins.adc1.stim_freq_pot,
  pins.adc1.noise_pot
};
constexpr uint8_t adc2UsedChannels[] = {
  pins.adc2.syn1_a, pins.adc2.syn2_a, pins.adc2.pd, pins.adc2.current_in
};
constexpr uint8_t usedGpios[] = {
  pins.spi.sck, pins.spi.mosi, pins.spi.miso, pins.spi.cs_adc1, pins.spi.cs_adc2,
  pins.dac.axon_a, pins.dac.stim_a, pins.gpio.syn1_d, pins.gpio.syn2_d,
  pins.gpio.axon_d, pins.gpio.stim_d, pins.gpio.spike, pins.gpio.led_common_anode,
  pins.gpio.led_green_cathode, pins.gpio.led_blue_cathode,
  pins.gpio.mode_button, pins.gpio.buzzer_button,
  pins.mode.lines[0], pins.mode.lines[1], pins.mode.lines[2], pins.mode.lines[3]
};

static_assert(adc_bits == 12 && bits12 == 4095, "MCP3208 code range");
static_assert(dac_bits == 8 && dac_max == 255, "ESP32 DAC code range");
static_assert(stim_dac_zero == 128 && stim_dac_span == 127, "Symmetric stimulus code range");
static_assert(uniqueChannels(adc1UsedChannels, 8), "ADC1 channels must be unique and valid");
static_assert(uniqueChannels(adc2UsedChannels, 8), "ADC2 channels must be unique and valid");
static_assert(uniqueChannels(usedGpios, 40), "GPIO assignments must be unique and in range");
static_assert(pins.dac.axon_a == 25 && pins.dac.stim_a == 26, "Native ESP32 DAC GPIOs");
static_assert(physicalPresetCount == modeLineCount * (modeLineCount - 1) &&
              validModeLedMatrix(), "Invalid Charlieplexing matrix");

// Bring-up considerations:
// - GPIO0, 2, 5, 12 and 15 are strapping pins. Do not disturb boot straps;
//   initialise the Charlieplexing lines and LED drivers safely after boot.
// - GPIO34, 35, 36 and 39 have no internal pulls. Disconnected synaptic
//   TTL inputs may float; verify on hardware rather than inventing a pull.
// - GPIO39 mode and optional buzzer button use external pull-downs.
// - Do not configure unused V3 peripherals or substitute dummy GPIO numbers.
