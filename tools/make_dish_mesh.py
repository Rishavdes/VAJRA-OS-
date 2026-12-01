#!/usr/bin/env python3
"""
Village dish mesh — the idea the user proposed, worked out honestly.

  panel 1  how the mesh would physically work (houses, dishes, hops, one map)
  panel 2  what one node costs and what data is allowed to travel
  panel 3  the three things that will actually break it

No jargon in the labels; the numbers are engineering estimates and are labelled
as such.
"""

from pathlib import Path
import math

W = 1500
OUT_SVG = Path("docs/dish-mesh.svg")
OUT_PNG = Path("docs/dish-mesh.png")

BG    = "#f7f5f0"
INK   = "#1a1a1a"
GREY  = "#6b6b6b"
LINE  = "#d8d4cc"
BLUE  = "#1f6feb"
RED   = "#d13438"
GREEN = "#117a3d"
AMBER = "#e08a00"
CARD  = "#fbfbf9"
SKY   = "#cfe3fb"
SKYD  = "#8ab8ee"
ROOF  = "#c9b9a4"

FONT = "-apple-system, 'Segoe UI', 'DejaVu Sans', sans-serif"


def esc(t):
    return str(t).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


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

    def line(self, x1, y1, x2, y2, stroke=INK, sw=3, dash=None, cap="round", op=1):
        d = f' stroke-dasharray="{dash}"' if dash else ""
        self.add(f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{stroke}" '
                 f'stroke-width="{sw}" stroke-linecap="{cap}" opacity="{op}"{d}/>')

    def path(self, d, stroke=INK, sw=3, fill="none", dash=None, op=1):
        ds = f' stroke-dasharray="{dash}"' if dash else ""
        self.add(f'<path d="{d}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}" '
                 f'stroke-linecap="round" stroke-linejoin="round" opacity="{op}"{ds}/>')

    def text(self, x, y, t, size=26, fill=INK, weight="400", anchor="start"):
        self.add(f'<text x="{x}" y="{y}" font-family="{FONT}" font-size="{size}" '
                 f'font-weight="{weight}" fill="{fill}" text-anchor="{anchor}">{esc(t)}</text>')

    def out(self, h):
        return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{h}" '
                f'viewBox="0 0 {W} {h}">' + "".join(self.p) + "</svg>")


