#!/usr/bin/env python3
"""
Composite the real VAJRA screen onto a photograph of the breadboard build.

Why this exists: image generators cannot spell. Every attempt produced a plausible menu
that was not VAJRA's menu. So the photograph provides the hardware and the screen is drawn
from the same palette constants and row layout as src/modules/vajra/vajra_ui.cpp.

Two things that had to be right for this to look real:

  1  Icons. DejaVu has no matching glyph for most of the shapes a menu uses, so the first
     version drew tofu boxes and question marks. The icons here are drawn as vectors with
     ImageDraw primitives - a few lines each, which is exactly how the firmware does it.

  2  Antialiasing. A 240x320 canvas upscaled 2.7x onto a photograph shows every jagged
     edge. Everything is drawn at 4x and downsampled with LANCZOS, then warped.
"""

from PIL import Image, ImageDraw, ImageFont, ImageFilter
import numpy as np

SRC = "vajra_assembled_source.png"
OUT = "vajra_assembled.png"

SUP = 4          # supersampling factor
W, H = 240, 320  # the real screen, in device pixels


def rgb565(c):
    r = ((c >> 11) & 0x1F) * 255 // 31
    g = ((c >> 5) & 0x3F) * 255 // 63
    b = (c & 0x1F) * 255 // 31
    return (r, g, b)


# palette straight out of vajra_ui.h
FG = rgb565(0xFD20)        # #FFD200 molten amber
DIM_UI = rgb565(0x8410)    # #848284 steel grey, as the firmware draws it
BG = (0, 0, 0)
PANEL = rgb565(0x2124)     # #212421
LINE = rgb565(0x4208)

# A photographed LCD loses contrast, so the dim tone is lifted a little. This is what the
# panel looks like through a camera, not a change to the palette.
DIM = (150, 150, 148)

FONT_B = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf"
FONT_R = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf"


def f_bold(px):
    return ImageFont.truetype(FONT_B, px * SUP)


def f_reg(px):
    return ImageFont.truetype(FONT_R, px * SUP)


# ---------------------------------------------------------------------------------
#  Icons, drawn as vectors. 16x16 device-pixel box, scaled by SUP.
# ---------------------------------------------------------------------------------
def icon_subghz(d, x, y, col, s):
    # three bars, rising: the spectrum
    for i, h in enumerate((4, 9, 7)):
        d.rectangle([x + i * 5 * s, y + (12 - h) * s, x + i * 5 * s + 3 * s, y + 12 * s], fill=col)


def icon_wifi24(d, x, y, col, s):
    # a transmitter: mast with two arcs
    d.line([x + 7 * s, y + 6 * s, x + 7 * s, y + 13 * s], fill=col, width=max(1, s))
    for r in (4, 7):
        d.arc([x + (7 - r) * s, y + (6 - r) * s, x + (7 + r) * s, y + (6 + r) * s],
              start=210, end=330, fill=col, width=max(1, s))


def icon_card(d, x, y, col, s):
    # RFID: a card with a stripe
    d.rectangle([x + 1 * s, y + 3 * s, x + 14 * s, y + 12 * s], outline=col, width=max(1, s))
    d.line([x + 1 * s, y + 6 * s, x + 14 * s, y + 6 * s], fill=col, width=max(1, s))


def icon_nfc(d, x, y, col, s):
    # three concentric arcs
    for r in (3, 6, 9):
        d.arc([x + (3 - r) * s, y + (8 - r) * s, x + (3 + r) * s, y + (8 + r) * s],
              start=300, end=60, fill=col, width=max(1, s))


def icon_ir(d, x, y, col, s):
    # sun: disc plus rays
    d.ellipse([x + 4 * s, y + 4 * s, x + 10 * s, y + 10 * s], outline=col, width=max(1, s))
    for dx, dy in ((0, -1), (0, 1), (-1, 0), (1, 0)):
        d.line([x + (7 + dx * 5) * s, y + (7 + dy * 5) * s,
                x + (7 + dx * 7) * s, y + (7 + dy * 7) * s], fill=col, width=max(1, s))


