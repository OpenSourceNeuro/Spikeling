/* SPDX-License-Identifier: GPL-3.0-or-later */
#pragma once

#include <Arduino.h>
#include <driver/uart.h>
#include <cstddef>
#include <cstdint>

/**
 * @file Transport_functions.h
 * @brief UART0 transport for original ESP32 boards with USB-to-UART bridges.
 *
 * The sole binary TX producer is the model loop and its synchronous command
 * handlers. No concurrent Serial.print, debug logger or Wi-Fi writer may use
 * UART0. Arduino Serial remains the RX stream for SerialCommand.
 *
 * TX ring buffering is intentionally disabled: availableForWrite() reports
 * FIFO space and uart_tx_chars() returns actual FIFO admission, without
 * waiting for transmit space. The driver takes its TX mutex; this is not a
 * hard real-time guarantee. Capacity is advisory, not a reservation.
 */
namespace board_transport {
inline constexpr uint32_t min_step_us = 500;
inline constexpr uint32_t max_step_us = 1000000;
inline constexpr uint32_t default_step_us = 2000;
inline constexpr unsigned long baud = 500000;
inline constexpr size_t rx_buffer_bytes = 1024;
inline constexpr uint8_t uart_bits_per_byte = 10; // 8N1
inline constexpr size_t longest_sample_bytes = 20;
inline constexpr size_t longest_status_bytes = 93;
static_assert(longest_sample_bytes * uart_bits_per_byte * 1000000ULL <=
              baud * min_step_us, "UART sample rate exceeds line capacity");
static_assert(default_step_us >= min_step_us && default_step_us <= max_step_us,
              "Invalid default wall-clock period");

inline constexpr bool validStepPeriod(int period_us) {
  return period_us >= int(min_step_us) && period_us <= int(max_step_us);
}

inline bool ready = false;
inline void begin() {
  // Resize only before opening UART0. No TX software ring (zero is intentional).
  const size_t rx_size = Serial.setRxBufferSize(rx_buffer_bytes);
  Serial.setTxBufferSize(0);
  Serial.begin(baud, SERIAL_8N1, 3, 1); // DevKitC USB-UART: RX0 GPIO3, TX0 GPIO1.
  ready = rx_size >= rx_buffer_bytes && uart_is_driver_installed(UART_NUM_0);
}

// A small Port-compatible adapter preserves the shared accounting interface.
// No HardwareSerial::write(): it can wait for space and reports requested,
// not necessarily admitted bytes. Do not retry a partial FIFO admission.
struct FifoPort {
  int availableForWrite() const {
    return ready ? Serial.availableForWrite() : 0;
  }
  size_t write(const uint8_t* frame, size_t size) const {
    if (!ready || !frame || !size || size > longest_status_bytes) return 0;
    const int written = uart_tx_chars(UART_NUM_0,
        reinterpret_cast<const char*>(frame), static_cast<uint32_t>(size));
    return written > 0 ? static_cast<size_t>(written) : 0;
  }
};
inline FifoPort port;
} // namespace board_transport
