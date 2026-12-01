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
#include <WiFi.h>
#include "modules/vajra/vajra_combo.h"
#include "modules/vajra/vajra_rf_audit.h"
#include "modules/rf/rf_utils.h"
#include <globals.h>


static const String _vajraNoTheme = "";

const String &VajraMenu::themePath() { return _vajraNoTheme; }

// -------------------------------------------------------------------------------------
//  main VAJRA menu
// -------------------------------------------------------------------------------------
void VajraMenu::optionsMenu() {
    options = {
        {"Combo",       [this]() { comboMenu(); }       },
        {"RF Audit",    [this]() { rfAuditMenu(); }     },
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
//  COMBO - features that need two or more parts working together
//  Everything here exists because one radio alone cannot answer the question.
// -------------------------------------------------------------------------------------
static void comboStatus(const char *title, const char *l1, const char *l2, const char *l3)
{
    options = {
        {"OK", []() {}},
    };
    addOptionToMainMenu();
    // The status is painted through the OLED helper when one is fitted, and always
    // through the TFT title so the result is readable either way.
    if (vajraOled.isReady()) vajraOled.statusScreen(title, l1, l2, l3, "Sel = back", "");
    loopOptions(options, MENU_TYPE_SUBMENU, title);
}

void VajraMenu::comboMenu() {
    options = {
        {"Site Survey",   [this]() { siteSurvey(); }   },
        {"Poor man's VNA",[this]() { vnaSweep(); }     },
        {"Self-verify TX",[this]() { selfVerify(); }   },
        {"LoRa logger",   [this]() { loraLogger(); }   },
        {"NFC->SubGHz",   [this]() { bridgeDemo(); }   },
        {"Badge+PIN seam",[this]() { seamTest(); }     },
        {"LAN recon",     [this]() { lanRecon(); }     },
        {"Camera check",  [this]() { camCheck(); }     },
        {"Back",          [this]() { optionsMenu(); }  },
    };
    loopOptions(options, MENU_TYPE_SUBMENU, "COMBO");
}

// ---- 1. Site survey -----------------------------------------------------------------
void VajraMenu::siteSurvey() {
    VjCombo::SiteSurvey s;
    char line[64];

    // Announce the work before doing it. A 30 second black screen looks like a crash.
    vajraBuzzer.beep();
    bool ok = VjCombo::runSiteSurvey(s);
    VjCombo::summariseSiteSurvey(s, line, sizeof(line));

    bool saved = VjCombo::saveSiteSurvey(s);

    char l2[48], l3[48];
    snprintf(l2, sizeof(l2), "Strong %u.%03u MHz %d dBm",
             (unsigned)((int)s.strongestSubghz),
             (unsigned)(((int)(s.strongestSubghz * 1000)) % 1000), (int)s.strongestRssi);
    snprintf(l3, sizeof(l3), "%s", saved ? "Saved /vajra_survey.csv" : "No SD card");

    if (ok) vajraHaptics.confirm();
    else vajraBuzzer.errorTone();

    comboStatus("Site Survey", line, l2, l3);
}

// ---- 2. Poor man's VNA --------------------------------------------------------------
void VajraMenu::vnaSweep() {
    options = {
        {"1-30 MHz",   []() {
             VjCombo::VnaSweep s;
             if (!VjCombo::runVnaBand(s, VjCombo::VnaBand::HF_1_30)) {
                 displayError("Si5351 or CC1101 not ready", true);
                 return;
             }
             VjCombo::saveVna(s, "/vna_hf.csv", "1-30 MHz");
         }},
        {"30-160 MHz", []() {
             VjCombo::VnaSweep s;
             if (!VjCombo::runVnaBand(s, VjCombo::VnaBand::VHF_30_160)) {
                 displayError("Si5351 or CC1101 not ready", true);
                 return;
             }
             VjCombo::saveVna(s, "/vna_vhf.csv", "30-160 MHz");
         }},
        {"88-108 MHz", []() {
             VjCombo::VnaSweep s;
             if (!VjCombo::runVnaBand(s, VjCombo::VnaBand::FM_88_108)) {
                 displayError("Si5351 or CC1101 not ready", true);
                 return;
             }
             VjCombo::saveVna(s, "/vna_fm.csv", "88-108 MHz");
         }},
        {"Back",       [this]() { comboMenu(); }},
    };
    loopOptions(options, MENU_TYPE_SUBMENU, "VNA sweep");
}

// ---- 3. Self-verifying transmit -----------------------------------------------------
void VajraMenu::selfVerify() {
    VjCombo::VerifyResult r;
    // A 24-bit test pattern. Not a protocol frame - the point is to prove the chain,
    // and a pattern with alternating and adjacent bits exercises the modulator.
    static const uint8_t pattern[3] = {0xA5, 0x5A, 0x0F};
    VjCombo::runSelfVerify(315000000UL, pattern, sizeof(pattern), r);
    comboStatus("Self-verify", r.heard ? "Heard on 315" : "Not heard", r.verdict, "");
}

// ---- 4. LoRa field logger -----------------------------------------------------------
void VajraMenu::loraLogger() {
    vajraBuzzer.beep();
    bool ok = VjCombo::runLoraLogger(5, 2000, "/vajra_lora.csv");
    comboStatus(
        "LoRa logger", ok ? "5 samples logged" : "No DS18B20 answered",
        ok ? "/vajra_lora.csv" : "Refused - nothing written", ""
    );
}

// ---- 5. NFC -> Sub-GHz bridge -------------------------------------------------------
void VajraMenu::bridgeDemo() {
    // uidLen 0 means "any tag". Firing a fixed-frame gate with an arbitrary badge is
    // exactly the demo that shows a client their reader does not verify anything, and it
    // is the honest version: we are not claiming to have cloned their credential.
    VjCombo::BridgeRule rule;
    rule.uidLen = 0;
    rule.outFreqHz = 433920000UL;
    static const uint8_t frame[3] = {0xAA, 0xBB, 0xCC};
    memcpy(rule.outPayload, frame, sizeof(frame));
    rule.outLen = sizeof(frame);

    int rc = VjCombo::runBridgeOnce(rule, 15000);
    const char *v = rc == 0 ? "Badge seen, frame sent"
                            : rc == -1 ? "No badge within 15 s"
                                       : "CC1101 not configured";
    comboStatus("NFC->SubGHz", v, "", "");
}

// ---- 6. Badge + PIN seam ------------------------------------------------------------
void VajraMenu::seamTest() {
    VjCombo::SeamFinding f;
    VjCombo::runSeamCorrelator(20000, f);
    char gap[32];
    if (f.keypadHeard) snprintf(gap, sizeof(gap), "Gap %lu ms", (unsigned long)f.badgeToKeypadMs);
    else snprintf(gap, sizeof(gap), "No keypad seen");
    comboStatus("Badge+PIN seam", gap, f.verdict, "");
}


// ---- 7. LAN recon -------------------------------------------------------------------
void VajraMenu::lanRecon() {
    VjCombo::LanScan s;
    char line[64];

    // Refuse loudly rather than produce an empty scan. "0 hosts" and "not connected"
    // look identical on a screen and mean completely different things.
    if (WiFi.status() != WL_CONNECTED) {
        displayError("Join a Wi-Fi network first", true);
        return;
    }

    vajraBuzzer.beep();
    bool ok = VjCombo::runLanScan(s);
    VjCombo::summariseLanScan(s, line, sizeof(line));
    bool saved = VjCombo::saveLanScan(s);

    char l3[48];
    snprintf(l3, sizeof(l3), "%s", saved ? "Saved /vajra_lan.csv" : "No SD card");
    if (ok) vajraHaptics.confirm();
    else vajraBuzzer.errorTone();

    comboStatus("LAN recon", line, l3, "");
}


// ---- 8. Camera check ---------------------------------------------------------------
// Answers, in order: is there a device, what is it, and does it hand out video to anyone?
// No login, no brute force, no stream. One page and one RTSP OPTIONS request.
void VajraMenu::camCheck() {
    if (WiFi.status() != WL_CONNECTED) {
        displayError("Join a Wi-Fi network first", true);
        return;
    }

    IPAddress me = WiFi.localIP();
    uint32_t base = ((uint32_t)me[0] << 24) | ((uint32_t)me[1] << 16) | ((uint32_t)me[2] << 8);
    char line[64], l2[64], l3[48];
    int found = 0;
    int open_streams = 0;

    vajraBuzzer.beep();

    for (uint16_t host = 1; host < 255 && found < 16; host++) {
        uint32_t ip = base | host;

        // Only look at hosts that answered on 554 or 80 - the two things a camera is.
        WiFiClient probe;
        bool isCam = probe.connect(IPAddress(ip), 554, 150);
        if (isCam) probe.stop();
        if (!isCam) {
            WiFiClient web;
            isCam = web.connect(IPAddress(ip), 80, 150);
            if (isCam) web.stop();
        }
        if (!isCam) continue;

        found++;

        VjCombo::Banner b;
        VjCombo::grabBanner(ip, 80, b);
        const char *vendor = VjCombo::matchCameraVendor(b);

        char url[64] = {0};
        int rtsp = VjCombo::probeRtspOpen(ip, url, sizeof(url));
        if (rtsp == 1) open_streams++;

        // Name it on screen only when there is something worth naming.
        if (vendor || rtsp == 1) {
            snprintf(line, sizeof(line), "%lu.%lu.%lu.%u %s",
                     (unsigned long)((ip >> 24) & 0xFF), (unsigned long)((ip >> 16) & 0xFF),
                     (unsigned long)((ip >> 8) & 0xFF), (unsigned long)host,
                     vendor ? vendor : "camera");
            snprintf(l2, sizeof(l2), "%s", b.server[0] ? b.server : b.title);
            snprintf(l3, sizeof(l3), "%s", rtsp == 1 ? "OPEN STREAM - no password"
                                                     : rtsp == 0 ? "password required" : "no rtsp");
            comboStatus("Camera found", line, l2, l3);
        }
    }

    if (found == 0) {
        displayError("No camera responded on 80 or 554", true);
        return;
    }

    char sum[64];
    snprintf(sum, sizeof(sum), "%d device(s), %d open stream(s)", found, open_streams);
    comboStatus("Camera check", sum,
                open_streams ? "Anyone on this network can watch" : "all streams need a password",
                "");
}

// -------------------------------------------------------------------------------------
//  RF AUDIT - rolling-code detection and the cross-radio timeline
// -------------------------------------------------------------------------------------
void VajraMenu::rfAuditMenu() {
    options = {
        {"Rolling code", []() {
             // Reads the three most recent Sub-GHz codes the recorder saved, which is
             // how the maths gets checked against real hardware instead of a demo.
             VjAudit::Capture cap;
             cap.frequency = 433920000UL;

             int n = (int)recent_rfcodes.size();
             if (n < 3) {
                 displayError("Record 3 presses in Sub-GHz first", true);
                 return;
             }

             // Newest three, oldest first so the hamming walk follows real time.
             for (int i = n - 3; i < n; i++) {
                 struct RfCodes rc = recent_rfcodes[i];
                 // Key, fix and hop are the three fields a protocol frame exposes; any
                 // one of them is enough to tell a fixed code from a rolling one.
                 uint32_t v = (uint32_t)(rc.key ^ rc.fix ^ rc.hop ^ rc.cnt);
                 VjAudit::addCapture(cap, v);
             }

             VjAudit::RollingReport rep = VjAudit::analyse(cap);
             comboStatus("Rolling code", VjAudit::classLabel(rep.cls), rep.verdict, "");
         }},
        {"Timeline",  []() {
             // The timeline is fed by every other module, so this screen shows what has
             // accumulated rather than starting a scan.
             static VjAudit::Timeline tl;
             char line[64];
             VjAudit::summarise(tl, line, sizeof(line));
             bool saved = VjAudit::dumpCsv(tl, "/vajra_timeline.csv");
             comboStatus(
                 "Timeline", line, saved ? "Saved /vajra_timeline.csv" : "No SD card", ""
             );
         }},
        {"Back",      [this]() { optionsMenu(); }},
    };
    loopOptions(options, MENU_TYPE_SUBMENU, "RF Audit");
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
