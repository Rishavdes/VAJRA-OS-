#!/usr/bin/env python3
"""
VAJRA field range card.

Answers exactly two questions, in numbers:

  Q1  How far does the *bag* version reach, with and without the dish?
  Q2  How far does VAJRA reach on its own, with no dish at all?

Everything here is an engineering estimate from link budget plus the antenna
aperture formula. It is NOT measured: the hardware is not built yet. Numbers are
given as ranges for that reason, and labelled as such.
"""

from pathlib import Path
import math

W = 1500
OUT_SVG = Path("docs/range-card.svg")
OUT_PNG = Path("docs/range-card.png")

BG    = "#f7f5f0"
INK   = "#1a1a1a"
GREY  = "#6b6b6b"
LINE  = "#d8d4cc"
BLUE  = "#1f6feb"
RED   = "#d13438"
GREEN = "#117a3d"
AMBER = "#e08a00"
CARD  = "#fbfbf9"

FONT = "-apple-system, 'Segoe UI', 'DejaVu Sans', sans-serif"
MONO = "'DejaVu Sans Mono', monospace"


def esc(t):
    return (str(t).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;"))


class S:
    def __init__(self):
        self.p = []

    def add(self, x):
        self.p.append(x)

    def rect(self, x, y, w, h, fill="none", stroke="none", rx=0, sw=2, dash=None):
        d = f' stroke-dasharray="{dash}"' if dash else ""
        self.add(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{fill}" '
                 f'stroke="{stroke}" stroke-width="{sw}"{d}/>')

    def circle(self, cx, cy, r, fill="none", stroke="none", sw=2):
        self.add(f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{fill}" stroke="{stroke}" '
                 f'stroke-width="{sw}"/>')

    def line(self, x1, y1, x2, y2, stroke=INK, sw=3, dash=None, cap="round"):
        d = f' stroke-dasharray="{dash}"' if dash else ""
        self.add(f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{stroke}" '
                 f'stroke-width="{sw}" stroke-linecap="{cap}"{d}/>')

    def path(self, d, stroke=INK, sw=3, fill="none"):
        self.add(f'<path d="{d}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}" '
                 f'stroke-linecap="round" stroke-linejoin="round"/>')

    def text(self, x, y, t, size=26, fill=INK, weight="400", anchor="start", fam="sans"):
        f = FONT if fam == "sans" else MONO
        self.add(f'<text x="{x}" y="{y}" font-family="{f}" font-size="{size}" '
                 f'font-weight="{weight}" fill="{fill}" text-anchor="{anchor}">{esc(t)}</text>')

    def out(self, h):
        return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{h}" '
                f'viewBox="0 0 {W} {h}">' + "".join(self.p) + "</svg>")


def panel(s, x, y, w, h, num, title, sub=None):
    s.rect(x, y, w, h, fill="#ffffff", stroke=LINE, rx=18, sw=2)
    s.text(x + 40, y + 62, str(num), 46, AMBER, "800")
    s.text(x + 96, y + 60, title, 34, INK, "700")
    if sub:
        s.text(x + 96, y + 100, sub, 23, GREY)


def bar(s, x, y, w, h, frac, col, label, value, vcol=INK):
    """one horizontal range bar"""
    s.rect(x, y, w, h, fill="#efece6", rx=h / 2)
    s.rect(x, y, max(w * frac, h * 1.2), h, fill=col, rx=h / 2)
    s.text(x, y - 12, label, 21, GREY, "600")
    s.text(x + w + 20, y + h / 2 + 9, value, 23, vcol, "800")


def dish_gain(D, f, eta=0.55):
    lam = 299792458 / f
    return 10 * math.log10(eta * (math.pi * D / lam) ** 2)


