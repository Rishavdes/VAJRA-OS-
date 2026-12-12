#!/usr/bin/env python3
"""
Annotated chart for the user's own meter: UNITY MAS830L.

Coordinates were read off a 200 px grid overlay on the original 3120x4160
photograph, so the boxes sit on the real features rather than near them.

Output: docs/VAJRA_MAS830L.png
"""
from PIL import Image, ImageDraw, ImageFont
import os

SRC = "/home/user/uploads/IMG_20261212_195957.jpg"
OUT = "/home/user/vajra-os/docs/VAJRA_MAS830L.png"

F = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
FR = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"

photo = Image.open(SRC).convert("RGB")
PH = 2080
photo = photo.resize((int(photo.width * PH / photo.height), PH), Image.LANCZOS)
PW = photo.width

PANEL = 1040
canvas = Image.new("RGB", (PW + PANEL, PH), "#0f172a")
canvas.paste(photo, (0, 0))
d = ImageDraw.Draw(canvas)

SX, SY = PW / 3120.0, PH / 4160.0

# box in ORIGINAL px, title, subtitle, colour
REGIONS = {
    "1": ((770, 3160, 980, 3360), "10 A  socket",
          "KABHI MAT \u2014 never touch", "#ef4444"),
    "2": ((1300, 3330, 1530, 3560), "COM  socket",
          "KAALI probe yahan", "#facc15"),
    "3": ((1850, 3300, 2090, 3530), "V\u03a9mA  socket",
          "LAAL probe yahan", "#ef4444"),
    "4": ((1300, 1500, 1470, 1640), "OFF",
          "kaam khatam = yahan", "#94a3b8"),
    "5": ((1560, 1530, 2075, 2210), "V DC  block",
          "20 par ghumao = volt naapna", "#22c55e"),
    "6": ((780, 1540, 1250, 1720), "V~ (AC)",
          "kabhi nahi", "#64748b"),
    "7": ((480, 1680, 830, 2500), "A (current)",
          "kabhi nahi", "#64748b"),
    "8": ((1320, 2500, 1950, 3130), "ohm + beep block",
          "yahi block \u2014 beep dhoondho", "#38bdf8"),
}

for num, (box, title, sub, col) in REGIONS.items():
    x0, y0, x1, y1 = box
    bb = (x0 * SX, y0 * SY, x1 * SX, y1 * SY)
    d.rounded_rectangle(bb, radius=16, outline=col, width=8)
    bx, by, r = bb[0] + 10, bb[1] + 10, 32
    d.ellipse([bx, by, bx + 2 * r, by + 2 * r], fill=col)
    f = ImageFont.truetype(F, 36)
    tw = d.textlength(num, font=f)
    d.text((bx + r - tw / 2, by + r - 24), num, font=f, fill="#0f172a")

px = PW + 34
f_title = ImageFont.truetype(F, 46)
f_h = ImageFont.truetype(F, 33)
f_b = ImageFont.truetype(FR, 28)
f_num = ImageFont.truetype(F, 32)

d.text((px, 30), "UNITY  MAS830L", font=f_title, fill="#f8fafc")
d.text((px, 86), "aapka meter \u2014 kaunsi cheez kahan hai", font=f_b, fill="#94a3b8")
d.line([px, 132, px + PANEL - 64, 132], fill="#334155", width=3)

ORDER = ["1", "2", "3", "", "4", "5", "6", "7", "8"]
y = 156
for num in ORDER:
    if num == "":
        d.line([px, y + 8, px + PANEL - 64, y + 8], fill="#334155", width=2)
        y += 34
        continue
    box, title, sub, col = REGIONS[num]
    d.rounded_rectangle([px, y, px + 48, y + 48], radius=12, fill=col)
    tw = d.textlength(num, font=f_num)
    d.text((px + 24 - tw / 2, y + 8), num, font=f_num, fill="#0f172a")
    d.text((px + 66, y - 4), title, font=f_h, fill="#f8fafc")
    d.text((px + 66, y + 34), sub, font=f_b, fill=col)
    y += 96

y += 6
d.line([px, y, px + PANEL - 64, y], fill="#334155", width=2)
y += 20
d.text((px, y), "PROBE \u2192  KAALI = 2   LAAL = 3", font=f_h, fill="#f8fafc")
y += 52
d.text((px, y), "10 A socket ko chhoona hi nahi.", font=f_b, fill="#f87171")
y += 42
d.text((px, y), "AC aur current \u2014 VAJRA mein zarurat nahi.", font=f_b, fill="#94a3b8")

y += 62
d.rounded_rectangle([px, y, px + PANEL - 64, y + 190], radius=16,
                    fill="#14532d", outline="#22c55e", width=3)
d.text((px + 22, y + 18), "BEEP TEST  (sabse pehle)", font=f_h, fill="#bbf7d0")
d.text((px + 22, y + 62), "1. Dial ko 8 wale block par ghumao", font=f_b, fill="#dcfce7")
d.text((px + 22, y + 100), "2. Dono probe aapas mein touch karo", font=f_b, fill="#dcfce7")
d.text((px + 22, y + 138), "3. Beep aayi?  \u2192  meter theek hai", font=f_b, fill="#dcfce7")

os.makedirs(os.path.dirname(OUT), exist_ok=True)
canvas.save(OUT)
print("wrote", OUT, canvas.size)
