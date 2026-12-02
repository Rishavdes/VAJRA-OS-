#!/usr/bin/env python3
"""
Tact push buttons — kya galat hai, aur kya behtar hai.

  1  aaj kya hai aur kya problem hai
  2  chaar options - feel, pins, price
  3  recommended: 5-way navigation switch - same 5 GPIOs, zero rewiring
  4  agar EC11 rotary encoder chahiye to pin plan
  5  feel checklist - jo firmware aur hardware dono mein karna hai
"""

from pathlib import Path
import html
import math

W = 1500
SVG = Path("docs/buttons.svg")
PNG = Path("docs/buttons.png")

BG, INK, GREY = "#f7f5f0", "#1a1a1a", "#6b6b6b"
LINE, BLUE, RED, GREEN, AMBER, CARD = "#d8d4cc", "#1f6feb", "#d13438", "#117a3d", "#e08a00", "#fbfbf9"
FONT = "-apple-system, 'Segoe UI', 'DejaVu Sans', sans-serif"
MONO = "'DejaVu Sans Mono', monospace"


def esc(t):
    return html.escape(str(t))


class S:
    def __init__(self):
        self.p = []

    def rect(self, x, y, w, h, fill="none", stroke="none", rx=0, sw=2, dash=None):
        d = f' stroke-dasharray="{dash}"' if dash else ""
        self.p.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{fill}" '
                      f'stroke="{stroke}" stroke-width="{sw}"{d}/>')

    def circle(self, cx, cy, r, fill="none", stroke="none", sw=2):
        self.p.append(f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"/>')

    def line(self, x1, y1, x2, y2, stroke=INK, sw=3, dash=None):
        d = f' stroke-dasharray="{dash}"' if dash else ""
        self.p.append(f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{stroke}" '
                      f'stroke-width="{sw}" stroke-linecap="round"{d}/>')

    def path(self, d, stroke=INK, sw=3, fill="none"):
        self.p.append(f'<path d="{d}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}" '
                      f'stroke-linecap="round" stroke-linejoin="round"/>')

    def text(self, x, y, t, size=26, fill=INK, weight="400", anchor="start", fam="sans"):
        f = FONT if fam == "sans" else MONO
        self.p.append(f'<text x="{x}" y="{y}" font-family="{f}" font-size="{size}" '
                      f'font-weight="{weight}" fill="{fill}" text-anchor="{anchor}">{esc(t)}</text>')

    def out(self, h):
        return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{h}" viewBox="0 0 {W} {h}">'
                f'<rect width="{W}" height="{h}" fill="{BG}"/>' + "".join(self.p) + "</svg>")


def panel(s, x, y, w, h, num, title, sub=None):
    s.rect(x, y, w, h, fill="#ffffff", stroke=LINE, rx=18)
    s.text(x + 40, y + 62, str(num), 46, AMBER, "800")
    s.text(x + 96, y + 60, title, 33, INK, "700")
    if sub:
        s.text(x + 96, y + 100, sub, 22, GREY)


def wrap(t, n):
    out, cur = [], ""
    for w in t.split():
        if not cur:
            cur = w
        elif len(cur) + 1 + len(w) <= n:
            cur += " " + w
        else:
            out.append(cur)
            cur = w
    if cur:
        out.append(cur)
    return out


