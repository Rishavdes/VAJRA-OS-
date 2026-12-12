# -*- coding: utf-8 -*-
"""VAJRA - Multimeter basics, 3 diagrams. Run from build/."""
import math

W, H = 2000, 1320
BG, CARD, TXT, DIM = "#0d1117", "#161b22", "#e6edf3", "#8b949e"
RED, GRN, YEL, BLU, ORG = "#ff4d4d", "#3fb950", "#ffd166", "#58a6ff", "#ff9f43"

out = []
def A(s): out.append(s)
def esc(s):
    return s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")
def T(x, y, s, sz, fill=TXT, w="400", anchor="start", mono=False):
    fam = "monospace" if mono else "sans-serif"
    A('<text x="%s" y="%s" font-family="%s" font-size="%s" fill="%s" font-weight="%s" '
      'text-anchor="%s">%s</text>' % (x, y, fam, sz, fill, w, anchor, esc(s)))
def rect(x, y, w, h, fill=CARD, stroke="#30363d", r=14, sw=2):
    A('<rect x="%s" y="%s" width="%s" height="%s" rx="%s" fill="%s" stroke="%s" stroke-width="%s"/>'
      % (x, y, w, h, r, fill, stroke, sw))
def circ(cx, cy, r, fill, stroke="none", sw=2):
    A('<circle cx="%s" cy="%s" r="%s" fill="%s" stroke="%s" stroke-width="%s"/>'
      % (cx, cy, r, fill, stroke, sw))
def line(x1, y1, x2, y2, c, sw=3):
    A('<line x1="%s" y1="%s" x2="%s" y2="%s" stroke="%s" stroke-width="%s" stroke-linecap="round"/>'
      % (x1, y1, x2, y2, c, sw))

A('<svg xmlns="http://www.w3.org/2000/svg" width="%d" height="%d" viewBox="0 0 %d %d">' % (W, H, W, H))
A('<rect width="%d" height="%d" fill="%s"/>' % (W, H, BG))

T(70, 74, "MULTIMETER - 3 cheez jo aapko naapni hai", 46, TXT, "800")
T(70, 112, "Bas 3 setting. Baaki sab dial par chhod do.", 22, DIM)

# ---------------- PANEL 1 ----------------
rect(70, 145, 560, 620)
T(96, 190, "(1)  MULTIMETER KI SHAPE", 25, YEL, "800")

rect(120, 215, 460, 420, "#0b1015", "#3d4b56", 20, 3)
rect(155, 240, 390, 95, "#0f2a1d", "#2e7d5b", 8, 2)
T(350, 305, "5.00", 56, "#5ff5a1", "800", "middle", mono=True)
T(163, 272, "screen", 15, GRN)

circ(350, 465, 105, "#1c2128", "#4a5560", 3)
for ang, lab in [(-135, "OFF"), (-90, "Vdc"), (-45, "Vac"), (0, "Ohm"), (45, "Adc"), (90, "Aac")]:
    rad = math.radians(ang - 90)
    T(350 + 78 * math.cos(rad), 465 + 78 * math.sin(rad) + 6, lab, 17, DIM, "600", "middle", mono=True)
line(350, 465, 350, 465 - 62, RED, 7)
circ(350, 465, 14, RED)

T(350, 592, "dial - yahan setting chunte hain", 16, DIM, "400", "middle")
T(350, 616, "OFF = band   Vdc = DC volt   Ohm/beep = continuity", 15, DIM, "400", "middle")

T(150, 690, "Sockets (neeche):", 17, TXT, "700")
circ(200, 725, 16, "#0b1015", "#000", 3); T(200, 772, "COM", 15, DIM, "600", "middle", mono=True)
circ(300, 725, 16, "#0b1015", "#000", 3); T(300, 772, "VOhmA", 15, DIM, "600", "middle", mono=True)
T(390, 715, "BLACK probe  ->  COM", 16, "#c9d1d9")
T(390, 740, "RED probe   ->  VOhmA", 16, "#c9d1d9")
T(390, 770, "(red ko 10A socket mein mat dalna)", 14, DIM)
T(150, 800, "", 10, DIM)

# ---------------- PANEL 2 ----------------
rect(660, 145, 620, 620)
T(686, 190, "(2)  BEEP TEST (continuity)", 25, YEL, "800")
T(686, 222, "Sawaal: ye do point aapas mein jude hain ya nahi?", 19, DIM)

circ(760, 300, 62, "#1c2128", "#4a5560", 3)
T(760, 310, "beep", 22, GRN, "800", "middle")
T(760, 385, "dial yahan", 15, DIM, "600", "middle")

line(880, 330, 1010, 280, "#111", 7)
line(880, 350, 1010, 400, RED, 7)
T(884, 318, "BLACK", 13, "#c9d1d9", "700")
T(884, 378, "RED", 13, RED, "700")

circ(1030, 280, 13, "#c9a227", "#000", 2)
circ(1030, 400, 13, "#c9a227", "#000", 2)
T(1055, 286, "point A", 16, DIM)
T(1055, 406, "point B", 16, DIM)

