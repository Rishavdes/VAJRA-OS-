#!/usr/bin/env python3
"""
VAJRA wiring diagram -> docs/wiring.svg + docs/wiring.png

Design rules, learned from the first attempt:
  - ONE pad per ESP32 pin, not one per wire. A pin that serves three modules is drawn once
    with three wires arriving at it, because that is the fact that matters: GPIO 11/12/13
    are shared by the display, the CC1101 and the NRF24.
  - A module's pins are spaced far enough apart (>= 40 px) that the label on each wire fits.
    Cramming four labels into 60 px is what made the first version unreadable.
  - Every label sits on its own horizontal segment, never on a vertical run where it would
    be crossed by other wires.
  - Nothing is drawn unless it is in CONNECTIONS, which mirrors
    boards/vajra-s3/interface.cpp. The picture cannot claim a wire the firmware lacks.
"""

from pathlib import Path
import html

OUT_SVG = Path("docs/wiring.svg")
OUT_PNG = Path("docs/wiring.png")

W, H = 3400, 3900

BG     = "#0b0d0e"
PANEL  = "#161a1c"
PANEL2 = "#1c2225"
EDGE   = "#2c3539"
TXT    = "#eae6dd"
DIM    = "#8b949a"
AMBER  = "#ffa600"
BOARD  = "#0e1a13"
BOARD_E= "#2f7d4f"
GREEN  = "#7ee787"

C_I2C = "#f5c518"
C_SPI = "#2ad4e0"
C_CS  = "#ff5fa2"
C_CTL = "#7ee787"
C_IR  = "#ff8c42"
C_1W  = "#e8e8e8"
C_125 = "#5b8def"
C_315 = "#b388ff"
C_BTN = "#ff4d4d"
C_AUD = "#e0b52a"
C_ADC = "#ff9f1a"
C_PWR = "#ff3b30"
C_GND = "#6b7377"

# module, module pin, esp pin, colour, group, note
CONNECTIONS = [
    ("PN532",   "SDA", 8,  C_I2C, "I2C",  "0x24"),
    ("PN532",   "SCL", 18, C_I2C, "I2C",  "0x24"),
    ("PN532",   "IRQ", 17, C_CTL, "CTRL", ""),
    ("PN532",   "RSTO",21, C_CTL, "CTRL", "conflict: LoRa RST"),

    ("Si5351",  "SDA", 8,  C_I2C, "I2C",  "0x60"),
    ("Si5351",  "SCL", 18, C_I2C, "I2C",  "0x60"),

    ("CC1101",  "SI",  11, C_SPI, "SPI",  "MOSI"),
    ("CC1101",  "SO",  13, C_SPI, "SPI",  "MISO"),
    ("CC1101",  "SCK", 12, C_SPI, "SPI",  ""),
    ("CC1101",  "CSN", 10, C_CS,  "CS",   ""),
    ("CC1101",  "GDO0",9,  C_CTL, "CTRL", ""),

    ("NRF24",   "MOSI",11, C_SPI, "SPI",  "shared"),
    ("NRF24",   "MISO",13, C_SPI, "SPI",  "shared"),
    ("NRF24",   "SCK", 12, C_SPI, "SPI",  "shared"),
    ("NRF24",   "CSN", 5,  C_CS,  "CS",   ""),
    ("NRF24",   "CE",  4,  C_CTL, "CTRL", ""),

    ("TFT",     "MOSI",11, C_SPI, "SPI",  "shared"),
    ("TFT",     "SCK", 12, C_SPI, "SPI",  "shared"),
    ("TFT",     "CS",  1,  C_CS,  "CS",   ""),
    ("TFT",     "DC",  2,  C_CTL, "CTRL", ""),

    ("IR RX",   "OUT", 15, C_IR,  "IR",   "38 kHz"),
    ("IR TX",   "SIG", 16, C_IR,  "IR",   "1k + 2N2222"),

    ("DS18B20", "DQ",  7,  C_1W,  "1W",   "4.7k pull-up"),
    ("RW1990",  "DQ",  7,  C_1W,  "1W",   "same bus"),

    ("RDM6300", "TX",  6,  C_125, "125k", "conflict: LoRa DIO0"),
    ("315 TX",  "DATA",45, C_315, "315",  "TX only"),

    ("BUZZER",  "SIG", 47, C_AUD, "AUD",  "1k + 2N2222"),
    ("VIBRO",   "SIG", 46, C_AUD, "AUD",  "10k pull-down"),
    ("BATTERY", "ADC", 48, C_ADC, "ADC",  "divider"),

    ("BUTTONS", "UP",     38, C_BTN, "BTN", "to GND"),
    ("BUTTONS", "DOWN",   39, C_BTN, "BTN", "to GND"),
    ("BUTTONS", "LEFT",   40, C_BTN, "BTN", "to GND"),
    ("BUTTONS", "RIGHT",  41, C_BTN, "BTN", "to GND"),
    ("BUTTONS", "SELECT", 42, C_BTN, "BTN", "to GND"),
]

