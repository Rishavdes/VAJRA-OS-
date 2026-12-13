#!/usr/bin/env python3
"""VAJRA -- phase A: where the ESP32 male ends go on the MB102.

The correction that matters on this page: a breadboard's linked holes run
VERTICALLY, down a column, not horizontally along a row. Holes a5 b5 c5 d5 e5 are
one net; holes a1 a2 a3 are three separate nets. Saying it the other way round
would have put 3.3 V and ground in adjacent holes of the same strip.

Because the columns do the joining, the board's power rails are not used at all.
That quietly answers the MB102 power-module worry: whatever that module does to
the red rail cannot reach the panel, because nothing is plugged into the rail.
"""
from PIL import Image, ImageDraw, ImageFont

W, H = 2600, 1780
BG = (250, 250, 248)
INK = (24, 26, 30)
MUTED = (108, 112, 120)
RED = (198, 42, 42)
GREEN = (28, 100, 56)
HOLE = (216, 208, 194)

F = "/usr/share/fonts/truetype/dejavu/"
def ft(s, b=True):
    return ImageFont.truetype(F + ("DejaVuSans-Bold.ttf" if b else "DejaVuSans.ttf"), s)

img = Image.new("RGB", (W, H), BG)
d = ImageDraw.Draw(img)

d.text((54, 28), "Step A: the six columns to use", font=ft(44), fill=INK)
d.text((54, 86),
       "A breadboard joins holes DOWN a column, not across a row.  a5 b5 c5 d5 e5 are one net.  "
       "a1 a2 a3 are three separate nets.", font=ft(22, False), fill=MUTED)

# ---------------------------------------------------------------- breadboard
BX0, BY0, BX1, BY1 = 60, 170, 2540, 1000
d.rounded_rectangle([BX0, BY0, BX1, BY1], 16, fill=(240, 236, 228), outline=(200, 194, 184), width=3)

NCOL = 23
CW = (BX1 - BX0 - 120) / NCOL
CX0 = BX0 + 90
RTOP = BY0 + 170
RBOT = BY1 - 190

# unused rails, shown greyed so nobody plugs into them
def dead_rail(y, label):
    d.rounded_rectangle([CX0 - 16, y - 13, BX1 - 60, y + 13], 8, fill=(226, 222, 214))
    for c in range(NCOL):
        xx = CX0 + c * CW + CW / 2
        d.ellipse([xx - 4, y - 4, xx + 4, y + 4], fill=(198, 194, 186))
    tw = d.textlength(label, font=ft(17))
    d.rounded_rectangle([CX0 - 12, y - 44, CX0 + 14 + tw, y - 12], 6, fill=(255, 255, 255))
    d.text((CX0, y - 28), label, font=ft(17), fill=(150, 146, 138), anchor="lm")

dead_rail(BY0 + 54, "- and + rails: NOT USED")


d.text((CX0 - 30, BY0 + 54), "", font=ft(10))

# column numbers
for c in range(NCOL):
    xx = CX0 + c * CW + CW / 2
    d.text((xx, RTOP - 34), str(c + 1), font=ft(15, False), fill=(158, 152, 142), anchor="mm")

LETTERS = ["a", "b", "c", "d", "e"]
RH = (RBOT - RTOP) / 5
for r, L in enumerate(LETTERS):
    yy = RTOP + RH * (r + 0.5)
    d.text((CX0 - 40, yy), L, font=ft(18), fill=(158, 152, 142), anchor="mm")

# ------------------------------------------------------------------ the nets
# column index (0-based), net name, colour, [row index for each wire]
NETS = [
    (0,  "GND", (52, 52, 58),   [0, 4],           "ESP32 G  /  TFT GND"),
    (2,  "3.3 V", RED,          [0, 1, 2, 3, 4],  "ESP32 3V3 x2  +  TFT VCC, LED, RESET"),
    (4,  "CS",  (140, 80, 180), [0, 1],           "ESP32 pin 8 (15)  /  TFT CS"),
    (6,  "DC",  (198, 134, 32), [0, 1],           "ESP32 pin 9 (16)  /  TFT DC"),
    (8,  "MOSI",(30, 120, 190), [0, 1],           "ESP32 pin 17 (11) /  TFT SDI"),
    (10, "SCK", (20, 140, 130), [0, 1],           "ESP32 pin 18 (12) /  TFT SCK"),
]

