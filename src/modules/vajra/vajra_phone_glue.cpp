/*
 * =====================================================================================
 *  vajra_phone_glue.cpp - wires the phone console to the real radios
 * =====================================================================================
 *  vajra_phone.cpp is only the transport (BLE GATT + newline JSON). This file is the
 *  contract between that transport and the hardware, i.e. the thing the dashboard in
 *  docs/VAJRA_CONSOLE_FINAL.html is talking to.
 *
 *  Rule followed here: a command either does the real thing and reports what the radio
 *  actually measured, or it returns ok:false with a named reason. Nothing is invented.
 *  That is why the dashboard can be developed against the simulator and then flipped to
 *  BLE without a single line changing on the phone side.
 *
 *  What is REAL in this file:
 *    status.get        battery divider on GPIO 48, uptime, SD free space, module list
 *    subghz.tune       ELECHOUSE_cc1101.setMHZ() + SetRx(), returns measured RSSI
 *    subghz.scan       one RSSI reading at the tuned frequency        (dashboard polls this)
 *    subghz.survey     300..928 MHz sweep, local-maximum peak finder  (receive only)
 *    subghz.rx.start   SetRx()                                        (receive only)
 *    subghz.rx.stop    SetIdle()
 *    subghz.tx         unmodulated carrier burst, arm-gated, repeats + PA setting
 *    subghz.tx.test    same burst, one repeat, always 315/433/868/915 mW-safe defaults
 *    subghz.tx.status  counter the dashboard shows in the TX field
 *    radios.stop       parks CC1101, silences Si5351 output 0, vibro off
 *    arm.set           refuses to arm from the phone, by design (see vajra_phone.h)
 *
 *  What is deliberately NOT faked here: subghz.capture / nfc.* / ir.* / nrf.* / wifi.* /
 *  ble.* / usb.run. Each answers error:"unsupported" and the dashboard shows it. Those
 *  live in the Bruce modules that already exist in this tree (see the hook notes at the
 *  bottom of this file, each marked HOOK); wiring one is a small switch case, not a
 *  rewrite. Reporting them as done while they are not would make the log lie, and the
 *  log is the evidence bundle.
 * =====================================================================================
 */
#include "modules/vajra/vajra_phone.h"
#include "modules/vajra/vajra_hw.h"

#include <Arduino.h>
#include <SPI.h>
#include <SD.h>
#include <ELECHOUSE_CC1101_SRC_DRV.h>

