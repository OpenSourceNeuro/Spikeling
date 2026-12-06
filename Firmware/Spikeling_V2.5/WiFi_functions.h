/** @file WiFi_functions.h
 * @brief Dormant experimental Wi-Fi/WebSocket transport, not the supported USB path.
 * The main sketch does not initialise or service this module and sample broadcast
 * is disabled. Do not enable without a dedicated compatibility and timing review.
 * This dispatcher duplicates only a subset of USB commands; it does not share
 * strict argument parsing or all range checks. Its DT minimum is 1000 us versus
 * USB 200 us. PC1 in VC selects host holding ownership without assigning v_hold.
 * Some indicator/CON calls reuse handlers that consult the USB SCmd token state.
 * Plain-text toFloat and JSON numeric coercion are not equivalent to USB parsing.
 * WebSocket sends are not included in USB acquisition counters. There is no
 * extended VC command field or status-query parity in this experimental path.
 * Review AP credentials/access controls and network send latency before use.
 */
#pragma once

#include <WiFi.h>
#include <WebSocketsServer.h> // (by Markus Sattler / Links2004)
#include <ArduinoJson.h>  //(by Benoit Blanchon)

// Shared timing, stimulus, patch, noise, synapses, PD and USB command handlers.
#include "Serial_functions.h"   // includes General_settings.h
#include "Telemetry_protocol.h"  // SamplePacket wire layout; optional Wi-Fi path remains disabled.

// -----------------------------
// WiFi / WebSocket configuration
// -----------------------------
static const char* WIFI_SSID = "SpikelingAP";
static const char* WIFI_PASS = "spiky";
static constexpr uint16_t WS_PORT = 81;

// If you want the WiFi stream to include your 0xAA 0x55 header:
// - OFF: WS frame is exactly 16 bytes (= SamplePacket)
// - ON : WS frame is 18 bytes (= header + SamplePacket)
static constexpr bool WIFI_SEND_SERIAL_HEADER = false;

// -----------------------------
// Streaming control
// -----------------------------
struct WifiStreamCtrl {
  volatile bool enabled = false;
  volatile uint16_t decim = 5;   // send 1 out of N samples
  uint16_t cnt = 0;
};

inline WifiStreamCtrl wifiStream;
inline WebSocketsServer ws(WS_PORT);