def build():
    s = S()
    px, pw = 80, W - 160
    y = 190

    s.text(80, 92, "Buttons  ·  tact se behtar kya hai", 56, INK, "800")
    s.text(80, 136, "Aap sahi ho — 6×6 tact switch sasta hai, par handheld jaisa feel nahi deta. Neeche asli options hain.",
           24, GREY)

    # ---------------- 1 today ----------------
    st = y
    panel(s, px, st, pw, 600, 1, "Aaj kya hai — 5 tact buttons, GPIO 38–42",
          "Har button ek GPIO. Kaam karta hai, par ungli ko raasta nahi batata.")

    # drawing: 5 buttons
    by = st + 150
    labels = ["Prev", "Next", "Up", "Down", "Sel"]
    for i, lb in enumerate(labels):
        bx = px + 60 + i * 190
        s.circle(bx + 55, by + 55, 46, fill="#f0ede6", stroke=INK, sw=3)
        s.circle(bx + 55, by + 55, 24, fill="#d8d4cc", stroke=GREY, sw=2)
        s.text(bx + 55, by + 132, lb, 19, INK, "700", "middle")
        s.text(bx + 55, by + 160, f"GPIO {38 + i}", 16, GREY, "400", "middle")

    probs = [
        ("feel", "6 mm ka travel, koi click nahi — bus stop par press hua ya nahi, pata nahi"),
        ("blind", "chaar alag buttons yaad rakhne padte hain; ek galat press menu se bahar"),
        ("cap", "bina cap ke ungli phisalti hai; cap lagao to height badh jaati hai"),
        ("no press-feel", "koi haptic sync nahi — motor alag, button alag"),
    ]
    py = by + 200
    for i, (k, v) in enumerate(probs):
        s.rect(px + 40, py + i * 54, pw - 80, 46, fill="#fdf1f1", stroke=RED, rx=8, sw=1)
        s.text(px + 60, py + i * 54 + 30, k, 18, RED, "800")
        s.text(px + 220, py + i * 54 + 30, v, 18, GREY)

    y = st + 600 + 40

    # ---------------- 2 options ----------------
    h2 = 730
    panel(s, px, y, pw, h2, 2, "Chaar options — feel, pins, price",
          "Pins sabse zaroori column hai: board par ek bhi free GPIO nahi bacha.")

    opts = [
        ("A", "5D rocker module", "FlyRobo SKU 2955 — ek part,\nchaar disha + press, 7-pin",
         "Flipper jaisa d-pad feel,\nungli andhere mein raasta\ndhoondh leti hai", "5 GPIO — same 38–42",
         "₹95", GREEN, True),
        ("B", "EC11 rotary encoder", "ghumaao + dabaao\n(click, detent)",
         "premium feel, list scroll\nnatural lagta hai", "3 GPIO (A, B, SW)",
         "₹69 Robocraze", BLUE, False),
        ("C", "Capacitive touch TTP223", "glass ke neeche 5 pad,\nkoi moving part nahi",
         "flat, waterproof, modern", "5 GPIO — same 38–42",
         "₹19 / 2 pcs", AMBER, False),
        ("D", "Mechanical / rubber keypad", "low-profile switch\n+ cap",
         "asli click, 20 M press", "5 GPIO — same 38–42",
         "₹40–80 each", BLUE, False),
    ]
    cw = (pw - 80 - 3 * 20) / 4
    for i, (l, name, what, feel, pins, cost, col, rec) in enumerate(opts):
        bx = px + 40 + i * (cw + 20)
        s.rect(bx, y + 140, cw, 470, fill=CARD, stroke=col, rx=14, sw=4 if rec else 3)
        s.circle(bx + 40, y + 186, 23, fill=col)
        s.text(bx + 40, y + 194, l, 21, "#ffffff", "800", "middle")
        if rec:
            s.rect(bx + cw - 130, y + 164, 110, 30, fill=GREEN, rx=6, sw=1)
            s.text(bx + cw - 75, y + 185, "BEST", 15, "#ffffff", "800", "middle")
        for j, ln in enumerate(wrap(name, 20)):
            s.text(bx + 20, y + 232 + j * 25, ln, 19, INK, "800")
        s.line(bx + 20, y + 286, bx + cw - 20, y + 286, LINE, 2)
        for j, ln in enumerate(what.split("\n")):
            s.text(bx + 20, y + 318 + j * 24, ln, 16, GREY)
        s.text(bx + 20, y + 402, "FEEL", 14, GREY, "800")
        for j, ln in enumerate(feel.split("\n")):
            s.text(bx + 20, y + 428 + j * 23, ln, 16, INK)
        s.text(bx + 20, y + 508, "PINS", 14, GREY, "800")
        s.text(bx + 20, y + 532, pins, 16, col, "700")
        s.text(bx + 20, y + 572, "PRICE", 14, GREY, "800")
        s.text(bx + 90, y + 572, cost, 17, BLUE, "800")

    s.text(px + 40, y + 646, "Note: bare Alps SKQUCAA010 switch ₹480 ka import hai — FlyRobo ka ready module ₹95, wahi switch, header ke saath.",
           18, INK, "600")
    s.text(px + 40, y + 676, "Aur ek option: 12 mm through-hole tact + cap (local ₹15 × 5) — sasta, par feel 6 mm se thoda hi behtar.",
           18, GREY)

    y += h2 + 40

    # ---------------- 3 recommended wiring ----------------
    h3 = 770
    panel(s, px, y, pw, h3, 3, "Recommended — 5-way switch, wahi 5 GPIO, zero rewiring",
          "Firmware ke liye kuch nahi badalta: har disha ek button hai, bas ab ek hi part mein.")

    wy = y + 160
    # switch drawing
    cx, cy = px + 250, wy + 150
    s.circle(cx, cy, 120, fill="#f0ede6", stroke=INK, sw=3)
    s.circle(cx, cy, 45, fill="#d8d4cc", stroke=GREY, sw=3)
    s.text(cx, cy + 8, "push", 17, INK, "700", "middle")
    for ang, lb in ((-90, "UP"), (90, "DOWN"), (180, "LEFT"), (0, "RIGHT")):
        a = math.radians(ang)
        tx, ty = cx + 100 * math.cos(a), cy + 100 * math.sin(a)
        s.text(tx, ty + 8, lb, 18, INK, "800", "middle")

    # pin table
    tx = px + 470
    s.rect(tx, wy + 20, 700, 460, fill=CARD, stroke=LINE, rx=12)
    s.text(tx + 28, wy + 58, "WIRING", 16, GREY, "800")
    s.text(tx + 360, wy + 58, "FIRMWARE MEIN", 16, GREY, "800")
    rows = [
        ("COM", "GND", "—"),
        ("UP", "GPIO 40", "Up"),
        ("DOWN", "GPIO 41", "Down"),
        ("LEFT", "GPIO 38", "Prev"),
        ("RIGHT", "GPIO 39", "Next"),
        ("PUSH (centre)", "GPIO 42", "Sel"),
    ]
    for i, (a, b, c) in enumerate(rows):
        yy = wy + 92 + i * 42
        s.text(tx + 28, yy, a, 18, INK, "700")
        s.text(tx + 200, yy, b, 18, BLUE, "800")
        s.text(tx + 400, yy, c, 17, GREY)

    s.line(tx + 24, wy + 352, tx + 676, wy + 352, LINE, 2)
    s.text(tx + 28, wy + 384, "USE: COM → GND, baaki 5 → GPIO 38–42.", 16, INK, "700")
    s.text(tx + 28, wy + 408, "INPUT_PULLUP; press par pin LOW.", 16, GREY)
    s.rect(px + 40, y + 664, pw - 80, 64, fill="#eaf5ee", stroke=GREEN, rx=10, sw=2)
    s.text(px + 64, y + 704, "Faayda: same 5 GPIO, same firmware calls, ek part — aur debounce code mein pehle se hai.",
           19, INK, "600")

    y += h3 + 40

    # ---------------- 4 encoder pin plan ----------------
    h4 = 500
    panel(s, px, y, pw, h4, 4, "Agar EC11 rotary encoder chahiye — pin plan aur trade",
          "Encoder behtar lagta hai, par 2 free GPIO mangta hai. Board par woh nahi hain.")

    s.text(px + 40, y + 148, "Encoder ke 3 pin: A, B, SW.  A/B quadrature padhne ke liye 2 GPIO, SW ek aur.", 20, INK, "600")

    trades = [
        ("Trade 1", "GPIO 3", "SD card ka purana CS — aaj khaali pada hai", GREEN),
        ("Trade 2", "GPIO 21", "PN532 RSTO — PN532 power-up par khud enumerate hota hai", GREEN),
        ("Trade 3", "GPIO 6", "RDM6300 — dega to 125 kHz RFID poora chala jaayega", RED),
    ]
    ty = y + 180
    for i, (label, pin, why, col) in enumerate(trades):
        s.rect(px + 40, ty + i * 74, pw - 80, 64, fill=CARD, stroke=col, rx=10, sw=2)
        s.text(px + 62, ty + i * 74 + 28, label, 17, col, "800")
        s.text(px + 62, ty + i * 74 + 52, pin, 16, INK, "800")
        s.text(px + 240, ty + i * 74 + 40, why, 18, GREY)

    s.text(px + 40, y + 424, "Ya sirf 2 buttons rakho (Prev/Sel) aur encoder se scroll karo — 2 trade, 125 kHz bacha rahega.",
           19, INK, "600")
    s.text(px + 40, y + 458, "Ya dono: encoder scroll ke liye, ek dedicated 'back' button — Flipper bhi yahi karta hai.",
           18, GREY)

    y += h4 + 40

    # ---------------- 5 feel checklist ----------------
    h5 = 430
    panel(s, px, y, pw, h5, 5, "Feel checklist — hardware + firmware dono",
          "Button ka feel sirf part se nahi banta; 4 cheezein milke banati hain.")

    checks = [
        ("Cap", "har button par 6 mm ka cap — andhere mein bhi pata chale kaunsa dabaya"),
        ("Haptic sync", "press par 15 ms motor pulse — ungli ko confirmation, screen ko nahi"),
        ("Debounce", "20 ms software + 100 nF hardware — ek press, ek action"),
        ("Long-press", "500 ms hold = back/menu — alag button ki zaroorat khatam"),
    ]
    cyy = y + 140
    for i, (k, v) in enumerate(checks):
        s.rect(px + 40, cyy + i * 66, pw - 80, 56, fill=CARD, stroke=LINE, rx=8, sw=1)
        s.rect(px + 40, cyy + i * 66, 7, 56, fill=AMBER, rx=3, sw=1)
        s.text(px + 66, cyy + i * 66 + 35, k, 19, INK, "800")
        s.text(px + 250, cyy + i * 66 + 35, v, 18, GREY)

    h = y + h5 + 60
    SVG.write_text(s.out(h))
    print("svg:", SVG, h)


if __name__ == "__main__":
    build()
