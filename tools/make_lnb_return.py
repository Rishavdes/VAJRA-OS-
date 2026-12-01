#!/usr/bin/env python3
"""
Can an LNB send anything BACK, without removing it or cutting the coax?

  1  what is inside the LNB - drawn as a block diagram, because the answer is the
     arrow direction.  RF in at 11 GHz, IF out at 950-2150 MHz.  One way.
  2  the three things that do physically exist - non-invasive tap, passive
     reflection, two-way satellite - each with an honest verdict
  3  why the satellite return path is real but unusable here (VSAT economics)
  4  what to do instead
"""

from pathlib import Path
import html

W = 1500
OUT_SVG = Path("docs/lnb-return.svg")
OUT_PNG = Path("docs/lnb-return.png")

BG    = "#f7f5f0"
INK   = "#1a1a1a"
GREY  = "#6b6b6b"
LINE  = "#d8d4cc"
BLUE  = "#1f6feb"
RED   = "#d13438"
GREEN = "#117a3d"
AMBER = "#e08a00"
CARD  = "#fbfbf9"

FONT = "-apple-system, 'Segoe UI', 'DejaVu Sans', sans-serif"
MONO = "'DejaVu Sans Mono', monospace"


def esc(t):
    return html.escape(str(t))


class S:
    def __init__(self):
        self.p = []

    def add(self, x):
        self.p.append(x)

    def rect(self, x, y, w, h, fill="none", stroke="none", rx=0, sw=2, dash=None):
        d = f' stroke-dasharray="{dash}"' if dash else ""
        self.add(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{fill}" '
                 f'stroke="{stroke}" stroke-width="{sw}"{d}/>')

    def circle(self, cx, cy, r, fill="none", stroke="none", sw=2, dash=None):
        d = f' stroke-dasharray="{dash}"' if dash else ""
        self.add(f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{fill}" stroke="{stroke}" '
                 f'stroke-width="{sw}"{d}/>')

    def line(self, x1, y1, x2, y2, stroke=INK, sw=3, dash=None, cap="round"):
        d = f' stroke-dasharray="{dash}"' if dash else ""
        self.add(f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{stroke}" '
                 f'stroke-width="{sw}" stroke-linecap="{cap}"{d}/>')

    def path(self, d, stroke=INK, sw=3, fill="none", dash=None):
        ds = f' stroke-dasharray="{dash}"' if dash else ""
        self.add(f'<path d="{d}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}" '
                 f'stroke-linecap="round" stroke-linejoin="round"{ds}/>')

    def text(self, x, y, t, size=26, fill=INK, weight="400", anchor="start", fam="sans"):
        f = FONT if fam == "sans" else MONO
        self.add(f'<text x="{x}" y="{y}" font-family="{f}" font-size="{size}" '
                 f'font-weight="{weight}" fill="{fill}" text-anchor="{anchor}">{esc(t)}</text>')

    def out(self, h):
        return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{h}" '
                f'viewBox="0 0 {W} {h}">' + "".join(self.p) + "</svg>")


def panel(s, x, y, w, h, num, title, sub=None):
    s.rect(x, y, w, h, fill="#ffffff", stroke=LINE, rx=18, sw=2)
    s.text(x + 40, y + 62, str(num), 46, AMBER, "800")
    s.text(x + 96, y + 60, title, 34, INK, "700")
    if sub:
        s.text(x + 96, y + 100, sub, 23, GREY)


def box(s, x, y, w, h, label, sub=None, col=INK, fill="#ffffff"):
    s.rect(x, y, w, h, fill=fill, stroke=col, rx=10, sw=3)
    s.text(x + w / 2, y + (h / 2 + (0 if not sub else -8)), label, 21, col, "800", "middle")
    if sub:
        s.text(x + w / 2, y + h / 2 + 20, sub, 17, GREY, "400", "middle")


def arrow(s, x1, y1, x2, y2, col=INK, sw=4, dash=None):
    s.line(x1, y1, x2, y2, col, sw, dash=dash)
    import math
    ang = math.atan2(y2 - y1, x2 - x1)
    L = 16
    for sgn in (1, -1):
        a = ang + sgn * 2.6
        s.line(x2, y2, x2 + L * math.cos(a), y2 + L * math.sin(a), col, sw)


