/*
 * =====================================================================================
 *  VAJRA hardware layer  -  the parts Bruce does not know about
 * =====================================================================================
 *  Bruce already drives: CC1101, NRF24, PN532, RDM6300 (125 kHz), IR TX/RX,
 *  1-Wire/iButton, one-pin 315 MHz RF, SD, and everything Wi-Fi/BLE.
 *
 *  This file adds the four things it has no concept of:
 *    1. Si5351A signal generator      (I2C 0x60)   - not in Bruce at all
 *    2. Vibration motor               (GPIO 46, 10k pull-down)
 *    3. Simple melody buzzer          (GPIO 47)
 *    4. A narrow SSD1306 raw driver   (I2C 0x3C)    - Bruce is TFT-only
 *
 *  Wiring assumed (see boards/vajra-s3/interface.cpp):
 *    Si5351  SDA 8  SCL 18  addr 0x60
 *    OLED    SDA 8  SCL 18  addr 0x3C or 0x3D
 *
 *  The OLED is OPTIONAL. If it is not fitted, Oled::begin() fails its address
 *  probe, sets _ready = false and every later call returns immediately - so the
 *  firmware runs normally on a TFT-only build. __has__vajraOled() tells you at
 *  runtime whether the panel answered.
 *    Vibro   46 -> 1k -> 2N2222 base, motor across 5V with 1N4148 flyback + 10k PD
 *    Buzzer  47 -> 1k -> 2N2222 base, 8 ohm speaker from 5V
 * =====================================================================================
 */

#ifndef __VAJRA_HW_H__
#define __VAJRA_HW_H__

#include <Arduino.h>
#include <Wire.h>

// ---------------------------------------------------------------------------------
//  Si5351A  -  signal generator, 8 kHz .. 160 MHz
// ---------------------------------------------------------------------------------
#define VAJRA_SI5351_ADDR 0x60
#define VAJRA_VIBRO_PIN   46   /* strapping pin - 10k pull-down to GND is mandatory */
#define VAJRA_BUZZER_PIN  47

namespace vajra {

class Si5351 {
public:
    // Returns true if the chip answered at 0x60.
    bool begin(TwoWire &bus = Wire, uint8_t addr = VAJRA_SI5351_ADDR);

    // Set output 0 to freqHz using a 25 MHz reference crystal.
    // range: 8000 .. 160000000 Hz. Returns false if out of range or not begun.
    bool setFrequency(uint32_t freqHz);

    // Turn output 0 on/off (the chip has 8 mA / 6 mA / 4 mA / 2 mA drive steps)
    bool enableOutput(bool on);

    // Drive strength: 0=2mA 1=4mA 2=6mA 3=8mA
    bool setDriveStrength(uint8_t step);

    bool isReady() const { return _ready; }
    uint32_t currentFrequency() const { return _freq; }

private:
    bool writeReg(uint8_t reg, uint8_t val);
    bool readReg(uint8_t reg, uint8_t &val);
    bool configurePLL(uint32_t freqHz);
    TwoWire *_wire = nullptr;
    uint8_t _addr = VAJRA_SI5351_ADDR;
    bool _ready = false;
    uint32_t _freq = 0;
};

// ---------------------------------------------------------------------------------
//  Vibration motor + buzzer
// ---------------------------------------------------------------------------------
class Haptics {
public:
    void begin();
    // pulse the motor for ms milliseconds (blocking but short - call from a menu fn)
    void buzz(uint16_t ms = 40);
    // a short confirming double-tap, used after a successful scan/save
    void confirm();
    void setEnabled(bool on) { _enabled = on; }
    bool enabled() const { return _enabled; }

private:
    bool _enabled = true;
};

class Buzzer {
public:
    void begin();
    // square wave on the pin for ms milliseconds at freqHz
    void tone(uint16_t freqHz, uint16_t ms);
    void beep() { tone(2000, 40); }
    void errorTone() { tone(400, 250); }
    void successTone();
    void setEnabled(bool on) { _enabled = on; }
    bool enabled() const { return _enabled; }

private:
    bool _enabled = true;
};

// ---------------------------------------------------------------------------------
//  Minimal SSD1306 driver - just enough for a status screen.
//  Deliberately tiny: no fonts beyond a 5x7 ASCII table, no graphics library.
// ---------------------------------------------------------------------------------
#define VAJRA_OLED_ADDR     0x3C   /* most 0.96" SSD1306 boards */
#define VAJRA_OLED_ADDR_ALT 0x3D   /* some ship with the DC pin strapped high */

class Oled {
public:
    // Probes 0x3C first, then 0x3D. Returns false (and stays inert) if neither answers.
    bool begin(TwoWire &bus = Wire, uint8_t addr = VAJRA_OLED_ADDR);
    bool isReady() const { return _ready; }

    void clear();
    void flush();

    // 5x7 font, 21 chars per line at scale 1, 7 usable lines on a 128x64 panel
    void text(uint8_t x, uint8_t y, const char *s, uint8_t scale = 1);

    // header bar + up to 5 body lines, used by every VAJRA screen
    void statusScreen(const char *title, const char *l1 = "", const char *l2 = "",
                      const char *l3 = "", const char *l4 = "", const char *l5 = "");

private:
    void cmd(uint8_t c);
    void setCursor(uint8_t page, uint8_t col);
    TwoWire *_wire = nullptr;
    uint8_t _addr = VAJRA_OLED_ADDR;
    bool _ready = false;
    uint8_t _buf[128 * 8]; // 8 pages of 128 columns
};

} // namespace vajra

// ---------------------------------------------------------------------------------
//  Singletons - defined in vajra_hw.cpp
// ---------------------------------------------------------------------------------
extern vajra::Si5351 vajraSi5351;
extern vajra::Haptics vajraHaptics;
extern vajra::Buzzer  vajraBuzzer;
extern vajra::Oled    vajraOled;

#endif
