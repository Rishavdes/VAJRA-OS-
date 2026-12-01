#!/usr/bin/env python3
"""
Vajra network, second revision.

The user's model, correctly understood this time:  ONE vajra of his own, on his own
dish, at the centre.  Everyone else's dishes stay untouched, still feeding their
TVs.  The question is whether his dish can talk to those working dishes, hop by hop,
and cover every frequency.

  1  the correction: his CC1101 purchase already includes an antenna (₹577 SKU 1993)
  2  what a working neighbour dish does when his signal arrives  (three answers)
  3  the two planes: a fixed 11 GHz up-link exists, a 433 return link does not
  4  where high frequency stops on the ESP32
  5  the relay chain that does work, drawn
  6  the map of what is reachable and what is not
"""

from pathlib import Path
import base64
import io
import html

W = 1500
OUT_SVG = Path("docs/vajra-network.svg")
OUT_PNG = Path("docs/vajra-network.png")
IMG = Path("docs/img")

BG    = "#f7f5f0"
INK   = "#1a1a1a"
GREY  = "#6b6b6b"
LINE  = "#d8d4cc"
BLUE  = "#1f6feb"
RED   = "#d13438"
GREEN = "#117a3d"
AMBER = "#e08a00"
CARD  = "#fbfbf9"
SKY   = "#cfe3fb"
SKYD  = "#8ab8ee"
ROOF  = "#c9b9a4"

FONT = "-apple-system, 'Segoe UI', 'DejaVu Sans', sans-serif"


def esc(t):
    return html.escape(str(t))


def data_uri(path, maxw=760):
    from PIL import Image
    im = Image.open(path).convert("RGB")
    if im.width > maxw:
        im = im.resize((maxw, round(im.height * maxw / im.width)), Image.LANCZOS)
    buf = io.BytesIO()
    im.save(buf, "JPEG", quality=88)
    return "data:image/jpeg;base64," + base64.b64encode(buf.getvalue()).decode()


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

    def line(self, x1, y1, x2, y2, stroke=INK, sw=3, dash=None, cap="round", op=1):
        d = f' stroke-dasharray="{dash}"' if dash else ""
        self.add(f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{stroke}" '
                 f'stroke-width="{sw}" stroke-linecap="{cap}" opacity="{op}"{d}/>')

    def path(self, d, stroke=INK, sw=3, fill="none", dash=None, op=1):
        ds = f' stroke-dasharray="{dash}"' if dash else ""
        self.add(f'<path d="{d}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}" '
                 f'stroke-linecap="round" stroke-linejoin="round" opacity="{op}"{ds}/>')

    def text(self, x, y, t, size=26, fill=INK, weight="400", anchor="start"):
        self.add(f'<text x="{x}" y="{y}" font-family="{FONT}" font-size="{size}" '
                 f'font-weight="{weight}" fill="{fill}" text-anchor="{anchor}">{esc(t)}</text>')

    def img(self, href, x, y, w, h):
        self.add(f'<image x="{x}" y="{y}" width="{w}" height="{h}" '
                 f'preserveAspectRatio="xMidYMid meet" href="{href}"/>')

    def out(self, h):
        return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{h}" '
                f'viewBox="0 0 {W} {h}">' + "".join(self.p) + "</svg>")


def panel(s, x, y, w, h, num, title, sub=None):
    s.rect(x, y, w, h, fill="#ffffff", stroke=LINE, rx=18, sw=2)
    s.text(x + 40, y + 62, str(num), 46, AMBER, "800")
    s.text(x + 96, y + 60, title, 34, INK, "700")
    if sub:
        s.text(x + 96, y + 100, sub, 23, GREY)


def house(s, x, y, w=132, h=96, roofh=40, kind="tv", label=None):
    """kind: 'tv' working dish, 'yours' the user's own, 'quiet' no dish"""
    s.rect(x, y, w, h, fill="#ffffff", stroke=INK, rx=4, sw=3)
    s.path(f"M {x-8} {y} L {x + w/2} {y - roofh} L {x + w + 8} {y} Z",
           stroke=INK, sw=3, fill=ROOF)
    dx = x + w * 0.60
    dy = y - roofh * 0.55
    if kind in ("tv", "yours"):
        s.line(dx, y - 4, dx, dy - 12, GREY, 4)
        s.path(f"M {dx-30} {dy+8} Q {dx-2} {dy-22} {dx+22} {dy+2}",
               stroke=SKYD, sw=8, fill=SKY)
        # the LNB, a small dot in front of the dish
        s.circle(dx - 12, dy - 5, 5,
                 fill=GREEN if kind == "yours" else AMBER)
    if label:
        s.text(x + w / 2, y + h + 32, label, 19, GREY, "600", "middle")


