/*
 * vajra_phone.cpp - phone console implementation.
 *
 * Deliberately dependency-light: the JSON parser here handles exactly the
 * shape the dashboard sends (flat object, scalar args) and nothing else. A
 * full JSON library on the control path is a liability - 4 KB allocations on
 * a board that is already running a TFT, three radios and a web server.
 *
 * Compile with -DVAJRA_NO_BLE to build Wi-Fi-only (saves ~110 KB of flash).
 */
#include "vajra_phone.h"

#ifndef VAJRA_NO_BLE
#include <NimBLEDevice.h>
#endif

namespace vajra {

PhoneConsole vajraPhone;

/* ------------------------------------------------------------------ */
/*  minimal parsing: pull "cmd":"x", "id":n, "freq":n, "payload":"x"   */
/* ------------------------------------------------------------------ */
static bool findString(const String &s, const char *key, String &out) {
  String pat = String("\"") + key + "\":\"";
  int i = s.indexOf(pat);
  if (i < 0) return false;
  i += pat.length();
  int j = s.indexOf('"', i);
  if (j < 0) return false;
  out = s.substring(i, j);
  return true;
}

static bool findNumber(const String &s, const char *key, long &out) {
  String pat = String("\"") + key + "\":";
  int i = s.indexOf(pat);
  if (i < 0) return false;
  i += pat.length();
  while (i < (int)s.length() && s[i] == ' ') i++;
  int j = i;
  if (j < (int)s.length() && (s[j] == '-' || s[j] == '+')) j++;
  while (j < (int)s.length() && isDigit(s[j])) j++;
  if (j == i) return false;
  out = s.substring(i, j).toInt();
  return true;
}

bool PhoneConsole::parseLine(const String &line, PhoneCmd &out) {
  if (!findString(line, "cmd", out.name)) return false;
  long idLong = 0;
  if (findNumber(line, "id", idLong)) out.id = (int)idLong;   /* best-effort */
  out.hasNum = findNumber(line, "freq", out.num);
  if (!out.hasNum) out.hasNum = findNumber(line, "ch", out.num);
  if (!findString(line, "payload", out.str)) findString(line, "arg", out.str);
  return true;
}

/* ------------------------------------------------------------------ */
/*  dispatch                                                           */
/* ------------------------------------------------------------------ */
bool PhoneConsole::dispatch(const String &line, String &reply) {
  PhoneCmd cmd;
  if (!parseLine(line, cmd)) {
    reply = "{\"ok\":false,\"error\":\"bad_json\"}";
    return true;
  }

  /* arm switch: the one thing a phone may not do on its own */
  if (cmd.name == "arm.set") {
    bool want = line.indexOf("true") >= 0;
    if (want) {
      reply = "{\"id\":" + String(cmd.id) + ",\"ok\":false,\"error\":\"arm_on_device\"}";
      return true;
    }
    _armed = false;
    reply = "{\"id\":" + String(cmd.id) + ",\"ok\":true,\"data\":{\"armed\":false}}";
    return true;
  }

  for (uint8_t i = 0; i < _count; i++) {
    if (_handlers[i].name == cmd.name) {
      String data;
      if (!_handlers[i].fn(cmd, data)) {
        reply = "{\"id\":" + String(cmd.id) + ",\"ok\":false,\"error\":\"rejected\"}";
      } else {
        reply = "{\"id\":" + String(cmd.id) + ",\"ok\":true,\"data\":" +
                (data.length() ? data : String("{}")) + "}";
      }
      return true;
    }
  }
  reply = "{\"id\":" + String(cmd.id) + ",\"ok\":false,\"error\":\"unknown_command\"}";
  return true;
}

void PhoneConsole::on(const char *cmd, PhoneHandler h) {
  for (uint8_t i = 0; i < _count; i++) {
    if (_handlers[i].name == cmd) { _handlers[i].fn = h; return; }
  }
  if (_count >= (sizeof(_handlers) / sizeof(_handlers[0]))) return;
  _handlers[_count].name = cmd;
  _handlers[_count].fn   = h;
  _count++;
}

/* ------------------------------------------------------------------ */
/*  BLE transport                                                      */
/* ------------------------------------------------------------------ */
#ifndef VAJRA_NO_BLE

static NimBLECharacteristic *gTx = nullptr;

/* NimBLE-Arduino 2.x passes a NimBLEConnInfo& to every callback; 1.x passed
 * only the attribute. Taking the arguments and ignoring them compiles under
 * both, which is why the parameter types are spelled out in full. */
class PhoneRxCB : public NimBLECharacteristicCallbacks {
  void onWrite(NimBLECharacteristic *c, NimBLEConnInfo &) override {
    String chunk = c->getValue().c_str();     /* already UTF-8 */
    vajraPhone.feedRaw(chunk);
  }
};

class PhoneServerCB : public NimBLEServerCallbacks {
  void onConnect(NimBLEServer *, NimBLEConnInfo &) override {
    /* one client only: advertising stops, so a second phone cannot listen in */
    NimBLEDevice::stopAdvertising();
  }
  void onDisconnect(NimBLEServer *, NimBLEConnInfo &, int) override {
    NimBLEDevice::startAdvertising();
  }
};

#endif  /* VAJRA_NO_BLE */

bool PhoneConsole::begin(const char *prefix) {
  _started = true;
  _rxBuf.reserve(512);

#ifndef VAJRA_NO_BLE
  String name = String(prefix) + "-" + String((uint32_t)(ESP.getEfuseMac() & 0xFFFF), HEX);
  NimBLEDevice::init(name.c_str());
  NimBLEDevice::setPower(ESP_PWR_LVL_P9);        /* ~+9 dBm, indoor control range */

  NimBLEServer *srv = NimBLEDevice::createServer();
  srv->setCallbacks(new PhoneServerCB());

  NimBLEService *svc = srv->createService(VAJRA_PHONE_SVC);

  NimBLECharacteristic *rx = svc->createCharacteristic(
      VAJRA_PHONE_RX, NIMBLE_PROPERTY::WRITE | NIMBLE_PROPERTY::WRITE_NR);
  rx->setCallbacks(new PhoneRxCB());

  gTx = svc->createCharacteristic(VAJRA_PHONE_TX,
                                  NIMBLE_PROPERTY::NOTIFY | NIMBLE_PROPERTY::READ);

  svc->start();

  NimBLEAdvertising *adv = NimBLEDevice::getAdvertising();
  adv->addServiceUUID(VAJRA_PHONE_SVC);
  adv->setName(name.c_str());
  adv->start();

#endif
  return _started;
}

bool PhoneConsole::connected() const {
#ifndef VAJRA_NO_BLE
  NimBLEServer *s = NimBLEDevice::getServer();
  return s && s->getConnectedCount() > 0;
#else
  return false;
#endif
}

void PhoneConsole::push(const String &line) {
#ifndef VAJRA_NO_BLE
  if (!gTx || !connected()) return;
  gTx->setValue((uint8_t *)(line + "\n").c_str(), line.length() + 1);
  gTx->notify();
#else
  (void)line;
#endif
}

/* Feed raw bytes from either transport (BLE chunk or WS message). */
void PhoneConsole::feedRaw(const String &chunk) {
  _rxBuf += chunk;
  int nl;
  while ((nl = _rxBuf.indexOf('\n')) >= 0) {
    String line = _rxBuf.substring(0, nl);
    _rxBuf.remove(0, nl + 1);
    line.trim();
    if (!line.length()) continue;
    String reply;
    dispatch(line, reply);
    push(reply);
  }
  if (_rxBuf.length() > 1024) _rxBuf = "";   /* runaway client, drop it */
}

void PhoneConsole::loop() {
  /* BLE is interrupt-driven; nothing to poll. Kept for symmetry with the
   * Wi-Fi transport, which the web server drives from its own task. */
}

}  // namespace vajra
