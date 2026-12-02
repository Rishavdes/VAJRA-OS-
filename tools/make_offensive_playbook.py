#!/usr/bin/env python3
"""
VAJRA — offensive playbook card.

  1  what "fully offensive" means on THIS hardware - five stages
  2  the attack matrix: what works, what it needs, what it is for
  3  Bluetooth: connect is not control - the three real paths
  4  dish + laptop + VAJRA, offensive, on your own gear
  5  what to add to make it stronger (prices, India)
  6  hard limits - the things no firmware will fix
"""

from pathlib import Path
import html
import math

W = 1500
SVG = Path("docs/offensive-playbook.svg")
PNG = Path("docs/offensive-playbook.png")

BG, INK, GREY = "#f7f5f0", "#1a1a1a", "#6b6b6b"
LINE, BLUE, RED, GREEN, AMBER, CARD = "#d8d4cc", "#1f6feb", "#d13438", "#117a3d", "#e08a00", "#fbfbf9"
FONT = "-apple-system, 'Segoe UI', 'DejaVu Sans', sans-serif"


def esc(t):
    return html.escape(str(t))


class S:
    def __init__(self):
        self.p = []

    def rect(self, x, y, w, h, fill="none", stroke="none", rx=0, sw=2, dash=None):
        d = f' stroke-dasharray="{dash}"' if dash else ""
        self.p.append(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{rx}" fill="{fill}" '
                      f'stroke="{stroke}" stroke-width="{sw}"{d}/>')

    def circle(self, cx, cy, r, fill="none", stroke="none", sw=2):
        self.p.append(f'<circle cx="{cx}" cy="{cy}" r="{r}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"/>')

    def line(self, x1, y1, x2, y2, stroke=INK, sw=3, dash=None):
        d = f' stroke-dasharray="{dash}"' if dash else ""
        self.p.append(f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{stroke}" '
                      f'stroke-width="{sw}" stroke-linecap="round"{d}/>')

    def path(self, d, stroke=INK, sw=3, fill="none"):
        self.p.append(f'<path d="{d}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}" '
                      f'stroke-linecap="round" stroke-linejoin="round"/>')

    def text(self, x, y, t, size=26, fill=INK, weight="400", anchor="start"):
        self.p.append(f'<text x="{x}" y="{y}" font-family="{FONT}" font-size="{size}" '
                      f'font-weight="{weight}" fill="{fill}" text-anchor="{anchor}">{esc(t)}</text>')

    def out(self, h):
        return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{h}" viewBox="0 0 {W} {h}">'
                f'<rect width="{W}" height="{h}" fill="{BG}"/>' + "".join(self.p) + "</svg>")


def panel(s, x, y, w, h, num, title, sub=None):
    s.rect(x, y, w, h, fill="#ffffff", stroke=LINE, rx=18)
    s.text(x + 40, y + 62, str(num), 46, AMBER, "800")
    s.text(x + 96, y + 60, title, 33, INK, "700")
    if sub:
        s.text(x + 96, y + 100, sub, 22, GREY)


def box(s, x, y, w, h, label, sub=None, col=INK, fill="#ffffff", ls=19):
    s.rect(x, y, w, h, fill=fill, stroke=col, rx=10, sw=3)
    if sub:
        s.text(x + w / 2, y + h / 2 - 5, label, ls, col, "800", "middle")
        s.text(x + w / 2, y + h / 2 + 20, sub, 15, GREY, "400", "middle")
    else:
        s.text(x + w / 2, y + h / 2 + 7, label, ls, col, "800", "middle")


def arrow(s, x1, y1, x2, y2, col=INK, sw=4):
    s.line(x1, y1, x2, y2, col, sw)
    a = math.atan2(y2 - y1, x2 - x1)
    for sgn in (1, -1):
        b = a + sgn * 2.6
        s.line(x2, y2, x2 + 14 * math.cos(b), y2 + 14 * math.sin(b), col, sw)


def wrap(t, n):
    out, cur = [], ""
    for w in t.split():
        if not cur:
            cur = w
        elif len(cur) + 1 + len(w) <= n:
            cur += " " + w
        else:
            out.append(cur)
            cur = w
    if cur:
        out.append(cur)
    return out


