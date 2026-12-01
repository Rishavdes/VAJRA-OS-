#!/usr/bin/env python3
"""
A plain-language, picture-first explanation of connecting a dish antenna to VAJRA.

No jargon. Every panel answers one question a person can point at:

  1  what a dish actually IS            (a mirror)
  2  why it does not work today         (two numbers that do not meet)
  3  the fix, in three steps            (take the translator off, put a wire on)
  4  how long the wire must be          (measured against a pen)
  5  which option to pick               (side by side, with real distances)
"""

from pathlib import Path
import html

W, H = 1500, 3260
OUT_SVG = Path("docs/dish-to-vajra.svg")
OUT_PNG = Path("docs/dish-to-vajra.png")

BG    = "#f7f5f0"
INK   = "#1a1a1a"
GREY  = "#6b6b6b"
LINE  = "#d8d4cc"
BLUE  = "#1f6feb"
RED   = "#d13438"
GREEN = "#117a3d"
AMBER = "#e08a00"
SKY   = "#cfe3fb"
SKYD  = "#8ab8ee"


def esc(t):
    return html.escape(str(t))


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

    def text(self, x, y, t, size=26, fill=INK, weight="400", anchor="start",
             fam="sans", op=1):
        f = ("-apple-system, 'Segoe UI', 'DejaVu Sans', sans-serif" if fam == "sans"
             else "'DejaVu Sans Mono', monospace")
        self.add(f'<text x="{x}" y="{y}" font-family="{f}" font-size="{size}" '
                 f'font-weight="{weight}" fill="{fill}" text-anchor="{anchor}" '
                 f'opacity="{op}">{esc(t)}</text>')

    def out(self):
        return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" '
                f'viewBox="0 0 {W} {H}">' + "".join(self.p) + "</svg>")


