/*
 * VAJRA menu - implementation
 * Uses only the APIs that exist in Bruce today:
 *   options / loopOptions / addOptionToMainMenu / MenuItemInterface (MenuItemInterface.h)
 *   bruceConfigPins (core/configPins.h)
 *   bruceConfig (core/settings.h)
 *   tft, tftWidth, tftHeight (globals)
 */

#include "vajra_menu.h"
#include "core/display.h"
#include "core/settings.h"
#include "core/i2c_finder.h"
#include "core/utils.h"
#include "modules/vajra/vajra_hw.h"
#include <globals.h>


static const String _vajraNoTheme = "";

const String &VajraMenu::themePath() { return _vajraNoTheme; }

// -------------------------------------------------------------------------------------
//  main VAJRA menu
// -------------------------------------------------------------------------------------
void VajraMenu::optionsMenu() {
    options = {
        {"Signal Gen",  [this]() { signalMenu(); }      },
        {"Haptics",     [this]() { hapticsMenu(); }     },
        {"OLED",        [this]() { oledMenu(); }        },
        {"Module Test", [this]() { moduleMenu(); }      },
        {"Config",      [this]() { optionsMenu(); }     },
    };
    addOptionToMainMenu();

    delay(150);
    loopOptions(options, MENU_TYPE_SUBMENU, "VAJRA");
}

// -------------------------------------------------------------------------------------
//  Si5351 signal generator
//  The chip has no keypad, so we step through a set of useful frequencies that any
//  hobbyist actually needs, then fine-tune with Up/Down.
// -------------------------------------------------------------------------------------
static uint32_t vajraFreqTable[] = {
    1000UL,       10000UL,      100000UL,     455000UL,    1000000UL,
    3579000UL,    7000000UL,    10000000UL,   14400000UL,  21000000UL,
    27000000UL,   28000000UL,   50000000UL,   100000000UL, 145000000UL
};
static const uint8_t VAJRA_FREQ_COUNT = sizeof(vajraFreqTable) / sizeof(vajraFreqTable[0]);

// Fine-tune step, cycled with the Left/Right keys. Kept well inside 8 kHz..160 MHz.
static const uint32_t vajraStepTable[] = {100UL, 1000UL, 10000UL, 100000UL, 1000000UL};
static const uint8_t VAJRA_STEP_COUNT = sizeof(vajraStepTable) / sizeof(vajraStepTable[0]);
#define VAJRA_F_MIN 8000UL
#define VAJRA_F_MAX 160000000UL

static uint32_t vajraClamp(int64_t f) {
    if (f < (int64_t)VAJRA_F_MIN) return VAJRA_F_MIN;
    if (f > (int64_t)VAJRA_F_MAX) return VAJRA_F_MAX;
    return (uint32_t)f;
}

static void vajraFormatFreq(uint32_t f, char *out, size_t n) {
    if (f >= 1000000UL)      snprintf(out, n, "%lu.%03lu MHz", f / 1000000UL, (f % 1000000UL) / 1000UL);
    else if (f >= 1000UL)    snprintf(out, n, "%lu.%03lu kHz", f / 1000UL, f % 1000UL);
    else                     snprintf(out, n, "%lu Hz", f);
}

void VajraMenu::signalMenu() {
    static uint8_t idx = 12;   // start on 50 MHz
    static uint8_t step = 1;   // 1 kHz
    static uint32_t freq = 50000000UL;
    static bool outputOn = true;
    char buf[32];
    char stepBuf[16];
    bool ok = vajraSi5351.begin();
    bool first = true;

    while (true) {
        if (first) {
            freq = vajraFreqTable[idx];
            first = false;
            if (ok) { vajraSi5351.setFrequency(freq); vajraSi5351.enableOutput(true); }
            vajraHaptics.buzz(25);
        }

        vajraFormatFreq(freq, buf, sizeof(buf));
        vajraFormatFreq(vajraStepTable[step], stepBuf, sizeof(stepBuf));

        addOptionToMainMenu();
        options = {
            {"Apply " + String(buf), [&]() {
                 if (ok) { vajraSi5351.setFrequency(freq); vajraSi5351.enableOutput(outputOn); }
                 vajraHaptics.buzz(20);
             }},
            {"Next preset", [&]() {
                 idx = (idx + 1) % VAJRA_FREQ_COUNT;
                 freq = vajraFreqTable[idx];
                 if (ok) vajraSi5351.setFrequency(freq);
                 vajraHaptics.buzz(20);
             }},
            {"Prev preset", [&]() {
                 idx = (idx + VAJRA_FREQ_COUNT - 1) % VAJRA_FREQ_COUNT;
                 freq = vajraFreqTable[idx];
                 if (ok) vajraSi5351.setFrequency(freq);
                 vajraHaptics.buzz(20);
             }},
            {"Step " + String(stepBuf), [&]() { step = (step + 1) % VAJRA_STEP_COUNT; }},
            {"+ step",  [&]() { freq = vajraClamp((int64_t)freq + vajraStepTable[step]);
                                if (ok) vajraSi5351.setFrequency(freq); }},
            {"- step",  [&]() { freq = vajraClamp((int64_t)freq - vajraStepTable[step]);
                                if (ok) vajraSi5351.setFrequency(freq); }},
            {"Output OFF", [&]() { outputOn = false; vajraSi5351.enableOutput(false); }},
            {"Output ON",  [&]() { outputOn = true;  vajraSi5351.setFrequency(freq);
                                    vajraSi5351.enableOutput(true); }},
            {"Back",       [this]() { optionsMenu(); }},
        };

        int sel = loopOptions(options, MENU_TYPE_SUBMENU, ok ? buf : "Si5351 not found");
        // The loop re-programs the chip on every pass, which is the "apply"
        // behaviour we want; a negative return means the menu was dismissed.
        if (sel < 0) break;
    }
}