// Route one optional float argument; not equivalent to validated USB dispatch.
static inline void dispatchToken(const String& cmd, bool hasVal, float v) {

  // --- Timing / model
  if (cmd == "DT" && hasVal) {
    int val_us = (int)v;
    if (val_us < 1000) val_us = 1000;
    if (val_us > 1000000) val_us = 1000000;
    timing.step_us = (uint32_t)val_us;
    return;
  }

  // --- Stimulus
  if (cmd == "FR1" && hasVal) {
    if (isfinite(v) && v >= -2147483648.0f && v < 2147483648.0f) {
      stim.freq = (int)v;
      stim.frequency_source = ControlSource::Host;
    }
    return;
  }
  if (cmd == "FR0" && !hasVal) { stim.frequency_source = ControlSource::Physical; return; }

  if (cmd == "ST1" && hasVal) {
    if (isfinite(v) && v >= -2147483648.0f && v < 2147483648.0f) {
      const int val = (int)v;
      stim.str_digital = val;
      stim.str_analog = val;
      stim.strength_source = ControlSource::Host;
    }
    return;
  }
  if (cmd == "ST0" && !hasVal) { stim.strength_source = ControlSource::Physical; return; }

  if (cmd == "SC1" && hasVal) {
    if (isfinite(v) && v >= -2147483648.0f && v < 2147483648.0f) {
      setStimulusMode(StimulusMode::Custom);
      stim.value_custom = (int)v;
    }
    return;
  }
  if (cmd == "SC0" && !hasVal) { setStimulusMode(StimulusMode::BuiltIn); return; }

  if (cmd == "TR")            { if (!hasVal && stim.mode == StimulusMode::Custom) stim.serialTrigger_enable = true; return; }

  // --- Photodiode
  if (cmd == "PG1" && hasVal) {
    const float scaled = v * (0.1f);
    if (isfinite(scaled)) { PD.gain = scaled; PD.gain_source = ControlSource::Host; }
    return;
  }
  if (cmd == "PG0" && !hasVal) { PD.gain_source = ControlSource::Physical; return; }

  if (cmd == "PD1" && hasVal) {
    const float scaled = v * (1.0f);
    if (isfinite(scaled)) { PD.decay = scaled; PD.decay_source = ParameterSource::Host; }
    return;
  }
  if (cmd == "PD0" && !hasVal) { PD.decay_source = ParameterSource::Default; return; }

  if (cmd == "PR1" && hasVal) {
    const float scaled = v * (1.0f);
    if (isfinite(scaled)) { PD.recovery = scaled; PD.recovery_source = ParameterSource::Host; }
    return;
  }
  if (cmd == "PR0" && !hasVal) { PD.recovery_source = ParameterSource::Default; return; }

  // --- Current clamp
  if (cmd == "PC1" && hasVal) {
    patch.current_clamp = v;  // Retain legacy Wi-Fi command behaviour.
    if (clampMode == ClampMode::VoltageClamp) patch.vc_hold_source = ControlSource::Host;
    else patch.cc_source = ControlSource::Host;
    return;
  }
  if (cmd == "PC0") {
    if (clampMode == ClampMode::VoltageClamp) patch.vc_hold_source = ControlSource::Physical;
    else patch.cc_source = ControlSource::Physical;
    return;
  }

  // --- Noise
  if (cmd == "NOA" && hasVal) { setNoiseHostAmplitude(v); return; }
  if (cmd == "NO0" && !hasVal) { selectPhysicalNoise(); return; }

  // --- Synapses
  if (cmd == "SG11" && hasVal) {
    const float scaled = v * (0.25f);
    if (isfinite(scaled)) { syn1.gain = scaled; syn1.gain_source = ControlSource::Host; }
    return;
  }
  if (cmd == "SG10" && !hasVal) { syn1.gain_source = ControlSource::Physical; return; }

  if (cmd == "SD11" && hasVal) {
    const float scaled = v * (1.0f / 1000.0f);
    if (isfinite(scaled)) { syn1.decay = scaled; syn1.decay_source = ParameterSource::Host; }
    return;
  }
  if (cmd == "SD10" && !hasVal) { syn1.decay_source = ParameterSource::Default; return; }

  if (cmd == "SG21" && hasVal) {
    const float scaled = v * (0.25f);
    if (isfinite(scaled)) { syn2.gain = scaled; syn2.gain_source = ControlSource::Host; }
    return;
  }
  if (cmd == "SG20" && !hasVal) { syn2.gain_source = ControlSource::Physical; return; }

  if (cmd == "SD21" && hasVal) {
    const float scaled = v * (1.0f / 1000.0f);
    if (isfinite(scaled)) { syn2.decay = scaled; syn2.decay_source = ParameterSource::Host; }
    return;
  }
  if (cmd == "SD20" && !hasVal) { syn2.decay_source = ParameterSource::Default; return; }

  // --- UI / indicators
  if (cmd == "BZ1") { Buzzer_on();  return; }
  if (cmd == "BZ0") { Buzzer_off(); return; }
  if (cmd == "LED1"){ LED_on();     return; }
  if (cmd == "LED0"){ LED_off();    return; }
  if (cmd == "CON"){ Connected();   return; }

  // Optional: report unknown command back to client (debug)
  // (Keep it short to avoid spamming)
  // ws.broadcastTXT("{\"type\":\"err\",\"msg\":\"Unknown cmd\"}");
}

/**
 * @brief Decode stream configuration, a single token command, or ping.
 * Decimation is limited to 1..500 submitted samples; not a wall-clock interval.
 */