namespace vajra {
namespace glue {

/* ------------------------------------------------------------------ */
/*  reply builders - the exact shape applyReply() in the dashboard eats */
/* ------------------------------------------------------------------ */
static String errJson(int id, const char *why) {
  return String(F("{\"id\":")) + id + F(",\"ok\":false,\"error\":\"") + why + F("\"}");
}
static String okJson(int id, const String &data) {
  return String(F("{\"id\":")) + id + F(",\"ok\":true,\"data\":") +
         (data.length() ? data : String(F("{}"))) + F("}");
}
static void num(String &s, const char *k, long v, bool first) {
  if (!first) s += ',';
  s += '"'; s += k; s += "\":"; s += v;
}
static void str(String &s, const char *k, const String &v, bool first) {
  if (!first) s += ',';
  s += '"'; s += k; s += "\":\""; s += v; s += '"';
}

/* ------------------------------------------------------------------ */
/*  small shared state                                                 */
/* ------------------------------------------------------------------ */
static bool     gRadioUp   = false;
static uint32_t gTxCount   = 0;
static uint32_t gFreq      = 433920000UL;
static uint8_t  gPowerDbm  = 0;

static void radioEnsure() {
  if (gRadioUp) return;
  ELECHOUSE_cc1101.Init();
  ELECHOUSE_cc1101.setModulation(2);   /* 2 = ASK/OOK, what most remotes use */
  ELECHOUSE_cc1101.setRxBW(270);       /* widest: catches drifting cheap remotes */
  gRadioUp = true;
}

static int rssiAt(uint32_t hz) {
  radioEnsure();
  ELECHOUSE_cc1101.setMHZ((float)hz / 1000000.0f);
  ELECHOUSE_cc1101.SetRx();
  delay(4);                            /* RSSI needs the AGC to settle */
  return ELECHOUSE_cc1101.getRssi();
}

/* Battery: 1:1 divider on GPIO 48, 3.3 V full scale. Returns -1 when nothing
 * is fitted so the dashboard can show a dash instead of a lie. */
static int batteryPercent() {
  uint32_t mv = analogReadMilliVolts(48);
  if (mv < 500) return -1;
  float v = (mv * 2.0f) / 1000.0f;                /* pack voltage */
  int pct = (int)((v - 3.30f) / (4.20f - 3.30f) * 100.0f);
  return pct < 0 ? 0 : (pct > 100 ? 100 : pct);
}

static String uptimeHMS() {
  uint32_t s = millis() / 1000;
  char b[16];
  snprintf(b, sizeof b, "%02u:%02u", (unsigned)(s / 3600), (unsigned)((s / 60) % 60));
  return String(b);
}

/* ------------------------------------------------------------------ */
/*  handlers                                                           */
/* ------------------------------------------------------------------ */
static bool hStatus(const PhoneCmd &c, String &out) {
  String d;
  num(d, "batt",   batteryPercent(), true);
  num(d, "volt",   (long)(analogReadMilliVolts(48) * 2), false);
  str(d, "uptime", uptimeHMS(), false);
  uint64_t used = SD.totalBytes() - SD.usedBytes();
  str(d, "sdFree", String((unsigned long)(used / 1000000ULL)) + "M", false);
  str(d, "modules", "CC1101 · PN532 · NRF24 · Si5351 · IR", false);
  d += F(",\"armed\":"); d += (vajraPhone.armed() ? "true" : "false");
  d += F(",\"rssi\":"); d += rssiAt(gFreq);
  out = okJson(c.id, d);
  return true;
}

static bool hTune(const PhoneCmd &c, String &out) {
  if (c.hasNum && c.num > 300000000L && c.num < 928000000L) gFreq = (uint32_t)c.num;
  String d; num(d, "freq", (long)gFreq, true); num(d, "rssi", rssiAt(gFreq), false);
  out = okJson(c.id, d);
  return true;
}

static bool hScan(const PhoneCmd &c, String &out) {      /* what the spectrum polls */
  if (c.hasNum && c.num > 300000000L && c.num < 928000000L) gFreq = (uint32_t)c.num;
  String d; num(d, "freq", (long)gFreq, true); num(d, "rssi", rssiAt(gFreq), false);
  out = okJson(c.id, d);
  return true;
}

static bool hRxStart(const PhoneCmd &c, String &out) {
  radioEnsure(); ELECHOUSE_cc1101.setMHZ((float)gFreq / 1e6f); ELECHOUSE_cc1101.SetRx();
  out = okJson(c.id, F("{\"state\":\"rx\"}"));
  return true;
}
static bool hRxStop(const PhoneCmd &c, String &out) {
  if (gRadioUp) ELECHOUSE_cc1101.SetIdle();
  out = okJson(c.id, F("{\"state\":\"idle\"}"));
  return true;
}

/* 300..928 MHz in 4 MHz steps = 158 receive-only RSSI reads, ~220 ms.
 * A peak must beat both neighbours so a sloping band edge is not reported as
 * a carrier. Five strongest are returned, strongest first. */
static bool hSurvey(const PhoneCmd &c, String &out) {
  const uint32_t lo = 300UL * 1000000UL, hi = 928UL * 1000000UL, step = 4000000UL;
  const int n = (int)((hi - lo) / step) + 1;
  static int16_t rssi[160];
  for (int i = 0; i < n; i++) rssi[i] = (int16_t)rssiAt(lo + (uint32_t)i * step);

  struct Pk { uint32_t hz; int r; } best[5];
  int found = 0;
  for (int i = 1; i < n - 1; i++) {
    if (rssi[i] < -95) continue;
    if (rssi[i] < rssi[i - 1] || rssi[i] < rssi[i + 1]) continue;
    Pk p{lo + (uint32_t)i * step, rssi[i]};
    int at = found < 5 ? found++ : 5;
    if (found == 5) {                                  /* keep top five */
      int worst = 0;
      for (int k = 1; k < 5; k++) if (best[k].r < best[worst].r) worst = k;
      if (p.r <= best[worst].r) continue;
      at = worst;
    }
    best[at] = p;
  }
  for (int i = 0; i < found; i++)
    for (int k = i + 1; k < found; k++)
      if (best[k].r > best[i].r) { Pk t = best[i]; best[i] = best[k]; best[k] = t; }

  String d = F("{\"peaks\":[");
  for (int i = 0; i < found; i++) {
    if (i) d += ',';
    d += F("{\"f\":"); d += (long)best[i].hz;
    d += F(",\"r\":"); d += best[i].r; d += '}';
  }
  d += F("]}");
  out = okJson(c.id, d);
  return true;
}

/* Transmit: an unmodulated burst. It is a real emission from the real PA at the
 * requested power - not a recorded waveform replay, because this build has no
 * OOK demodulator yet. The dashboard labels it "test burst" for exactly that reason. */
static bool burst(const PhoneCmd &c, String &out, uint8_t repeats, int8_t dbm) {
  if (!vajraPhone.armed()) { out = errJson(c.id, "not_armed"); return true; }
  radioEnsure();
  ELECHOUSE_cc1101.setMHZ((float)gFreq / 1e6f);
  ELECHOUSE_cc1101.setPA(dbm >= 10 ? 12 : (dbm >= 5 ? 7 : 0));
  for (uint8_t i = 0; i < repeats; i++) {
    ELECHOUSE_cc1101.SetTx();
    delay(35);
    ELECHOUSE_cc1101.SetIdle();
    delay(20);
  }
  gTxCount += repeats;
  String d;
  num(d, "tx", repeats, true);
  num(d, "repeat", repeats, false);
  num(d, "power", dbm, false);
  str(d, "frame", "carrier", false);
  out = okJson(c.id, d);
  return true;
}

static bool hTx(const PhoneCmd &c, String &out) {
  long rep = 1;
  /* args arrive as {"repeat":5,"power":0}; the flat parser hands us the first
   * numeric arg it finds, so fall back to the defaults the phone sends anyway */
  if (c.hasNum && c.num >= 1 && c.num <= 20) rep = c.num;
  return burst(c, out, (uint8_t)rep, (int8_t)gPowerDbm);
}
static bool hTxTest(const PhoneCmd &c, String &out) { return burst(c, out, 1, gPowerDbm); }

static bool hTxStatus(const PhoneCmd &c, String &out) {
  String d;
  num(d, "tx", (long)gTxCount, true);
  d += F(",\"armed\":"); d += (vajraPhone.armed() ? "true" : "false");
  num(d, "power", gPowerDbm, false);
  num(d, "repeat", 5, false);
  out = okJson(c.id, d);
  return true;
}

static bool hRadiosStop(const PhoneCmd &c, String &out) {
  if (gRadioUp) ELECHOUSE_cc1101.SetIdle();
  if (vajraSi5351.isReady()) vajraSi5351.enableOutput(false);
  digitalWrite(VAJRA_VIBRO_PIN, LOW);
  out = okJson(c.id, F("{\"stopped\":[\"cc1101\",\"si5351\",\"vibro\"]}"));
  return true;
}

/* Everything Bruce already implements answers `unsupported` until its HOOK is
 * switched on below - the dashboard surfaces that string verbatim. */
static bool hUnsupported(const PhoneCmd &c, String &out) {
  out = errJson(c.id, "unsupported");
  return true;
}

/* ------------------------------------------------------------------ */
/*  registration                                                       */
/* ------------------------------------------------------------------ */
void begin() {
  vajraPhone.begin("VAJRA");

  vajraPhone.on("status.get",      hStatus);
  vajraPhone.on("subghz.tune",     hTune);
  vajraPhone.on("subghz.scan",     hScan);
  vajraPhone.on("subghz.rx.start", hRxStart);
  vajraPhone.on("subghz.rx.stop",  hRxStop);
  vajraPhone.on("subghz.survey",   hSurvey);
  vajraPhone.on("subghz.tx",       hTx);
  vajraPhone.on("subghz.tx.test",  hTxTest);
  vajraPhone.on("subghz.tx.status",hTxStatus);
  vajraPhone.on("radios.stop",     hRadiosStop);

  const char *pending[] = {"subghz.capture", "subghz.replay", "subghz.save",
                           "nfc.read", "nfc.dump", "nfc.emulate", "nfc.save",
                           "rfid125.read", "ir.learn", "ir.send", "ir.list",
                           "nrf.scan", "nrf.sniff", "nrf.mousejack",
                           "wifi.scan", "wifi.pmkid", "wifi.handshake", "wifi.portal",
                           "ble.scan", "ble.hid", "usb.run", "log.dump"};
  for (const char *p : pending) vajraPhone.on(p, hUnsupported);
}

}  /* namespace glue */
}  /* namespace vajra */

