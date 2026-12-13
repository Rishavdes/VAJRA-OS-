#!/usr/bin/env python3
"""VAJRA -- pin map, split by how confident we actually are.

Two different questions get two different answers, and they must not be mixed:

  A. WHICH GPIO DOES WHAT.  Answerable with certainty, from the repository's own
     boards/vajra-s3/interface.cpp, plus the three LEDs the user measured.

  B. WHICH PHYSICAL HOLE IS GPIO N.  This is the open one. The board does print
     labels, but at this photograph's resolution the two-digit GPIO numbers do
     not resolve -- only the longer text (RST, TX, RX, UART, PROG, BOOT, RESET,
     SCL SDA VCC GND, B+, B-) is legible. So this panel is a counted estimate
     anchored on the legible landmarks, and it is marked as such.

Pretending B is settled is how the last two charts went wrong.
"""
from PIL import Image, ImageDraw, ImageFont

W, H = 2600, 1900
BG = (248, 248, 246)
INK = (24, 26, 30)
MUTED = (108, 113, 121)
GREEN = (22, 122, 70)
AMBER = (176, 108, 0)
RED = (188, 38, 38)
BLUE = (26, 96, 140)

F = "/usr/share/fonts/truetype/dejavu/"
def ft(sz, bold=True):
    return ImageFont.truetype(F + ("DejaVuSans-Bold.ttf" if bold else "DejaVuSans.ttf"), sz)

f_h = ft(46)
f_sub = ft(24, False)
f_sec = ft(30)
f_col = ft(21)
f_cell = ft(21)
f_cellb = ft(21)
f_small = ft(19, False)
f_note = ft(21, False)
f_tag = ft(18)

img = Image.new("RGB", (W, H), BG)
d = ImageDraw.Draw(img)

d.text((60, 40), "VAJRA - pin map, separated from pin position", font=f_h, fill=INK)
d.text((60, 100),
       "Left panel: certain, from the code.  Right panel: counted from the readable labels, still to be confirmed by eye.",
       font=f_sub, fill=MUTED)

# =========================================================== PANEL A (left)
AX, AY, AW = 60, 165, 1180
d.rounded_rectangle([AX, AY, AX + AW, AY + 1200], 16, fill=(255, 255, 255),
                   outline=(206, 208, 212), width=2)
d.text((AX + 26, AY + 20), "A.  Which GPIO does what  -  CERTAIN", font=f_sec, fill=GREEN)
d.text((AX + 26, AY + 62),
       "Source: boards/vajra-s3/interface.cpp plus the three LEDs you measured.",
       font=f_small, fill=MUTED)

rows_a = [
    ("GPIO", "Use", "Where it comes from"),
    ("11", "TFT MOSI", "repo build flag"),
    ("12", "TFT SCLK", "repo build flag"),
    ("13", "TFT MISO", "repo build flag"),
    ("15", "TFT CS", "repo build flag"),
    ("16", "TFT DC", "repo build flag"),
    ("8",  "I2C SDA", "interface.cpp"),
    ("18", "I2C SCL", "interface.cpp"),
    ("10", "CC1101 CS", "interface.cpp"),
    ("21", "CC1101 GDO0", "interface.cpp"),
    ("47", "nRF24 CS", "interface.cpp"),
    ("48", "nRF24 CE", "interface.cpp"),
    ("3",  "LoRa CS", "interface.cpp"),
    ("6",  "LoRa DIO0", "interface.cpp"),
    ("44", "RDM6300 RX", "interface.cpp"),
    ("4",  "battery ADC", "ANALOG_BAT_PIN"),
    ("1",  "IR TX", "interface.cpp"),
    ("40", "IR RX  -- but also the RED LED", "CONFLICT"),
    ("43", "RF RX  -- but also UART0 TX", "CONFLICT"),
    ("38-42", "5 buttons -- overlaps 40 LED and 41/42", "CONFLICT"),
]
cy = AY + 110
colx = [AX + 30, AX + 150, AX + 620]
for j, (a, b, c) in enumerate(rows_a):
    is_head = j == 0
    conflict = c == "CONFLICT"
    fill = (240, 241, 243) if is_head else ((255, 244, 236) if conflict else None)
    if fill:
        d.rectangle([AX + 14, cy - 6, AX + AW - 14, cy + 36], fill=fill)
    d.text((colx[0], cy), a, font=(f_col if is_head else f_cellb),
           fill=(RED if conflict and not is_head else INK))
    d.text((colx[1], cy), b, font=(f_col if is_head else f_cell), fill=INK)
    d.text((colx[2], cy), c, font=f_small, fill=(RED if conflict and not is_head else MUTED))
    cy += 42

d.text((AX + 30, cy + 12),
       "The three bottom rows are real conflicts that must be settled before VAJRA OS is flashed.",
       font=f_note, fill=RED)

spare_y = cy + 62
d.text((AX + 30, spare_y), "Spare pins, free for the 5 buttons and the SD card", font=f_col, fill=GREEN)
d.text((AX + 30, spare_y + 34),
       "On the header, nothing assigned:  5, 6, 7, 9, 14, 17, 2, 33, 34, 45, 46, 21, 48",
       font=f_small, fill=INK)
d.text((AX + 30, spare_y + 66),
       "Row 1 carries 5, 6, 7, 17, 9, 14, 46.  Row 2 carries 2, 45, 48, 21.",
       font=f_small, fill=MUTED)
d.text((AX + 30, spare_y + 100),
       "GPIO 35, 36, 37 are marked NC on the board and cannot be used - they are the PSRAM pins.",
       font=f_small, fill=MUTED)