def build():
    s = S()
    px, pw = 80, W - 160
    y = 180

    # ---------------- header ----------------
    s.text(80, 96, "Vajra  network", 58, INK, "800")
    s.text(80, 138, "Aapka model — ek VAJRA aapki dish par, baaki sab ki dish chalti rahe. Kya mumkin hai?",
           25, GREY)

    # ================= 1  CORRECTION =================
    h1 = 470
    panel(s, px, y, pw, h1, 1, "Pehle: aap sahi ho, main galat tha",
          "Jo CC1101 aapne chuna hai, uske saath antenna pehle se aata hai.")

    im = data_uri(IMG / "flyrobo-cc1101-combo.jpg", 660)
    s.rect(px + 40, y + 130, 620, 262, fill="#ffffff", stroke=LINE, rx=10, sw=2)
    s.img(im, px + 40, y + 130, 620, 262)

    ex = 720
    s.text(ex, y + 176, "FlyRobo  ·  SKU 1993  ·  ₹577", 24, INK, "800")
    s.text(ex, y + 212, "CC1101 SMA Antenna Wireless Transceiver Module", 22, GREY)
    s.line(ex, y + 236, ex + 640, y + 236, LINE, 2)
    s.text(ex, y + 276, "Board + SMA antenna dono saath.", 24, GREEN, "700")
    s.text(ex, y + 310, "To 17 cm wire ki zaroorat sirf tab hai jab aap behtar range chahte ho.",
           22, INK)
    s.text(ex, y + 342, "Yaani: kuch khareedna nahi. Antenna already aapke paas aa rahi hai.", 22, GREY)

    s.rect(ex, y + 404, 640, 44, fill="#fff7e6", stroke=AMBER, rx=10, sw=2)
    s.text(ex + 18, y + 433, "Main ise pehle miss kar gaya tha. Aapka screenshot sahi hai.", 21, INK, "700")

    y += h1 + 40

    # ================= 2  WHAT A TV DISH DOES =================
    h2 = 720
    panel(s, px, y, pw, h2, 2, "Padosi ki dish aapke signal ka kya karegi",
          "Teen jawab hain. Sirf ek aapke kaam ka hai.")

    ans = [
        ("A", "Kuch nahi\nkaregi", "Uska LNB 950–2150 MHz\nka receiver hai.\nAapka 433 uske liye\nshor hai. Filter ho jaata\nhai.",
         "Dish ko pata bhi nahi\nchalega. 99 % cases.", GREY),
        ("B", "Signal LNB\nke andar", "950–2150 MHz par bhejo\nto LNB use pakad legi —\npar set-top box ko\nbhej degi, aapko nahi.",
         "Uske TV par noise,\naapko wapas kuch nahi.", RED),
        ("C", "Woh dish aapko\nbhej de", "Uska LNB hatana padega,\nya coax kaatna padega.\nDono se uska TV band.",
         "Woh apni dish aapse\nnahi todega. Yahi rukawat.", AMBER),
    ]
    cw = (pw - 80) / 3 - 28
    for i, (letter, title, body, verdict, col) in enumerate(ans):
        bx = px + 40 + i * ((pw - 80) / 3)
        s.rect(bx, y + 120, cw, 466, fill=CARD, stroke=col, rx=14, sw=3)
        s.circle(bx + 46, y + 178, 26, fill=col)
        s.text(bx + 46, y + 188, letter, 26, "#ffffff", "800", "middle")
        for j, ln in enumerate(title.split("\n")):
            s.text(bx + 88, y + 176 + j * 26, ln, 22, INK, "800")
        s.line(bx + 24, y + 230, bx + cw - 24, y + 230, LINE, 2)
        for j, ln in enumerate(body.split("\n")):
            s.text(bx + 24, y + 268 + j * 27, ln, 19, GREY)
        s.rect(bx + 24, y + 402, cw - 48, 152, fill="#ffffff", stroke=col, rx=10, sw=1)
        for j, ln in enumerate(verdict.split("\n")):
            s.text(bx + 40, y + 440 + j * 28, ln, 19, col, "700")

    s.rect(px + 40, y + 620, pw - 80, 62, fill="#fde0e0", stroke=RED, rx=12, sw=2)
    s.text(px + 64, y + 660, "Ek dish doosri dish se tabhi baat karti hai jab dono ek hi kaam ke liye bani hon.",
           24, RED, "800")

    y += h2 + 40

    # ================= 3  TWO PLANES =================
    h3 = 660
    panel(s, px, y, pw, h3, 3, "Do alag raaste hain — ek upar, ek neeche",
          "11 GHz ka raasta pehle se bana hua hai. Wapas aane ka raasta banane padega.")

    # upper plane
    s.text(px + 40, y + 170, "UP  ·  dish se aasman tak  ·  11 GHz Ku band  ·  already works", 23, GREEN, "800")
    s.line(px + 60, y + 230, px + 1400, y + 230, "#9a9a9a", 5)
    s.text(px + 60, y + 214, "satellite", 19, GREY)
    # dishes pointing up
    for i, hx in enumerate((240, 520, 800, 1080)):
        s.line(hx, y + 230, hx, y + 268, GREY, 4)
        s.path(f"M {hx} {y + 268} L {hx+30} {y+300}", SKYD, 3, dash="8 8")
    s.text(px + 40, y + 336, "Har dish yahan se signal leti hai. LNB 11 GHz ko 950–2150 MHz bana deta hai.",
           22, INK)
    s.text(px + 40, y + 366, "Yeh sab already chal raha hai — kuch banane ki zaroorat nahi.", 22, GREEN, "700")

    # lower plane
    s.text(px + 40, y + 430, "DOWN  ·  dish se dish tak  ·  433 MHz  ·  yeh missing hai", 23, RED, "800")

    # your dish with a node
    hx = 240
    house(s, hx, y + 500, 132, 96, 40, "yours", "aapki dish")
    s.rect(hx + 34, y + 468, 64, 26, fill=AMBER, rx=5)
    s.text(hx + 66, y + 486, "VAJRA", 15, "#ffffff", "800", "middle")

    # neighbour dish with LNB still on
    house(s, 760, y + 500, 132, 96, 40, "tv", "padosi ki dish")
    s.text(760 + 66, y + 468 + 0, "", 19, GREY)

    # the blocked path
    s.line(hx + 200, y + 560, 720, y + 560, RED, 4, dash="14 10")
    s.circle((hx + 200 + 720) / 2, y + 560, 26, fill="#ffffff", stroke=RED, sw=3)
    s.text((hx + 200 + 720) / 2, y + 570, "?", 28, RED, "800", "middle")
    s.text((hx + 200 + 720) / 2, y + 620, "yahan koi link nahi hai", 21, RED, "700", "middle")

    s.text(940, y + 520, "Uski dish sirf 11 GHz sun rahi hai.", 22, INK, "600")
    s.text(940, y + 552, "433 MHz ke liye uska darwaza", 22, INK, "600")
    s.text(940, y + 584, "band hai — LNB usko block", 22, INK, "600")
    s.text(940, y + 616, "karti hai, kholti nahi.", 22, INK, "600")

    y += h3 + 40

    # ================= 4  HIGHER FREQUENCY =================
    h4 = 640
    panel(s, px, y, pw, h4, 4, "High frequency se zyada door — par kitni?",
          "Saaf line mein 2.4 GHz 433 se zyada jaata hai, kyunki antenna chhota aur gain zyada ho jaata hai.")

    rows = [
        ("433 MHz", "10 mW", "17 cm wire  ·  2 dBi", "150 – 250 m", 0.30, BLUE),
        ("2.4 GHz", "100 mW", "NRF24 PA+LNA  ·  20 dBi", "500 – 800 m", 0.85, GREEN),
        ("5.8 GHz", "10 mW", "37 cm dish  ·  26 dBi", "600 – 900 m", 0.95, AMBER),
    ]
    for i, (band, pwr, ant, rng, frac, col) in enumerate(rows):
        yy = y + 190 + i * 82
        s.text(px + 40, yy + 8, band, 23, INK, "800")
        s.text(px + 200, yy + 8, pwr, 21, GREY)
        s.text(px + 320, yy + 8, ant, 21, GREY)
        s.rect(px + 660, yy - 12, 540, 26, fill="#efece6", rx=13)
        s.rect(px + 660, yy - 12, max(540 * frac, 26), 26, fill=col, rx=13)
        s.text(px + 1400, yy + 8, rng, 22, col, "800", "end")

    s.rect(px + 40, y + 442, pw - 80, 150, fill="#f2f6ff", stroke=BLUE, rx=12, sw=2)
    s.text(px + 64, y + 480, "Yeh 800 m 20 m ke link ka jawab nahi hai — woh already 40× zyada hai.",
           24, BLUE, "800")
    s.text(px + 64, y + 516, "5.8 GHz ko 5.8 GHz par chalna padega. ESP32-S3 mein uski radio nahi hai.",
           22, INK)
    s.text(px + 64, y + 548, "10 GHz se upar: bilkul nahi. 2.4 GHz tak — aur wahan hi ruk jaate hain.", 22, INK)
    s.text(px + 64, y + 578, "Yaani chhat se chhat tak ke liye 433 hi sabse door jaata hai, kyunki woh sabse kam deewar sunta hai.",
           21, GREY)

    y += h4 + 40

    # ================= 5  THE CHAIN THAT WORKS =================
    h5 = 620
    panel(s, px, y, pw, h5, 5, "Woh chain jo sach mein kaam karti hai",
          "Har 2 gharon mein ek chhota node — lekin woh node aapse lena padega, padosi ki dish se nahi.")

    xs = [150, 420, 690, 960, 1230]
    pts = []
    for i, hx in enumerate(xs):
        yours = i == 0
        house(s, hx, y + 240, 120, 88, 38, "yours" if yours else "quiet",
              ["aapki dish", "node", "node", "node", "node"][i])
        if yours:
            s.rect(hx + 30, y + 210, 60, 24, fill=AMBER, rx=4)
            s.text(hx + 60, y + 227, "VAJRA", 14, "#ffffff", "800", "middle")
        else:
            s.rect(hx + 30, y + 210, 60, 24, fill=BLUE, rx=4)
            s.text(hx + 60, y + 227, "NODE", 14, "#ffffff", "800", "middle")

    for i in range(len(xs) - 1):
        x1, x2 = xs[i] + 126, xs[i + 1]
        s.line(x1, y + 224, x2, y + 224, GREEN, 4, dash="12 9")
        s.text((x1 + x2) / 2, y + 208, "433", 17, GREEN, "800", "middle")

    s.text(px + 40, y + 400, "Har node mein sirf:", 24, INK, "800")
    chips = [("ESP32-S3 board", 250), ("CC1101 with its antenna", 330), ("waterproof box", 250), ("₹1,250", 150)]
    cx = px + 40
    for label, cwid in chips:
        s.rect(cx, y + 424, cwid, 46, fill="#f2f6ff" if label != "₹1,250" else "#eaf5ee",
               stroke=BLUE if label != "₹1,250" else GREEN, rx=10, sw=2)
        s.text(cx + cwid / 2, y + 454, label, 21, INK if label != "₹1,250" else GREEN, "700", "middle")
        cx += cwid + 20

    s.text(px + 40, y + 520, "Aapki dish ki zaroorat sirf pehle node ke liye hai — wahan se network shuru hota hai.",
           23, INK, "600")
    s.text(px + 40, y + 552, "Baaki nodes ki apni chhoti antenna kaafi hai. Kisi ki TV nahi band hoti.", 23, INK, "600")
    s.text(px + 40, y + 590, "Yahi aapke idea ka sach: network banega, par padosi ki dish use nahi hogi — unki chhat par ek box lagega.",
           21, GREY)

    y += h5 + 40

    # ================= 6  REACH MAP =================
    h6 = 470
    panel(s, px, y, pw, h6, 6, "Kya reachable hai, kya nahi",
          "Ek nazar mein poora sach.")

    ok = ["433 / 315 MHz remotes — aapki dish se, 150–250 m",
          "2.4 GHz Wi-Fi aur BLE — NRF24 se, 500–800 m",
          "Apne nodes ki chain — 433 hops, koi limit nahi",
          "Node ka dish 11 GHz leta hai — sirf TV ke liye"]
    no = ["Padosi ki dish se guzarna — LNB ke bina nahi",
          "950–2150 MHz sunna — CC1101 se nahi",
          "Ku band 11 GHz — ESP32 mein radio nahi",
          "Dusri dish ka signal modna — nahi"]

    s.text(px + 40, y + 170, "haan", 22, GREEN, "800")
    for i, t in enumerate(ok):
        s.circle(px + 52, y + 206 + i * 40, 6, fill=GREEN)
        s.text(px + 74, y + 213 + i * 40, t, 21, INK)
    s.text(px + 900, y + 170, "nahi", 22, RED, "800")
    for i, t in enumerate(no):
        s.circle(px + 912, y + 206 + i * 40, 6, fill=RED)
        s.text(px + 934, y + 213 + i * 40, t, 21, INK)

    s.rect(px + 40, y + 390, pw - 80, 50, fill="#eaf5ee", stroke=GREEN, rx=10, sw=2)
    s.text(px + 62, y + 423, "Ek line: aapki dish pehla node hai. Baaki network nodes se banta hai, padosi ki dish se nahi.",
           21, GREEN, "800")

    total = y + h6 + 60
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
        pg.wait_for_timeout(1200)
        pg.locator("svg").first.screenshot(path=str(OUT_PNG), timeout=180000)
        b.close()
    print("wrote", OUT_PNG)


if __name__ == "__main__":
    main()
