/*
 * =====================================================================================
 *  VAJRA OS - UI implementation
 * =====================================================================================
 *  Uses only the standard Bruce display globals (tft, tftWidth, tftHeight) and the
 *  bruceConfig theme colours, so it works on any display backend Bruce can build
 *  (TFT_eSPI / Arduino_GFX / LovyanGFX). No assumptions about rotation or driver.
 * =====================================================================================
 */

#include "vajra_ui.h"
#include "vajra_mascot.h"

#if defined(VAJRA_BUILD)

#include "core/display.h"
#include "core/theme.h"
#include "core/utils.h"
#include "core/i2c_finder.h"
#include <globals.h>

namespace vajra {

// -----------------------------------------------------------------------------------
//  Boot: paint the VAJRA palette over whatever Bruce config holds.
//  Bruce keeps its colours in bruceConfig (a BruceTheme). _setUiColor is the public
//  supported way to change them, so menus, borders and selection all follow suit.
// -----------------------------------------------------------------------------------
void uiBootTheme(void) {
    uint16_t sec = VJ_FG_DIM;
    uint16_t bg = VJ_BG;
    bruceConfig._setUiColor(VJ_FG, &sec, &bg);
}

// -----------------------------------------------------------------------------------
//  Small drawing helpers. Kept local so the header stays free of tft dependencies.
// -----------------------------------------------------------------------------------
static int16_t W() { return tftWidth; }
static int16_t H() { return tftHeight; }

static void centred(const char *s, int16_t y, uint8_t size, uint16_t fg, uint16_t bg) {
    tft.setTextSize(size);
    tft.setTextColor(fg, bg);
    int16_t w = tft.textWidth(s);
    int16_t x = (W() - w) / 2;
    if (x < 0) x = 0;
    tft.setCursor(x, y);
    tft.print(s);
}

// A lightning-bolt "vajra" mark, drawn from primitives so it scales with the panel.
static void drawVajraMark(int16_t cx, int16_t cy, int16_t r, uint16_t colour) {
    // Three converging arms around a core - an abstract vajra/pylon.
    for (int i = 0; i < 3; i++) {
        float a = -PI / 2.0f + i * (2.0f * PI / 3.0f);
        int16_t x1 = cx + (int16_t)(cosf(a) * r * 1.35f);
        int16_t y1 = cy + (int16_t)(sinf(a) * r * 1.35f);
        tft.drawLine(cx, cy, x1, y1, colour);
        tft.fillCircle(x1, y1, r / 5 + 1, colour);
    }
    tft.fillCircle(cx, cy, r / 3 + 1, colour);
    tft.drawCircle(cx, cy, r / 2, colour);
}

// -----------------------------------------------------------------------------------
//  Mascot - the 96x96 RGB565 sprite from vajra_mascot.h, drawn centred.
//  0x0000 pixels are skipped so the character sits on any background.
// -----------------------------------------------------------------------------------
void uiDrawMascot(int16_t cx, int16_t cy) {
    const int16_t x0 = cx - VAJRA_MASCOT_W / 2;
    const int16_t y0 = cy - VAJRA_MASCOT_H / 2;
    for (int16_t y = 0; y < VAJRA_MASCOT_H; y++) {
        for (int16_t x = 0; x < VAJRA_MASCOT_W; x++) {
            uint16_t px = vajraMascot[y * VAJRA_MASCOT_W + x];
            if (px == VAJRA_MASCOT_TRANSPARENT) continue;
            tft.drawPixel(x0 + x, y0 + y, px);
        }
    }
}

// Same sprite, scaled down by 2, for headers where 96 px is too big.
void uiDrawMascotSmall(int16_t cx, int16_t cy) {
    const int16_t half = VAJRA_MASCOT_W / 2;
    const int16_t x0 = cx - half / 2;
    const int16_t y0 = cy - half / 2;
    for (int16_t y = 0; y < half; y++) {
        for (int16_t x = 0; x < half; x++) {
            uint16_t px = vajraMascot[(y * 2) * VAJRA_MASCOT_W + (x * 2)];
            if (px == VAJRA_MASCOT_TRANSPARENT) continue;
            tft.drawPixel(x0 + x, y0 + y, px);
        }
    }
}

// -----------------------------------------------------------------------------------
//  Boot splash - shown once, right after the TFT comes up.
// -----------------------------------------------------------------------------------
void uiBootSplash(void) {
    tft.fillScreen(VJ_BG);

    const int16_t cx = W() / 2;

    // frame
    tft.drawRect(2, 2, W() - 4, H() - 4, VJ_LINE);
    tft.drawRect(4, 4, W() - 8, H() - 8, VJ_PANEL);

    // A thin amber rule top and bottom, like the mock-up.
    tft.drawFastHLine(0, 0, W(), VJ_FG);
    tft.drawFastHLine(0, H() - 1, W(), VJ_LINE);

    // The character itself.
    uiDrawMascot(cx, H() / 2 - 44);

    centred(OS_NAME, H() / 2 + 12, 3, VJ_FG, VJ_BG);
    centred(OS_TAGLINE, H() / 2 + 40, 1, VJ_FG_DIM, VJ_BG);

    // progress run along the bottom
    const int16_t bx = 24, bw = W() - 48;
    tft.drawRect(bx, H() - 34, bw, 8, VJ_LINE);
    for (int i = 0; i <= 60; i++) {
        int16_t filled = (bw - 4) * i / 60;
        if (filled > 0) tft.fillRect(bx + 2, H() - 32, filled, 4, VJ_FG);
        delay(4);
    }

    centred(OS_VERSION, H() - 18, 1, VJ_FG_DIM, VJ_BG);
}

// -----------------------------------------------------------------------------------
//  Header bar shared by the VAJRA screens.
// -----------------------------------------------------------------------------------
void uiHeader(void) {
    tft.fillRect(0, 0, W(), 22, VJ_PANEL);
    tft.drawFastHLine(0, 22, W(), VJ_FG);

    tft.setTextSize(1);
    tft.setTextColor(VJ_FG, VJ_PANEL);
    tft.setCursor(6, 6);
    tft.print(OS_NAME);

    // right-hand side: live clock once Bruce has synced or the user set it,
    // otherwise the version. timeStr is maintained by core/display.cpp.
    tft.setTextColor(VJ_FG_DIM, VJ_PANEL);
    String right = clock_set ? String(timeStr) : String(OS_VERSION);
    int16_t w = tft.textWidth(right.c_str());
    tft.setCursor(W() - w - 6, 6);
    tft.print(right);
}

// -----------------------------------------------------------------------------------
//  Home / status screen
// -----------------------------------------------------------------------------------
void uiHomeScreen(void) {
    tft.fillScreen(VJ_BG);
    uiHeader();

    drawVajraMark(38, 66, 18, VJ_FG);

    tft.setTextSize(2);
    tft.setTextColor(VJ_FG, VJ_BG);
    tft.setCursor(70, 52);
    tft.print("VAJRA");

    tft.setTextSize(1);
    tft.setTextColor(VJ_FG_DIM, VJ_BG);
    tft.setCursor(70, 74);
    tft.print("ESP32-S3 N16R8");

    // hardware presence readout - what the firmware actually found on the buses
    int16_t y = H() > 260 ? 108 : 96;
    struct Row {
        const char *name;
        bool present;
    };
    Row rows[3] = {
        {"PN532  NFC", check_i2c_address(0x24)},
        {"Si5351 SIG", check_i2c_address(0x60)},
        {"OLED  STA", check_i2c_address(0x3C) || check_i2c_address(0x3D)},
    };
    for (int i = 0; i < 3; i++) {
        tft.setTextColor(rows[i].present ? VJ_OK : VJ_ERR, VJ_BG);
        tft.drawCircle(16, y + 4, 3, rows[i].present ? VJ_OK : VJ_ERR);
        if (rows[i].present) tft.fillCircle(16, y + 4, 2, VJ_OK);

        tft.setTextColor(rows[i].present ? VJ_FG : VJ_FG_DIM, VJ_BG);
        tft.setCursor(28, y);
        tft.print(rows[i].name);

        tft.setCursor(W() - 46, y);
        tft.setTextColor(rows[i].present ? VJ_OK : VJ_ERR, VJ_BG);
        tft.print(rows[i].present ? "VJ_OK" : "--");
        y += 16;
    }

    tft.drawFastHLine(8, y + 2, W() - 16, VJ_LINE);
    tft.setTextColor(VJ_FG_DIM, VJ_BG);
    tft.setCursor(8, y + 10);
    tft.print("> hold SEL for menu");
}

// -----------------------------------------------------------------------------------
//  Message box
// -----------------------------------------------------------------------------------
void uiMessage(const char *title, const char *body, uint8_t kind) {
    uint16_t accent = VJ_FG;
    if (kind == 1) accent = VJ_OK;
    else if (kind == 2) accent = VJ_ERR;
    else if (kind == 3) accent = VJ_WARN;

    const int16_t m = 10;
    tft.fillRect(m, H() / 2 - 42, W() - 2 * m, 84, VJ_PANEL);
    tft.drawRect(m, H() / 2 - 42, W() - 2 * m, 84, accent);

    tft.setTextSize(2);
    tft.setTextColor(accent, VJ_PANEL);
    tft.setCursor(m + 10, H() / 2 - 32);
    tft.print(title);

    tft.setTextSize(1);
    tft.setTextColor(VJ_FG, VJ_PANEL);
    tft.setCursor(m + 10, H() / 2 - 6);
    tft.print(body);
}

// -----------------------------------------------------------------------------------
//  Title strip, used at the top of VAJRA sub-screens
// -----------------------------------------------------------------------------------
void uiTitleStrip(const char *text) {
    tft.fillRect(0, 24, W(), 24, VJ_FG);
    tft.setTextSize(2);
    tft.setTextColor(VJ_BG, VJ_FG);
    tft.setCursor(8, 28);
    tft.print(text);
}

// -----------------------------------------------------------------------------------
//  Bar gauge
// -----------------------------------------------------------------------------------
void uiBarGauge(int x, int y, int w, int h, uint8_t percent, uint16_t colour) {
    if (percent > 100) percent = 100;
    tft.drawRect(x, y, w, h, VJ_LINE);
    int inner = (w - 2) * percent / 100;
    if (inner > 0) tft.fillRect(x + 1, y + 1, inner, h - 2, colour);
    else tft.fillRect(x + 1, y + 1, w - 2, h - 2, VJ_PANEL);
}

} // namespace vajra

#endif // VAJRA_BUILD