# ========================================================== PANEL B (right)
BX, BY, BW = 1300, 165, 1240
d.rounded_rectangle([BX, BY, BX + BW, BY + 1200], 16, fill=(255, 255, 255),
                   outline=(206, 208, 212), width=2)
d.text((BX + 26, BY + 20), "B.  Which hole is which GPIO  -  TO CONFIRM", font=f_sec, fill=AMBER)
d.text((BX + 26, BY + 62),
       "Counted from the RST and TX/RX labels. The photo is not sharp enough to read the two-digit digits.",
       font=f_small, fill=MUTED)

def row(x0, y, pins, title, hl):
    d.text((x0, y - 86), title, font=f_col, fill=MUTED)
    for i, p in enumerate(pins):
        cx = x0 + 26 + i * 52
        d.ellipse([cx - 15, y - 15, cx + 15, y + 15], fill=(30, 96, 58),
                  outline=(196, 156, 56), width=3)
        col = hl.get(p, (32, 36, 42))
        d.text((cx, y - 40), p, font=f_tag, fill=col, anchor="mm")
        d.text((cx, y + 36), str(i + 1), font=f_tag, fill=(120, 138, 128), anchor="mm")

HL1 = {"RST": (255, 214, 84), "15": (120, 220, 255), "16": (120, 220, 255),
       "11": (120, 220, 255), "12": (120, 220, 255), "13": (120, 220, 255)}
ROW1 = ["G", "5V", "3V3", "RST", "4", "5", "6", "7", "15", "16", "17", "18",
        "3", "46", "9", "10", "11", "12", "13", "14", "G", "5V"]
HL2 = {"TX": (255, 214, 84), "RX": (255, 214, 84),
       "42": (130, 240, 160), "41": (130, 240, 160), "40": (255, 130, 130)}
ROW2 = ["G", "TX", "RX", "1", "2", "42", "41", "40", "39", "38", "NC",
        "0", "45", "48", "47", "21", "20", "19"]

d.text((BX + 26, BY + 104), "RST ROW", font=f_col, fill=INK)
row(BX + 20, BY + 220, ROW1, "", HL1)
d.text((BX + 26, BY + 300),
       "RST is the anchor - it is printed large and you can read it.  Counting from it:",
       font=f_note, fill=INK)
d.text((BX + 26, BY + 334),
       "CS = 6th hole    DC = 7th    MOSI = 14th    SCLK = 15th    MISO = 16th",
       font=f_note, fill=BLUE)

d.text((BX + 26, BY + 420), "UART ROW", font=f_col, fill=INK)
row(BX + 20, BY + 536, ROW2, "", HL2)
d.text((BX + 26, BY + 616),
       "TX and RX are printed large. Counting past them: the three LEDs sit together.",
       font=f_note, fill=INK)
d.text((BX + 26, BY + 650),
       "42 = GREEN  41 = WHITE  40 = RED   (those three colours were measured, not guessed)",
       font=f_note, fill=GREEN)

# verification box
VY = BY + 720
d.rounded_rectangle([BX + 26, VY, BX + BW - 26, VY + 300], 14,
                   fill=(255, 246, 226), outline=(228, 186, 90), width=2)
d.text((BX + 48, VY + 18), "How to confirm panel B in two minutes, without reading tiny text", font=f_col, fill=AMBER)
steps = [
    "1.  Photograph the header straight on, in daylight, phone as close as it will focus.",
    "2.  Crop to one row and zoom. The numbers are white on dark green.",
    "3.  Check three landmarks: RST, TX, RX, and that the row ends with G, 5V.",
    "4.  If they line up, panel B is confirmed. If not, send the photo and I will redo it.",
]
for j, s in enumerate(steps):
    d.text((BX + 48, VY + 56 + j * 38), s, font=f_note, fill=INK)
d.text((BX + 48, VY + 216),
       "A wrong wiring here cannot damage anything - every pin involved is 3.3 V logic.",
       font=f_small, fill=MUTED)
d.text((BX + 48, VY + 250),
       "A wrong map shows up as a blank screen, not a dead board.",
       font=f_small, fill=MUTED)

# ============================================================== NEXT STEPS
NY = 1340
d.rounded_rectangle([60, NY, W - 60, NY + 480], 16, fill=(255, 255, 255),
                   outline=(206, 208, 212), width=2)
d.text((86, NY + 18), "What we do next, in order", font=f_sec, fill=INK)

steps = [
    ("1", "Confirm panel B", "One phone photo of the header, straight on. Then this page is final."),
    ("2", "Wire the TFT", "8 wires: VCC, LED, RST-to-3V3, GND, then CS, DC, MOSI, SCLK. Never 5 V."),
    ("3", "Flash test/tft_test", "pio run -e tft-ili9341 -t upload. Colour walk = wiring correct."),
    ("4", "Settle the 3 conflicts", "IR RX on 40 fights the red LED. RF RX on 43 and RDM6300 on 44 are the console."),
    ("5", "Flash VAJRA OS", "pio run -t upload from the repo root. Serial then moves to /dev/ttyACM0."),
]
y = NY + 70
for n, t, s in steps:
    d.ellipse([90, y + 2, 126, y + 38], fill=INK)
    d.text((108, y + 20), n, font=f_col, fill=(255, 255, 255), anchor="mm")
    d.text((146, y + 2), t, font=f_col, fill=INK)
    d.text((146, y + 30), s, font=f_small, fill=MUTED)
    y += 82

img.save("/home/user/docs/VAJRA_PIN_MAP_HONEST.png")
img.save("/home/user/pn.png")
print("saved", img.size)
