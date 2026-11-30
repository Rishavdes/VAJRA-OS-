/*
 * =====================================================================================
 *  VAJRA OS - theme + branding
 * =====================================================================================
 *  Everything visual that is VAJRA-specific lives here, so upstream Bruce files only
 *  ever need a one-line #if hook. Nothing in this file runs on a non-VAJRA build.
 *
 *  Colour scheme: "Forge" - deep charcoal background, molten-amber accent, steel
 *  secondary. RGB565. Deliberately not Bruce's default cyan so nobody mistakes a
 *  VAJRA build for a stock one.
 * =====================================================================================
 */

#ifndef __VAJRA_UI_H__
#define __VAJRA_UI_H__

#include <Arduino.h>
#include <stdint.h>

#if defined(VAJRA_BUILD)

namespace vajra {

// ------------------------------------------------------------------ colours (RGB565)
//  Forge palette (exact RGB565 values, converted here so the mock-ups match):
//    VJ_FG      0xFD20  R31 G52 B0    -> #FFD200  molten amber
//    VJ_FG_DIM  0x8410  R16 G32 B16   -> #848284  steel grey
//    VJ_BG      0x0000  R0  G0  B0    -> #000000  true black
//    VJ_PANEL   0x2124  R4  G9  B4    -> #212421  charcoal card
//    VJ_LINE    0x4208  R8  G16 B8    -> #424142  groove / border
//    VJ_OK      0x07E0  R0  G63 B0    -> #00FF00  green
//    VJ_ERR     0xF800  R31 G0  B0    -> #FF0000  red
//    VJ_WARN    0xFE60  R31 G57 B0    -> #FFD800  bright amber
constexpr uint16_t VJ_FG      = 0xFD20;
constexpr uint16_t VJ_FG_DIM  = 0x8410;
constexpr uint16_t VJ_BG      = 0x0000;
constexpr uint16_t VJ_PANEL   = 0x2124;
constexpr uint16_t VJ_LINE    = 0x4208;
constexpr uint16_t VJ_OK      = 0x07E0;
constexpr uint16_t VJ_ERR     = 0xF800;
constexpr uint16_t VJ_WARN    = 0xFE60;

constexpr const char *OS_NAME    = "VAJRA OS";
constexpr const char *OS_TAGLINE = "forge your own signal";
constexpr const char *OS_VERSION = "1.0";

// ------------------------------------------------------------------ lifecycle
// Called once from _setup_gpio() in the board's interface.cpp, after tft exists.
void uiBootTheme(void);

// Called from main.cpp right after the display is initialised.
void uiBootSplash(void);

// Draws the VAJRA mascot (96x96 sprite) centred on (cx, cy).
void uiDrawMascot(int16_t cx, int16_t cy);

// Same sprite at half size - handy for headers and dialogs.
void uiDrawMascotSmall(int16_t cx, int16_t cy);

// Called from _post_setup_gpio() - draws the home/status screen.
void uiHomeScreen(void);

// Redraws just the header bar (OS name + time + battery-less VAJRA status).
void uiHeader(void);

// Draws a full-screen message box. kind: 0 info, 1 ok, 2 error, 3 warn
void uiMessage(const char *title, const char *body, uint8_t kind = 0);

// Small helper used by the VAJRA menu: an inverted title strip.
void uiTitleStrip(const char *text);

// Signal-strength style bar meter, used by the VAJRA menu's RF readout.
void uiBarGauge(int x, int y, int w, int h, uint8_t percent, uint16_t colour = VJ_FG);

} // namespace vajra

#endif // VAJRA_BUILD
#endif // __VAJRA_UI_H__