def house(s, x, y, w=150, h=110, roofh=46, dish=True, label=None, node=False, col=INK):
    """a house with a roof dish; returns the dish position"""
    s.rect(x, y, w, h, fill="#ffffff", stroke=col, rx=4, sw=3)
    s.path(f"M {x-10} {y} L {x + w/2} {y - roofh} L {x + w + 10} {y} Z",
           stroke=col, sw=3, fill=ROOF)
    dx, dy = x + w * 0.62, y - roofh * 0.55
    if dish:
        # pole
        s.line(dx, y - 4, dx, dy - 16, GREY, 4)
        # dish facing up-left
        s.path(f"M {dx-34} {dy+8} Q {dx-2} {dy-24} {dx+26} {dy+2}", stroke=SKYD, sw=9, fill=SKY)
        s.line(dx - 30, dy + 6, dx - 8, dy - 4, AMBER, 3)
    if label:
        s.text(x + w / 2, y + h + 34, label, 21, GREY, "600", "middle")
    if node:
        s.rect(x + w - 54, y + h - 34, 44, 24, fill=AMBER, rx=4)
        s.text(x + w - 32, y + h - 16, "N", 17, "#ffffff", "800", "middle")
    return dx, dy - 20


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
    s.text(80, 96, "Village  dish  mesh", 58, INK, "800")
    s.text(80, 138, "Aapka idea. Kaam kar sakta hai — par sirf ek chhote version mein.",
           26, GREY)

    # ---------------- panel 1 : how it works ----------------
    h1 = 800
    panel(s, px, y, pw, h1, 1, "How it would physically work",
          "Har ghar ki dish ek node ban jaati hai. Nodes ek doosre tak signal pahunchate hain.")

    hy = y + 250
    xs = [140, 400, 660, 920, 1180]
    names = ["Ghar 1", "Ghar 2", "Ghar 3", "Ghar 4", "Ghar 5"]
    pts = []
    for i, x in enumerate(xs):
        d = house(s, x, hy, 150, 110, 46, True, names[i], node=True)
        pts.append(d)

    # mesh links
    for i in range(len(pts) - 1):
        x1, y1 = pts[i]
        x2, y2 = pts[i + 1]
        s.line(x1 + 6, y1 - 6, x2 - 6, y2 - 6, GREEN, 4, dash="12 9")
        mx, my = (x1 + x2) / 2, (y1 + y2) / 2 - 26
        s.rect(mx - 52, my - 16, 104, 30, fill="#eaf5ee", stroke=GREEN, rx=8, sw=0)
        s.text(mx, my + 5, "300–500 m", 17, GREEN, "800", "middle")

    s.text(px + 40, y + 470, "Each house keeps its own dish. Nothing is taken off the roof.",
           23, INK, "600")
    s.text(px + 40, y + 502, "The LNB does come off — that part is unchanged. A VAJRA node sits",
           23, INK, "600")
    s.text(px + 40, y + 534, "where the LNB was, with the 433 MHz wire at the focus.", 23, INK, "600")

    # the map on the right
    mx0, my0 = 1000, y + 520
    s.rect(mx0, my0, 340, 240, fill="#111827", stroke="#111827", rx=14, sw=3)
    s.text(mx0 + 170, my0 + 34, "one shared map", 19, "#9fd0ff", "700", "middle")
    import random
    random.seed(7)
    for gx in range(6):
        for gy in range(5):
            v = random.random()
            col = "#117a3d" if v > 0.66 else ("#e08a00" if v > 0.33 else "#3a4152")
            s.rect(mx0 + 26 + gx * 49, my0 + 60 + gy * 32, 44, 27, fill=col, rx=3)
    s.text(mx0 + 170, my0 + 228, "signal strength, per frequency", 17, "#9fd0ff", "600", "middle")

    s.text(px + 40, y + 620, "Every node sends only three things to the map:", 24, INK, "800")
    chips = [("frequency", 200), ("signal strength", 250), ("count + time", 240)]
    cx = px + 40
    for label, cwid in chips:
        s.rect(cx, y + 646, cwid, 44, fill="#f2f6ff", stroke=BLUE, rx=10, sw=2)
        s.text(cx + cwid / 2, y + 675, label, 21, BLUE, "700", "middle")
        cx += cwid + 22
    s.text(px + 40, y + 736, "Never the message itself. Only that something is there. Legal reason in panel 3.",
           21, GREY)

    y += h1 + 40

    # ---------------- panel 2 : one node ----------------
    h2 = 680
    panel(s, px, y, pw, h2, 2, "What one node costs",
          "Aapke paas dish pehle se hai — wahi sabse mehnga hissa tha, aur woh free hai.")

    rows = [
        ("ESP32-S3 N16R8 board", "₹849", "Robu, same board as VAJRA"),
        ("CC1101 module", "₹250", "FlyRobo, same one"),
        ("Weatherproof box + cable", "₹150", "local hardware shop"),
        ("Dish + LNB removal", "₹0", "already on every roof"),
    ]
    ry = y + 180
    for i, (item, price, note) in enumerate(rows):
        s.text(px + 40, ry + i * 44, item, 23, INK, "600")
        s.text(px + 460, ry + i * 44, price, 23, GREEN, "800", "end")
        s.text(px + 500, ry + i * 44, note, 21, GREY)
    s.line(px + 40, ry + 4 * 44 - 18, px + 900, ry + 4 * 44 - 18, LINE, 2)
    s.text(px + 40, ry + 4 * 44 + 16, "Per node", 24, INK, "800")
    s.text(px + 460, ry + 4 * 44 + 16, "≈ ₹1,250", 26, GREEN, "800", "end")

    s.rect(px + 940, y + 175, 400, 330, fill="#fff7e6", stroke=AMBER, rx=12, sw=2)
    s.text(px + 964, y + 213, "How many nodes", 24, AMBER, "800")
    lines = [
        ("College project", "3 nodes  ·  ~1 km"),
        ("One village", "6 – 10 nodes  ·  2 – 4 km"),
        ("Ek kasba", "20+ nodes  ·  har node\nmein bijli + internet"),
    ]
    for j, (k, v) in enumerate(lines):
        s.text(px + 964, y + 254 + j * 64, k, 21, INK, "700")
        for m, ln in enumerate(v.split("\n")):
            s.text(px + 964, y + 280 + j * 64 + m * 24, ln, 20, GREY)

    s.text(px + 40, y + 512, "Backhaul: nodes talk to each other over Wi-Fi (ESP-NOW), not over the dish.",
           23, INK, "600")
    s.text(px + 40, y + 544, "The dish is for listening. Wi-Fi is for carrying the map back. Do not mix the two.",
           23, INK, "600")
    s.text(px + 40, y + 588, "Yeh do alag kaam hain — dish sunati hai, Wi-Fi map pahunchata hai.", 21, GREY)

    y += h2 + 40

    # ---------------- panel 3 : the honest limits ----------------
    h3 = 720
    panel(s, px, y, pw, h3, 3, "Teen cheezein jo ise todengi",
          "Har idea ka ek weak point hota hai. Yeh teen hain — pehle se jaan lo.")

    limits = [
        ("1", "Coordinates", "Every node must know where it is\nand when the sample was taken,\nor the map is just noise.",
         "Add GPS (₹400) or place\nnodes by hand on a drawing.", BLUE),
        ("2", "Dish direction", "A dish hears in one direction.\nIf node 1 faces north and\nnode 4 faces west, the map\nhas a hole in the middle.",
         "Face every dish the same\nway, or map one direction\nat a time.", AMBER),
        ("3", "Kanoon", "Receiving is legal. Sharing what\npeople say is not. Indian\nTelegraph Act, Section 24.",
         "Send only frequency, strength\nand count. Never the payload.\nAnd get consent from the\nhouses you put nodes on.", RED),
    ]
    cw = (pw - 80) / 3 - 28
    for i, (num, title, body, fix, col) in enumerate(limits):
        bx = px + 40 + i * ((pw - 80) / 3)
        s.rect(bx, y + 120, cw, 500, fill=CARD, stroke=col, rx=14, sw=3)
        s.circle(bx + 46, y + 170, 26, fill=col)
        s.text(bx + 46, y + 180, num, 26, "#ffffff", "800", "middle")
        for j, ln in enumerate(title.split("\n")):
            s.text(bx + 88, y + 162 + j * 26, ln, 22, INK, "800")
        for j, ln in enumerate(body.split("\n")):
            s.text(bx + 24, y + 238 + j * 27, ln, 19, GREY)
        s.rect(bx + 24, y + 400, cw - 48, 196, fill="#f2f6ff", stroke=col, rx=10, sw=1)
        s.text(bx + 40, y + 430, "Fix", 19, col, "800")
        for j, ln in enumerate(fix.split("\n")):
            s.text(bx + 40, y + 462 + j * 27, ln, 18, INK)

    s.rect(px + 40, y + 646, pw - 80, 66, fill="#eaf5ee", stroke=GREEN, rx=12, sw=2)
    s.text(px + 64, y + 676, "3 nodes = strong college project.  50 nodes = a product with money, permission and lawyers.",
           23, GREEN, "800")
    s.text(px + 64, y + 702, "Chhote se shuru karo.", 22, INK, "600")

    total = y + h3 + 60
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
        pg.wait_for_timeout(1000)
        pg.locator("svg").first.screenshot(path=str(OUT_PNG), timeout=180000)
        b.close()
    print("wrote", OUT_PNG)


if __name__ == "__main__":
    main()
