#!/usr/bin/env python3
"""VAJRA -- pin finder chart.

The Edgehax board has no GPIO numbers printed on the silkscreen; the header is
bare holes. But the manufacturer's own pinout PDF lists every pin in order, so
counting from a known landmark works. This chart is that counting, made visible.

Order of the left header is taken from the PDF legend left of the board graphic,
top to bottom. Order of the right header likewise, from the legend on its right.
The UART trio on the right sits above GPIO 1 and is the landmark everything else
is counted from, because TX and RX are printed on the silkscreen.
"""
from PIL import Image, ImageDraw, ImageFont

W, H = 2200, 1500
BG = (247, 247, 245)
INK = (28, 30, 34)
MUTED = (110, 114, 122)
BOARD = (28, 92, 52)
BOARD_EDGE = (18, 64, 36)
PAD = (212, 168, 62)

# (label, kind) -- kind drives colour. 'none' for pins we never use.
LEFT = [
    ("5V", "power"), ("RST", "ctrl"), ("3V3", "power"),
    ("GPIO 4", "gpio"), ("GPIO 5", "gpio"), ("GPIO 6", "gpio"), ("GPIO 7", "gpio"),
    ("GPIO 15", "gpio"), ("GPIO 16", "gpio"), ("GPIO 17", "gpio"), ("GPIO 18", "gpio"),
    ("GPIO 8", "gpio"), ("GPIO 3", "gpio"), ("GPIO 46", "gpio"),
    ("GPIO 9", "gpio"), ("GPIO 10", "gpio"), ("GPIO 11", "gpio"), ("GPIO 12", "gpio"),
    ("GPIO 13", "gpio"), ("GPIO 14", "gpio"),
    ("5V", "power"), ("GND", "gnd"),
]

RIGHT = [
    ("GND", "gnd"), ("TX", "uart"), ("RX", "uart"),
    ("GPIO 1", "gpio"), ("GPIO 2", "gpio"),
    ("GPIO 42", "led"), ("GPIO 41", "led"), ("GPIO 40", "led"),
    ("GPIO 39", "gpio"), ("GPIO 38", "gpio"),
    ("GPIO 37", "danger"), ("GPIO 36", "danger"), ("GPIO 35", "danger"),
    ("GPIO 0", "ctrl"), ("GPIO 45", "gpio"),
    ("GPIO 48", "gpio"), ("GPIO 47", "gpio"), ("GPIO 21", "gpio"),
    ("GPIO 20", "danger"), ("GPIO 19", "danger"),
    ("GND", "gnd"), ("GND", "gnd"),
]

COLOURS = {
    "power":  ((210, 60, 50), (255, 255, 255)),
    "ctrl":   ((120, 70, 150), (255, 255, 255)),
    "gpio":   ((30, 120, 140), (255, 255, 255)),
    "led":    ((20, 130, 70), (255, 255, 255)),
    "uart":   ((235, 140, 30), (30, 30, 30)),
    "danger": ((90, 90, 96), (235, 235, 235)),
    "gnd":    ((50, 50, 54), (235, 235, 235)),
}

F = "/usr/share/fonts/truetype/dejavu/"
f_title = ImageFont.truetype(F + "DejaVuSans-Bold.ttf", 54)
f_sub = ImageFont.truetype(F + "DejaVuSans.ttf", 26)
f_pin = ImageFont.truetype(F + "DejaVuSans-Bold.ttf", 27)
f_idx = ImageFont.truetype(F + "DejaVuSans.ttf", 21)
f_note = ImageFont.truetype(F + "DejaVuSans-Bold.ttf", 23)
f_small = ImageFont.truetype(F + "DejaVuSans.ttf", 21)
f_legend = ImageFont.truetype(F + "DejaVuSans.ttf", 23)

img = Image.new("RGB", (W, H), BG)
d = ImageDraw.Draw(img)

d.text((60, 42), "VAJRA - which header pin is which GPIO", font=f_title, fill=INK)
d.text((60, 108),
       "The board prints no numbers on the header. Count from TX / RX - those two ARE printed.",
       font=f_sub, fill=MUTED)

