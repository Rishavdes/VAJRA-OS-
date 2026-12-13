#!/usr/bin/env python3
"""VAJRA -- where to physically put the two modules, on an MB102 breadboard.

Drawn top-down, the way you look at it on the desk. The ESP32-S3 straddles the
centre channel because that is the only way a 22-pin-per-side board fits, and
straddling is also what keeps its two rows of pins electrically separate.

The TFT does not go on the breadboard. It is 50 by 70 mm, it would cover the
sockets, and its header is along one edge only -- so it sits on the desk beside
the board and reaches it with eight jumpers. That is the normal way to do it.

Pin positions on the lower edge come from the user reading their own board:
3v3, 3v3, rst, 4, 5, 6, 7, 15, 16, 17, 18, 8, 3, 46, 9, 10, 11, 12, 13, 14, 5v, G.
"""
from PIL import Image, ImageDraw, ImageFont

W, H = 2500, 1620
BG = (250, 250, 248)
INK = (24, 26, 30)
MUTED = (110, 114, 122)
RED = (198, 42, 42)
GREEN = (28, 100, 56)
HOLES = (222, 214, 200)
RAIL_RED = (206, 64, 54)
RAIL_BLUE = (58, 92, 150)

F = "/usr/share/fonts/truetype/dejavu/"
def ft(s, b=True):
    return ImageFont.truetype(F + ("DejaVuSans-Bold.ttf" if b else "DejaVuSans.ttf"), s)

img = Image.new("RGB", (W, H), BG)
d = ImageDraw.Draw(img)

d.text((56, 30), "Where to put them on the MB102 breadboard", font=ft(44), fill=INK)
d.text((56, 88), "ESP32-S3 sits on the board and straddles the centre channel.  The 2.8\" TFT sits on the desk beside it.", font=ft(23, False), fill=MUTED)

# ---------------------------------------------------------------- breadboard
BX0, BY0, BX1, BY1 = 70, 190, 1560, 1180
d.rounded_rectangle([BX0, BY0, BX1, BY1], 18, fill=(238, 234, 226), outline=(198, 192, 182), width=3)

NCOL = 46
COLW = (BX1 - BX0 - 80) / NCOL
CX0 = BX0 + 40

def rail(y, colour, label):
    d.rounded_rectangle([CX0 - 12, y - 16, BX1 - 28, y + 16], 10, fill=colour)
    for c in range(NCOL):
        d.ellipse([CX0 + c * COLW + COLW / 2 - 4, y - 4, CX0 + c * COLW + COLW / 2 + 4, y + 4], fill=(255, 255, 255))
    tw = d.textlength(label, font=ft(19))
    d.rounded_rectangle([CX0 + 2, y - 50, CX0 + 22 + tw, y - 12], 8, fill=(255, 255, 255))
    d.text((CX0 + 12, y - 31), label, font=ft(19), fill=colour, anchor="lm")

# top rails
rail(BY0 + 70, RAIL_RED, "+ 3.3 V  (red line)")
rail(BY0 + 132, RAIL_BLUE, "-  GND  (blue line)")
# bottom rails
rail(BY1 - 120, RAIL_RED, "+ 3.3 V  (red line)")
rail(BY1 - 56, RAIL_BLUE, "-  GND  (blue line)")

# centre channel
CH_Y0, CH_Y1 = 620, 720
d.rectangle([CX0 - 12, CH_Y0, BX1 - 28, CH_Y1], fill=(214, 208, 198))
d.text(((CX0 + BX1) / 2, (CH_Y0 + CH_Y1) / 2), "centre channel   -   the two halves are NOT connected here",
       font=ft(21, False), fill=(120, 112, 100), anchor="mm")

# hole grid
def grid(y0, y1, rows):
    for c in range(NCOL):
        for r in range(rows):
            yy = y0 + (y1 - y0) * (r + 0.5) / rows
            xx = CX0 + c * COLW + COLW / 2
            d.ellipse([xx - 4, yy - 4, xx + 4, yy + 4], fill=HOLES)

grid(BY0 + 200, CH_Y0 - 10, 5)
grid(CH_Y1 + 10, BY1 - 200, 5)

# column numbers
for c in range(0, NCOL, 5):
    xx = CX0 + c * COLW + COLW / 2
    d.text((xx, BY0 + 190), str(c + 1), font=ft(15, False), fill=(150, 144, 134), anchor="mm")

# ------------------------------------------------------------- ESP32-S3 body
E0, E1 = CX0 + 0.2 * COLW, CX0 + 31.2 * COLW
d.rounded_rectangle([E0, 370, E1, 975], 10, fill=GREEN, outline=(16, 62, 36), width=4)
d.text(((E0 + E1) / 2, 432), "ESP32-S3  (S3-PRO)", font=ft(28), fill=(255, 255, 255), anchor="mm")
d.text(((E0 + E1) / 2, 466), "straddles the channel - one row of pins in each half", font=ft(18, False), fill=(198, 226, 210), anchor="mm")

d.rounded_rectangle([E0 + 200, 500, E1 - 200, 620], 8, fill=(52, 54, 58))
d.text(((E0 + E1) / 2, 560), "ESP32-S3-WROOM-1  N16R8", font=ft(19, False), fill=(220, 224, 228), anchor="mm")
d.text((E1 - 220, 540), "USB-C x2", font=ft(17, False), fill=(230, 234, 238), anchor="rm")
d.text((E1 - 220, 580), "on this side  ->", font=ft(17, False), fill=(230, 234, 238), anchor="rm")

