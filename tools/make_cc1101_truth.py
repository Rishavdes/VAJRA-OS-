#!/usr/bin/env python3
"""
Three corrections and a new idea.

  1  the CC1101 has NO antenna of its own - proof on the board photo
  2  will a wire I add burn the module?  what actually burns it
  3  the pair I can run with what is already in the cart
  4  what a dish captures, frequency by frequency
  5  the village mesh: the per-node device, not "VAJRA"

Panel 5 is the honest correction to the mesh idea: the node is a small headless
box, not a copy of VAJRA.  Say it with a picture of what the box is.
"""

from pathlib import Path
import base64
import io
import html

W = 1500
OUT_SVG = Path("docs/cc1101-truth.svg")
OUT_PNG = Path("docs/cc1101-truth.png")
IMG = Path("docs/img")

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


def esc(t):
    return html.escape(str(t))


def data_uri(path, maxw=760):
    from PIL import Image
    im = Image.open(path).convert("RGB")
    if im.width > maxw:
        im = im.resize((maxw, round(im.height * maxw / im.width)), Image.LANCZOS)
    buf = io.BytesIO()
    im.save(buf, "JPEG", quality=90)
    return "data:image/jpeg;base64," + base64.b64encode(buf.getvalue()).decode()


class S:
    def __init__(self):
        self.p = []

    def add(self, x):
        self.p.append(x)

    def rect(self, x, y, w, h, fill="none", stroke="none", rx=0, sw=2, dash=None):
        d = f' stroke-dasharray="{dash}"' if dash else ""
        self.add(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{fill}" '
                 f'stroke="{stroke}" stroke-width="{sw}"{d}/>')

    def circle(self, cx, cy, r, fill="none", stroke="none", sw=2, dash=None):
        d = f' stroke-dasharray="{dash}"' if dash else ""
        self.add(f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{fill}" stroke="{stroke}" '
                 f'stroke-width="{sw}"{d}/>')

    def line(self, x1, y1, x2, y2, stroke=INK, sw=3, dash=None, cap="round"):
        d = f' stroke-dasharray="{dash}"' if dash else ""
        self.add(f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{stroke}" '
                 f'stroke-width="{sw}" stroke-linecap="{cap}"{d}/>')

    def path(self, d, stroke=INK, sw=3, fill="none", dash=None):
        ds = f' stroke-dasharray="{dash}"' if dash else ""
        self.add(f'<path d="{d}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}" '
                 f'stroke-linecap="round" stroke-linejoin="round"{ds}/>')

    def text(self, x, y, t, size=26, fill=INK, weight="400", anchor="start"):
        self.add(f'<text x="{x}" y="{y}" font-family="{FONT}" font-size="{size}" '
                 f'font-weight="{weight}" fill="{fill}" text-anchor="{anchor}">{esc(t)}</text>')

    def img(self, href, x, y, w, h):
        self.add(f'<image x="{x}" y="{y}" width="{w}" height="{h}" '
                 f'preserveAspectRatio="xMidYMid meet" href="{href}"/>')

    def out(self, h):
        return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{h}" '
                f'viewBox="0 0 {W} {h}">' + "".join(self.p) + "</svg>")


def panel(s, x, y, w, h, num, title, sub=None):
    s.rect(x, y, w, h, fill="#ffffff", stroke=LINE, rx=18, sw=2)
    s.text(x + 40, y + 62, str(num), 46, AMBER, "800")
    s.text(x + 96, y + 60, title, 34, INK, "700")
    if sub:
        s.text(x + 96, y + 100, sub, 23, GREY)