# ---------------------------------------------------------------- board body
BX0, BX1 = 860, 1340
BY0, BY1 = 190, 1380
d.rounded_rectangle([BX0, BY0, BX1, BY1], 26, fill=BOARD, outline=BOARD_EDGE, width=5)
d.rounded_rectangle([940, 210, 1260, 430], 12, fill=(198, 202, 206), outline=(150, 154, 158), width=3)
d.text((1100, 300), "ESP32-S3", font=f_note, fill=(60, 64, 70), anchor="mm")
d.text((1100, 340), "WROOM-1 N16R8", font=f_small, fill=(80, 84, 90), anchor="mm")
d.text((1100, 560), "S3-PRO", font=ImageFont.truetype(F + "DejaVuSans-Bold.ttf", 34), fill=(255, 255, 255), anchor="mm")

for cx in (1000, 1200):
    d.rounded_rectangle([cx - 55, 1180, cx + 55, 1290], 10, fill=(200, 204, 208), outline=(150, 154, 158), width=3)
d.text((1100, 1160), "USB-C", font=f_small, fill=(230, 235, 230), anchor="mm")

# ------------------------------------------------------------------ headers
TOP = 232
PITCH = 48
PAD_R = 13

def draw_side(pins, x_pad, x_label, align):
    for i, (label, kind) in enumerate(pins):
        y = TOP + i * PITCH
        fg, bg = COLOURS[kind]
        d.ellipse([x_pad - PAD_R, y - PAD_R, x_pad + PAD_R, y + PAD_R], fill=PAD, outline=(150, 118, 40), width=2)
        # index number, small, outside the pad
        num = str(i + 1)
        ix = x_pad - 34 if align == "left" else x_pad + 34
        d.text((ix, y), num, font=f_idx, fill=MUTED, anchor="mm")
        # label pill
        tw = d.textlength(label, font=f_pin)
        pw = tw + 30
        x0 = x_label - pw if align == "left" else x_label
        d.rounded_rectangle([x0, y - 17, x0 + pw, y + 17], 17, fill=bg)
        d.text((x0 + pw / 2, y), label, font=f_pin, fill=fg, anchor="mm")

draw_side(LEFT, BX0 - 26, BX0 - 78, "left")
draw_side(RIGHT, BX1 + 26, BX1 + 78, "right")

d.text((BX0 - 400, 196), "LEFT HEADER", font=f_note, fill=MUTED, anchor="mm")
d.text((BX1 + 400, 196), "RIGHT HEADER", font=f_note, fill=MUTED, anchor="mm")

# ------------------------------------------------------- TFT callout arrows
def find(side, label, occurrence=0):
    pins = LEFT if side == "L" else RIGHT
    n = 0
    for i, (l, k) in enumerate(pins):
        if l == label:
            if n == occurrence:
                return i
            n += 1
    return None

# Red rings mark the five pins the panel takes. Drawn around the pads rather
# than as arrows, because arrows crossing the label pills make both unreadable.
tft = [("GPIO 11"), ("GPIO 12"), ("GPIO 13"), ("GPIO 15"), ("GPIO 16")]

def find_left(label):
    for i, (l, k) in enumerate(LEFT):
        if l == label:
            return i
    return None

for label in tft:
    i = find_left(label)
    if i is None:
        continue
    y = TOP + i * PITCH
    x = BX0 - 26
    d.ellipse([x - PAD_R - 8, y - PAD_R - 8, x + PAD_R + 8, y + PAD_R + 8],
              outline=(200, 40, 40), width=4)

# Landmark note sits in the footer instead of beside the pins, where it would
# collide with the label pills.