# lower pin row with the user's confirmed sequence
ROW = ["3V3", "3V3", "RST", "4", "5", "6", "7", "15", "16", "17", "18",
       "8", "3", "46", "9", "10", "11", "12", "13", "14", "5V", "G"]
PY = 890
for i, name in enumerate(ROW):
    xx = E0 + 16 + i * ((E1 - E0 - 32) / (len(ROW) - 1))
    d.ellipse([xx - 7, PY - 7, xx + 7, PY + 7], fill=(14, 44, 26), outline=(206, 168, 66), width=2)
    hot = name in ("3V3", "RST", "15", "16", "11", "12", "G", "5V")
    col = (255, 236, 120) if name in ("15", "16", "11", "12") else ((255, 150, 150) if name == "5V" else ((200, 230, 210) if hot else (150, 190, 168)))
    dy = 34 if i % 2 == 0 else 62
    d.text((xx, PY + dy), name, font=ft(17), fill=col, anchor="mm")
    d.text((xx, PY + 96 if i % 2 == 0 else 124), str(i + 1), font=ft(13, False), fill=(150, 190, 168), anchor="mm")



# ---------------------------------------------------------- TFT on the desk
TX = 1700
d.rounded_rectangle([TX, 300, TX + 700, 1000], 14, fill=(176, 44, 44), outline=(126, 24, 24), width=4)
d.text((TX + 350, 350), "2.8\" TFT V1.2", font=ft(28), fill=(255, 255, 255), anchor="mm")
d.text((TX + 350, 386), "off the breadboard, on the desk", font=ft(18, False), fill=(246, 214, 214), anchor="mm")
d.rounded_rectangle([TX + 60, 420, TX + 640, 900], 6, fill=(58, 78, 66), outline=(30, 40, 34), width=3)
d.text((TX + 350, 660), "screen faces you", font=ft(20, False), fill=(150, 170, 158), anchor="mm")

tftlist = ["VCC", "GND", "CS", "RESET", "DC", "SDI", "SCK", "LED"]
for i, n in enumerate(tftlist):
    yy = 300 + i * 84
    d.rectangle([TX - 20, yy - 14, TX + 4, yy + 14], fill=(206, 168, 66))
    d.text((TX + 24, yy), n, font=ft(18), fill=(255, 255, 255), anchor="lm")

d.text((TX, 1030), "Eight jumpers come off this edge.", font=ft(21), fill=INK)
d.text((TX, 1062), "Its header is on one side only, so it cannot sit on the", font=ft(19, False), fill=MUTED)
d.text((TX, 1090), "breadboard without covering the sockets.", font=ft(19, False), fill=MUTED)

# --------------------------------------------------------------- notes box
NY = 1220
d.rounded_rectangle([70, NY, 1230, NY + 330], 14, fill=(255, 255, 255), outline=(208, 210, 214), width=2)
d.text((98, NY + 14), "Why straddle the channel", font=ft(25), fill=INK)
d.text((98, NY + 54), "An MB102 has 5 linked holes on each side of the centre gap, and nothing", font=ft(20, False), fill=INK)
d.text((98, NY + 84), "linking the two sides. Put a 22-pin board across the gap and every pin", font=ft(20, False), fill=INK)
d.text((98, NY + 114), "gets its own column - no two pins are shorted together.", font=ft(20, False), fill=INK)
d.text((98, NY + 158), "Lay it along the gap, not across the short way.", font=ft(21), fill=GREEN)
d.text((98, NY + 196), "The two row-ends that hang off the board are the ones you cannot use -", font=ft(19, False), fill=MUTED)
d.text((98, NY + 222), "which is why the 22 pins you read start at 3V3 and end at G.", font=ft(19, False), fill=MUTED)
d.text((98, NY + 262), "Wire from the top of the board down, so the jumper never has to cross", font=ft(19, False), fill=MUTED)
d.text((98, NY + 288), "the module itself.", font=ft(19, False), fill=MUTED)

d.rounded_rectangle([1260, NY, W - 70, NY + 330], 14, fill=(255, 240, 232), outline=(216, 96, 84), width=2)
d.text((1288, NY + 14), "The two pins to be careful with", font=ft(25), fill=RED)
d.text((1288, NY + 58), "Pin 21 = 5V      Pin 22 = G", font=ft(29), fill=INK)
d.text((1288, NY + 104), "They are side by side at the far right end of the row.", font=ft(21, False), fill=INK)
d.text((1288, NY + 134), "GND is the very last hole. Its neighbour to the left is 5 V.", font=ft(21, False), fill=INK)
d.text((1288, NY + 178), "Say the number out loud before pushing the GND jumper in.", font=ft(21), fill=RED)
d.text((1288, NY + 216), "5 V into the panel's VCC destroys the controller. There is no", font=ft(20, False), fill=INK)
d.text((1288, NY + 242), "other pin on this build that can hurt anything.", font=ft(20, False), fill=INK)
d.text((1288, NY + 286), "Pin 1 and pin 2 are both 3V3, so either one feeds the red rail.", font=ft(20, False), fill=GREEN)

img.save("/home/user/docs/VAJRA_BREADBOARD_LAYOUT.png")
img.save("/home/user/bb.png")
print("saved", img.size)
