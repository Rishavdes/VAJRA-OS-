#!/usr/bin/env python3
"""VAJRA -- the ESP32 does not go on the breadboard.

The user's board will not seat: the pins are too short or too thin for the
breadboard springs, so the board floats on its pin tips and covers rows b to j.
Forcing it bends pins and breaks the spring contacts.

The fix is not a different board. It is that the breadboard was never needed as
a holder -- it is needed as a junction. Male-to-female jumpers solve it: the
female end grips a pin on the ESP32, the male end pushes into a breadboard hole.
The microSD-shaped problem of three wires wanting one 3V3 hole then becomes a
rail, which is what rails are for.
"""
from PIL import Image, ImageDraw, ImageFont

W, H = 2500, 1500
BG = (250, 250, 248)
INK = (24, 26, 30)
MUTED = (110, 114, 122)
RED = (198, 42, 42)
GREEN = (28, 100, 56)
GOOD = (30, 120, 70)
HOLE = (222, 214, 200)
RAIL_R = (206, 64, 54)
RAIL_B = (58, 92, 150)

F = "/usr/share/fonts/truetype/dejavu/"
def ft(s, b=True):
    return ImageFont.truetype(F + ("DejaVuSans-Bold.ttf" if b else "DejaVuSans.ttf"), s)

img = Image.new("RGB", (W, H), BG)
d = ImageDraw.Draw(img)

d.text((56, 30), "The ESP32-S3 does not go on the breadboard", font=ft(44), fill=INK)
d.text((56, 88), "Its pins will not seat, and forcing them bends pins and cracks the breadboard springs.", font=ft(23, False), fill=MUTED)

# ------------------------------------------------------------------ breadboard
BX0, BY0, BX1, BY1 = 700, 200, 1750, 900
d.rounded_rectangle([BX0, BY0, BX1, BY1], 14, fill=(238, 234, 226), outline=(198, 192, 182), width=3)

NCOL, NROW = 26, 10
CW = (BX1 - BX0 - 90) / NCOL
CX0 = BX0 + 50

# rails along the long edges
def rail(y, colour, label):
    d.rounded_rectangle([CX0 - 14, y - 15, BX1 - 34, y + 15], 9, fill=colour)
    for c in range(NCOL):
        xx = CX0 + c * CW + CW / 2
        d.ellipse([xx - 4, y - 4, xx + 4, y + 4], fill=(255, 255, 255))
    tw = d.textlength(label, font=ft(18))
    d.rounded_rectangle([CX0 + 2, y - 46, CX0 + 20 + tw, y - 12], 7, fill=(255, 255, 255))
    d.text((CX0 + 11, y - 29), label, font=ft(18), fill=colour, anchor="lm")

rail(BY0 + 56, RAIL_R, "+  3.3 V")
rail(BY0 + 108, RAIL_B, "-  GND")

CH0, CH1 = 520, 580
d.rectangle([CX0 - 14, CH0, BX1 - 34, CH1], fill=(214, 208, 198))
d.text(((CX0 + BX1) / 2 - 20, (CH0 + CH1) / 2), "centre channel", font=ft(19, False), fill=(122, 114, 102), anchor="mm")

def grid(y0, y1, rows, letters):
    for r in range(rows):
        yy = y0 + (y1 - y0) * (r + 0.5) / rows
        d.text((CX0 - 34, yy), letters[r], font=ft(16), fill=(150, 144, 134), anchor="mm")
        for c in range(NCOL):
            xx = CX0 + c * CW + CW / 2
            d.ellipse([xx - 4, yy - 4, xx + 4, yy + 4], fill=HOLE)

grid(BY0 + 150, CH0 - 12, 5, list("abcde"))
grid(CH1 + 12, BY1 - 150, 5, list("fghij"))

for c in range(0, NCOL, 5):
    xx = CX0 + c * CW + CW / 2
    d.text((xx, BY0 + 132), str(c + 1), font=ft(14, False), fill=(160, 154, 144), anchor="mm")

# ------------------------------------------------------- 3V3 junction row
JY = BY0 + 150 + (CH0 - 12 - BY0 - 150) * (2.5) / 5
d.ellipse([CX0 + 3 * CW + CW / 2 - 9, JY - 9, CX0 + 3 * CW + CW / 2 + 9, JY + 9], fill=(210, 70, 60))
d.ellipse([CX0 + 5 * CW + CW / 2 - 9, JY - 9, CX0 + 5 * CW + CW / 2 + 9, JY + 9], fill=(210, 70, 60))
d.ellipse([CX0 + 7 * CW + CW / 2 - 9, JY - 9, CX0 + 7 * CW + CW / 2 + 9, JY + 9], fill=(210, 70, 60))
d.ellipse([CX0 + 1 * CW + CW / 2 - 9, JY - 9, CX0 + 1 * CW + CW / 2 + 9, JY + 9], fill=(210, 70, 60))
d.text((CX0 + 1 * CW, JY + 30), "row c: 4 holes, one net", font=ft(17), fill=(190, 60, 52), anchor="lm")