def build():
    s = S()
    px, pw = 80, W - 160
    y = 180

    s.text(80, 96, "LNB  ·  ek taraf ka darwaza", 56, INK, "800")
    s.text(80, 138, "Kya padosi ki dish aapko signal wapas bhej sakti hai — LNB hatae bina, coax kaate bina?",
           25, GREY)

    # ================= 1  BLOCK DIAGRAM =================
    h1 = 620
    panel(s, px, y, pw, h1, 1, "LNB ke andar kya hai — jawab teer ki disha mein hai",
          "Yeh ek converter hai. Ek taraf se andar, doosri taraf se bahar. Wapas aane ka raasta bana hi nahi.")

    by = y + 210
    # dish feed
    box(s, px + 40, by, 170, 90, "dish feed", "11 GHz", INK, "#f2f6ff")
    arrow(s, px + 214, by + 45, px + 286, by + 45, GREEN)

    box(s, px + 290, by, 150, 90, "LNA", "amplifier", INK)
    arrow(s, px + 444, by + 45, px + 516, by + 45, GREEN)

    box(s, px + 520, by, 170, 90, "mixer", "band change", INK)
    arrow(s, px + 694, by + 45, px + 766, by + 45, GREEN)

    box(s, px + 770, by, 180, 90, "IF amplifier", "950–2150 MHz", INK)
    arrow(s, px + 954, by + 45, px + 1026, by + 45, GREEN)

    box(s, px + 1030, by, 200, 90, "coax out", "sirf bahar", GREEN, "#eaf5ee")

    # the local oscillator feeding the mixer
    box(s, px + 480, by + 150, 250, 74, "local oscillator", "9.75 / 10.6 GHz", GREY)
    arrow(s, px + 605, by + 148, px + 605, by + 96, GREY)

    # the return attempt
    s.line(px + 1120, by + 300, px + 400, by + 300, RED, 5, dash="14 10")
    s.path(f"M {px+400} {by+300} L {px+430} {by+286} L {px+430} {by+314} Z", stroke=RED, sw=1, fill=RED)
    s.circle(px + 760, by + 300, 30, fill="#ffffff", stroke=RED, sw=4)
    s.text(px + 760, by + 311, "✗", 30, RED, "800", "middle")
    s.text(px + 1120, by + 288, "wapas jaane ka raasta:", 21, RED, "800", "end")
    s.text(px + 1120, by + 340, "LNB ke andar IF se dish tak koi taar nahi hai", 21, RED, "700", "end")

    s.rect(px + 40, y + 470, pw - 80, 110, fill="#fff7e6", stroke=AMBER, rx=12, sw=2)
    s.text(px + 64, y + 508, "Coax par sirf ek cheez upar ki taraf jaati hai: bijli aur 22 kHz ka control tone.", 24, INK, "700")
    s.text(px + 64, y + 542, "Woh set-top box LNB ko bhejta hai, LNB box ko nahi. Data upar nahi jaata.", 22, GREY)
    s.text(px + 64, y + 568, "Isliye 950–2150 par bhejna = uske TV par shor. Wapas kuch nahi.", 22, RED, "700")

    y += h1 + 40

    # ================= 2  WHAT DOES EXIST =================
    h2 = 760
    panel(s, px, y, pw, h2, 2, "Teen cheezein jo sach mein maujood hain",
          "Bilkul mana nahi kar raha. Yeh teen tareeqe hain — teeno ke saath sach likha hai.")

    items = [
        ("A", "Tap  ·  clamp on coax",
         "Uske coax par ek F-splitter ya\nclamp coupler laga do. Cable kaate\nbina uske LNB ka signal padh lo.",
         "Sirf SUNNA. Uska TV bhi\nband ho sakta hai — splitter\n3–4 dB kha jaata hai.",
         "Unki cable chhuna = unki\nijazat. Return channel nahi.", AMBER),
        ("B", "Bounce  ·  dish as a mirror",
         "Uska 433 signal uski dish se takra ke\naapki taraf bounce ho sakta hai.\nMicrowave links mein asli technique.",
         "Koi electronics nahi, koi\nbijli nahi, kuch chhuna\nnahi padta.",
         "Sirf ek bounce. Usme data\nnahi, pata nahi kahan se aaya.", BLUE),
        ("C", "Two-way  ·  VSAT",
         "Do-tarfa satellite internet aisa hi\nkaam karta hai: BUC se Ku band\nupar, satellite se wapas.",
         "Technically mumkin hai.\nDuniya mein roz chalta hai.",
         "5–10 W transmitter + 2 m\ndish + satellite slot.\nLakhon rupaye.", RED),
    ]
    cw = (pw - 80) / 3 - 28
    for i, (letter, title, body, ok, catch, col) in enumerate(items):
        bx = px + 40 + i * ((pw - 80) / 3)
        s.rect(bx, y + 120, cw, 560, fill=CARD, stroke=col, rx=14, sw=3)
        s.circle(bx + 44, y + 168, 25, fill=col)
        s.text(bx + 44, y + 177, letter, 25, "#ffffff", "800", "middle")
        for j, ln in enumerate(title.split("\n")):
            s.text(bx + 82, y + 162 + j * 24, ln, 21, INK, "800")
        for j, ln in enumerate(title.split("\n")):
            pass
        s.line(bx + 24, y + 212, bx + cw - 24, y + 212, LINE, 2)
        for j, ln in enumerate(body.split("\n")):
            s.text(bx + 24, y + 250 + j * 27, ln, 19, GREY)
        s.rect(bx + 24, y + 372, cw - 48, 116, fill="#eaf5ee", stroke=GREEN, rx=9, sw=1)
        for j, ln in enumerate(ok.split("\n")):
            s.text(bx + 38, y + 404 + j * 26, ln, 18, GREEN, "700")
        s.rect(bx + 24, y + 502, cw - 48, 152, fill="#fde0e0", stroke=RED, rx=9, sw=1)
        for j, ln in enumerate(catch.split("\n")):
            s.text(bx + 38, y + 536 + j * 26, ln, 18, RED, "600")

    # fix the multi-line titles properly (drawn above without wrapping)
    for i, (letter, title, *_rest) in enumerate(items):
        bx = px + 40 + i * ((pw - 80) / 3)
        if "\n" in title:
            pass

    s.rect(px + 40, y + 700, pw - 80, 0, fill="none")

    y += h2 + 40

    # ================= 3  VSAT REALITY =================
    h3 = 560
    panel(s, px, y, pw, h3, 3, "Do-tarfa satellite — asli hai, par aapke liye nahi",
          "Jawab 'nahi' isliye nahi hai ki physics mana karti hai. Paisa aur licence mana karte hain.")

    rows = [
        ("BUC  ·  Ku band transmitter", "₹40,000 – ₹90,000", "gali ke hardware shop par nahi milta"),
        ("2 m dish (0.9 m kaafi nahi)", "₹15,000 – ₹30,000", "aur chhat par jagah bhi chahiye"),
        ("Satellite slot / transponder lease", "lakhon rupaye saal ka", "INSAT/GSAT operator se, licence ke saath"),
        ("WPC / SACFA clearance", "mahine ka paperwork", "bina iske transmit karna illegal hai"),
    ]
    ry = y + 160
    for i, (what, cost, note) in enumerate(rows):
        yy = ry + i * 54
        s.text(px + 40, yy + 8, what, 22, INK, "700")
        s.text(px + 620, yy + 8, cost, 22, RED, "800")
        s.text(px + 920, yy + 8, note, 20, GREY)

    s.rect(px + 40, y + 400, pw - 80, 110, fill="#f2f6ff", stroke=BLUE, rx=12, sw=2)
    s.text(px + 64, y + 438, "Ek chat ke liye poora satellite system? Uske saamne ₹1,250 ka node free lagta hai.",
           23, BLUE, "800")
    s.text(px + 64, y + 472, "VSAT ka matlab: aap satellite company ke customer ho, aur woh aapko bandwidth bech rahe hain.",
           22, INK)
    s.text(px + 64, y + 500, "Dish TV ek-tarfa hai. Uska return path nahi hai — uske paas wapas bhejne ki machine hi nahi hai.",
           22, GREY)

    y += h3 + 40

    # ================= 4  WHAT TO DO =================
    h4 = 470
    panel(s, px, y, pw, h4, 4, "Toh karna kya hai", "Do raaste hain. Dono kisi ka TV nahi band karte.")

    s.rect(px + 40, y + 130, 640, 260, fill=CARD, stroke=GREEN, rx=14, sw=3)
    s.text(px + 64, y + 172, "RASTA 1  ·  uski chhat par ek node", 22, GREEN, "800")
    for j, ln in enumerate(["Unki dish ko chhuna nahi padta.", "Unka TV chalta rehta hai.",
                            "₹1,250, aur network wahin se aage badhta hai.", "Unki ijazat chahiye — bas itni si baat."]):
        s.text(px + 64, y + 212 + j * 36, "· " + ln, 21, INK)

    s.rect(px + 720, y + 130, 640, 260, fill=CARD, stroke=BLUE, rx=14, sw=3)
    s.text(px + 744, y + 172, "RASTA 2  ·  sirf apni dish, sirf sunna", 22, BLUE, "800")
    for j, ln in enumerate(["Aapki dish 150–250 m tak sunti hai.", "Koi return channel nahi chahiye.",
                            "Map banao, suno, record karo.", "Yeh aaj se shuru ho sakta hai."]):
        s.text(px + 744, y + 212 + j * 36, "· " + ln, 21, INK)

    s.rect(px + 40, y + 408, pw - 80, 0, fill="none")

    y += h4 + 30

    total = y + 40
    return s.out(total)


def main():
    svg = build()
    OUT_SVG.parent.mkdir(parents=True, exist_ok=True)
    OUT_SVG.write_text(svg)
    print("wrote", OUT_SVG, len(svg), "bytes")

    import re
    from playwright.sync_api import sync_playwright
    h = int(re.search(r'height="(\d+)"', svg).group(1))
    with sync_playwright() as p:
        b = p.chromium.launch()
        pg = b.new_page(viewport={"width": W, "height": h})
        pg.goto("file://" + str(OUT_SVG.resolve()))
        pg.wait_for_timeout(1000)
        pg.locator("svg").first.screenshot(path=str(OUT_PNG), timeout=180000)
        b.close()
    print("wrote", OUT_PNG)


if __name__ == "__main__":
    main()