def build():
    s = S()
    s.rect(0, 0, W, H, fill=BG)

    # =====================================================================
    #  HEADER
    # =====================================================================
    s.text(80, 96, "Dish  →  VAJRA", 62, INK, "800")
    s.text(80, 142, "In pictures. No technical words. Read it like a comic.", 26, GREY)

    # =====================================================================
    #  PANEL 1  —  what a dish is
    # =====================================================================
    px, py, pw, ph = 80, 190, W - 160, 500
    s.rect(px, py, pw, ph, fill="#ffffff", stroke=LINE, rx=18, sw=2)

    s.text(px + 40, py + 62, "1", 46, AMBER, "800")
    s.text(px + 96, py + 60, "A dish is just a MIRROR for invisible light", 34, INK, "700")

    # dish drawing
    cx, cy = 430, py + 300
    s.path(f"M {cx-220} {cy-120} Q {cx+40} {cy+40} {cx-220} {cy+200}",
           stroke=SKYD, sw=16, fill="none")
    s.path(f"M {cx-226} {cy-124} Q {cx+34} {cy+40} {cx-226} {cy+204}",
           stroke=SKY, sw=6, fill="none")
    # incoming parallel rays
    for dy in (-95, -40, 15, 70):
        s.line(cx - 620, cy + dy + 20, cx - 250, cy + dy - 10, SKYD, 4)
    # reflected to focus
    s.path(f"M {cx-215} {cy-105} L {cx-70} {cy+40}", stroke=AMBER, sw=5)
    s.path(f"M {cx-210} {cy+40} L {cx-70} {cy+40}", stroke=AMBER, sw=5)
    s.path(f"M {cx-200} {cy+170} L {cx-70} {cy+40}", stroke=AMBER, sw=5)
    s.circle(cx - 62, cy + 40, 15, fill=AMBER)
    s.text(cx - 62, cy + 110, "focus", 24, AMBER, "700", "middle")

    # explanation
    ex = 760
    s.text(ex, py + 150, "Light falls on the curved surface.", 27, INK)
    s.text(ex, py + 190, "The curve bends all of it to one point.", 27, INK)
    s.text(ex, py + 240, "That is the whole trick. A torch does the", 27, INK)
    s.text(ex, py + 276, "same thing with a bulb.", 27, INK)
    s.line(ex, py + 310, ex + 610, py + 310, LINE, 2)
    s.text(ex, py + 356, "Louder signal at that one point →", 27, GREEN, "700")
    s.text(ex, py + 396, "your radio can hear things far away.", 27, GREEN, "700")
    s.text(ex, py + 444, "You do not need to understand why.", 24, GREY, "400")

    # =====================================================================
    #  PANEL 2  —  why it does not work today
    # =====================================================================
    py2 = py + ph + 40
    s.rect(px, py2, pw, 620, fill="#ffffff", stroke=LINE, rx=18, sw=2)
    s.text(px + 40, py2 + 62, "2", 46, AMBER, "800")
    s.text(px + 96, py2 + 60, "Right now it speaks a language VAJRA cannot hear", 34, INK, "700")

    # the little box on the arm (LNB)
    lx, ly = 380, py2 + 230
    s.rect(lx, ly, 120, 86, fill="#e8e8e8", stroke=GREY, rx=8, sw=3)
    s.text(lx + 60, ly + 52, "LNB", 26, INK, "700", "middle")
    s.text(lx + 60, ly + 140, "this small box", 22, GREY, "400", "middle")
    s.text(lx + 60, ly + 172, "on the arm", 22, GREY, "400", "middle")

    # frequency ruler, zoomed to 900-1000 MHz so the gap is visible
    rx0, ry = 660, py2 + 250
    rw = 720
    DEF_LO, DEF_HI = 900.0, 1000.0

    def fpos(mhz):
        return rx0 + (mhz - DEF_LO) / (DEF_HI - DEF_LO) * rw

    s.text(rx0, ry - 96, "scale is zoomed in on one small corner", 20, GREY)

    # VAJRA's hearing
    s.rect(rx0, ry - 60, fpos(928) - rx0, 40, fill="#d8f0e0", stroke=GREEN, rx=8, sw=3)
    s.text(rx0 + 14, ry - 33, "VAJRA can hear", 20, GREEN, "700")

    # the dish box's language
    s.rect(fpos(950), ry + 74, rx0 + rw - fpos(950), 40, fill="#fde0e0", stroke=RED, rx=8, sw=3)
    s.text(fpos(950) + 14, ry + 101, "the dish's box starts here", 20, RED, "700")

    # the axis
    s.line(rx0, ry, rx0 + rw, ry, INK, 4)
    s.line(fpos(928), ry - 6, fpos(928), ry + 6, GREEN, 4, cap="butt")
    s.line(fpos(950), ry - 6, fpos(950), ry + 6, RED, 4, cap="butt")

    # the gap bracket
    gy = ry + 34
    s.line(fpos(928), gy, fpos(928), gy + 16, RED, 3)
    s.line(fpos(950), gy, fpos(950), gy + 16, RED, 3)
    s.line(fpos(928), gy + 8, fpos(950), gy + 8, RED, 3)
    s.text(fpos(939), ry + 156, "this small gap", 25, RED, "800", "middle")
    s.text(fpos(939), ry + 186, "is the whole problem", 25, RED, "800", "middle")

    s.text(rx0, ry + 30, "900 MHz", 19, GREY, "400", "start")
    s.text(rx0 + rw, ry + 30, "1000 MHz", 19, GREY, "400", "end")

    # everyday comparison
    comp_y = py2 + 530
    s.rect(px + 40, comp_y - 40, pw - 80, 80, fill="#fff7e6", stroke=AMBER, rx=12, sw=2)
    s.text(px + 64, comp_y + 8, "Example:", 24, AMBER, "700")
    s.text(px + 210, comp_y + 8,
           "Your radio stops at 92.8 FM. The station is on 95 FM.  Two knobs apart — still nothing.",
           25, INK)

    # =====================================================================
    #  PANEL 3  —  the fix
    # =====================================================================
    py3 = py2 + 620 + 40
    s.rect(px, py3, pw, 620, fill="#ffffff", stroke=LINE, rx=18, sw=2)
    s.text(px + 40, py3 + 62, "3", 46, AMBER, "800")
    s.text(px + 96, py3 + 60, "The fix: take the box off, put a piece of wire there",
           34, INK, "700")

    steps = [
        ("A", "Take the box off", "Unscrew or unclip\nthe small box.\n\nPut it in a drawer.\nYou do not need it."),
        ("B", "Look at the dish", "You now have a bare\ndish pointing at the\nsky.\n\nNothing stands in\nfront of it now."),
        ("C", "Tape wire there", "Exactly where the\nbox was.\n\nThat wire is the new\near — and it speaks\nVAJRA's language.\n\nRun a wire from it\nto the CC1101."),
    ]
    sx = px + 40
    for i, (letter, title, body) in enumerate(steps):
        bx = sx + i * ((pw - 80) / 3)
        bw = (pw - 80) / 3 - 28
        s.rect(bx, py3 + 110, bw, 440, fill="#fbfbf9", stroke=LINE, rx=14, sw=2)
        s.circle(bx + 46, py3 + 168, 30, fill=AMBER)
        s.text(bx + 46, py3 + 179, letter, 32, "#ffffff", "800", "middle")
        s.text(bx + 92, py3 + 178, title, 25, INK, "700")
        for j, ln in enumerate(body.split("\n")):
            s.text(bx + 26, py3 + 240 + j * 36, ln, 21, GREY)

    # =====================================================================
    #  PANEL 4  —  how long the wire
    # =====================================================================
    py4 = py3 + 620 + 40
    s.rect(px, py4, pw, 480, fill="#ffffff", stroke=LINE, rx=18, sw=2)
    s.text(px + 40, py4 + 62, "4", 46, AMBER, "800")
    s.text(px + 96, py4 + 60, "How long must the wire be?  It depends on the radio",
           34, INK, "700")

    # ballpoint pen for scale
    pen_x, pen_y = 150, py4 + 210
    s.rect(pen_x, pen_y, 300, 26, fill="#2b2b2b", rx=13)
    s.rect(pen_x + 300, pen_y + 6, 40, 14, fill="#c9c9c9", rx=4)
    s.text(pen_x, pen_y + 76, "a normal pen = 14 cm", 22, GREY)

    # wire A
    s.line(560, py4 + 170, 560 + 346, py4 + 170, BLUE, 12)
    s.text(560, py4 + 140, "17.3 cm", 30, BLUE, "800")
    s.text(560, py4 + 216, "for 433 MHz", 24, INK, "700")
    s.text(560, py4 + 250, "(gate remotes, Freedish remote,", 21, GREY)
    s.text(560, py4 + 278, "water tank alarm)", 21, GREY)
    s.text(560, py4 + 316, "taller than a pen", 21, GREEN, "600")

    # wire B
    s.line(560, py4 + 370, 560 + 31, py4 + 370, RED, 12)
    s.circle(560 + 31, py4 + 370, 30, fill="none", stroke=RED, sw=2, dash="4 4")
    s.text(1000, py4 + 340, "3.1 cm", 30, RED, "800")
    s.text(1000, py4 + 380, "for 2.4 GHz (Wi-Fi, NRF24)", 24, INK, "700")
    s.text(1000, py4 + 414, "shorter than your little finger", 21, GREY)

    s.text(1000, py4 + 190, "One wire, two lengths.", 26, INK, "600")
    s.text(1000, py4 + 224, "That is the only maths.", 26, INK, "600")

    # =====================================================================
    #  PANEL 5  —  which option
    # =====================================================================
    py5 = py4 + 480 + 40
    s.rect(px, py5, pw, 470, fill="#ffffff", stroke=LINE, rx=18, sw=2)
    s.text(px + 40, py5 + 62, "5", 46, AMBER, "800")
    s.text(px + 96, py5 + 60, "Which one should you actually do?", 34, INK, "700")

    cols = [
        ("Dish + 17 cm wire", "gate remote at 300 m\ninstead of 50 m", "Needs a clear\nview of the sky", GREEN),
        ("Dish + 3 cm wire", "Wi-Fi from 800 m —\nbut you must aim it", "Beam is very narrow.\nAim, aim, aim.", AMBER),
        ("No dish, just wire", "5× better than the\nstock antenna", "Fits in your room.\n₹0. Start here.", GREEN),
    ]
    for i, (title, gain, catch, col) in enumerate(cols):
        bx = px + 40 + i * ((pw - 80) / 3)
        bw = (pw - 80) / 3 - 28
        s.rect(bx, py5 + 110, bw, 320, fill="#fbfbf9", stroke=col, rx=14, sw=3)
        s.text(bx + 24, py5 + 156, title, 26, INK, "800")
        s.line(bx + 24, py5 + 180, bx + bw - 24, py5 + 180, LINE, 2)
        for j, ln in enumerate(gain.split("\n")):
            s.text(bx + 24, py5 + 222 + j * 32, ln, 23, GREEN, "600")
        for j, ln in enumerate(catch.split("\n")):
            s.text(bx + 24, py5 + 322 + j * 30, ln, 21, GREY)

    s.rect(px + 40, py5 + 380, pw - 80, 84, fill="#eaf5ee", stroke=GREEN, rx=12, sw=2)
    s.text(px + 64, py5 + 416,
           "Start with the last one. One piece of wire, cut with a ruler, plugged into the CC1101.",
           25, GREEN, "700")
    s.text(px + 64, py5 + 448, "The dish can wait.", 25, GREEN, "700")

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
        pg.wait_for_timeout(400)
        pg.screenshot(path=str(OUT_PNG))
        b.close()
    print("wrote", OUT_PNG)


if __name__ == "__main__":
    main()
