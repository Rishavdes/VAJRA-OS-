#!/usr/bin/env python3
"""VAJRA -- visual wiring, one wire per row.

The first draft drew real wires between two board outlines and the lines crossed
each other, which is exactly the thing that makes a beginner mis-plug a jumper.
So each connection now gets its own horizontal row: board pin on the left, module
pin on the right, one straight coloured line between them, and nothing crosses
anything.

Row order is the order to wire them in: ground first, then the two power rails,
then the four signal wires.
"""
from PIL import Image, ImageDraw, ImageFont

W, H = 2400, 1810
BG = (250, 250, 248)
INK = (24, 26, 30)
MUTED = (110, 114, 122)
RED = (198, 42, 42)
GREEN = (28, 100, 56)

F = "/usr/share/fonts/truetype/dejavu/"
def ft(s, b=True):
    return ImageFont.truetype(F + ("DejaVuSans-Bold.ttf" if b else "DejaVuSans.ttf"), s)

img = Image.new("RGB", (W, H), BG)
d = ImageDraw.Draw(img)

d.text((56, 32), "ESP32-S3 (S3-PRO)  ->  2.8\" TFT V1.2", font=ft(46), fill=INK)
d.text((56, 92), "Eight wires.  Unplug USB first.  None of them goes to 5 V.", font=ft(25, False), fill=RED)

# column headers
LX, MX, RX = 120, 1060, 1760
HY = 168
d.text((LX - 40, HY), "ESP32-S3  (board)", font=ft(23), fill=MUTED)
d.text((MX, HY), "wire", font=ft(23), fill=MUTED)
d.text((RX - 20, HY), "2.8\" TFT V1.2  (module)", font=ft(23), fill=MUTED)

rows = [
    # (board pin text, board sublabel, tft pin, colour, what it does, note)
    ("G",      "ground",        "GND",        (52, 52, 58),    "common ground", "wire this first"),
    ("3V3",    "3.3 V out",     "VCC",        (200, 44, 44),   "panel power",   "NEVER 5 V"),
    ("3V3",    "same rail",     "LED",        (196, 60, 156),  "backlight",     "no backlight = black screen"),
    ("3V3",    "same rail",     "RESET",      (216, 128, 36),  "panel reset",   "tied high, saves a pin"),
    ("GPIO 15","free pin",      "CS",         (140, 80, 180),  "chip select",   "panel's own gate"),
    ("GPIO 16","free pin",      "DC",         (198, 134, 32),  "data/command",  "tells data from instruction"),
    ("GPIO 11","SPI MOSI",      "SDI (MOSI)", (30, 120, 190),  "pixels out",    "shared SPI bus"),
    ("GPIO 12","SPI SCK",       "SCK",        (20, 140, 130),  "clock",         "shared SPI bus"),
]

y = 214
ROWH = 138
for i, (bp, bsub, tp, col, what, note) in enumerate(rows):
    if i % 2 == 0:
        d.rectangle([48, y - 14, W - 48, y + ROWH - 26], fill=(255, 255, 255))

    # ---- board side pill
    d.rounded_rectangle([LX - 40, y + 6, LX + 300, y + 62], 12, fill=(28, 96, 56))
    d.text((LX, y + 34), bp, font=ft(29), fill=(255, 255, 255), anchor="lm")
    d.text((LX - 30, y + 78), bsub, font=ft(19, False), fill=MUTED)

    # ---- the wire
    wy = y + 34
    d.line([(LX + 312, wy), (RX - 30, wy)], fill=col, width=8)
    # number badge in the middle of the wire
    bx = (LX + 312 + RX - 30) // 2
    d.ellipse([bx - 26, wy - 26, bx + 26, wy + 26], fill=col, outline=(255, 255, 255), width=3)
    d.text((bx, wy), str(i + 1), font=ft(25), fill=(255, 255, 255), anchor="mm")

    # what it does, on its own two lines between the rows
    d.text((bx - 10, wy + 34), what, font=ft(21), fill=INK, anchor="lm")
    d.text((bx - 10, wy + 60), note, font=ft(19, False), fill=MUTED, anchor="lm")

    # ---- module side pill
    d.rounded_rectangle([RX - 20, y + 6, RX + 340, y + 62], 12, fill=(176, 44, 44))
    d.text((RX + 10, y + 34), tp, font=ft(27), fill=(255, 255, 255), anchor="lm")

    y += ROWH

# ---------------------------------------------------- leave alone panel
NY = y + 6
d.rounded_rectangle([48, NY, 1180, NY + 250], 14, fill=(255, 255, 255), outline=(208, 210, 214), width=2)
d.text((76, NY + 14), "Leave these 10 module pins empty", font=ft(26), fill=INK)
d.text((76, NY + 54), "SDO (MISO)", font=ft(21), fill=MUTED)
d.text((330, NY + 54), "display can talk back - not needed to draw", font=ft(20, False), fill=MUTED)
touch = ["T_CLK", "T_CS", "T_DIN", "T_DO", "T_IRQ"]
for j, t in enumerate(touch):
    d.text((76 + (j % 3) * 260, NY + 92 + (j // 3) * 34), t, font=ft(21), fill=MUTED)
d.text((76, NY + 168), "Those 5 are the touchscreen. Step 2b adds it with ONE wire (T_CS -> GPIO 2),", font=ft(20, False), fill=MUTED)
d.text((76, NY + 196), "because T_CLK, T_DIN and T_DO already sit on the SPI bus.", font=ft(20, False), fill=MUTED)
d.text((76, NY + 224), "SD_CS / SD_MOSI / SD_MISO / SD_SCK are separate pads on the back - also leave them.", font=ft(19, False), fill=MUTED)

d.rounded_rectangle([1210, NY, W - 48, NY + 250], 14, fill=(255, 240, 232), outline=(216, 96, 84), width=2)
d.text((1238, NY + 14), "The one rule that protects the hardware", font=ft(26), fill=RED)
d.text((1238, NY + 58), "Rows 2, 3 and 4 all go to 3V3.   Row 2 must never be 5 V.", font=ft(23), fill=INK)
d.text((1238, NY + 96), "The board's 5V pin is one hole away from 3V3 in the same row.", font=ft(21, False), fill=INK)
d.text((1238, NY + 126), "Count the holes before you push the wire in, and say the number out loud.", font=ft(21, False), fill=INK)
d.text((1238, NY + 172), "A wrong signal wire: dark screen, nothing damaged.", font=ft(21, False), fill=GREEN)
d.text((1238, NY + 202), "A 5 V wire on VCC: the panel controller is gone for good.", font=ft(21, False), fill=RED)

# ------------------------------------------------------------- order box
OY = NY + 276
d.rounded_rectangle([48, OY, W - 48, OY + 150], 14, fill=(240, 248, 242), outline=(72, 150, 100), width=2)
d.text((76, OY + 14), "Order of work", font=ft(25), fill=GREEN)
d.text((76, OY + 56), "1.  Unplug USB.   2.  Wire row 1 (ground).   3.  Wire rows 2-4 to 3V3.   "
                      "4.  Wire rows 5-8 signals.", font=ft(21, False), fill=INK)
d.text((76, OY + 92), "5.  Look at all eight, one at a time.   6.  Plug USB back in.   "
                      "7.  Run the test sketch and watch the screen.", font=ft(21, False), fill=INK)
d.text((76, OY + 124), "If it stays dark, unplug and check row order again - it is always a wire, not the board.",
       font=ft(20, False), fill=MUTED)

img.save("/home/user/docs/VAJRA_VISUAL_WIRING_TFT.png")
img.save("/home/user/vw.png")
print("saved", img.size)