def icon_sine(d, x, y, col, s):
    # signal generator: one period of a sine
    pts = []
    for i in range(15):
        t = i / 14.0
        pts.append((x + (1 + t * 14) * s, y + (7 - 4 * np.sin(t * 2 * np.pi)) * s))
    d.line(pts, fill=col, width=max(1, s))


def icon_usb(d, x, y, col, s):
    # BadUSB: a plug
    d.rectangle([x + 2 * s, y + 2 * s, x + 11 * s, y + 9 * s], outline=col, width=max(1, s))
    d.line([x + 11 * s, y + 5 * s, x + 14 * s, y + 5 * s], fill=col, width=max(1, s * 2))


def icon_wifi(d, x, y, col, s):
    # the usual three bars
    for i, w in enumerate((4, 8, 12)):
        yy = y + (4 + i * 3) * s
        d.line([x + (7 - w // 2) * s, yy, x + (7 + w // 2) * s, yy], fill=col, width=max(1, s))


def icon_bt(d, x, y, col, s):
    # the bluetooth rune
    d.line([x + 7 * s, y + 1 * s, x + 7 * s, y + 14 * s], fill=col, width=max(1, s))
    d.line([x + 7 * s, y + 1 * s, x + 11 * s, y + 5 * s, x + 4 * s, y + 11 * s], fill=col, width=max(1, s))
    d.line([x + 7 * s, y + 14 * s, x + 11 * s, y + 10 * s, x + 4 * s, y + 4 * s], fill=col, width=max(1, s))


def icon_button(d, x, y, col, s):
    # iButton: a fob with a dot
    d.ellipse([x + 2 * s, y + 2 * s, x + 13 * s, y + 13 * s], outline=col, width=max(1, s))
    d.ellipse([x + 6 * s, y + 6 * s, x + 9 * s, y + 9 * s], fill=col)


# the real main menu, in the order MainMenu.cpp builds it
ROWS = [
    (icon_subghz, "Sub-GHz",       "300-928"),
    (icon_wifi24, "2.4 GHz",       "NRF24"),
    (icon_card,   "RFID 125 kHz",  "RDM6300"),
    (icon_nfc,    "NFC 13.56 MHz", "PN532"),
    (icon_ir,     "Infrared",      "38 kHz"),
    (icon_sine,   "Signal Gen",    "Si5351"),
    (icon_usb,    "BadUSB",        "HID"),
    (icon_wifi,   "Wi-Fi",         "ESP32"),
    (icon_bt,     "Bluetooth",     "BLE"),
    (icon_button, "iButton",       "1-Wire"),
]


def render_screen():
    """Draw at 4x, then downsample. Returns exactly 240x320."""
    w, h = W * SUP, H * SUP
    img = Image.new("RGB", (w, h), BG)
    d = ImageDraw.Draw(img)
    s = SUP

    # ---- header, as uiHeader() draws it: 22 px panel, 1 px amber rule ----
    d.rectangle([0, 0, w, 22 * s], fill=PANEL)
    d.line([0, 22 * s, w, 22 * s], fill=FG, width=s)
    d.text((6 * s, 5 * s), "VAJRA", font=f_bold(11), fill=FG)
    right = "MAIN MENU"
    tw = d.textlength(right, font=f_reg(8))
    d.text((w - tw - 6 * s, 7 * s), right, font=f_reg(8), fill=DIM)

    # ---- rows: 20 px each, starting under the header ----
    y = 24
    f_lbl = f_bold(11)
    f_val = f_reg(7)
    for i, (ic, label, value) in enumerate(ROWS):
        sel = i == 0
        if sel:
            d.rectangle([0, y * s, w, (y + 19) * s], fill=FG)
        col_lbl = BG if sel else FG
        col_val = BG if sel else DIM
        col_ic = BG if sel else FG

        ic(d, 5 * s, (y + 2) * s, col_ic, s)
        d.text((24 * s, (y + 4) * s), label, font=f_lbl, fill=col_lbl)
        vw = d.textlength(value, font=f_val)
        d.text((w - vw - 6 * s, (y + 6) * s), value, font=f_val, fill=col_val)
        y += 20

    # ---- footer ----
    d.rectangle([0, (H - 16) * s, w, h], fill=PANEL)
    d.line([0, (H - 16) * s, w, (H - 16) * s], fill=LINE, width=s)
    d.text((7 * s, (H - 13) * s), "\u25B2\u25BC move", font=f_reg(8), fill=FG)
    hint = "\u25CF open"
    hw = d.textlength(hint, font=f_reg(8))
    d.text((w - hw - 7 * s, (H - 13) * s), hint, font=f_reg(8), fill=FG)

    return img.resize((W, H), Image.LANCZOS)


def perspective_coeffs(src_pts, dst_pts):
    """PIL PERSPECTIVE wants the inverse mapping: destination -> source."""
    A, B = [], []
    for (x, y), (u, v) in zip(dst_pts, src_pts):
        A.append([x, y, 1, 0, 0, 0, -u * x, -u * y]); B.append(u)
        A.append([0, 0, 0, x, y, 1, -v * x, -v * y]); B.append(v)
    res = np.linalg.solve(np.array(A, dtype=float), np.array(B, dtype=float))
    return res.tolist()


def main():
    photo = Image.open(SRC).convert("RGB")

    # The LCD's active area, measured off the photograph. The right edge is 9 px further
    # left at the bottom than at the top - the camera is not square to the panel, and
    # ignoring that tilt was visible as a skewed menu.
    corners = [(671, 201), (875, 200), (866, 497), (662, 498)]

    screen = render_screen()
    coeffs = perspective_coeffs([(0, 0), (W, 0), (W, H), (0, H)], corners)

    # No pre-scaling: the coefficients are in source pixels. BICUBIC does the upscale.
    warped = screen.transform(photo.size, Image.PERSPECTIVE, coeffs, Image.BICUBIC)

    # Mask 1 px inside the measured corners. Without this a sliver of the photo's glass
    # bezel shows through at the left edge, which is exactly what made it look pasted on.
    inner = [(x + (1 if x < 760 else -1), y + (1 if y < 350 else -1)) for x, y in corners]
    mask = Image.new("L", photo.size, 0)
    ImageDraw.Draw(mask).polygon(inner, fill=255)

    # A photographed LCD is never pure black and never sharp.
    arr = np.asarray(warped).astype(np.float32) * 0.90 + 5.0
    warped = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8))
    warped = warped.filter(ImageFilter.GaussianBlur(0.45))

    # ---- glass ----
    # A perfect black rectangle reads as a digital insert, not a panel. Real LCDs under a
    # window pick up a soft diagonal sheen, and their far corner is slightly out of focus.
    # Both are added here, scaled by depth so the near edge stays crisp.
    glare = Image.new("L", photo.size, 0)
    gd = ImageDraw.Draw(glare)
    for i in range(90):
        a = int(26 * (1 - i / 90.0))
        gd.polygon([(560 + i * 3, 150), (700 + i * 3, 150),
                    (760 + i * 3, 560), (620 + i * 3, 560)], fill=a)
    glare = glare.filter(ImageFilter.GaussianBlur(28))
    glare = Image.composite(glare, Image.new("L", photo.size, 0), mask)

    warped = Image.composite(
        Image.blend(warped, Image.new("RGB", warped.size, (255, 250, 235)), 0.0), warped, mask
    )
    base = photo.copy()
    base.paste(warped, (0, 0), mask)
    base = Image.composite(Image.blend(base, Image.new("RGB", base.size, (255, 252, 240)), 0.0),
                           base, Image.new("L", base.size, 255))
    base = Image.composite(
        Image.blend(base, Image.new("RGB", base.size, (255, 252, 240)), 0.10), base, glare
    )
    out = base

    # a light vignette so the panel cannot look brighter than the scene around it
    cx, cy = photo.size[0] / 2, photo.size[1] / 2
    yy, xx = np.mgrid[0:photo.size[1], 0:photo.size[0]]
    r = np.sqrt(((xx - cx) / cx) ** 2 + ((yy - cy) / cy) ** 2)
    vig = np.clip(1.0 - 0.16 * np.clip(r - 0.55, 0, 1.4), 0.8, 1.0)
    arr = np.asarray(out).astype(np.float32) * vig[:, :, None]
    out = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8))

    out.save(OUT, quality=96)
    print("wrote", OUT, out.size)


if __name__ == "__main__":
    main()