static inline void handleCommandJson(const String& s) {
  StaticJsonDocument<256> doc;
  auto err = deserializeJson(doc, s);
  if (err) return;

  const char* type = doc["type"] | "";

  // {"type":"stream","enable":true,"decim":5}
  if (!strcmp(type, "stream")) {
    if (doc.containsKey("enable")) wifiStream.enabled = (bool)doc["enable"];
    if (doc.containsKey("decim")) {
      int d = (int)doc["decim"];
      if (d < 1) d = 1;
      if (d > 500) d = 500;
      wifiStream.decim = (uint16_t)d;
    }
    return;
  }

  // {"type":"scmd","cmd":"ST1","v":50}
  // {"type":"scmd","cmd":"TR"}        (no value)
  if (!strcmp(type, "scmd")) {
    const char* c = doc["cmd"];
    if (!c) return;
    bool hasVal = doc.containsKey("v");
    float v = hasVal ? (float)doc["v"] : 0.0f;
    dispatchToken(String(c), hasVal, v);
    return;
  }

  // {"type":"ping"} -> {"type":"pong",...}
  if (!strcmp(type, "ping")) {
    StaticJsonDocument<128> out;
    out["type"] = "pong";
    out["ws"] = WS_PORT;
    String resp;
    serializeJson(out, resp);
    ws.broadcastTXT(resp);
    return;
  }
}

static inline void onWsEvent(uint8_t num, WStype_t type, uint8_t * payload, size_t length) {
  switch (type) {
    case WStype_CONNECTED: {
      IPAddress ip = WiFi.softAPIP();
      String hello = String("{\"type\":\"hello\",\"ip\":\"") + ip.toString() +
                     String("\",\"ws\":") + WS_PORT +
                     String(",\"proto\":\"SamplePacket16\"}");
      ws.sendTXT(num, hello);
    } break;

    case WStype_TEXT: {
      String msg((char*)payload, length);
      // JSON or fallback "TOKEN value"
      if (msg.length() && msg[0] == '{') {
        handleCommandJson(msg);
      } else {
        // Minimal plain-text support: "ST1 50"; conversion is not strict.
        int sp = msg.indexOf(' ');
        String c = (sp >= 0) ? msg.substring(0, sp) : msg;
        String rest = (sp >= 0) ? msg.substring(sp + 1) : "";
        rest.trim();
        bool hasVal = rest.length() > 0;
        float v = hasVal ? rest.toFloat() : 0.0f;
        dispatchToken(c, hasVal, v);
      }
    } break;

    default:
      break;
  }
}

/**
 * @brief Start the experimental access point and WebSocket listener.
 * Not called by the current sketch; network startup is not hardware acceptance.
 */
static inline void setupWifiAP() {
  WiFi.mode(WIFI_AP);
  WiFi.setSleep(false); // lower latency for streaming
  WiFi.softAP(WIFI_SSID, WIFI_PASS);

  ws.begin();
  ws.onEvent(onWsEvent);

  // Optional heartbeat to keep Android WebSocket stable:
  // ws.enableHeartbeat(15000, 3000, 2);
}

/**
 * @brief Service WebSocket callbacks; execution time is not guaranteed by the model scheduler.
 */
static inline void wifiLoop() {
  ws.loop();
}

/**
 * @brief Broadcast every Nth supplied legacy sample when streaming is enabled.
 * Uses 16-byte payload or optional 18-byte AA 55 frame, not AA 56.
 * No host acknowledgement or USB transport accounting is provided.
 */
static inline void wifiSendSamplePacket(const SamplePacket& p) {
  if (!wifiStream.enabled) return;
  if (++wifiStream.cnt < wifiStream.decim) return;
  wifiStream.cnt = 0;

  if constexpr (!WIFI_SEND_SERIAL_HEADER) {
    ws.broadcastBIN((const uint8_t*)&p, sizeof(p));              // 16 bytes
  } else {
    uint8_t buf[2 + sizeof(SamplePacket)];
    buf[0] = 0xAA; buf[1] = 0x55;
    memcpy(&buf[2], &p, sizeof(p));
    ws.broadcastBIN(buf, sizeof(buf));                           // 18 bytes
  }
}
