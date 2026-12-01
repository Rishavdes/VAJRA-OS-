#!/usr/bin/env python3
"""
Part 2 of the dish explainer: the three things the first page left unanswered.

  1  "the dish must face where the signal comes from"  -> drawn as a cone
  2  "why can a dish not talk back"                    -> the cable eats the voice
  3  "is there any way to make it talk"                -> three honest ways
  4  "what does the LNB actually look like"            -> real photographs
  5  "so what do I do"                                 -> one page, three steps

Every panel is self-contained: a picture on the left, words on the right,
nothing that needs earlier knowledge.
"""

from pathlib import Path
import base64
import html

W = 1500
OUT_SVG = Path("docs/dish-to-vajra-part2.svg")
OUT_PNG = Path("docs/dish-to-vajra-part2.png")
IMG = Path("docs/img")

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
CARD  = "#fbfbf9"


def esc(t):
    return html.escape(str(t))


def data_uri(path, maxw=760):
    from PIL import Image
    import io
    im = Image.open(path).convert("RGB")
    if im.width > maxw:
        im = im.resize((maxw, round(im.height * maxw / im.width)), Image.LANCZOS)
    buf = io.BytesIO()
    im.save(buf, "JPEG", quality=88)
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

    def line(self, x1, y1, x2, y2, stroke=INK, sw=3, dash=None, cap="round", op=1):
        d = f' stroke-dasharray="{dash}"' if dash else ""
        self.add(f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{stroke}" '
                 f'stroke-width="{sw}" stroke-linecap="{cap}" opacity="{op}"{d}/>')

    def path(self, d, stroke=INK, sw=3, fill="none", dash=None, op=1):
        ds = f' stroke-dasharray="{dash}"' if dash else ""
        self.add(f'<path d="{d}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}" '
                 f'stroke-linecap="round" stroke-linejoin="round" opacity="{op}"{ds}/>')

    def text(self, x, y, t, size=26, fill=INK, weight="400", anchor="start",
             fam="sans", op=1):
        f = ("-apple-system, 'Segoe UI', 'DejaVu Sans', sans-serif" if fam == "sans"
             else "'DejaVu Sans Mono', monospace")
        self.add(f'<text x="{x}" y="{y}" font-family="{f}" font-size="{size}" '
                 f'font-weight="{weight}" fill="{fill}" text-anchor="{anchor}" '
                 f'opacity="{op}">{esc(t)}</text>')

    def img(self, href, x, y, w, h):
        self.add(f'<image x="{x}" y="{y}" width="{w}" height="{h}" '
                 f'preserveAspectRatio="xMidYMid slice" href="{href}"/>')

    def out(self, h):
        return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{h}" '
                f'viewBox="0 0 {W} {h}">' + "".join(self.p) + "</svg>")


def arrow_down(s, x, y, col, L=90):
    """diagonal arrow pointing down-right"""
    s.line(x, y, x + L * 0.72, y + L * 0.72, col, 4)
    s.path(f"M {x+L*0.72} {y+L*0.72} L {x+L*0.42} {y+L*0.62} "
           f"L {x+L*0.62} {y+L*0.42} Z", stroke=col, sw=1, fill=col)


def arrow_right(s, x, y, col, L=120, sw=5):
    """horizontal arrow pointing right: a signal arriving at the dish"""
    s.line(x, y, x + L, y, col, sw)
    s.path(f"M {x+L} {y} L {x+L-24} {y-13} L {x+L-24} {y+13} Z",
           stroke=col, sw=1, fill=col)


def dish(s, rimx, cy, R=155, d=95, col=SKYD, fill=SKY):
    """A dish facing LEFT. Returns the focus point (where the LNB sits)."""
    # back shell
    s.path(f"M {rimx} {cy-R} Q {rimx-2*d} {cy} {rimx} {cy+R}", stroke=col, sw=17, fill="none")
    s.path(f"M {rimx} {cy-R} Q {rimx-2*d} {cy} {rimx} {cy+R}", stroke=fill, sw=6, fill="none")
    # rim, drawn as a short horizontal pair so the mouth is visible
    s.line(rimx, cy - R, rimx + 16, cy - R, col, 6)
    s.line(rimx, cy + R, rimx + 16, cy + R, col, 6)
    fx = rimx - d - 46
    # arm from the dish to the focus
    s.line(rimx - d + 6, cy, fx, cy, AMBER, 4)
    return fx, cy


