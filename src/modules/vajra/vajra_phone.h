/*
 * vajra_phone.h - the phone console transport.
 *
 * One control surface, two radios:
 *   BLE  -> GATT UART (NimBLE), works without joining any network
 *   Wi-Fi-> the existing Bruce web server, WebSocket at /ws
 *
 * Both speak the same wire format the dashboard uses:
 *   newline-terminated JSON, one object per line
 *   phone -> board : {"id":7,"cmd":"subghz.tune","args":{"freq":433920000}}
 *   board -> phone : {"id":7,"ok":true,"data":{...}}
 *                    {"id":7,"ok":false,"error":"not_armed"}
 *
 * The board never trusts the phone for safety. Transmit-driven commands are
 * refused unless the arm switch was set *on the device itself* (hold PUSH for
 * two seconds). A stolen phone therefore cannot fire the radio.
 */
#pragma once

#include <Arduino.h>
#include <functional>

namespace vajra {

/* UUIDs must match docs/VAJRA_PHONE_DASHBOARD.html exactly. */
#define VAJRA_PHONE_SVC "6a1d0001-6a1d-4a1d-9a1d-6a1d00000001"
#define VAJRA_PHONE_RX  "6a1d0002-6a1d-4a1d-9a1d-6a1d00000001"  /* phone writes  */
#define VAJRA_PHONE_TX  "6a1d0003-6a1d-4a1d-9a1d-6a1d00000001"  /* board notifies */

/* A command as it arrives on the wire. Kept deliberately small: the phone
 * sends one command with at most a few scalar arguments. */
struct PhoneCmd {
  int         id   = 0;
  String      name;              /* "subghz.tune"                        */
  long        num  = 0;          /* first numeric arg, if any            */
  String      str;               /* first string arg, if any             */
  bool        hasNum = false;
};

/* Return true if you handled it and filled `out`. Return false and the
 * dispatcher answers error:"unknown_command" - which is what the dashboard
 * shows as a toast, so a missing handler is visible, never silent. */
using PhoneHandler = std::function<bool(const PhoneCmd &cmd, String &out)>;

class PhoneConsole {
public:
  /* Starts BLE advertising as "VAJRA-<last 4 of MAC>". Safe to call once.
   * Returns false if the BLE stack refused to start (low memory is the usual
   * reason) - the Wi-Fi path still works in that case. */
  bool begin(const char *deviceNamePrefix = "VAJRA");

  /* Call from loop(). Drains the BLE write buffer and answers. Non-blocking. */
  void loop();

  /* Register a command. Later registration of the same name replaces it. */
  void on(const char *cmd, PhoneHandler h);

  /* Send an unsolicited line to a connected phone (log lines, alerts). */
  void push(const String &jsonLine);

  /* Feed raw bytes from any transport: a BLE write chunk, or one WebSocket
   * frame. Buffers partial lines and dispatches on every newline. */
  void feedRaw(const String &chunk);

  /* Safety: only the device can arm transmit-driven commands. */
  bool armed() const { return _armed; }
  void setArmed(bool on) { _armed = on; }

  bool connected() const;

private:
  bool dispatch(const String &line, String &reply);
  static bool parseLine(const String &line, PhoneCmd &out);

  struct Entry { String name; PhoneHandler fn; };
  Entry _handlers[24];
  uint8_t _count = 0;

  bool    _started = false;
  bool    _armed   = false;
  String  _rxBuf;
  void   *_server  = nullptr;   /* NimBLE server, kept opaque here */
};

extern PhoneConsole vajraPhone;

}  // namespace vajra
