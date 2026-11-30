/*
 * VAJRA hardware layer - implementation
 * See vajra_hw.h for the wiring this assumes.
 */

#include "vajra_hw.h"

vajra::Si5351 vajraSi5351;
vajra::Haptics vajraHaptics;
vajra::Buzzer  vajraBuzzer;
vajra::Oled    vajraOled;

namespace vajra {

// ===================================================================================
//  Si5351A
// ===================================================================================
static const uint8_t SI5351_REG_DEVICE_STATUS = 0;
static const uint8_t SI5351_REG_OUTPUT_EN     = 3;
static const uint8_t SI5351_REG_CLK0_PDN      = 16;
static const uint8_t SI5351_REG_MS0_P1        = 44;
static const uint8_t SI5351_REG_MS0_P3        = 47;
static const uint8_t SI5351_REG_MS0_P2        = 50;
static const uint8_t SI5351_REG_PLLB          = 34;
static const uint8_t SI5351_REG_CLK0_CTRL     = 16;

bool Si5351::writeReg(uint8_t reg, uint8_t val) {
    if (!_wire) return false;
    _wire->beginTransmission(_addr);
    _wire->write(reg);
    _wire->write(val);
    return _wire->endTransmission() == 0;
}

bool Si5351::readReg(uint8_t reg, uint8_t &val) {
    if (!_wire) return false;
    _wire->beginTransmission(_addr);
    _wire->write(reg);
    if (_wire->endTransmission(false) != 0) return false;
    if (_wire->requestFrom((int)_addr, 1) != 1) return false;
    val = _wire->read();
    return true;
}

bool Si5351::begin(TwoWire &bus, uint8_t addr) {
    _wire = &bus;
    _addr = addr;

    // Probe: read the status register. A missing chip returns 0xFF.
    uint8_t st = 0xFF;
    if (!readReg(SI5351_REG_DEVICE_STATUS, st)) {
        _ready = false;
        return false;
    }

    // Power everything down first, then bring up only what we need.
    writeReg(SI5351_REG_OUTPUT_EN, 0xFF); // all outputs disabled
    writeReg(177, 0xAC);                  // crystal load capacitance 10 pF
    writeReg(183, 0xC0);                  // CLK0/CLK1 non-inverted
    _ready = true;
    return true;
}

// SI5351A maths:  f_out = f_vco / (a + b/c) / (d + e/f)
// We fix the feedback divider to 36 for PLLB (= 25 MHz * 36 = 900 MHz VCO),
// then solve the multisynth divider. That keeps the VCO inside the chip's
// 600-900 MHz window for the whole 8 kHz .. 160 MHz range.
bool Si5351::configurePLL(uint32_t freqHz) {
    const uint32_t xtal = 25000000UL;
    const uint32_t fvco = xtal * 36UL; // 900 MHz

    // divider = fvco / f_out, expressed as a + b/c with c = 1e6
    uint32_t divider_x1e6 = (uint32_t)((uint64_t)fvco * 1000000ULL / freqHz);
    uint32_t a = divider_x1e6 / 1000000UL;
    uint32_t rem = divider_x1e6 % 1000000UL;
    uint32_t b = rem;
    uint32_t c = 1000000UL;

    // The multisynth integer divider must be 4..900 for CLK0..CLK2
    if (a < 4 || a > 900) return false;

    uint8_t ms[8];
    ms[0] = (uint8_t)((b >> 8) & 0xFF);
    ms[1] = (uint8_t)(b & 0xFF);
    ms[2] = (uint8_t)((c >> 8) & 0xFF);
    ms[3] = (uint8_t)(c & 0xFF);
    ms[4] = (uint8_t)(a & 0xFF);        // p1 low
    ms[5] = (uint8_t)(a >> 8);          // p1 high
    ms[6] = 0;                          // p3 (R divider = 1)
    ms[7] = 0;

    for (uint8_t i = 0; i < 8; i++) writeReg(SI5351_REG_MS0_P1 + i, ms[i]);

    // PLLB: feedback multiplier 36 -> 0x24, integer mode
    writeReg(SI5351_REG_PLLB, (uint8_t)(36 << 2));
    writeReg(SI5351_REG_PLLB + 1, 0);

    // Put multisynth 0 on PLLB, integer mode, CLK0 = MS0
    writeReg(SI5351_REG_CLK0_CTRL, 0x0F);
    return true;
}

bool Si5351::setFrequency(uint32_t freqHz) {
    if (!_ready) return false;
    if (freqHz < 8000UL || freqHz > 160000000UL) return false;
    if (!configurePLL(freqHz)) return false;
    enableOutput(true);
    _freq = freqHz;
    return true;
}

bool Si5351::enableOutput(bool on) {
    if (!_ready) return false;
    // bit 0 of reg 16 = CLK0 power-down; 0 = enabled
    writeReg(SI5351_REG_CLK0_PDN, on ? 0x00 : 0x80);
    return writeReg(SI5351_REG_OUTPUT_EN, on ? 0xFE : 0xFF);
}

bool Si5351::setDriveStrength(uint8_t step) {
    if (!_ready || step > 3) return false;
    // CLK0 drive strength lives in reg 16 bits 1:0
    writeReg(SI5351_REG_CLK0_CTRL, (uint8_t)((step & 0x03) | 0x0C));
    return true;
}

// ===================================================================================
//  Haptics + Buzzer
// ===================================================================================
void Haptics::begin() {
    pinMode(VAJRA_VIBRO_PIN, OUTPUT);
    digitalWrite(VAJRA_VIBRO_PIN, LOW);
}

void Haptics::buzz(uint16_t ms) {
    if (!_enabled) return;
    digitalWrite(VAJRA_VIBRO_PIN, HIGH);
    delay(ms);
    digitalWrite(VAJRA_VIBRO_PIN, LOW);
}

void Haptics::confirm() {
    if (!_enabled) return;
    for (uint8_t i = 0; i < 2; i++) {
        digitalWrite(VAJRA_VIBRO_PIN, HIGH);
        delay(35);
        digitalWrite(VAJRA_VIBRO_PIN, LOW);
        if (i == 0) delay(60);
    }
}

void Buzzer::begin() {
    pinMode(VAJRA_BUZZER_PIN, OUTPUT);
    digitalWrite(VAJRA_BUZZER_PIN, LOW);
}

void Buzzer::tone(uint16_t freqHz, uint16_t ms) {
    if (!_enabled || freqHz == 0) return;
    // Arduino-ESP32 cores 1.x/2.x use ledcSetup()+ledcAttachPin(); core 3.x replaced
    // both with a single ledcAttach(pin, freq, resolution). Bruce builds against
    // core 3.x, so both paths are kept here to stay portable.
#if defined(ESP_ARDUINO_VERSION_MAJOR) && ESP_ARDUINO_VERSION_MAJOR >= 3
    ledcAttach(VAJRA_BUZZER_PIN, freqHz, 8);
    ledcWrite(VAJRA_BUZZER_PIN, 128);
    delay(ms);
    ledcWrite(VAJRA_BUZZER_PIN, 0);
    ledcDetach(VAJRA_BUZZER_PIN);
#else
    ledcSetup(0, freqHz, 8);   // channel 0, 8-bit resolution
    ledcAttachPin(VAJRA_BUZZER_PIN, 0);
    ledcWrite(0, 128);
    delay(ms);
    ledcWrite(0, 0);
    ledcDetachPin(VAJRA_BUZZER_PIN);
#endif
    digitalWrite(VAJRA_BUZZER_PIN, LOW);
}

void Buzzer::successTone() {
    if (!_enabled) return;
    tone(1200, 60);
    delay(30);
    tone(1800, 90);
}

// ===================================================================================
//  SSD1306
// ===================================================================================
// 5x7 ASCII, 0x20..0x7F. Each glyph is 5 column-bytes; bit0 = top row.
static const uint8_t FONT5X7[][5] = {
    {0x00,0x00,0x00,0x00,0x00}, // space
    {0x00,0x00,0x5F,0x00,0x00}, // !
    {0x00,0x07,0x00,0x07,0x00}, // "
    {0x14,0x7F,0x14,0x7F,0x14}, // #
    {0x24,0x2A,0x7F,0x2A,0x12}, // $
    {0x23,0x13,0x08,0x64,0x62}, // %
    {0x36,0x49,0x55,0x22,0x50}, // &
    {0x00,0x05,0x03,0x00,0x00}, // '
    {0x00,0x1C,0x22,0x41,0x00}, // (
    {0x00,0x41,0x22,0x1C,0x00}, // )
    {0x14,0x08,0x3E,0x08,0x14}, // *
    {0x08,0x08,0x3E,0x08,0x08}, // +
    {0x00,0x50,0x30,0x00,0x00}, // ,
    {0x08,0x08,0x08,0x08,0x08}, // -
    {0x00,0x60,0x60,0x00,0x00}, // .
    {0x20,0x10,0x08,0x04,0x02}, // /
    {0x3E,0x51,0x49,0x45,0x3E}, // 0
    {0x00,0x42,0x7F,0x40,0x00}, // 1
    {0x42,0x61,0x51,0x49,0x46}, // 2
    {0x21,0x41,0x45,0x4B,0x31}, // 3
    {0x18,0x14,0x12,0x7F,0x10}, // 4
    {0x27,0x45,0x45,0x45,0x39}, // 5
    {0x3C,0x4A,0x49,0x49,0x30}, // 6
    {0x01,0x71,0x09,0x05,0x03}, // 7
    {0x36,0x49,0x49,0x49,0x36}, // 8
    {0x06,0x49,0x49,0x29,0x1E}, // 9
    {0x00,0x36,0x36,0x00,0x00}, // :
    {0x00,0x56,0x36,0x00,0x00}, // ;
    {0x08,0x14,0x22,0x41,0x00}, // <
    {0x14,0x14,0x14,0x14,0x14}, // =
    {0x00,0x41,0x22,0x14,0x08}, // >
    {0x02,0x01,0x51,0x09,0x06}, // ?
    {0x32,0x49,0x79,0x41,0x3E}, // @
    {0x7E,0x11,0x11,0x11,0x7E}, // A
    {0x7F,0x49,0x49,0x49,0x36}, // B
    {0x3E,0x41,0x41,0x41,0x22}, // C
    {0x7F,0x41,0x41,0x22,0x1C}, // D
    {0x7F,0x49,0x49,0x49,0x41}, // E
    {0x7F,0x09,0x09,0x09,0x01}, // F
    {0x3E,0x41,0x49,0x49,0x7A}, // G
    {0x7F,0x08,0x08,0x08,0x7F}, // H
    {0x00,0x41,0x7F,0x41,0x00}, // I
    {0x20,0x40,0x41,0x3F,0x01}, // J
    {0x7F,0x08,0x14,0x22,0x41}, // K
    {0x7F,0x40,0x40,0x40,0x40}, // L
    {0x7F,0x02,0x0C,0x02,0x7F}, // M
    {0x7F,0x04,0x08,0x10,0x7F}, // N
    {0x3E,0x41,0x41,0x41,0x3E}, // O
    {0x7F,0x09,0x09,0x09,0x06}, // P
    {0x3E,0x41,0x51,0x21,0x5E}, // Q
    {0x7F,0x09,0x19,0x29,0x46}, // R
    {0x46,0x49,0x49,0x49,0x31}, // S
    {0x01,0x01,0x7F,0x01,0x01}, // T
    {0x3F,0x40,0x40,0x40,0x3F}, // U
    {0x1F,0x20,0x40,0x20,0x1F}, // V
    {0x3F,0x40,0x38,0x40,0x3F}, // W
    {0x63,0x14,0x08,0x14,0x63}, // X
    {0x07,0x08,0x70,0x08,0x07}, // Y
    {0x61,0x51,0x49,0x45,0x43}, // Z
    {0x00,0x7F,0x41,0x41,0x00}, // [
    {0x02,0x04,0x08,0x10,0x20}, // backslash
    {0x00,0x41,0x41,0x7F,0x00}, // ]
    {0x04,0x02,0x01,0x02,0x04}, // ^
    {0x40,0x40,0x40,0x40,0x40}, // _
    {0x00,0x01,0x02,0x04,0x00}, // `
    {0x20,0x54,0x54,0x54,0x78}, // a
    {0x7F,0x48,0x44,0x44,0x38}, // b
    {0x38,0x44,0x44,0x44,0x20}, // c
    {0x38,0x44,0x44,0x48,0x7F}, // d
    {0x38,0x54,0x54,0x54,0x18}, // e
    {0x08,0x7E,0x09,0x01,0x02}, // f
    {0x0C,0x52,0x52,0x52,0x3E}, // g
    {0x7F,0x08,0x04,0x04,0x78}, // h
    {0x00,0x44,0x7D,0x40,0x00}, // i
    {0x20,0x40,0x44,0x3D,0x00}, // j
    {0x7F,0x10,0x28,0x44,0x00}, // k
    {0x00,0x41,0x7F,0x40,0x00}, // l
    {0x7C,0x04,0x18,0x04,0x78}, // m
    {0x7C,0x08,0x04,0x04,0x78}, // n
    {0x38,0x44,0x44,0x44,0x38}, // o
    {0x7C,0x14,0x14,0x14,0x08}, // p
    {0x08,0x14,0x14,0x18,0x7C}, // q
    {0x7C,0x08,0x04,0x04,0x08}, // r
    {0x48,0x54,0x54,0x54,0x20}, // s
    {0x04,0x3F,0x44,0x40,0x20}, // t
    {0x3C,0x40,0x40,0x20,0x7C}, // u
    {0x1C,0x20,0x40,0x20,0x1C}, // v
    {0x3C,0x40,0x30,0x40,0x3C}, // w
    {0x44,0x28,0x10,0x28,0x44}, // x
    {0x0C,0x50,0x50,0x50,0x3C}, // y
    {0x44,0x64,0x54,0x4C,0x44}, // z
    {0x00,0x08,0x36,0x41,0x00}, // {
    {0x00,0x00,0x7F,0x00,0x00}, // |
    {0x00,0x41,0x36,0x08,0x00}, // }
    {0x08,0x08,0x2A,0x1C,0x08}, // ~
    {0x08,0x1C,0x2A,0x08,0x08}, // (arrow-ish, unused)
};

void Oled::cmd(uint8_t c) {
    _wire->beginTransmission(_addr);
    _wire->write(0x00); // control byte: command stream
    _wire->write(c);
    _wire->endTransmission();
}

void Oled::setCursor(uint8_t page, uint8_t col) {
    cmd(0xB0 | (page & 0x07));
    cmd(0x00 | (col & 0x0F));
    cmd(0x10 | ((col >> 4) & 0x0F));
}

bool Oled::begin(TwoWire &bus, uint8_t addr) {
    _wire = &bus;
    _addr = addr;
    memset(_buf, 0, sizeof(_buf));

    // Probe, and fall back to the alternate address. A board with the DC pin
    // strapped high answers on 0x3D instead of 0x3C.
    _wire->beginTransmission(_addr);
    if (_wire->endTransmission() != 0) {
        _addr = VAJRA_OLED_ADDR_ALT;
        _wire->beginTransmission(_addr);
        if (_wire->endTransmission() != 0) {
            // No OLED fitted (TFT-only build): stay silent, never block boot.
            _addr = addr;
            _ready = false;
            return false;
        }
    }

    static const uint8_t init_seq[] = {
        0xAE,       // display off
        0xD5, 0x80, // clock divide
        0xA8, 0x3F, // multiplex 64
        0xD3, 0x00, // display offset
        0x40,       // start line 0
        0x8D, 0x14, // charge pump on
        0x20, 0x00, // memory mode horizontal
        0xA1,       // segment remap
        0xC8,       // COM scan remapped
        0xDA, 0x12, // COM pins
        0x81, 0xCF, // contrast
        0xD9, 0xF1, // pre-charge
        0xDB, 0x40, // VCOMH
        0xA4,       // display follows RAM
        0xA6,       // normal (not inverted)
        0xAF        // display on
    };
    for (uint8_t c : init_seq) cmd(c);

    clear();
    flush();
    _ready = true;
    return true;
}

void Oled::clear() { memset(_buf, 0, sizeof(_buf)); }

void Oled::flush() {
    if (!_ready) return;
    for (uint8_t page = 0; page < 8; page++) {
        setCursor(page, 0);
        _wire->beginTransmission(_addr);
        _wire->write(0x40); // control byte: data stream
        for (uint8_t col = 0; col < 128; col++) _wire->write(_buf[page * 128 + col]);
        _wire->endTransmission();
    }
}

void Oled::text(uint8_t x, uint8_t y, const char *s, uint8_t scale) {
    if (!_ready || !s) return;
    uint8_t page = y / 8;
    uint8_t cursor = x;
    if (page > 7) return;

    while (*s && cursor < 128) {
        char ch = *s++;
        // font table only covers printable ASCII 0x20..0x7E
        if ((unsigned char)ch < 0x20 || (unsigned char)ch > 0x7E) ch = '?';
        const uint8_t *g = FONT5X7[ch - 0x20];
        for (uint8_t c = 0; c < 5; c++) {
            uint8_t colbits = g[c];
            for (uint8_t r = 0; r < 8; r++) {
                bool on = (colbits >> r) & 0x01;
                if (!on) continue;
                for (uint8_t sy = 0; sy < scale; sy++) {
                    for (uint8_t sx = 0; sx < scale; sx++) {
                        int px = cursor + c * scale + sx;
                        int py = y + r * scale + sy;
                        if (px < 128 && py < 64) _buf[(py / 8) * 128 + px] |= (1 << (py % 8));
                    }
                }
            }
        }
        cursor += 6 * scale;
    }
}

void Oled::statusScreen(const char *title, const char *l1, const char *l2,
                        const char *l3, const char *l4, const char *l5) {
    if (!_ready) return;
    clear();
    // inverted header bar
    for (uint8_t col = 0; col < 128; col++) _buf[col] = 0xFF;
    // draw the title as inverted pixels (black glyphs on the white bar)
    {
        uint8_t cursor = 2;
        const char *t = title;
        while (*t && cursor < 126) {
            char ch = *t++;
            if ((unsigned char)ch < 0x20 || (unsigned char)ch > 0x7E) ch = '?';
            const uint8_t *g = FONT5X7[ch - 0x20];
            for (uint8_t c = 0; c < 5; c++) {
                for (uint8_t r = 0; r < 8; r++) {
                    int px = cursor + c;
                    int py = 1 + r;
                    if (px < 128 && py < 8) {
                        if ((g[c] >> r) & 0x01) _buf[px] &= ~(1 << py); // clear = black glyph
                        else                   _buf[px] |=  (1 << py);
                    }
                }
            }
            cursor += 6;
        }
    }
    if (l1 && *l1) text(2, 16, l1, 1);
    if (l2 && *l2) text(2, 26, l2, 1);
    if (l3 && *l3) text(2, 36, l3, 1);
    if (l4 && *l4) text(2, 46, l4, 1);
    if (l5 && *l5) text(2, 56, l5, 1);
    flush();
}

} // namespace vajra