def build():
    s = S()
    y = 190
    px, pw = 80, W - 160

    # =====================================================================
    #  HEADER
    # =====================================================================
    s.text(80, 96, "Dish  →  VAJRA", 62, INK, "800")
    s.text(80, 142, "Part 2.  Which way it points, can it talk back, and what the LNB is.",
           26, GREY)

    # =====================================================================
    #  PANEL 1  —  which direction
    # =====================================================================
    h1 = 660
    s.rect(px, y, pw, h1, fill="#ffffff", stroke=LINE, rx=18, sw=2)
    s.text(px + 40, y + 62, "1", 46, AMBER, "800")
    s.text(px + 96, y + 60, "A dish listens in ONE direction only", 34, INK, "700")
    s.text(px + 96, y + 100, "Not because it is weak — because it is pointed.", 24, GREY)

    cy = y + 400
    RIMX = 760
    fx, fy = dish(s, RIMX, cy)
    s.circle(fx, fy, 15, fill=AMBER)

    # the listening cone, opening to the left, apex at the focus
    far_x = 120
    half = 190
    s.path(f"M {fx} {cy} L {far_x} {cy-half}", stroke=SKY, sw=3, dash="10 10")
    s.path(f"M {fx} {cy} L {far_x} {cy+half}", stroke=SKY, sw=3, dash="10 10")
    s.path(f"M {far_x} {cy-half} L {far_x} {cy+half}", stroke=SKY, sw=3, dash="6 10", op=0.7)

    # inside the cone: green, heard
    for ddy in (-60, 0, 60):
        arrow_right(s, 170, cy + ddy, GREEN, 120, 5)
    s.text(150, cy + 148, "heard", 21, GREEN, "800")

    # outside the cone: grey, not heard
    s.line(306, cy - 258, 350, cy - 214, RED, 8)
    s.line(350, cy - 258, 306, cy - 214, RED, 8)
    s.text(372, cy - 228, "not heard", 22, "#6f6f6f", "800")

    s.text(140, cy - 214, "listening cone", 20, "#4d7fb5", "700")
    s.text(600, cy + 225, "the dish on your roof", 21, GREY, "600")

    ex = 1010
    s.text(ex, y + 210, "Wherever you turn", 28, INK, "700")
    s.text(ex, y + 248, "the dish, that is the", 28, INK, "700")
    s.text(ex, y + 286, "direction it hears.", 28, INK, "700")
    s.line(ex, y + 322, ex + 400, y + 322, LINE, 2)
    s.text(ex, y + 368, "Turn it to the gate →", 25, GREY)
    s.text(ex, y + 402, "you hear that gate.", 25, GREY)
    s.text(ex, y + 466, "Turn it to the tower →", 25, GREY)
    s.text(ex, y + 500, "you hear that tower.", 25, GREY)
    s.line(ex, y + 540, ex + 400, y + 540, LINE, 2)
    s.text(ex, y + 582, "A stick antenna hears", 23, GREY)
    s.text(ex, y + 612, "everywhere, so weakly.", 23, GREY)

    # =====================================================================
    #  PANEL 2  —  why it cannot talk back
    # =====================================================================
    y2 = y + h1 + 40
    h2 = 660
    s.rect(px, y2, pw, h2, fill="#ffffff", stroke=LINE, rx=18, sw=2)
    s.text(px + 40, y2 + 62, "2", 46, AMBER, "800")
    s.text(px + 96, y2 + 60, "Yes — it can talk. Here is why it usually does not.", 34, INK, "700")
    s.text(px + 96, y2 + 100, "Not a rule. A problem of power.", 24, GREY)

    # dish on the roof, cable down to the board
    cy2 = y2 + 300
    fx2, fy2 = dish(s, 560, cy2, R=140, d=86)
    # the 17 cm wire standing at the focus
    s.line(fx2, fy2 - 20, fx2, fy2 - 84, BLUE, 9)
    s.text(fx2 - 24, fy2 - 100, "the wire", 20, BLUE, "700", "middle")

    # coax going down to a board
    s.path(f"M {fx2} {fy2+18} C {fx2+90} {cy2+120} {fx2+150} {cy2+150} {fx2+215} {cy2+205}",
           stroke="#7a7a7a", sw=9, fill="none")
    bx, by = fx2 + 130, cy2 + 196
    s.rect(bx, by, 190, 90, fill="#20313f", stroke="#20313f", rx=8)
    s.text(bx + 95, by + 44, "CC1101", 20, "#ffffff", "700", "middle")
    s.text(bx + 95, by + 70, "+ VAJRA", 17, "#9fd0ff", "600", "middle")

    # the loss marker on the cable
    s.circle(fx2 + 42, cy2 + 118, 34, fill="#fde0e0", stroke=RED, sw=3)
    s.text(fx2 + 42, cy2 + 128, "−6", 24, RED, "800", "middle")
    s.text(fx2 - 170, cy2 + 190, "long cable", 21, RED, "700")
    s.text(fx2 - 170, cy2 + 218, "eats your voice", 21, RED, "700")

    ex2 = 900
    s.text(ex2, y2 + 180, "VAJRA talks with about", 26, INK, "600")
    s.text(ex2, y2 + 214, "10 milliwatts.  A TV dish's", 26, INK, "600")
    s.text(ex2, y2 + 248, "outdoor transmitter uses", 26, INK, "600")
    s.text(ex2, y2 + 282, "many watts.", 26, INK, "600")

    s.line(ex2, y2 + 316, ex2 + 500, y2 + 316, LINE, 2)

    s.text(ex2, y2 + 362, "Your 10 milliwatts go up a", 25, GREY)
    s.text(ex2, y2 + 396, "thick cable and arrive at the", 25, GREY)
    s.text(ex2, y2 + 430, "dish as almost nothing.", 25, GREY)
    s.text(ex2, y2 + 486, "The dish is a good ear,", 25, GREEN, "600")
    s.text(ex2, y2 + 520, "but a bad mouth.", 25, GREEN, "600")

    s.line(ex2, y2 + 556, ex2 + 500, y2 + 556, LINE, 2)
    s.text(ex2, y2 + 600, "But it CAN talk — if you", 26, AMBER, "800")
    s.text(ex2, y2 + 634, "remove the cable. Next panel.", 26, AMBER, "800")

    # =====================================================================
    #  PANEL 3  —  three ways to transmit
    # =====================================================================
    y3 = y2 + h2 + 40
    h3 = 700
    s.rect(px, y3, pw, h3, fill="#ffffff", stroke=LINE, rx=18, sw=2)
    s.text(px + 40, y3 + 62, "3", 46, AMBER, "800")
    s.text(px + 96, y3 + 60, "Three ways to make the dish talk back", 34, INK, "700")

    ways = [
        ("A", "Put the radio\nON the dish",
         "Put the CC1101 itself at\nthe focus. No long cable,\nso nothing is lost.",
         "Needs power and a USB cable\nrunning to the roof.",
         "A few hundred metres."),
        ("B", "Radio + an amplifier",
         "2.4 GHz only. A 2 W\nmodule in the line adds\nabout +33 dB.",
         "433 MHz above 10 mW needs\na WPC licence. 2.4 GHz is\nfree for your own gear.",
         "1 km and more, but you must\naim it exactly."),
        ("C", "Listen only",
         "Dish for receiving, and talk\nfrom a short 17 cm wire\nindoors.",
         "Nothing to buy. Nothing\nillegal. This is the sane one.",
         "Hear far, talk near."),
    ]
    cw = (pw - 80) / 3 - 28
    for i, (letter, title, body, catch, verdict) in enumerate(ways):
        bx = px + 40 + i * ((pw - 80) / 3)
        col = GREEN if i < 2 else BLUE
        s.rect(bx, y3 + 110, cw, 560, fill=CARD, stroke=col, rx=14, sw=3)
        s.circle(bx + 46, y3 + 166, 30, fill=col)
        s.text(bx + 46, y3 + 177, letter, 32, "#ffffff", "800", "middle")
        for j, ln in enumerate(title.split("\n")):
            s.text(bx + 92, y3 + 176 + j * 26, ln, 24, INK, "800")
        s.line(bx + 24, y3 + 226, bx + cw - 24, y3 + 226, LINE, 2)
        for j, ln in enumerate(body.split("\n")):
            s.text(bx + 24, y3 + 268 + j * 32, ln, 21, INK)
        for j, ln in enumerate(catch.split("\n")):
            s.text(bx + 24, y3 + 400 + j * 30, ln, 20, GREY)
        s.rect(bx + 24, y3 + 500, cw - 48, 1, fill=LINE)
        s.line(bx + 24, y3 + 500, bx + cw - 24, y3 + 500, LINE, 2)
        for j, ln in enumerate(verdict.split("\n")):
            s.text(bx + 24, y3 + 546 + j * 30, ln, 21, GREEN, "700")

    # =====================================================================
    #  PANEL 4  —  the LNB, real photos
    # =====================================================================
    y4 = y3 + h3 + 40
    h4 = 780
    s.rect(px, y4, pw, h4, fill="#ffffff", stroke=LINE, rx=18, sw=2)
    s.text(px + 40, y4 + 62, "4", 46, AMBER, "800")
    s.text(px + 96, y4 + 60, "This is the LNB — the box you must take off", 34, INK, "700")
    s.text(px + 96, y4 + 100, "Real photograph of a DD Free Dish. Look for the grey tube on the arm.",
           24, GREY)

    big = data_uri(IMG / "lnb-on-dish.webp")
    small = data_uri(IMG / "lnb-side.webp")
    s.rect(px + 40, y4 + 130, 620, 344, fill="#ffffff", stroke=LINE, rx=10, sw=2)
    s.img(big, px + 40, y4 + 130, 620, 344)
    s.text(px + 40, y4 + 508, "Number 2 in this picture is the LNB.", 22, INK, "700")
    s.text(px + 40, y4 + 538, "It sits on the arm, in front of the dish.", 22, GREY)

    s.rect(px + 40, y4 + 570, 300, 175, fill="#ffffff", stroke=LINE, rx=10, sw=2)
    s.img(small, px + 40, y4 + 570, 300, 175)
    s.text(px + 356, y4 + 626, "Side view.", 21, INK, "700")
    s.text(px + 356, y4 + 656, "White plastic cap = front,", 20, GREY)
    s.text(px + 356, y4 + 682, "the part that looks at the dish.", 20, GREY)
    s.text(px + 356, y4 + 722, "The little threaded stub at the", 20, GREY)
    s.text(px + 356, y4 + 748, "back = where the cable screws on.", 20, GREY)

    ex4 = 1000
    s.text(ex4, y4 + 180, "What it is:", 26, INK, "800")
    s.text(ex4, y4 + 220, "A grey plastic tube, about the", 24, GREY)
    s.text(ex4, y4 + 250, "size of a torch battery.", 24, GREY)
    s.text(ex4, y4 + 300, "White cap on the front.", 24, GREY)
    s.text(ex4, y4 + 330, "Screw stub on the back.", 24, GREY)

    s.text(ex4, y4 + 396, "How it is held:", 26, INK, "800")
    s.text(ex4, y4 + 436, "One clamp with two screws.", 24, GREY)
    s.text(ex4, y4 + 466, "Loosen them and it slides out.", 24, GREY)

    s.rect(ex4, y4 + 520, 420, 96, fill="#eaf5ee", stroke=GREEN, rx=12, sw=2)
    s.text(ex4 + 20, y4 + 556, "Ten seconds to remove.", 24, GREEN, "800")
    s.text(ex4 + 20, y4 + 590, "Nothing breaks.", 24, GREEN, "700")

    s.text(ex4, y4 + 676, "Keep it in a drawer. If you ever", 22, GREY)
    s.text(ex4, y4 + 704, "want TV back, screw it on again.", 22, GREY)

    # =====================================================================
    #  PANEL 5  —  what to do now
    # =====================================================================
    y5 = y4 + h4 + 40
    h5 = 580
    s.rect(px, y5, pw, h5, fill="#ffffff", stroke=LINE, rx=18, sw=2)
    s.text(px + 40, y5 + 62, "5", 46, AMBER, "800")
    s.text(px + 96, y5 + 60, "So what do you actually do?", 34, INK, "700")

    rows = [
        ("1", "Cut 17.3 cm of wire, put it on the CC1101",
         "Today. Free. This alone gives about 5× the stock antenna.",
         GREEN),
        ("2", "Later: point the dish, listen only",
         "Dish on the roof with the LNB removed, 17.3 cm wire at the focus.",
         BLUE),
        ("3", "Only if you truly want to talk far",
         "2.4 GHz plus a small amplifier, aimed. Separate build, separate rules.",
         AMBER),
    ]
    for i, (num, title, sub, col) in enumerate(rows):
        ry = y5 + 120 + i * 106
        s.rect(px + 40, ry, pw - 80, 88, fill=CARD, stroke=LINE, rx=12, sw=2)
        s.circle(px + 88, ry + 44, 26, fill=col)
        s.text(px + 88, ry + 54, num, 26, "#ffffff", "800", "middle")
        s.text(px + 136, ry + 38, title, 25, INK, "700")
        s.text(px + 136, ry + 70, sub, 21, GREY)

    s.rect(px + 40, y5 + 470, pw - 80, 80, fill="#eaf5ee", stroke=GREEN, rx=12, sw=2)
    s.text(px + 64, y5 + 506,
           "Sochna band karo. Ek taar, 17.3 cm, aur CC1101 par laga do.", 26, GREEN, "800")
    s.text(px + 64, y5 + 536,
           "Dish aur amplifier baad mein — jab pehla wala kaam kar jaaye.", 23, INK)

    total_h = y5 + h5 + 60
    return s.out(total_h)


def main():
    svg = build()
    OUT_SVG.parent.mkdir(parents=True, exist_ok=True)
    OUT_SVG.write_text(svg)
    print("wrote", OUT_SVG, len(svg), "bytes")

    from playwright.sync_api import sync_playwright
    import re
    h = int(re.search(r'height="(\d+)"', svg).group(1))
    with sync_playwright() as p:
        b = p.chromium.launch()
        pg = b.new_page(viewport={"width": W, "height": h})
        pg.goto("file://" + str(OUT_SVG.resolve()))
        pg.wait_for_timeout(1500)
        pg.locator("svg").first.screenshot(path=str(OUT_PNG), timeout=180000)
        b.close()
    print("wrote", OUT_PNG)


if __name__ == "__main__":
    main()