for col, name, colour, rows, caption in NETS:
    xx = CX0 + col * CW + CW / 2
    # the whole column highlighted
    d.rounded_rectangle([xx - 22, RTOP - 6, xx + 22, RBOT + 6], 12, outline=colour, width=3)
    for r in range(5):
        yy = RTOP + RH * (r + 0.5)
        filled = r in rows
        d.ellipse([xx - 11, yy - 11, xx + 11, yy + 11],
                  fill=colour if filled else (240, 236, 228),
                  outline=colour if filled else (200, 194, 184), width=3)
    # label above
    tw = d.textlength(name, font=ft(20))
    d.rounded_rectangle([xx - tw / 2 - 12, RTOP - 96, xx + tw / 2 + 12, RTOP - 58], 8, fill=colour)
    d.text((xx, RTOP - 77), name, font=ft(20), fill=(255, 255, 255), anchor="mm")
    # caption below
    d.text((xx, RBOT + 56 + col * 7), caption, font=ft(15, False), fill=MUTED, anchor="mm")

d.text(((CX0 + BX1) / 2, RBOT + 168),
       "Six columns.  Everything else on the board stays empty, including both pairs of rails.",
       font=ft(21), fill=GREEN, anchor="mm")

# --------------------------------------------------------------- verify box
VY = 1090
d.rounded_rectangle([54, VY, 1270, VY + 300], 14, fill=(255, 255, 255), outline=(206, 208, 212), width=2)
d.text((82, VY + 14), "How to check it, with no multimeter", font=ft(25), fill=INK)
checks = [
    "1.  Count columns from the left edge of the board.  The first one you use is column 1.",
    "2.  The 3.3 V column must be the one with five wires in it - count them.",
    "3.  Every signal column takes exactly two wires, in rows a and b.",
    "4.  No two different names may share a column.  Look down each column once more.",
    "5.  Nothing at all goes into the - and + rails.",
]
for j, c in enumerate(checks):
    d.text((82, VY + 58 + j * 40), c, font=ft(20, False), fill=INK)
d.text((82, VY + 262), "If a wire is in the wrong column, pull it and move it.  Nothing is damaged yet.",
       font=ft(19, False), fill=MUTED)

d.rounded_rectangle([1300, VY, W - 54, VY + 300], 14, fill=(255, 240, 232), outline=(216, 96, 84), width=2)
d.text((1328, VY + 14), "The MB102 power module question, answered", font=ft(25), fill=RED)
d.text((1328, VY + 58), "It looks like a small board clipped to one end of the breadboard, with a", font=ft(20, False), fill=INK)
d.text((1328, VY + 88), "round DC socket and usually a jumper cap marked 3V3 / 5V.", font=ft(20, False), fill=INK)
d.text((1328, VY + 130), "If yours has one:  remove the jumper cap, or simply leave the module unpowered.", font=ft(21), fill=INK)
d.text((1328, VY + 168), "But this build does not use the rails at all, so even a 5 V rail cannot", font=ft(20, False), fill=INK)
d.text((1328, VY + 198), "reach the panel.  Nothing is plugged into it.", font=ft(20, False), fill=INK)
d.text((1328, VY + 240), "That is the safest possible answer, and it needs no measurement.", font=ft(21), fill=GREEN)

# ------------------------------------------------------------- ESP32 mapping
MY = 1430
d.rounded_rectangle([54, MY, W - 54, MY + 280], 14, fill=(240, 248, 242), outline=(72, 150, 100), width=2)
d.text((82, MY + 14), "ESP32-S3 jumper  ->  which column", font=ft(25), fill=GREEN)

pairs = [
    ("G",    "column 1, row a  (and row e for the TFT later)", (52, 52, 58)),
    ("3V3",  "column 3, row a", RED),
    ("3V3",  "column 3, row b", RED),
    ("15",   "column 5, row a", (140, 80, 180)),
    ("16",   "column 7, row a", (198, 134, 32)),
    ("11",   "column 9, row a", (30, 120, 190)),
    ("12",   "column 11, row a", (20, 140, 130)),
    ("5V",   "NOWHERE - leave this jumper in the bag", (198, 42, 42)),
]
x = 84
for i, (pin, where, colour) in enumerate(pairs):
    col = i % 2
    row = i // 2
    xx = 84 + col * 1230
    yy = MY + 62 + row * 52
    d.rounded_rectangle([xx, yy, xx + 76, yy + 38], 7, fill=colour)
    d.text((xx + 38, yy + 19), pin, font=ft(20), fill=(255, 255, 255), anchor="mm")
    d.text((xx + 94, yy + 19), where, font=ft(19, False), fill=INK, anchor="lm")

img.save("/home/user/docs/VAJRA_STEP_A_BREADBOARD_COLUMNS.png")
img.save("/home/user/sa.png")
print("saved", img.size)
