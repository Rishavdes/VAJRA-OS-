#!/usr/bin/env python3
"""
Composite the real VAJRA screen onto a photograph of the breadboard build.

Why this exists: image generators cannot spell. Every attempt produced a plausible-looking
menu that was not VAJRA's menu - "SYS MENU / RADIO CONFIG / ANTENNA TUNE / BATTERY / EXIT".
Publishing that would be a fake screenshot of software that does not exist.

So the photograph provides the hardware, and the screen is rendered from the same palette
constants and the same row layout as src/modules/vajra/vajra_ui.cpp, then warped onto the
panel with a perspective transform, blurred and tinted to match the camera.

The hardware is a photograph. The screen is not a photo of a screen - it is what the screen
would actually show. That distinction is stated in the README.
"""

from PIL import Image, ImageDraw, ImageFont, ImageFilter
import numpy as np
import math

SRC = "vajra_assembled_v3.png"
OUT = "vajra_assembled.png"

# ---- palette, copied from src/modules/vajra/vajra_ui.h ------------------------------
VJ_FG = (0xFD, 0x20)      # RGB565 -> expanded below
def rgb565(c):
    r = ((c >> 11) & 0x1F) * 255 // 31
    g = ((c >> 5) & 0x3F) * 255 // 63
    b = (c & 0x1F) * 255 // 31
    return (r, g, b)

FG = rgb565(0xFD20)       # molten amber  #FFD200
DIM = rgb565(0x8410)      # steel grey    #848284
BG = (0, 0, 0)
PANEL = rgb565(0x2124)    # #212421
LINE = rgb565(0x4208)     # #424142

FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf"
FONT_R = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf"


def font(size, bold=True):
    return ImageFont.truetype(FONT if bold else FONT_R, size)


# ---- the real main menu, exactly as the device shows it ----------------------------
ROWS = [
    ("\u2581", "Sub-GHz",        "300-928"),
    ("\u2302", "2.4 GHz",        "NRF24"),
    ("\u25ad", "RFID 125 kHz",   "RDM6300"),
    ("\u2767", "NFC 13.56 MHz",  "PN532"),
    ("\u2731", "Infrared",       "38 kHz"),
    ("\u223F", "Signal Gen",     "Si5351"),
    ("\u2691", "BadUSB",         "HID"),
    ("\u224B", "Wi-Fi",          "ESP32"),
    ("\u269C", "Bluetooth",      "BLE"),
    ("\u26B2", "iButton",        "1-Wire"),
]


def render_screen(w=240, h=320):
    img = Image.new("RGB", (w, h), BG)
    d = ImageDraw.Draw(img)

    # ---- header, exactly as uiHeader() draws it ----
    d.rectangle([0, 0, w, 22], fill=PANEL)
    d.line([0, 22, w, 22], fill=FG)
    d.text((6, 6), "VAJRA", font=font(11), fill=FG)
    right = "MAIN MENU"
    tw = d.textlength(right, font=font(9, False))
    d.text((w - tw - 6, 7), right, font=font(9, False), fill=DIM)

    # ---- menu rows, 20 px each, first one selected ----
    y = 24
    f_lbl = font(11)
    f_val = font(8, False)
    for i, (icon, label, value) in enumerate(ROWS):
        selected = i == 0
        if selected:
            d.rectangle([0, y, w, y + 19], fill=FG)
        col_lbl = BG if selected else FG
        col_val = BG if selected else DIM
        col_ic = BG if selected else FG
        d.text((7, y + 4), icon, font=font(10), fill=col_ic)
        d.text((24, y + 4), label, font=f_lbl, fill=col_lbl)
        vw = d.textlength(value, font=f_val)
        d.text((w - vw - 7, y + 6), value, font=f_val, fill=col_val)
        y += 20

    # ---- footer ----
    d.rectangle([0, h - 16, w, h], fill=PANEL)
    d.line([0, h - 16, w, h - 16], fill=LINE)
    d.text((8, h - 13), "\u25B2\u25BC move", font=font(8, False), fill=FG)
    hint = "\u25CF open"
    hw = d.textlength(hint, font=font(8, False))
    d.text((w - hw - 8, h - 13), hint, font=font(8, False), fill=FG)

    return img


def perspective_coeffs(src_pts, dst_pts):
    """PIL PERSPECTIVE needs the inverse mapping, dst -> src."""
    A = []
    B = []
    for (x, y), (u, v) in zip(dst_pts, src_pts):
        A.append([x, y, 1, 0, 0, 0, -u * x, -u * y])
        B.append(u)
        A.append([0, 0, 0, x, y, 1, -v * x, -v * y])
        B.append(v)
    res = np.linalg.solve(np.array(A, dtype=float), np.array(B, dtype=float))
    return res.tolist()


def main():
    photo = Image.open(SRC).convert("RGB")

    # the LCD panel, measured off the photograph
    corners_photo = [
        (667, 211),   # top-left
        (870, 210),   # top-right
        (869, 491),   # bottom-right
        (668, 492),   # bottom-left
    ]

    w, h = 240, 320
    screen = render_screen(w, h)

    # warp the flat screen onto the photographed parallelogram
    src = [(0, 0), (w, 0), (w, h), (0, h)]
    coeffs = perspective_coeffs(src, corners_photo)

    # Warp the 240x320 screen straight onto the photographed panel. Do NOT pre-scale the
    # source: the perspective coefficients are expressed in source pixels, so a 3x resize
    # silently shrinks the field of view to the top-left corner and shows four rows.
    # BICUBIC does the upscaling, and the slight softness it leaves is correct anyway -
    # a photographed LCD is never sharp.
    warped = screen.transform(photo.size, Image.PERSPECTIVE, coeffs, Image.BICUBIC)
    # valid region mask
    mask = Image.new("L", photo.size, 0)
    ImageDraw.Draw(mask).polygon(corners_photo, fill=255)

    # mask off everything the screen did not cover
    warped_np = np.asarray(warped).astype(np.float32)
    mask_np = np.asarray(mask).astype(np.float32) / 255.0

    # a photographed LCD is never pure black and never sharp: lift the blacks a touch
    # and soften, then add a faint sheen so it sits in the scene instead of on top of it.
    warped_np = warped_np * 0.88 + 6.0
    warped_img = Image.fromarray(np.clip(warped_np, 0, 255).astype(np.uint8))
    warped_img = warped_img.filter(ImageFilter.GaussianBlur(0.6))

    out = photo.copy()
    out.paste(warped_img, (0, 0), mask)

    # gentle vignette over the whole frame so the pasted panel cannot look brighter
    wgt = np.zeros((photo.size[1], photo.size[0]), dtype=np.float32)
    cx, cy = photo.size[0] / 2, photo.size[1] / 2
    yy, xx = np.mgrid[0:photo.size[1], 0:photo.size[0]]
    r = np.sqrt(((xx - cx) / cx) ** 2 + ((yy - cy) / cy) ** 2)
    vig = np.clip(1.0 - 0.16 * np.clip(r - 0.55, 0, 1.4), 0.8, 1.0)
    arr = np.asarray(out).astype(np.float32) * vig[:, :, None]
    out = Image.fromarray(np.clip(arr, 0, 255).astype(np.uint8))

    out.save(OUT, quality=95)
    print("wrote", OUT, out.size)


if __name__ == "__main__":
    main()