# --------------------------------------------------------------- TFT box
TY = 470
d.rounded_rectangle([40, TY, 520, TY + 330], 16, fill=(255, 255, 255), outline=(206, 208, 212), width=2)
d.text((64, TY + 22), "TFT - 5 signal wires", font=f_note, fill=INK)
d.text((64, TY + 46), "ringed in red on the left header", font=f_small, fill=(200, 40, 40))
rows = [("GPIO 11", "MOSI / SDA", "data to panel"),
        ("GPIO 12", "SCLK / SCL", "clock"),
        ("GPIO 13", "MISO / SDO", "data from panel"),
        ("GPIO 15", "CS", "chip select"),
        ("GPIO 16", "DC / RS", "data or command")]
for j, (g, p, w) in enumerate(rows):
    y = TY + 84 + j * 44
    d.text((64, y), g, font=f_pin, fill=(30, 120, 140))
    d.text((200, y), p, font=f_legend, fill=INK)
    d.text((200, y + 24), w, font=f_small, fill=MUTED)

d.rounded_rectangle([40, TY + 356, 520, TY + 500], 16, fill=(255, 244, 224), outline=(230, 190, 90), width=2)
d.text((64, TY + 376), "POWER - never 5 V on VCC", font=f_note, fill=(160, 100, 0))
d.text((64, TY + 412), "VCC, LED  ->  3.3 V rail", font=f_legend, fill=INK)
d.text((64, TY + 442), "GND       ->  GND rail", font=f_legend, fill=INK)
d.text((64, TY + 472), "RESET     ->  3.3 V or leave free", font=f_small, fill=MUTED)

# ------------------------------------------------------------ danger box
DY = 1000
d.rounded_rectangle([1560, DY, 2160, DY + 350], 16, fill=(255, 255, 255), outline=(206, 208, 212), width=2)
d.text((1584, DY + 20), "Never touch these", font=f_note, fill=(190, 40, 40))
bad = [("GPIO 35 / 36 / 37", "PSRAM - driving these crashes the board"),
       ("GPIO 19 / 20", "native USB - kills the port"),
       ("GPIO 43 / 44", "UART0 console - kills the serial log"),
       ("GPIO 0", "BOOT strap - hold at reset only"),
       ("GPIO 45 / 46", "strapping - leave alone at boot")]
for j, (a, b) in enumerate(bad):
    y = DY + 62 + j * 54
    d.ellipse([1586, y + 6, 1598, y + 18], fill=(190, 40, 40))
    d.text((1612, y), a, font=f_pin, fill=INK)
    d.text((1612, y + 26), b, font=f_small, fill=MUTED)

# ------------------------------------------------------------- legend
LY = 100
LX = 1560
d.rounded_rectangle([LX, LY, 2160, LY + 330], 16, fill=(255, 255, 255), outline=(206, 208, 212), width=2)
d.text((LX + 24, LY + 18), "Colour legend", font=f_note, fill=INK)
leg = [("power", "power rail"), ("ctrl", "control / strap"), ("gpio", "free GPIO"),
       ("led", "onboard LED"), ("uart", "UART0 console"), ("danger", "do not use"), ("gnd", "ground")]
for j, (k, txt) in enumerate(leg):
    y = LY + 62 + j * 38
    fg, bg = COLOURS[k]
    d.rounded_rectangle([LX + 24, y - 13, LX + 130, y + 13], 13, fill=bg)
    d.text((LX + 77, y), k, font=f_small, fill=fg, anchor="mm")
    d.text((LX + 148, y), txt, font=f_legend, fill=INK, anchor="lm")

# ------------------------------------------------------------- footer
d.text((60, H - 104),
       "ANCHOR: on the right header, the 2nd and 3rd pins from the top are printed TX and RX on the board itself.",
       font=f_note, fill=(190, 40, 40))
d.text((60, H - 74),
       "Left header: pin 1 = 5V at the top, and the BOTTOM two pins are 5V then GND. Count between them.",
       font=f_small, fill=MUTED)
d.text((60, H - 44),
       "GPIO 40 / 41 / 42 are the three user LEDs, confirmed by eye on 2026-12-12.",
       font=f_small, fill=MUTED)

img.save("/home/user/docs/VAJRA_PIN_FINDER.png")
img.save("/home/user/pin_finder_preview.png")
print("saved", img.size)
