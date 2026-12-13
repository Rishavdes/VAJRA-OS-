#!/usr/bin/env python3
"""VAJRA -- TFT wiring card, first-project friendly.

Eight wires, drawn as a straight list rather than a schematic, because a
schematic is the wrong picture for someone who has never wired a module.
Each row shows what is printed on the module, where it goes on the board, and
what that wire does -- in that order, left to right, top to bottom.

The panel's own silkscreen was read from the user's delivery photograph:
2.8" TFT SPI 240x320 V1.2, pins VCC GND CS RESET DC SDI(MOSI) SCK LED SDO(MISO)
plus a five-pin touch group T_CLK T_CS T_DIN T_DO T_IRQ and four separate SD pads.
"""
from PIL import Image, ImageDraw, ImageFont

W, H = 2340, 1600
BG = (250, 250, 248)
INK = (26, 28, 32)
MUTED = (110, 115, 123)
RED = (194, 40, 40)
GREEN = (20, 120, 66)
AMBER = (172, 106, 0)
BLUE = (28, 92, 140)

F = "/usr/share/fonts/truetype/dejavu/"
def ft(s, b=True):
    return ImageFont.truetype(F + ("DejaVuSans-Bold.ttf" if b else "DejaVuSans.ttf"), s)

img = Image.new("RGB", (W, H), BG)
d = ImageDraw.Draw(img)

d.text((58, 38), "VAJRA  -  TFT wiring: 8 wires, nothing else", font=ft(46), fill=INK)
d.text((58, 98), "Power off and unplug USB before you attach any wire.  Rule 8.", font=ft(26, False), fill=RED)

# ---------------------------------------------------------------- columns
CX = [70, 470, 900, 1240]
d.text((CX[0], 168), "TFT module says", font=ft(24), fill=MUTED)
d.text((CX[1], 168), "Board pin", font=ft(24), fill=MUTED)
d.text((CX[2], 168), "Voltage", font=ft(24), fill=MUTED)
d.text((CX[3], 168), "What it does", font=ft(24), fill=MUTED)

rows = [
    ("VCC",   "3V3",   "3.3 V",  "power for the whole panel",      RED),
    ("GND",   "G",     "0 V",    "common ground - connect first",  INK),
    ("CS",    "GPIO 15", "signal", "the panel's own gate",         INK),
    ("RESET", "3V3",   "3.3 V",  "tied high, so no GPIO needed",   AMBER),
    ("DC",    "GPIO 16", "signal", "data or command",              INK),
    ("SDI (MOSI)", "GPIO 11", "signal", "board sends pixels",      INK),
    ("SCK",   "GPIO 12", "signal", "the clock that paces the data", INK),
    ("LED",   "3V3",   "3.3 V",  "backlight - no LED, black screen", AMBER),
]

y = 214
for i, (a, b, v, use, col) in enumerate(rows):
    if i % 2 == 0:
        d.rectangle([50, y - 8, W - 50, y + 54], fill=(255, 255, 255))
    d.text((CX[0], y), a, font=ft(30), fill=INK)
    d.text((CX[1], y), b, font=ft(30), fill=(RED if b == "3V3" else BLUE))
    d.text((CX[2], y + 4), v, font=ft(23, False), fill=(RED if v == "3.3 V" else MUTED))
    d.text((CX[3], y + 4), use, font=ft(23, False), fill=MUTED)
    y += 62

# ------------------------------------------------------------------- 3V3 note
NY = y + 16
d.rounded_rectangle([50, NY, W - 50, NY + 132], 14, fill=(255, 238, 232),
                   outline=(214, 90, 80), width=3)
d.text((78, NY + 16), "Three wires go to 3V3, and never to 5V", font=ft(27), fill=RED)
d.text((78, NY + 52),
       "VCC, RESET and LED all take 3.3 V.  The board has a 3V3 pin - use that one.  "
       "5 V on VCC destroys the controller permanently.",
       font=ft(22, False), fill=INK)
d.text((78, NY + 86),
       "There is no 5 V wire in this entire build.  Nothing on this board wants 5 V.",
       font=ft(22, False), fill=GREEN)

# ------------------------------------------------------------ skip list boxes
SY = NY + 168
d.rounded_rectangle([50, SY, 1150, SY + 300], 14, fill=(255, 255, 255),
                   outline=(208, 210, 214), width=2)
d.text((78, SY + 16), "Leave these unconnected for now", font=ft(25), fill=INK)
skip = [
    ("SDO (MISO)", "panel can talk back - not needed to draw"),
    ("T_CLK", "touch clock"),
    ("T_CS", "touch chip select  -  goes to GPIO 2 in step 2b"),
    ("T_DIN", "touch data in"),
    ("T_DO", "touch data out"),
    ("T_IRQ", "touch interrupt"),
]
for j, (a, b) in enumerate(skip):
    yy = SY + 58 + j * 38
    d.text((80, yy), a, font=ft(21), fill=MUTED)
    d.text((300, yy), b, font=ft(20, False), fill=MUTED)

d.rounded_rectangle([1190, SY, W - 50, SY + 300], 14, fill=(255, 255, 255),
                   outline=(208, 210, 214), width=2)
d.text((1218, SY + 16), "Separate SD pads - also leave alone", font=ft(25), fill=INK)
sd = [("SD_CS", "SD_MOSI", "SD_MISO", "SD_SCK")]
d.text((1218, SY + 60),
       "The card slot has its own four pads on the back of the panel.",
       font=ft(21, False), fill=INK)
d.text((1218, SY + 94),
       "They are not shared with the display header, so wiring the screen",
       font=ft(21, False), fill=INK)
d.text((1218, SY + 126),
       "does not put the card on the SPI bus by accident.",
       font=ft(21, False), fill=INK)
d.text((1218, SY + 176),
       "SD card stays off in this build.  Six GPIOs are already spoken for",
       font=ft(21, False), fill=MUTED)
d.text((1218, SY + 208),
       "and every SDMMC mapping collides with a radio or a button.",
       font=ft(21, False), fill=MUTED)
d.text((1218, SY + 254), "Step 2b adds touch.  Not now.", font=ft(22), fill=AMBER)

# ----------------------------------------------------------------- checklist
CY = SY + 336
d.rounded_rectangle([50, CY, W - 50, CY + 300], 14, fill=(240, 248, 242),
                   outline=(70, 150, 100), width=2)
d.text((78, CY + 14), "Before you plug the USB back in", font=ft(27), fill=GREEN)

checks = [
    "1.  Count the wires.  There should be exactly eight, and no loose strand touching a neighbour.",
    "2.  Look for 3V3 on the board and confirm nothing is plugged into the 5V pin.",
    "3.  Touch nothing metal to anything metal while the board is off - a bent wire is easier to fix now.",
    "4.  Then plug USB in, and run the test:  cd test/tft_test  &&  pio run -e tft-ili9341 -t upload",
]
for j, c in enumerate(checks):
    d.text((80, CY + 60 + j * 40), c, font=ft(21, False), fill=INK)

d.text((80, CY + 228),
       "If the screen stays dark: it is the wiring, not the board.  Nothing here can be damaged by a wrong signal wire.",
       font=ft(20, False), fill=MUTED)
d.text((80, CY + 258),
       "Only a wrong power wire can damage anything - and this card has no 5 V wire at all.",
       font=ft(20, False), fill=MUTED)

img.save("/home/user/docs/VAJRA_TFT_WIRING_CARD.png")
img.save("/home/user/tftw.png")
print("saved", img.size)