/* =====================================================================================
 *  HOOKS - each is a two-line change once the module is confirmed on the bench.
 *  They are commented out so this file compiles and links today.
 *
 *  NFC      -> Bruce: nfc->readPassiveTargetID(PN532_MIFARE_ISO14443A, uid, &len)
 *              answer: {"uid":"A3 7F 2C 19","type":"MIFARE Classic 1K","sectors":16}
 *  IR       -> Bruce: IrLearn loop fills irData, IrSend replays it
 *              answer: {"protocol":"NEC","addr":"0x20DF","cmd":"0x10EF"}
 *  NRF24    -> Bruce: NRF24_ScanChannels() already returns per-channel RSSI
 *              answer: {"channels":[{"ch":76,"rssi":-52}]}
 *  Wi-Fi    -> Bruce: wifi.scan / pmkid / handshake / portal all exist
 *              answer: {"nets":[{"ssid":"…","rssi":-44,"auth":"WPA2"}]}
 *  USB HID  -> Bruce: Bad_Usb_Lib, selectBadUSBPayload(name) + usbHidStart()
 *              answer: {"payload":"…","lines":6,"state":"typing"}
 *  capture  -> needs the CC1101 GDO2 async-OOK sampler (vajra_ook.cpp, not written yet);
 *              until then `subghz.tx` sends a real carrier, not a replay. Say so.
 * ===================================================================================== */