# ------------------------------------------------------------------- ESP32
EX0, EX1 = 70, 500
EY0, EY1 = 260, 860
d.rounded_rectangle([EX0, EY0, EX1, EY1], 14, fill=GREEN, outline=(16, 62, 36), width=4)
d.text(((EX0 + EX1) / 2, EY0 + 40), "ESP32-S3", font=ft(28), fill=(255, 255, 255), anchor="mm")
d.text(((EX0 + EX1) / 2, EY0 + 74), "S3-PRO", font=ft(20, False), fill=(198, 226, 210), anchor="mm")
d.rounded_rectangle([EX0 + 40, 370, EX1 - 40, 460], 7, fill=(52, 54, 58))
d.text(((EX0 + EX1) / 2, 415), "WROOM-1", font=ft(18, False), fill=(220, 224, 228), anchor="mm")

d.text(((EX0 + EX1) / 2, EY1 + 40), "lying flat on the desk", font=ft(21), fill=GOOD, anchor="mm")
d.text(((EX0 + EX1) / 2, EY1 + 70), "not on the breadboard", font=ft(21), fill=GOOD, anchor="mm")

# pins on the right edge, with female-end jumpers leaving them
pins = [("3V3", 490), ("3V3", 530), ("15", 574), ("16", 618),
        ("11", 662), ("12", 706), ("5V", 750), ("G", 794)]
for name, y in pins:
    d.ellipse([EX1 - 16, y - 15, EX1 + 16, y + 15], fill=(14, 44, 26), outline=(206, 168, 66), width=3)
    d.text((EX1 - 34, y), name, font=ft(19), fill=(255, 255, 255), anchor="rm")

# ------------------------------------------------------- M-F jumper callout
CY = 980
d.rounded_rectangle([70, CY, 1230, CY + 250], 14, fill=(255, 255, 255), outline=(208, 210, 214), width=2)
d.text((98, CY + 16), "M-F jumper  -  the part that solves this", font=ft(25), fill=INK)

# draw the jumper
jx, jy = 130, CY + 130
d.rounded_rectangle([jx, jy - 16, jx + 90, jy + 16], 9, fill=(60, 60, 66))
d.text((jx + 45, jy), "male", font=ft(17), fill=(255, 255, 255), anchor="mm")
d.rounded_rectangle([jx + 100, jy - 20, jx + 210, jy + 20], 10, fill=(196, 60, 60))
d.text((jx + 155, jy), "female", font=ft(17), fill=(255, 255, 255), anchor="mm")

d.text((98, CY + 176), "The female end grips a pin on the ESP32.  The male end pushes into a breadboard hole.", font=ft(21, False), fill=INK)
d.text((98, CY + 208), "You already own these - they are in the M-F pack from your Robu order.", font=ft(21, False), fill=GOOD)

d.rounded_rectangle([1260, CY, W - 70, CY + 250], 14, fill=(255, 240, 232), outline=(216, 96, 84), width=2)
d.text((1288, CY + 16), "Do not force the pins in", font=ft(25), fill=RED)
d.text((1288, CY + 58), "A pin that needs force bends the moment it gives way,", font=ft(21, False), fill=INK)
d.text((1288, CY + 88), "and a breadboard spring that gets stretched never grips", font=ft(21, False), fill=INK)
d.text((1288, CY + 118), "again - that column is dead for the rest of the build.", font=ft(21, False), fill=INK)
d.text((1288, CY + 160), "If it does not slide in with light thumb pressure,", font=ft(21), fill=RED)
d.text((1288, CY + 190), "it is the wrong approach, not a stuck pin.", font=ft(21), fill=RED)

# ---------------------------------------------------------------- flow box
FY = 1270
d.rounded_rectangle([70, FY, W - 70, FY + 190], 14, fill=(240, 248, 242), outline=(72, 150, 100), width=2)
d.text((98, FY + 14), "How the three 3V3 wires now work", font=ft(25), fill=GREEN)
d.text((98, FY + 56), "ESP32 3V3        ->  row c, hole 1", font=ft(21), fill=INK)
d.text((98, FY + 88), "TFT  VCC         ->  row c, hole 2", font=ft(21), fill=INK)
d.text((98, FY + 120), "TFT  LED         ->  row c, hole 3", font=ft(21), fill=INK)
d.text((98, FY + 152), "TFT  RESET       ->  row c, hole 4", font=ft(21), fill=INK)
d.text((820, FY + 56), "Row c is five linked holes. Put 3.3 V into one of them", font=ft(20, False), fill=MUTED)
d.text((820, FY + 88), "and all five carry 3.3 V - that is what a row is for.", font=ft(20, False), fill=MUTED)
d.text((820, FY + 120), "So the panel's three power pins each get their own hole,", font=ft(20, False), fill=MUTED)
d.text((820, FY + 152), "and no rail is needed here at all.", font=ft(20, False), fill=MUTED)

img.save("/home/user/docs/VAJRA_ESP32_NOT_ON_BREADBOARD.png")
img.save("/home/user/nb.png")
print("saved", img.size)
