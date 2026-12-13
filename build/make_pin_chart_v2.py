#!/usr/bin/env python3
"""VAJRA -- verified pin chart, read off the actual board.

Source: the native JPEG of the board in the Robu cart PDF (page 0, 3453x1671),
zoomed 4-5x. Every label on the header is printed, just very small and in white
on dark green -- which is why it reads as blank at arm's length.

Two corrections against the manufacturer's PDF drawing and against my earlier
chart, both from the photograph:

  1. The RST row carries an extra G and 5V, and the order is
     G, 5V, 3V3, RST, 4, 5, 6, 7, 15, 16, 17, 18, 3, 46, 9, 10, 11, 12, 13, 14,
     G, 5V -- so pin one is NOT 5V, it is G. My earlier 5V-at-pin-one anchor was
     wrong.

  2. GPIO 35, 36 and 37 are marked NC on this board. They are not broken out to
     the header at all, which means the PSRAM pins that threaten a crash are not
     physically reachable. That removes one whole class of mistake.
"""
from PIL import Image, ImageDraw, ImageFont

W, H = 3120, 1660
BG = (247, 247, 245)
INK = (24, 26, 30)
MUTED = (105, 110, 118)
FOAM = (232, 233, 235)
BOARD = (26, 88, 50)
PAD = (206, 164, 60)

F = "/usr/share/fonts/truetype/dejavu/"
f_title = ImageFont.truetype(F + "DejaVuSans-Bold.ttf", 52)
f_sub = ImageFont.truetype(F + "DejaVuSans.ttf", 25)
f_pin = ImageFont.truetype(F + "DejaVuSans-Bold.ttf", 23)
f_tiny = ImageFont.truetype(F + "DejaVuSans-Bold.ttf", 17)
f_idx = ImageFont.truetype(F + "DejaVuSans.ttf", 19)
f_note = ImageFont.truetype(F + "DejaVuSans-Bold.ttf", 24)
f_small = ImageFont.truetype(F + "DejaVuSans.ttf", 21)
f_tft = ImageFont.truetype(F + "DejaVuSans-Bold.ttf", 20)

# Board order, read left to right in the photograph.
# The RST row is the one that carries the TFT pins.
RST_ROW = ["G", "5V", "3V3", "RST", "4", "5", "6", "7", "15", "16", "17", "18",
           "3", "46", "9", "10", "11", "12", "13", "14", "G", "5V"]
# The other row, same photo orientation, left to right.
UART_ROW = ["G", "TX", "RX", "1", "2", "42", "41", "40", "39", "38", "NC",
            "0", "45", "48", "47", "21", "20", "19"]

TFT = {"15": "CS", "16": "DC", "11": "MOSI", "12": "SCLK", "13": "MISO"}
LEDS = {"42": "GREEN", "41": "WHITE", "40": "RED"}

img = Image.new("RGB", (W, H), BG)
d = ImageDraw.Draw(img)

d.text((60, 40), "VAJRA - pin chart, read off the actual board",
       font=f_title, fill=INK)
d.text((60, 104),
       "The numbers ARE printed on the board - very small, white on dark green. "
       "4x zoom of your own photograph, transcribed.",
       font=f_sub, fill=MUTED)

# ------------------------------------------------------------------ foam/board
BX0, BX1 = 200, 2980
BY0, BY1 = 175, 895
d.rounded_rectangle([BX0 - 18, BY0 - 18, BX1 + 18, BY1 + 18], 14, fill=FOAM)
d.rounded_rectangle([BX0, BY0, BX1, BY1], 10, fill=BOARD)

d.rounded_rectangle([300, 330, 800, 800], 8, fill=(46, 48, 52), outline=(120, 122, 126), width=3)
d.text((550, 370), "ESP32-S3", font=f_note, fill=(225, 228, 232), anchor="mm")
d.text((550, 404), "WROOM-1 N16R8", font=f_small, fill=(190, 194, 200), anchor="mm")

ROW_Y_RST = 350
ROW_Y_UART = 745
PITCH = 92
X0 = 880

def draw_row(pins, y, label_above, highlight):
    total = len(pins) * PITCH
    x0 = X0
    for i, lab in enumerate(pins):
        x = x0 + i * PITCH
        # hole
        d.ellipse([x - 22, y - 22, x + 22, y + 22], fill=(14, 40, 24),
                  outline=(150, 118, 40), width=3)
        # label
        col = INK
        if lab in highlight:
            col = highlight[lab][0]
        d.text((x, y - 50), lab, font=f_pin, fill=col if col != INK else (240, 242, 244), anchor="mm")
        d.text((x, y + 44), str(i + 1), font=f_idx, fill=(150, 200, 165), anchor="mm")

# highlight maps: label -> (text colour,)  red for TFT, green for LEDs
tft_hl = {k: ((255, 214, 84),) for k in TFT}
led_hl = {k: ((110, 235, 150),) for k in LEDS}