def build():
    s = S()
    px, pw = 80, W - 160
    y = 180

    # ================= HEADER =================
    s.text(80, 96, "VAJRA  ·  range card", 58, INK, "800")
    s.text(80, 138, "How far it hears, how far it talks, and what fits in a bag.",
           26, GREY)
    s.rect(px, y, pw, 96, fill="#fff7e6", stroke=AMBER, rx=12, sw=2)
    s.text(px + 24, y + 40, "Banaya nahi hai abhi — yeh hisaab se nikle numbers hain, naape hue nahi.",
           25, INK, "700")
    s.text(px + 24, y + 72, "Isliye har jagah range diya hai (kam se kam · zyada se zyada), ek fixed number nahi.",
           23, GREY)
    y += 96 + 44

    # ================= 1. THE ONE RULE =================
    h1 = 470
    panel(s, px, y, pw, h1, 1, "Distance is decided by three things only",
          "Power is the one everybody thinks about. Antenna is the one that actually works.")

    boxes = [
        ("POWER", "10 milliwatt", "+3 dB = 2×", "Cheap to get, but India caps it at\n10 mW on 433. Nothing to win here.", GREY),
        ("ANTENNA", "2 to 24 dBi", "+6 dB = 2×", "Every 6 dB doubles your distance.\nThis is the free one.", GREEN),
        ("DATA RATE", "1.2 to 250 kbps", "+20 dB = 10×", "Slower = further. Use the slowest\nspeed that still works.", BLUE),
    ]
    bw = (pw - 80) / 3 - 28
    for i, (title, big, rule, note, col) in enumerate(boxes):
        bx = px + 40 + i * ((pw - 80) / 3)
        s.rect(bx, y + 120, bw, 300, fill=CARD, stroke=col, rx=14, sw=3)
        s.text(bx + 24, y + 162, title, 21, col, "800")
        s.text(bx + 24, y + 212, big, 30, INK, "800")
        s.text(bx + 24, y + 248, rule, 22, GREEN, "700")
        s.line(bx + 24, y + 272, bx + bw - 24, y + 272, LINE, 2)
        for j, ln in enumerate(note.split("\n")):
            s.text(bx + 24, y + 306 + j * 28, ln, 20, GREY)

    y += h1 + 40

    # ================= 2. 433 MHz, NO DISH =================
    h2 = 640
    panel(s, px, y, pw, h2, 2, "433 MHz, no dish, just the 17 cm wire",
          "VAJRA's own reach. Same radio, three different places.")

    bx0, bw0 = px + 330, 780
    rows = [
        ("Inside a room, walls in between", 0.10, "20 – 30 m", GREY),
        ("Village lane, houses on both sides", 0.22, "40 – 60 m", BLUE),
        ("Open field, nothing in the way", 0.85, "150 – 250 m", GREEN),
    ]
    for i, (lab, frac, val, col) in enumerate(rows):
        bar(s, bx0, y + 170 + i * 82, bw0, 30, frac, col, lab, val)
    s.text(bx0, y + 400, "scale: 0 ——————————————————————— 300 m", 19, GREY, "400", fam="mono")

    s.rect(px + 40, y + 440, pw - 80, 160, fill="#f2f6ff", stroke=BLUE, rx=12, sw=2)
    s.text(px + 64, y + 480, "Why such a big spread?  Walls.", 25, BLUE, "800")
    s.text(px + 64, y + 516, "433 MHz goes through a wall and loses about half its reach each time.",
           23, INK)
    s.text(px + 64, y + 548, "A village lane is 4 walls. An open field is zero walls. Same radio.",
           23, INK)
    s.text(px + 64, y + 580, "Isliye ek number nahi de sakta — jagah badalne par number badal jaata hai.",
           21, GREY)

    y += h2 + 40

    # ================= 3. 2.4 GHz, NO DISH =================
    h3 = 740
    panel(s, px, y, pw, h3, 3, "2.4 GHz, no dish, NRF24 with the amplifier",
          "100 milliwatt instead of 10 — ten times the power, but a shorter wavelength.")

    rows3 = [
        ("Inside a room", 0.05, "20 – 40 m", GREY),
        ("Village lane", 0.25, "100 – 200 m", BLUE),
        ("Open field, clear line of sight", 0.9, "500 – 800 m", GREEN),
    ]
    for i, (lab, frac, val, col) in enumerate(rows3):
        bar(s, bx0, y + 170 + i * 82, bw0, 30, frac, col, lab, val)
    s.text(bx0, y + 400, "scale: 0 ——————————————————————— 900 m", 19, GREY, "400", fam="mono")

    s.text(px + 40, y + 470, "Transmit side", 25, INK, "800")
    s.text(px + 40, y + 506, "20 dBm = 100 mW. India allows 100 mW EIRP on 2.4 GHz, so the module",
           23, GREY)
    s.text(px + 40, y + 536, "must be set to 18 dBm once an antenna is screwed on. Above that",
           23, GREY)
    s.text(px + 40, y + 566, "it is a licence problem, not a hardware problem.", 23, GREY)

    s.rect(px + 40, y + 600, pw - 80, 96, fill="#eaf5ee", stroke=GREEN, rx=12, sw=2)
    s.text(px + 64, y + 636, "2.4 GHz sees walls much worse than 433 does. Great outside, bad inside a house.",
           23, GREEN, "800")
    s.text(px + 64, y + 668, "Aapke lane mein 433 behtar chalega, khol maidan mein 2.4 GHz.", 22, INK)

    y += h3 + 40

    # ================= 4. THE DISH SURPRISE =================
    h4 = 780
    panel(s, px, y, pw, h4, 4, "The surprise: a bag-sized dish is useless on 433",
          "Gain depends on the dish size measured in wavelengths. 433 MHz has a 69 cm wave; 2.4 GHz has 12 cm.")

    gx, gy = px + 300, y + 170
    gW, gH = 620, 300
    SC = 9       # px per dBi
    sizes = [(0.37, "37 cm", "bag"), (0.45, "45 cm", "shoulder bag"),
             (0.60, "60 cm", "car boot"), (0.90, "90 cm", "roof dish"),
             (1.50, "150 cm", "dish TV")]
    colw = gW / 5

    # axis
    s.line(gx - 20, gy, gx - 20, gy + gH, LINE, 2)
    for dbi in (0, 10, 20, 30):
        yy = gy + gH - dbi * SC
        s.line(gx - 26, yy, gx + gW, yy, "#eeeae3", 1)
        s.text(gx - 34, yy + 7, f"{dbi}", 18, GREY, "400", "end")
    s.text(gx - 34, gy - 16, "dBi", 18, GREY, "700", "end")

    for i, (D, name, where) in enumerate(sizes):
        cx = gx + colw * i + colw / 2
        g433 = dish_gain(D, 433.92e6)
        g24 = dish_gain(D, 2.45e9)
        # 433 bar
        s.rect(cx - 52, gy + gH - max(g433, 0.4) * SC, 44, max(g433, 0.4) * SC,
               fill=BLUE, rx=4)
        s.text(cx - 30, gy + gH - max(g433, 0.4) * SC - 10, f"{g433:.1f}", 19, BLUE, "800", "middle")
        # 2.4 bar
        s.rect(cx + 8, gy + gH - g24 * SC, 44, g24 * SC, fill=GREEN, rx=4)
        s.text(cx + 30, gy + gH - g24 * SC - 10, f"{g24:.1f}", 19, GREEN, "800", "middle")
        s.text(cx, gy + gH + 34, name, 21, INK, "800", "middle")
        s.text(cx, gy + gH + 60, where, 18, GREY, "400", "middle")

    # legend
    s.rect(gx + gW - 300, gy - 60, 24, 24, fill=BLUE, rx=4)
    s.text(gx + gW - 266, gy - 40, "433 MHz", 21, INK, "600")
    s.rect(gx + gW - 130, gy - 60, 24, 24, fill=GREEN, rx=4)
    s.text(gx + gW - 96, gy - 40, "2.4 GHz", 21, INK, "600")

    # the punchline
    s.rect(px + 40, y + 560, pw - 80, 176, fill="#fde0e0", stroke=RED, rx=12, sw=2)
    s.text(px + 64, y + 600, "Read the first column.", 26, RED, "800")
    s.text(px + 64, y + 636, "A 37 cm dish gives 1.9 dBi on 433 MHz. Your 17 cm piece of wire gives 2 dBi.",
           24, INK)
    s.text(px + 64, y + 668, "So on 433, a bag dish is WORSE than the free wire. It is not a small gain — it is nothing.",
           24, INK)
    s.text(px + 64, y + 706, "On 2.4 GHz the same dish gives 17 dBi, which is 5.6× the range. That is real.",
           24, GREEN, "700")

    y += h4 + 40

    # ================= 5. THE BAG SETUP =================
    h5 = 780
    panel(s, px, y, pw, h5, 5, "What actually goes in the bag",
          "Three antennas, three jobs. Nothing needs the roof.")

    cards = [
        ("433 MHz", "5-element Yagi", "9 dBi  ·  2.2× range",
         "Boom 35 cm, made from a steel\ntape measure. Rolls up.",
         "40 × 12 cm", "about 130 g", "₹0 – ₹200", BLUE),
        ("2.4 GHz", "37 cm dish", "17 dBi  ·  5.6× range",
         "A small dish, the kind sold for\nthe 5.8 GHz camera links.",
         "38 × 38 × 8 cm", "about 400 g", "₹400 – ₹600", GREEN),
        ("Both", "20 cm SMA pigtail", "the connector",
         "Screws the antenna onto the\nCC1101's SMA socket.",
         "20 cm coil", "30 g", "₹80", AMBER),
    ]
    cw = (pw - 80) / 3 - 28
    for i, (band, name, gain, body, size, wt, price, col) in enumerate(cards):
        bx = px + 40 + i * ((pw - 80) / 3)
        s.rect(bx, y + 120, cw, 400, fill=CARD, stroke=col, rx=14, sw=3)
        s.text(bx + 24, y + 160, band, 20, col, "800")
        s.text(bx + 24, y + 200, name, 27, INK, "800")
        s.text(bx + 24, y + 232, gain, 21, GREEN, "700")
        s.line(bx + 24, y + 252, bx + cw - 24, y + 252, LINE, 2)
        for j, ln in enumerate(body.split("\n")):
            s.text(bx + 24, y + 288 + j * 28, ln, 20, GREY)
        s.line(bx + 24, y + 372, bx + cw - 24, y + 372, LINE, 2)
        s.text(bx + 24, y + 404, size, 20, INK, "700")
        s.text(bx + 24, y + 434, wt, 20, GREY)
        s.text(bx + 24, y + 470, price, 22, col, "800")

    s.rect(px + 40, y + 560, pw - 80, 176, fill="#eaf5ee", stroke=GREEN, rx=12, sw=2)
    s.text(px + 64, y + 600, "Bag total: about 40 × 28 × 12 cm, under 1.5 kg, and it works exactly like the roof dish.",
           25, GREEN, "800")
    s.text(px + 64, y + 638, "Yagi for 433, dish for 2.4 GHz. Both screw onto the same SMA socket, one at a time.",
           23, INK)
    s.text(px + 64, y + 674, "Height beats gain in a lane: the same Yagi at 3 m instead of 1 m gains about",
           23, INK)
    s.text(px + 64, y + 706, "another 6 dB. Carry a camera tripod — that is the cheapest upgrade there is.",
           23, INK)

    y += h5 + 40

    # ================= 6. HOW TO PUT IT UP THERE =================
    h6 = 720
    panel(s, px, y, pw, h6, 6, "How to actually put the radio on the dish",
          "One rule decides everything: the four wires between CC1101 and ESP32 cannot be long.")

    s.rect(px + 40, y + 120, pw - 80, 96, fill="#fde0e0", stroke=RED, rx=12, sw=2)
    s.text(px + 64, y + 158, "Do not run the SPI wires (SI, SO, SCK, CSN) further than about 30 cm.",
           25, RED, "800")
    s.text(px + 64, y + 190, "They are not a cable, they are a bus. Lengthen them and the radio stops answering.",
           23, INK)

    ways = [
        ("A", "Whole VAJRA\non the dish",
         "Waterproof box at the focus,\nwhole board inside. Power up\nthe pole with 5 m of USB.\nYou control it by Wi-Fi.",
         "Loss: 0.6 dB only", "Needs weatherproofing", GREEN),
        ("B", "Coax down\nto your hand",
         "Radio stays with you. 5 m of\nRG-58, then a 17 cm wire\nat the focus.",
         "433 only. 2 dB lost in 5 m", "2.4 GHz loses 6 dB — skip", AMBER),
        ("C", "Long USB,\nnot long SPI",
         "Active USB to a second ESP32\nat the focus, which talks\nWi-Fi back to you.",
         "Cleanest, but two boards", "More parts, more power", BLUE),
    ]
    cw2 = (pw - 80) / 3 - 28
    for i, (letter, title, body, good, bad, col) in enumerate(ways):
        bx = px + 40 + i * ((pw - 80) / 3)
        s.rect(bx, y + 244, cw2, 400, fill=CARD, stroke=col, rx=14, sw=3)
        s.circle(bx + 44, y + 296, 26, fill=col)
        s.text(bx + 44, y + 305, letter, 26, "#ffffff", "800", "middle")
        for j, ln in enumerate(title.split("\n")):
            s.text(bx + 84, y + 288 + j * 28, ln, 22, INK, "800")
        for j, ln in enumerate(body.split("\n")):
            s.text(bx + 24, y + 372 + j * 28, ln, 18, GREY)
        s.line(bx + 24, y + 486, bx + cw2 - 24, y + 486, LINE, 2)
        s.text(bx + 24, y + 520, good, 20, GREEN, "700")
        s.text(bx + 24, y + 554, bad, 20, RED, "600")

    s.text(px + 40, y + 690, "Yeh teenon " + "kaam karte hain. Pehla sabse zyada fayda deta hai, teesra sabse saaf.",
           23, GREY)

    total = y + h6 + 60
    return s.out(total)


def main():
    svg = build()
    OUT_SVG.parent.mkdir(parents=True, exist_ok=True)
    OUT_SVG.write_text(svg)
    print("wrote", OUT_SVG, len(svg), "bytes")

    import re
    from playwright.sync_api import sync_playwright
    h = int(re.search(r'height="(\d+)"', svg).group(1))
    with sync_playwright() as p:
        b = p.chromium.launch()
        pg = b.new_page(viewport={"width": W, "height": h})
        pg.goto("file://" + str(OUT_SVG.resolve()))
        pg.wait_for_timeout(1200)
        pg.locator("svg").first.screenshot(path=str(OUT_PNG), timeout=180000)
        b.close()
    print("wrote", OUT_PNG)


if __name__ == "__main__":
    main()