# pads in an order that keeps the left-side wires short and the shared SPIs in the middle
PAD_ORDER = [8, 18, 17, 21, 11, 12, 13, 10, 9, 4, 5, 1, 2, 15, 16, 7, 6, 45, 46, 47, 48, 38, 39, 40, 41, 42]

LEFT_MODULES  = ["PN532", "Si5351", "CC1101", "NRF24"]
RIGHT_MODULES = ["TFT", "IR RX", "IR TX", "DS18B20", "RW1990", "RDM6300", "315 TX",
                 "BUTTONS", "BUZZER", "VIBRO", "BATTERY"]

INFO = {
    "PN532":   ("PN532",    "NFC 13.56 MHz reader", "I2C · address 0x24"),
    "Si5351":  ("Si5351A",  "Signal generator",     "I2C · address 0x60 · 8 kHz-160 MHz"),
    "CC1101":  ("CC1101",   "Sub-GHz radio",        "SPI · 300-928 MHz · transmits too"),
    "NRF24":   ("NRF24L01+","2.4 GHz radio",        "SPI · PA+LNA on the 3.3 V adapter"),
    "TFT":     ("TFT 2.8\"", "Display 240x320",     "SPI · ST7789"),
    "IR RX":   ("IR RECEIVER", "38 kHz demodulator", "TSOP-style, 3 pins"),
    "IR TX":   ("IR EMITTER",  "940 nm LED",        "driven through 2N2222"),
    "DS18B20": ("DS18B20",  "Temperature probe",    "1-Wire, shares the bus"),
    "RW1990":  ("RW1990",   "iButton key",          "1-Wire, read + write"),
    "RDM6300": ("RDM6300",  "125 kHz reader",       "UART output"),
    "315 TX":  ("315 MHz TX","one-pin transmitter", "ASK, TX only"),
    "BUTTONS": ("BUTTONS  x5",  "navigation cluster", "GPIO 38-42, each to GND"),
    "BUZZER":  ("BUZZER",   "8 ohm or piezo",       "actively driven"),
    "VIBRO":   ("VIBRATION MOTOR", "",              "1k base resistor"),
    "BATTERY": ("18650 + ADC", "battery",           "divider to GPIO 48"),
}


def esc(t):
    return html.escape(str(t))


class Svg:
    def __init__(self):
        self.p = []

    def add(self, s):
        self.p.append(s)

    def rect(self, x, y, w, h, fill="none", stroke="none", rx=0, sw=2):
        self.add(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{fill}" '
                 f'stroke="{stroke}" stroke-width="{sw}"/>')

    def text(self, x, y, t, size=20, fill=TXT, weight="400", anchor="start",
             mono=True, opacity=1):
        fam = ("ui-monospace, 'DejaVu Sans Mono', monospace" if mono
               else "'DejaVu Sans', system-ui, sans-serif")
        self.add(f'<text x="{x}" y="{y}" font-family="{fam}" font-size="{size}" '
                 f'font-weight="{weight}" fill="{fill}" text-anchor="{anchor}" '
                 f'opacity="{opacity}">{esc(t)}</text>')

    def path(self, d, stroke, sw=3, opacity=1):
        self.add(f'<path d="{d}" fill="none" stroke="{stroke}" stroke-width="{sw}" '
                 f'stroke-linecap="round" stroke-linejoin="round" opacity="{opacity}"/>')

    def line(self, x1, y1, x2, y2, stroke, sw=3):
        self.add(f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{stroke}" '
                 f'stroke-width="{sw}" stroke-linecap="round"/>')

    def circle(self, cx, cy, r, fill):
        self.add(f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{fill}"/>')

    def out(self):
        return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" '
                f'viewBox="0 0 {W} {H}">' + "".join(self.p) + "</svg>")