draw_row(RST_ROW, ROW_Y_RST, "RST row", tft_hl)
draw_row(UART_ROW, ROW_Y_UART, "UART row", led_hl)

# TFT annotation under the RST row
for lab, role in TFT.items():
    i = RST_ROW.index(lab)
    x = X0 + i * PITCH
    # stagger so neighbouring names do not collide
    dy = 92 if i % 2 == 0 else 120
    d.text((x, ROW_Y_RST + dy), role, font=f_tft, fill=(255, 190, 40), anchor="mm")

for lab, colour in LEDS.items():
    i = UART_ROW.index(lab)
    x = X0 + i * PITCH
    dy = 92 if i % 2 == 0 else 120
    d.text((x, ROW_Y_UART + dy), colour, font=f_tiny, fill=(120, 240, 160), anchor="mm")

d.text((X0, ROW_Y_RST - 96), "RST ROW  -  the row with RST printed on it", font=f_note, fill=(200, 210, 205))
d.text((X0, ROW_Y_UART - 96), "UART ROW  -  the row with TX and RX printed on it", font=f_note, fill=(200, 210, 205))

# ------------------------------------------------------------- count-from-RST
CY = 950
d.rounded_rectangle([60, CY, 1300, CY + 300], 14, fill=(255, 236, 200), outline=(226, 178, 70), width=3)
d.text((88, CY + 22), "How to find the TFT pins", font=f_note, fill=(150, 92, 0))
lines = [
    "Find the row that has RST printed on it.",
    "Count from RST:  RST=1, 4=2, 5=3, 6=4, 7=5 ...",
    "CS   = 6th     (GPIO 15)",
    "DC   = 7th     (GPIO 16)",
    "MOSI = 14th    (GPIO 11)",
    "SCLK = 15th    (GPIO 12)",
    "MISO = 16th    (GPIO 13)",
]
for j, t in enumerate(lines):
    d.text((88, CY + 62 + j * 33), t, font=f_small if j else f_small, fill=INK)

# ------------------------------------------------------------------ danger box
DX = 1360
d.rounded_rectangle([DX, CY, 3060, CY + 300], 14, fill=(255, 255, 255), outline=(206, 208, 212), width=3)
d.text((DX + 24, CY + 22), "What the photograph changed", font=f_note, fill=(190, 40, 40))
items = [
    ("GPIO 35 / 36 / 37  =  NC", "not broken out to any header - the PSRAM pins are unreachable, so that risk is gone"),
    ("Pin 1 of the RST row = G, not 5V", "order is G, 5V, 3V3, RST - my earlier chart had 5V first and was wrong"),
    ("The other row has 18 pins", "G, TX, RX, 1, 2, 42, 41, 40, 39, 38, NC, 0, 45, 48, 47, 21, 20, 19"),
]
y = CY + 62
for a, b in items:
    d.ellipse([DX + 26, y + 7, DX + 38, y + 19], fill=(190, 40, 40))
    d.text((DX + 52, y), a, font=f_pin, fill=INK)
    d.text((DX + 52, y + 28), b, font=f_small, fill=MUTED)
    y += 78

# ---------------------------------------------------------------------- power
PY = 1300
d.rounded_rectangle([60, PY, 1300, PY + 210], 14, fill=(255, 255, 255), outline=(206, 208, 212), width=3)
d.text((88, PY + 20), "TFT power - never 5V on VCC", font=f_note, fill=(190, 40, 40))
d.text((88, PY + 62), "VCC and LED/BL  ->  3V3 rail", font=f_small, fill=INK)
d.text((88, PY + 94), "GND             ->  GND", font=f_small, fill=INK)
d.text((88, PY + 126), "RESET           ->  3V3, or leave free", font=f_small, fill=INK)
d.text((88, PY + 160), "The board has a 3V3 pin on the RST row, 3rd from the left.", font=f_small, fill=MUTED)

d.rounded_rectangle([DX, PY, 3060, PY + 210], 14, fill=(255, 255, 255), outline=(206, 208, 212), width=3)
d.text((DX + 24, PY + 20), "Also confirmed on the board", font=f_note, fill=INK)
d.text((DX + 24, PY + 62), "microSD slot is on the board itself.", font=f_small, fill=INK)
d.text((DX + 24, PY + 94), "Two USB-C ports labelled UART and PROG.", font=f_small, fill=INK)
d.text((DX + 24, PY + 126), "I2C header: SCL, SDA, VCC, GND.", font=f_small, fill=INK)
d.text((DX + 24, PY + 160), "Silkscreen: EDX-S3P-V3-0926  S3-PRO", font=f_small, fill=MUTED)

img.save("/home/user/docs/VAJRA_PIN_FINDER.png")
img.save("/home/user/pf2.png")
print("saved", img.size)