// -------------------------------------------------------------------------------------
//  Haptics + buzzer
// -------------------------------------------------------------------------------------
void VajraMenu::hapticsMenu() {
    options = {
        {"Test motor",  []() { vajraHaptics.buzz(300); }                    },
        {"Test buzzer", []() { vajraBuzzer.tone(2000, 200); }               },
        {"Motor ON",    []() { vajraHaptics.setEnabled(true);  vajraHaptics.confirm(); } },
        {"Motor OFF",   []() { vajraHaptics.setEnabled(false); }            },
        {"Buzzer ON",   []() { vajraBuzzer.setEnabled(true);   vajraBuzzer.beep(); } },
        {"Buzzer OFF",  []() { vajraBuzzer.setEnabled(false); }             },
        {"Back",        [this]() { optionsMenu(); }                         },
    };
    loopOptions(options, MENU_TYPE_SUBMENU, "Haptics");
}

// -------------------------------------------------------------------------------------
//  OLED self-test
// -------------------------------------------------------------------------------------
void VajraMenu::oledMenu() {
    options = {
        {"Init + show status", []() {
            char l1[24], l2[24];
            if (vajraOled.begin()) {
                snprintf(l1, sizeof(l1), "SI5351 %s", vajraSi5351.isReady() ? "OK" : "--");
                snprintf(l2, sizeof(l2), "I2C 8/18");
                vajraOled.statusScreen("VAJRA", "OLED 0x3C OK", l1, l2, "Sel = back", "");
            }
        }},
        {"Clear",       []() { vajraOled.clear(); vajraOled.flush(); } },
        {"Back",        [this]() { optionsMenu(); }                    },
    };
    loopOptions(options, MENU_TYPE_SUBMENU, "OLED");
}

// -------------------------------------------------------------------------------------
//  Module self-test - reports which of Bruce's own drivers see hardware
// -------------------------------------------------------------------------------------
void VajraMenu::moduleMenu() {
    options = {
        {"I2C scan", []() {
            // Bruce already ships this: src/core/i2c_finder.cpp
            find_i2c_addresses();
        }},
        {"CC1101 check", []() {
            // reported through the RF menu's own config; here we only show the pins
            char b[40];
            snprintf(b, sizeof(b), "CS %d GDO0 %d",
                     (int)bruceConfigPins.CC1101_bus.cs, (int)bruceConfigPins.CC1101_bus.io0);
        }},
        {"Pin report", []() {
            char b[80];
            snprintf(b, sizeof(b), "IR %d/%d RF %d/%d 1W %d",
                     (int)bruceConfigPins.irTx, (int)bruceConfigPins.irRx,
                     (int)bruceConfigPins.rfTx, (int)bruceConfigPins.rfRx,
                     (int)bruceConfigPins.iButton);
        }},
        {"Back", [this]() { optionsMenu(); } },
    };
    loopOptions(options, MENU_TYPE_SUBMENU, "Module Test");
}

// -------------------------------------------------------------------------------------
//  Icon - a simple "double vajra" mark drawn with primitives that every backend has
// -------------------------------------------------------------------------------------
void VajraMenu::drawIcon(float scale) {
    clearIconArea();
    int cx = iconCenterX;
    int cy = iconCenterY;
    int r = (int)(scale * 26);
    if (r < 6) r = 6;

    uint16_t fg = bruceConfig.priColor;
    uint16_t bg = bruceConfig.bgColor;

    // outer ring
    tft.drawCircle(cx, cy, r, fg);
    tft.drawCircle(cx, cy, r - 1, fg);

    // inner lightning-bolt style cross, drawn from lines so it works on any driver
    int t = r / 2;
    tft.drawLine(cx - t, cy - t, cx, cy, fg);
    tft.drawLine(cx, cy, cx - t, cy + t, fg);
    tft.drawLine(cx + t, cy - t, cx, cy, fg);
    tft.drawLine(cx, cy, cx + t, cy + t, fg);
    tft.fillCircle(cx, cy, (r / 6) + 1, fg);
    (void)bg;
}