def build():
    s = Svg()
    s.rect(0, 0, W, H, fill=BG)

    s.text(70, 90, "VAJRA — WIRING", 56, AMBER, "800")
    s.text(70, 134, "Every wire, every pin. One pad per ESP32 pin — where three wires arrive at "
                    "one pad, that pin is shared.", 23, DIM)
    s.text(70, 166, "Source of truth: boards/vajra-s3/interface.cpp", 20, DIM, opacity=0.75)

    # ---------------- geometry ----------------
    BX, BW = 1450, 320
    BY, BH = 250, 2620
    PAD_TOP = BY + 140
    PAD_BOT = BY + BH - 110
    n = len(PAD_ORDER)
    pad_y = {}
    step = (PAD_BOT - PAD_TOP) / (n - 1)
    for i, gp in enumerate(PAD_ORDER):
        pad_y[gp] = PAD_TOP + i * step

    LCOL_X, LCOL_W = 70, 700
    RCOL_X, RCOL_W = 2180, 700

    PINSTEP = 52
    # module height from pin count: header + one 52 px lane per pin + footer
    def heights(mods):
        h = {}
        for m in mods:
            pins = [c for c in CONNECTIONS if c[0] == m]
            h[m] = 122 + PINSTEP * len(pins) + 22
        return h

    lh, rh = heights(LEFT_MODULES), heights(RIGHT_MODULES)

    def place(mods, h, top, gap):
        pos, y = {}, top
        for m in mods:
            pos[m] = (y, y + h[m])
            y += h[m] + gap
        return pos

    lpos = place(LEFT_MODULES, lh, 270, 34)
    rpos = place(RIGHT_MODULES, rh, 262, 20)

    # pin y inside a module
    PIN0 = 118   # first pin's offset from the module top (clears the description)

    pin_y = {}
    for m in LEFT_MODULES + RIGHT_MODULES:
        y0, _ = (lpos[m] if m in lpos else rpos[m])
        k = 0
        for c in CONNECTIONS:
            if c[0] == m:
                pin_y[(m, c[1])] = y0 + PIN0 + k * PINSTEP
                k += 1

    # ---------------- wires ----------------
    # one vertical lane per module, offset per wire so they never sit on top of each other
    for m in LEFT_MODULES:
        pins = [c for c in CONNECTIONS if c[0] == m]
        for i, (mod, mpin, gp, col, grp, note) in enumerate(pins):
            y_from = pin_y[(m, mpin)]
            x_from = LCOL_X + LCOL_W
            y_to = pad_y[gp]
            lane = x_from + 30 + i * 13
            s.path(f"M {x_from} {y_from} L {lane} {y_from} L {lane} {y_to} L {BX} {y_to}",
                   col, 3.2)
            s.text(x_from + 40, y_from - 11, f"{mpin}  GPIO {gp}", 19, col, "700")

    for m in RIGHT_MODULES:
        pins = [c for c in CONNECTIONS if c[0] == m]
        for i, (mod, mpin, gp, col, grp, note) in enumerate(pins):
            y_from = pin_y[(m, mpin)]
            x_from = RCOL_X
            y_to = pad_y[gp]
            lane = x_from - 30 - i * 13
            s.path(f"M {x_from} {y_from} L {lane} {y_from} L {lane} {y_to} L {BX + BW} {y_to}",
                   col, 3.2)
            s.text(x_from - 40, y_from - 11, f"GPIO {gp}  {mpin}", 19, col, "700", "end")

    # ---------------- module boxes ----------------
    def draw(m, pos, side):
        y0, y1 = pos
        x = LCOL_X if side == "L" else RCOL_X
        w = LCOL_W
        name, sub, tech = INFO[m]
        s.rect(x, y0, w, y1 - y0, fill=PANEL, stroke=EDGE, rx=9, sw=2)
        s.rect(x, y0, 7, y1 - y0, fill=AMBER if side == "L" else "#3b8ee0", rx=3)
        s.text(x + 26, y0 + 44, name, 27, TXT, "800", mono=False)
        if sub:
            s.text(x + 26, y0 + 72, sub, 19, DIM, mono=False)
        if tech:
            s.text(x + 26, y0 + 96, tech, 17, AMBER, "500", mono=False, opacity=0.8)
        # pin stubs and pin names
        pins = [c for c in CONNECTIONS if c[0] == m]
        for (mod, mpin, gp, col, grp, note) in pins:
            py = pin_y[(m, mpin)]
            if side == "L":
                s.line(x + w, py, x + w + 18, py, col, 4)
                s.text(x + w - 16, py + 7, mpin, 19, col, "700", "end")
            else:
                s.line(x - 18, py, x, py, col, 4)
                s.text(x + 16, py + 7, mpin, 19, col, "700", "start")
            if note:
                s.text(x + w - 16 if side == "L" else x + 16, py - 22,
                       note, 15, DIM, mono=False,
                       anchor="end" if side == "L" else "start", opacity=0.8)

    for m in LEFT_MODULES:
        draw(m, lpos[m], "L")
    for m in RIGHT_MODULES:
        draw(m, rpos[m], "R")

    # ---------------- the board ----------------
    s.rect(BX, BY, BW, BH, fill=BOARD, stroke=BOARD_E, rx=12, sw=3)
    s.text(BX + BW / 2, BY + 54, "ESP32-S3", 32, GREEN, "800", "middle", mono=False)
    s.text(BX + BW / 2, BY + 88, "N16R8", 25, GREEN, "600", "middle")
    s.text(BX + BW / 2, BY + 116, "16 MB flash · 8 MB PSRAM", 16, DIM, "400", "middle",
           mono=False)

    for gp in PAD_ORDER:
        y = pad_y[gp]
        s.line(BX - 14, y, BX, y, "#5a6367", 2)
        s.line(BX + BW, y, BX + BW + 14, y, "#5a6367", 2)
        s.circle(BX, y, 7, "#cfd6d2")
        s.circle(BX + BW, y, 7, "#cfd6d2")
        s.text(BX + BW / 2, y + 8, f"GPIO {gp}", 21, "#cfd6d2", "700", "middle")

    # shared-pin marker: how many wires land on each pad
    from collections import Counter
    hits = Counter(c[2] for c in CONNECTIONS)
    for gp, cnt in hits.items():
        if cnt > 1:
            y = pad_y[gp]
            s.rect(BX + BW / 2 - 100, y - 16, 190, 32, fill="#1d2b22", stroke="#2f7d4f", rx=6)
            s.text(BX + BW / 2 - 18, y + 7, f"GPIO {gp}", 19, GREEN, "700", "middle")
            s.text(BX + BW / 2 + 74, y + 6, f"x{cnt}", 15, GREEN, "700", "end")

    # ---------------- legend ----------------
    LX, LY = 70, 2960
    s.text(LX, LY, "WIRE COLOUR", 24, AMBER, "800")
    legend = [
        (C_I2C, "I2C — SDA GPIO 8 · SCL GPIO 18"),
        (C_SPI, "SPI — MOSI 11 · MISO 13 · SCK 12"),
        (C_CS,  "Chip select — one per device"),
        (C_CTL, "Control / interrupt"),
        (C_IR,  "Infrared"),
        (C_1W,  "1-Wire — GPIO 7"),
        (C_125, "125 kHz reader"),
        (C_315, "315 MHz transmitter"),
        (C_BTN, "Buttons — GPIO 38-42 to GND"),
        (C_AUD, "Buzzer / vibration motor"),
        (C_ADC, "Battery divider — GPIO 48"),
    ]
    leg_note = "green pill  =  this pin is shared, x2 means two modules land on it"
    for i, (c, label) in enumerate(legend):
        y = LY + 40 + i * 30
        s.line(LX, y - 6, LX + 56, y - 6, c, 6)
        s.text(LX + 74, y, label, 19, TXT, mono=False)
    ny = LY + 40 + len(legend) * 30 + 8
    s.rect(LX, ny - 20, 120, 30, fill="#1d2b22", stroke="#2f7d4f", rx=6)
    s.text(LX + 60, ny + 2, "GPIO 8 x2", 15, GREEN, "700", "middle")
    s.text(LX + 140, ny + 2, "shared pin — two or more modules land here", 18, DIM, mono=False)

    # ---------------- conflicts ----------------
    CX, CY, CW = 900, 2960, 1180
    s.rect(CX, CY, CW, 300, fill="#2a1a10", stroke=AMBER, rx=12, sw=2)
    s.text(CX + 26, CY + 44, "TWO CONFLICTS", 26, AMBER, "800", mono=False)
    body = [
        ("PN532 RSTO · GPIO 21", "LoRa SX1278 RESET also wants GPIO 21"),
        ("RDM6300 TX · GPIO 6", "LoRa SX1278 DIO0 also wants GPIO 6"),
    ]
    y = CY + 96
    for a, b in body:
        s.text(CX + 26, y, "•", 20, AMBER)
        s.text(CX + 46, y, a, 20, TXT, "700", mono=False)
        s.text(CX + 46, y + 26, b, 18, DIM, mono=False)
        y += 66
    s.text(CX + 26, CY + 236, "125 kHz RFID and LoRa cannot both be connected at once. "
                              "The 315 MHz RECEIVER is deliberately unused —", 18, TXT, mono=False)
    s.text(CX + 26, CY + 262, "one-pin receivers jam the CC1101's GDO line. TX only.",
           18, TXT, mono=False)

    # ---------------- table, two columns ----------------
    TX, TY = 70, 3330
    s.text(TX, TY, "EVERY CONNECTION", 26, AMBER, "800", mono=False)
    s.text(TX, TY + 28, f"{len(CONNECTIONS)} wires · if it is not here, the firmware does not drive it",
           17, DIM, mono=False)

    half = (len(CONNECTIONS) + 1) // 2
    for col in range(2):
        cx0 = TX + col * 1650
        s.text(cx0, TY + 70, "MODULE", 16, AMBER, "700")
        s.text(cx0 + 300, TY + 70, "PIN", 16, AMBER, "700")
        s.text(cx0 + 560, TY + 70, "ESP32", 16, AMBER, "700")
        s.text(cx0 + 860, TY + 70, "WIRE", 16, AMBER, "700")
        s.line(cx0, TY + 80, cx0 + 1500, TY + 80, EDGE, 2)
        for i in range(half):
            idx = col * half + i
            if idx >= len(CONNECTIONS):
                break
            mod, mpin, gp, colr, grp, note = CONNECTIONS[idx]
            y = TY + 108 + i * 27
            s.text(cx0, y, mod, 16, TXT)
            s.text(cx0 + 300, y, mpin, 16, DIM)
            s.text(cx0 + 560, y, f"GPIO {gp}", 16, TXT, "600")
            s.line(cx0 + 860, y - 6, cx0 + 940, y - 6, colr, 6)
            s.text(cx0 + 960, y, grp, 16, DIM)

    return s.out()


def main():
    svg = build()
    OUT_SVG.parent.mkdir(parents=True, exist_ok=True)
    OUT_SVG.write_text(svg)
    print("wrote", OUT_SVG)

    from playwright.sync_api import sync_playwright
    with sync_playwright() as p:
        b = p.chromium.launch()
        pg = b.new_page(viewport={"width": W, "height": H})
        pg.goto("file://" + str(OUT_SVG.resolve()))
        pg.wait_for_timeout(500)
        pg.screenshot(path=str(OUT_PNG))
        b.close()
    print("wrote", OUT_PNG)


if __name__ == "__main__":
    main()