rect(696, 450, 548, 96, "#0f2a1d", "#2e7d5b", 10, 2)
T(716, 484, "BEEP AAYI  =  jude hue hain", 23, GRN, "800")
T(716, 516, "awaaz sunai de + screen par 0", 17, "#9fe8bf")
T(716, 538, "-> normal hai (GND-GND par beep aani chahiye)", 15, DIM)

rect(696, 560, 548, 96, "#2a0d10", "#7d2e35", 10, 2)
T(716, 594, "BEEP NAHI  =  kate hue hain", 23, RED, "800")
T(716, 626, "screen par '1' ya 'OL' dikhega", 17, "#f0a9a9")
T(716, 648, "-> +5V aur GND ke beech AISA hona chahiye", 15, DIM)

rect(696, 678, 548, 66, "#141b22", "#30363d", 10, 2)
T(716, 708, "BEEP +5V-GND par aayi? = SHORT. Power MAT do.", 18, ORG, "700")
T(716, 732, "galat lagi wire dhoondho, phir dobara naapo.", 15, DIM)

# ---------------- PANEL 3 ----------------
rect(1310, 145, 620, 620)
T(1336, 190, "(3)  DC VOLTAGE", 25, YEL, "800")
T(1336, 222, "Sawaal: is pad par kitna volt aa raha hai?", 19, DIM)

circ(1410, 300, 62, "#1c2128", "#4a5560", 3)
T(1410, 296, "Vdc", 26, BLU, "700", "middle")
T(1410, 320, "20 range", 12, BLU, "600", "middle")
T(1410, 385, "dial yahan", 15, DIM, "600", "middle")

line(1530, 330, 1660, 280, "#111", 7)
line(1530, 350, 1660, 400, RED, 7)
T(1534, 318, "BLACK", 13, "#c9d1d9", "700")
T(1534, 378, "RED", 13, RED, "700")

circ(1680, 280, 13, "#c9a227", "#000", 2)
circ(1680, 400, 13, "#c9a227", "#000", 2)
T(1705, 286, "VCC pad", 16, DIM)
T(1705, 406, "GND pad", 16, DIM)

rect(1346, 450, 548, 150, "#141b22", "#30363d", 10, 2)
T(1366, 486, "Screen par kya aaye:", 20, TXT, "700")
T(1366, 518, "3.30   ->  ye 3.3V pad hai  (SAHI)", 19, GRN, "600", mono=True)
T(1366, 548, "5.00   ->  ye 5V pad hai  (DHYAAN)", 19, ORG, "600", mono=True)
T(1366, 578, "0.00   ->  board OFF, ya galat pad", 19, DIM, "600", mono=True)

rect(1346, 620, 548, 124, "#0f1720", "#1f6feb", 10, 2)
T(1366, 654, "Point naapo aise:", 19, BLU, "700")
T(1366, 682, "BLACK ko GND par TIKA do (chhod do)", 17, "#c9d1d9")
T(1366, 706, "RED se ek-ek pad chhuo aur screen padho", 17, "#c9d1d9")
T(1366, 730, "probe ko dabao mat - bas touch karo", 15, DIM)

# ---------------- BOTTOM ----------------
rect(70, 795, 1860, 165)
T(96, 838, "AAPKO BAS YE 3 NAAPNE HAIN (aaj ke liye)", 26, YEL, "800")
cols = [
    ("1", "18650 cell", "red wire vs cell ka +", "3.7 V", "minus aaye = ULTA"),
    ("2", "MT3608 output", "VOUT+ vs VOUT-", "5.0 V", "ghuma kar set karo"),
    ("3", "AMS1117 output", "OUT+ vs OUT-", "3.3 V", "5V aaye = pad galat"),
]
for i, (n, a, b, c, d) in enumerate(cols):
    x = 96 + i * 616
    rect(x, 862, 590, 82, "#101820", "#2d3742", 10, 2)
    circ(x + 30, 903, 17, ORG); T(x + 30, 910, n, 19, "#0d1117", "800", "middle")
    T(x + 60, 892, a, 19, TXT, "700")
    T(x + 60, 916, b, 15, DIM, mono=True)
    T(x + 430, 895, c, 26, GRN, "800", "start", mono=True)
    T(x + 430, 922, d, 14, DIM)

T(70, 1012, "3 RULES", 24, YEL, "800")
rules = [
    "1.  Probe ki dhaatu wali tip chhuo, haath se nahi.  Screen dekho, awaaz suno.",
    "2.  Voltage ke liye dial Vdc par, beep ke liye continuity par.  Galat dial = galat reading.",
    "3.  3.7V / 5V / 3.3V - teeno insaan ke liye safe.  Sirf battery ka SHORT garam hota hai.",
]
y = 1050
for r in rules:
    T(70, y, r, 18, "#c9d1d9"); y += 32

T(70, 1180, "Multimeter KHUD reading leta hai - aap sirf 2 probe chhuote ho. Kuch jalta nahi.",
  21, DIM)
T(70, 1215, "Beech mein rukna: har reading worksheet mein likho. Wahi mera input hoga.",
  19, DIM)

T(70, 1280, "VAJRA - multimeter basics - build/make_multimeter.py se generated", 15, "#30363d")

A("</svg>")
open("../docs/VAJRA_MULTIMETER.svg", "w").write("\n".join(out))
print("SVG written")