def build():
    s = S()
    px, pw = 80, W - 160
    y = 190

    s.text(80, 92, "VAJRA  ·  offensive playbook", 56, INK, "800")
    s.text(80, 136, "Fully offensive ka matlab — apne hardware par, ijaazat ke saath. Har panel mein sach aur limit dono likhe hain.",
           24, GREY)

    # ---------------- 1 five stages ----------------
    st_y = y
    panel(s, px, st_y, pw, 440, 1, "Poora offensive kaam 5 stage ka hota hai",
          "Har stage mein VAJRA ka apna role hai — jo karta hai, woh asli hota hai.")
    stages = [
        ("1", "Recon", "kya hai aas-paas", "Wi-Fi/BLE scan, 433 survey,\nLAN sweep, spectrum", BLUE),
        ("2", "Access", "andar kaise ghusna", "BadUSB HID, Evil Portal,\nhandshake/PMKID capture", BLUE),
        ("3", "Exploit", "ek control todna", "weak-auth BLE GATT, own\nSTB UART, own card PoC", AMBER),
        ("4", "Persist", "wapsi ka raasta", "script se scheduled\ntask (client ke PC par)", AMBER),
        ("5", "Exfil", "proof bahar laana", "CSV/SD dump, DNS beacon\n(own lab, fake string)", RED),
    ]
    cw = (pw - 80 - 4 * 18) / 5
    for i, (n, t, q, tools, col) in enumerate(stages):
        bx = px + 40 + i * (cw + 18)
        s.rect(bx, st_y + 140, cw, 250, fill=CARD, stroke=col, rx=12, sw=3)
        s.circle(bx + 30, st_y + 176, 19, fill=col)
        s.text(bx + 30, st_y + 183, n, 19, "#ffffff", "800", "middle")
        s.text(bx + 58, st_y + 183, t, 20, INK, "800")
        s.text(bx + 20, st_y + 214, q, 16, GREY)
        yy = st_y + 250
        for ln in wrap(tools.replace("\n", " "), 23):
            s.text(bx + 20, yy, ln, 15, INK)
            yy += 23

    s.rect(px + 40, st_y + 448 - 40, pw - 80, 0, fill="none")
    y = st_y + 440 + 40

    # ---------------- 2 attack matrix ----------------
    h2 = 142 + 62 + 12 * 50 + 30
    panel(s, px, y, pw, h2, 2, "Attack matrix — kya chalta hai, kis cheez se",
          "Har line aapke hardware par testable hai. 'Legal' column ka matlab: apna gear ya likhit permission.")

    hy = y + 142
    s.rect(px + 40, hy, pw - 80, 52, fill="#f0ede6", stroke=LINE, rx=8)
    for label, cx in (("CAPABILITY", 62), ("HARDWARE", 460), ("RANGE", 780), ("SHART", 900), ("NOTE", 1150)):
        s.text(px + cx, hy + 34, label, 18, INK, "800")

    rows = [
        ("BadUSB – HID keystroke", "USB-C + SD", "0 m (plug)", "locked PC tak pahunch", "best vector", GREEN),
        ("Evil Portal – creds capture", "Wi-Fi + SD", "30–50 m", "target apna AP chunte", "lab only", GREEN),
        ("WPA handshake + PMKID", "Wi-Fi + SD", "30–80 m", "client connect kare", "crack on laptop", GREEN),
        ("Deauth / beacon spam", "Wi-Fi", "30–80 m", "own network", "crime if not", AMBER),
        ("BLE spam (popups)", "BLE 5", "10–30 m", "koi nahi", "annoy only", AMBER),
        ("BLE HID keyboard", "BLE", "10 m", "phone/laptop pair accept kare", "needs pairing", AMBER),
        ("Weak-auth BLE GATT write", "BLE", "10–20 m", "device ka auth weak ho", "locks, bands", AMBER),
        ("Rolling-code capture", "CC1101", "20–100 m", "signal aapka ho", "verdict only", GREEN),
        ("433/315 replay", "CC1101 + SD", "20–150 m", "apna gate/remote", "fixed codes", GREEN),
        ("NRF24 – mouse/keyboard sniff", "NRF24 PA+LNA", "50–200 m", "unencrypted dongle", "MouseJack", RED),
        ("NFC read/clone (own card)", "PN532", "4 cm", "card aapka ho", "not ISO-DEP", GREEN),
        ("LAN recon + port sweep", "Wi-Fi + SD", "router tak", "network par ho", "5 ports", GREEN),
    ]
    ry = hy + 62
    for i, (cap, hw, rng, need, note, col) in enumerate(rows):
        s.rect(px + 40, ry, pw - 80, 46, fill=CARD if i % 2 == 0 else "#ffffff", stroke=LINE, rx=7, sw=1)
        s.rect(px + 40, ry, 6, 46, fill=col, rx=3, sw=1)
        s.text(px + 62, ry + 30, cap, 18, INK, "700")
        s.text(px + 460, ry + 30, hw, 16, GREY)
        s.text(px + 780, ry + 30, rng, 16, INK)
        s.text(px + 900, ry + 30, need, 16, GREY)
        s.text(px + 1150, ry + 30, note, 15, col, "600")
        ry += 50

    h2 = (ry - y) + 30
    s.rect(px, y, 0, 0)
    y += h2 + 40

    # ---------------- 3 bluetooth ----------------
    h3 = 760
    panel(s, px, y, pw, h3, 3, "Bluetooth — connect ≠ control",
          "Koi apna phone VAJRA se jod de, to phone control nahi ho jaata. Asli raaste neeche hain.")

    # flow
    fy = y + 150
    box(s, px + 40, fy, 200, 90, "Phone", "user ka", INK, "#f2f6ff")
    arrow(s, px + 246, fy + 45, px + 320, fy + 45, GREY)
    box(s, px + 326, fy, 210, 90, "pairing", "user Accept kare", AMBER, "#fff7e6")
    arrow(s, px + 542, fy + 45, px + 616, fy + 45, GREY)
    box(s, px + 622, fy, 230, 90, "BLE link", "GATT services", INK, "#f2f6ff")
    arrow(s, px + 858, fy + 45, px + 932, fy + 45, GREEN)
    box(s, px + 938, fy, 250, 90, "VAJRA", "sirf apne services", GREEN, "#eaf5ee")

    s.text(px + 40, fy + 136, "BLE mein phone hi 'central' hota hai — woh decide karta hai kis service se baat karni hai.", 19, INK, "600")
    s.text(px + 40, fy + 164, "VAJRA uski permission ke bina kuch nahi kar sakti.", 19, INK, "600")

    paths = [
        ("A", "BLE HID keyboard", "VAJRA khud ko keyboard banati hai.\nPair accept hone ke baad typing kar sakti hai.", "Phone/laptop par pair + Accept\nzaroori. iOS par keyboard ka\nnotification bhi aata hai.", AMBER),
        ("B", "Weak-auth GATT", "Smart lock, band, e-scooter — jinme\nGATT write bina auth ke manzoor hai.", "Device aisa hona chahiye.\nPhone par kaam nahi karta.", AMBER),
        ("C", "BLE spam", "Apple/Google fast-pair ads bhej ke\npopup dikhana.", "Sirf popup. Control nahi,\ncrash nahi, data nahi.", RED),
    ]
    py = fy + 200
    cw3 = (pw - 80) / 3 - 26
    for i, (l, t, body, catch, col) in enumerate(paths):
        bx = px + 40 + i * ((pw - 80) / 3)
        s.rect(bx, py, cw3, 230, fill=CARD, stroke=col, rx=12, sw=3)
        s.circle(bx + 38, py + 42, 22, fill=col)
        s.text(bx + 38, py + 50, l, 22, "#ffffff", "800", "middle")
        s.text(bx + 74, py + 49, t, 21, INK, "800")
        s.line(bx + 22, py + 74, bx + cw3 - 22, py + 74, LINE, 2)
        for j, ln in enumerate(body.split("\n")):
            s.text(bx + 24, py + 108 + j * 25, ln, 17, GREY)
        for j, ln in enumerate(catch.split("\n")):
            s.text(bx + 24, py + 172 + j * 23, ln, 16, col, "700")

    s.text(px + 40, py + 258, "Bluetooth Classic (A2DP, RFCOMM, SPP) ESP32-S3 par hai hi nahi — sirf BLE.", 19, RED, "600")
    s.text(px + 40, py + 286, "Isliye 'classic' wale attack VAJRA par nahi chalenge.", 19, RED, "600")

    y += h3 + 40

    # ---------------- 4 dish + laptop ----------------
    h4 = 600
    panel(s, px, y, pw, h4, 4, "Dish + laptop + VAJRA — offensive, apne gear par",
          "Dish ek receiver hai. Offensive value uske gain se aati hai, transmit se nahi.")

    jobs = [
        ("RF recon", "RTL-SDR + dish: 950–1766 MHz ka\nwaterfall — kaunsa band vyast hai,\nkaunsa khaali. Pentest ka pehla step.", BLUE),
        ("Far-field Wi-Fi", "Dish 2.4 GHz par kaam nahi karti. Laptop\n+ 5 dBi antenna se 300–500 m tak\napna network scan karo.", BLUE),
        ("Long-range C2", "VAJRA + LoRa (SX1278): 2–5 km\ntelemetry — bina SIM, bina tower,\napne nodes ke beech.", GREEN),
        ("Own STB forensics", "Apne box ka firmware UART se dump,\nIR codes, iCAS behaviour padhna —\nclient ko dikhane ke liye.", AMBER),
        ("Weather-sat imagery", "NOAA 137 MHz: asli baadal photo.\nSite survey ke report mein map\nke saath lagti hai.", GREEN),
        ("433 reflector hop", "Dish passive reflector: 1–3 km hop\nbina bijli, bina electronics —\nremote sensor tak pahunch.", AMBER),
    ]
    gy = y + 140
    cw2 = (pw - 80 - 22) / 2
    for i, (t, body, col) in enumerate(jobs):
        bx = px + 40 + (i % 2) * (cw2 + 22)
        by = gy + (i // 2) * 132
        s.rect(bx, by, cw2, 118, fill=CARD, stroke=LINE, rx=12)
        s.rect(bx, by, 7, 118, fill=col, rx=3, sw=1)
        s.text(bx + 28, by + 36, t, 21, INK, "800")
        for j, ln in enumerate(body.split("\n")):
            s.text(bx + 28, by + 64 + j * 24, ln, 17, GREY)

    s.text(px + 40, y + 560,
            "Satellite par bhejna offensive nahi hai — woh licensed uplink hai. Dish se attack nahi hota; dish se suna jaata hai.",
            19, INK, "600")

    y += h4 + 40

    # ---------------- 5 add-ons ----------------
    h5 = 560
    panel(s, px, y, pw, h5, 5, "Aur offensive banane ke liye kya jodein",
          "Sab optional. Har cheez ka pin aur price neeche — VAJRA ka pin budget poora bhara hua hai.")

    adds = [
        ("GPS module (NEO-6M)", "war-driving: har scan par lat/long", "₹289 · Robu 1270231"),
        ("5 dBi 2.4 GHz antenna", "Wi-Fi recon 300–500 m (omni, sab disha)", "₹261 · Robu SKU 778990"),
        ("433 MHz antenna (3 dBi)", "CC1101 thoda behtar, magnet base", "₹459 · Robu 1119169"),
        ("W5500 Ethernet", "wired LAN recon, Wi-Fi ke bina", "₹455 · Robu 699627"),
        ("TP4056 (Type-C)", "18650 charging board", "₹19 · Robu 835842"),
        ("32 GB microSD", "loot: handshakes, CSV, dumps", "₹350"),
        ("USB-A OTG adapter", "BadUSB ko har laptop par", "₹90"),
        ("Second ESP32 (node)", "door ka remote sensor node", "₹849"),
    ]
    ay = y + 140
    for i, (part, why, cost) in enumerate(adds):
        s.rect(px + 40, ay, pw - 80, 44, fill=CARD if i % 2 == 0 else "#ffffff", stroke=LINE, rx=7, sw=1)
        s.text(px + 62, ay + 29, part, 18, INK, "800")
        s.text(px + 430, ay + 29, why, 17, GREY)
        s.text(px + 1000, ay + 29, cost, 16, BLUE, "700")
        ay += 48

    y += h5 + 40

    # ---------------- 6 hard limits ----------------
    h6 = 430
    panel(s, px, y, pw, h6, 6, "Jo kabhi nahi hoga — firmware se bhi nahi",
          "Yeh physics aur chip ki limit hai. Inhe 'baad mein fix kar lenge' mat samajhna.")
    lims = [
        ("5 GHz Wi-Fi", "ESP32-S3 sirf 2.4 GHz. 5 GHz router par attack nahi."),
        ("Bluetooth Classic / A2DP", "Chip mein BR/EDR radio hi nahi hai."),
        ("USB mass storage", "ESP32-S3 USB device — HID ban sakta hai, pen drive nahi."),
        ("Metasploit / full nmap", "FreeRTOS par Linux tool nahi chalte. LAN recon limited hai."),
        ("Phone ko 'control' karna", "Pairing, permissions aur OS sandbox se nahi nikla ja sakta."),
        ("1.5 GHz se upar sunna", "CC1101 928 MHz, RTL-SDR 1.766 GHz par rukte hain."),
    ]
    ly = y + 140
    for i, (what, why) in enumerate(lims):
        bx = px + 40 + (i % 2) * 660
        by = ly + (i // 2) * 88
        s.rect(bx, by, 620, 74, fill="#fdf1f1", stroke=RED, rx=10, sw=2)
        s.text(bx + 20, by + 30, what, 20, RED, "800")
        s.text(bx + 20, by + 55, why, 17, GREY)

    h = y + h6 + 60
    SVG.write_text(s.out(h))
    print("svg:", SVG, h)


if __name__ == "__main__":
    build()