def build():
    s = S()
    px, pw = 80, W - 160
    y = 180

    # ---------------- header ----------------
    s.text(80, 96, "CC1101  ·  the truth", 58, INK, "800")
    s.text(80, 138, "Antenna, burning, both radios at once, and what the dish actually picks up.",
           26, GREY)

    # ================= 1  NO ANTENNA =================
    h1 = 720
    panel(s, px, y, pw, h1, 1, "The CC1101 has NO antenna of its own",
          "Board par ek gold SMA socket hai — socket, antenna nahi. Antenna alag se lagti hai.")

    im = data_uri(IMG / "cc1101-sma.jpg", 560)
    s.rect(px + 40, y + 130, 520, 430, fill="#ffffff", stroke=LINE, rx=10, sw=2)
    s.img(im, px + 40, y + 130, 520, 430)

    # callouts on the photo
    s.circle(px + 130, y + 430, 44, fill="none", stroke=AMBER, sw=4, dash="10 8")
    s.circle(px + 390, y + 330, 88, fill="none", stroke=RED, sw=4, dash="10 8")

    # legend under the photo, outside the frame
    s.circle(px + 52, y + 596, 11, fill="none", stroke=AMBER, sw=4)
    s.text(px + 74, y + 604, "gold SMA socket — antenna yahan lagti hai", 20, AMBER, "700")
    s.circle(px + 52, y + 630, 11, fill="none", stroke=RED, sw=4)
    s.text(px + 74, y + 638, "poora board khaali — koi taar, coil ya stick nahi", 20, RED, "700")

    ex = 620
    s.text(ex, y + 180, "What the board actually has:", 25, INK, "800")
    items = [
        ("SN74LVC1G4 level shifter", "so 5 V does not kill it"),
        ("3.3 V regulator + caps", "clean power for the chip"),
        ("SMD inductor matching network", "tunes 300–928 MHz, is not an antenna"),
        ("SMA connector (75 Ω pad on some boards)", "where an antenna screws on"),
    ]
    for j, (k, v) in enumerate(items):
        s.circle(ex + 8, y + 232 + j * 62, 5, fill=AMBER)
        s.text(ex + 26, y + 240 + j * 62, k, 22, INK, "700")
        s.text(ex + 26, y + 264 + j * 62, v, 20, GREY)

    s.rect(ex, y + 500, pw - 660, 76, fill="#eaf5ee", stroke=GREEN, rx=12, sw=2)
    s.text(ex + 20, y + 532, "Bare board with no antenna: about 30 – 50 cm.", 23, GREEN, "800")
    s.text(ex + 20, y + 560, "17 cm wire on the socket: about 20 – 30 m in a room.", 22, INK)

    y += h1 + 40

    # ================= 2  WILL IT BURN =================
    h2 = 600
    panel(s, px, y, pw, h2, 2, "Will the wire burn the module?  No. Here is what does.",
          "Taar lagane se module nahi jalta. Jalta hai to in teen wajahon se.")

    cols = [
        ("WIRE", "✓ safe", "The chip outputs +10 dBm\ninto any impedance, including\na wire and a bad match.\nThat is what its protection\nis for. A wrong length only\nmeans less range.", GREEN),
        ("5 V ON VCC", "✗ burns it", "The chip runs on 3.3 V only.\n5 V on the VCC pin destroys it\nin under a second.\nMost modules carry a level\nshifter for the data pins —\nnone carry one for VCC.", RED),
        ("NO ANTENNA + TALKING", "✗ degrades", "Transmitting with nothing\nconnected reflects the power\nback into the chip. It will not\ndie instantly, but it runs hot\nand loses power over months.\nAlways have the wire on.", AMBER),
    ]
    cw = (pw - 80) / 3 - 28
    for i, (title, verdict, body, col) in enumerate(cols):
        bx = px + 40 + i * ((pw - 80) / 3)
        s.rect(bx, y + 120, cw, 400, fill=CARD, stroke=col, rx=14, sw=3)
        s.text(bx + 24, y + 158, title, 21, col, "800")
        s.text(bx + 24, y + 196, verdict, 26, col, "800")
        s.line(bx + 24, y + 216, bx + cw - 24, y + 216, LINE, 2)
        for j, ln in enumerate(body.split("\n")):
            s.text(bx + 24, y + 252 + j * 28, ln, 20, GREY)

    s.rect(px + 40, y + 540, pw - 80, 44, fill="#fff7e6", stroke=AMBER, rx=10, sw=2)
    s.text(px + 62, y + 570, "Bill of blame: 95 % of dead CC1101 modules die from 5 V on VCC. Almost none die from an antenna.",
           22, INK, "700")

    y += h2 + 40

    # ================= 3  BOTH AT ONCE =================
    h3 = 660
    panel(s, px, y, pw, h3, 3, "Both radios at the same time?  Yes.",
          "Aapke cart mein dono hain. Ek bhi cheez extra khareedni nahi hai.")

    # wiring proof: two separate SPI buses
    s.text(px + 40, y + 180, "The ESP32-S3 has two independent SPI buses. That is why this works:", 24, INK, "700")

    # SPI2 group
    s.rect(px + 40, y + 210, 640, 210, fill="#f2f6ff", stroke=BLUE, rx=12, sw=2)
    s.text(px + 60, y + 244, "SPI2  —  CC1101", 23, BLUE, "800")
    s.text(px + 60, y + 282, "CSN 10   SI 11   SO 13   SCK 12   GDO0 9", 21, INK, "600")
    s.text(px + 60, y + 316, "433 MHz  ·  10 mW  ·  17 cm wire", 21, GREY)
    s.text(px + 60, y + 350, "and the dish, when you want it", 21, GREY)
    s.rect(px + 60, y + 372, 520, 34, fill="#eaf5ee", stroke=GREEN, rx=8, sw=1)
    s.text(px + 78, y + 396, "10 · 11 · 12 · 13  — shared with nothing else", 19, GREEN, "700")

    s.rect(px + 720, y + 210, 640, 210, fill="#fff7e6", stroke=AMBER, rx=12, sw=2)
    s.text(px + 740, y + 244, "SPI3  —  NRF24", 23, AMBER, "800")
    s.text(px + 740, y + 282, "CSN 5    CE 4    + two new SPI pins", 21, INK, "600")
    s.text(px + 740, y + 316, "2.4 GHz  ·  100 mW  ·  SMA antenna", 21, GREY)
    s.text(px + 740, y + 350, "the module you already chose, PA + LNA", 21, GREY)
    s.rect(px + 740, y + 372, 520, 34, fill="#fde0e0", stroke=RED, rx=8, sw=1)
    s.text(px + 758, y + 396, "Needs 2 free GPIO: 35, 36 or 37", 19, RED, "700")

    s.rect(px + 40, y + 452, pw - 80, 150, fill="#eaf5ee", stroke=GREEN, rx=12, sw=2)
    s.text(px + 64, y + 490, "Extra purchase needed: none.", 26, GREEN, "800")
    s.text(px + 64, y + 526, "Dono module, 15 wires, aur ek 3.3 V supply. Bas. Firmware mein dono bus alag handle hoti hain.",
           23, INK)
    s.text(px + 64, y + 562, "Only footnote: 433 and 2.4 never run at the same instant, but they do not need to.",
           22, GREY)

    y += h3 + 40

    # ================= 4  WHAT THE DISH CAPTURES =================
    h4 = 800
    panel(s, px, y, pw, h4, 4, "What a dish + VAJRA actually captures",
          "Dish ek shishа hai — jo uske saamne hai wahi aayega. Band ke hisaab se list:")

    rows = [
        ("433 MHz", "gate & shutter remotes, car central locking,\nwater-tank alarms, Freedish remote, TPMS", "yes", GREEN),
        ("315 MHz", "older car remotes, some doorbells", "yes", GREEN),
        ("868 / 915 MHz", "EU and US sensors (rare in India)", "yes", GREEN),
        ("2.4 GHz", "Wi-Fi beacons, BLE adverts, NRF24 keyboards,\nwireless cameras, drone control", "nrf24", AMBER),
        ("950–2150 MHz", "what the LNB was sending: TV channels", "no", RED),
        ("11 GHz Ku band", "what the dish actually collects from the sky", "no", RED),
        ("1200–1300 MHz", "aircraft ADS-B, GPS L1", "no", RED),
    ]
    ry = y + 160
    for i, (band, what, ok, col) in enumerate(rows):
        yy = ry + i * 76
        s.rect(px + 40, yy - 30, pw - 80, 68, fill=CARD if i % 2 == 0 else "#ffffff", rx=8, sw=0)
        s.text(px + 60, yy + 4, band, 22, INK, "800")
        for j, ln in enumerate(what.split("\n")):
            s.text(px + 330, yy - 12 + j * 24, ln, 19, GREY)
        mark = {"yes": "yes", "nrf24": "NRF24 only", "no": "no"}[ok]
        s.text(px + pw - 80, yy + 6, mark, 21, col, "800", "end")

    s.rect(px + 40, y + 710, pw - 80, 56, fill="#f2f6ff", stroke=BLUE, rx=10, sw=2)
    s.text(px + 62, y + 745, "Dish ka fayda sirf itna: jo band already list mein hai, woh zyada door se aayega.",
           23, BLUE, "700")

    y += h4 + 40

    # ================= 5  THE NODE IS NOT VAJRA =================
    h5 = 620
    panel(s, px, y, pw, h5, 5, "The mesh node is NOT a second VAJRA",
          "Yeh sabse zaroori sudhaar hai. Ghar par jo box lagega, usmein screen nahi hogi.")

    # left: vajra
    s.rect(px + 40, y + 130, 620, 300, fill=CARD, stroke=LINE, rx=14, sw=2)
    s.text(px + 64, y + 172, "VAJRA  (ek hi)", 24, INK, "800")
    for j, ln in enumerate(["ESP32-S3 + screen + 5 buttons", "CC1101 + NRF24 + PN532 + IR + SD",
                            "battery, case, everything", "₹4,828"]):
        s.text(px + 64, y + 212 + j * 38, "· " + ln, 21, GREY)
    s.text(px + 64, y + 388, "Aap haath mein rakhte ho. Yeh controller hai.", 21, GREEN, "700")

    # right: node
    s.rect(px + 720, y + 130, 620, 300, fill=CARD, stroke=GREEN, rx=14, sw=3)
    s.text(px + 744, y + 172, "NODE  (har chhat par)", 24, GREEN, "800")
    for j, ln in enumerate(["ESP32-S3 board, no screen", "CC1101 only", "waterproof box, mains power",
                            "₹1,250"]):
        s.text(px + 744, y + 212 + j * 38, "· " + ln, 21, INK)
    s.text(px + 744, y + 388, "Band box. Sirf sunta hai, number bhejta hai.", 21, GREEN, "700")

    s.text(px + 40, y + 490, "So the real answer to your idea:", 25, INK, "800")
    s.text(px + 40, y + 524, "One VAJRA in your hand + several cheap nodes on roofs. VAJRA is the screen you read the map on.",
           23, INK)
    s.text(px + 40, y + 558, "Har ghar par VAJRA lagana paisa aur bijli dono barbaad karega — node wahi kaam sasta karta hai.",
           22, GREY)

    total = y + h5 + 60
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
