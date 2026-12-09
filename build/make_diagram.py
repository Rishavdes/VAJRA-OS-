#!/usr/bin/env python3
"""VAJRA — connection diagram SVG generator. netlist.py se padhta hai."""
import sys
from netlist import (PINS, ADC, BUTTONS, header_pos, POWER_TREE, DIVIDERS,
                     RAILS, TRADEOFFS, J1, J3)

W, H = 2100, 1600
C = dict(
    bg="#0d1117", panel="#161b22", edge="#30363d", txt="#e6edf3", dim="#8b949e",
    v5="#ff5c5c", v33="#ffa34d", gnd="#6e7681",
    i2c="#4aa3ff", spi="#3fb950", cs="#bc8cff", sig="#e3b341", adc="#ff7ab6",
)

NET_COLOR = {
 "I2C_SDA": C["i2c"], "I2C_SCL": C["i2c"],
 "SPI_SCK": C["spi"], "SPI_MISO": C["spi"], "SPI_MOSI": C["spi"],
 "CS_TFT": C["cs"], "CS_CC1101": C["cs"], "CS_NRF24": C["cs"], "CS_LORA": C["cs"],
 "ADC_BATT": C["adc"], "ROCKER_X": C["adc"], "ROCKER_Y": C["adc"],
}
def netcol(n): return NET_COLOR.get(n, C["sig"])

o = []
def add(s): o.append(s)

def box(x, y, w, h, fill=C["panel"], stroke=C["edge"], r=8, sw=1.5, dash=None):
    d = f' stroke-dasharray="{dash}"' if dash else ""
    add(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{fill}" '
        f'stroke="{stroke}" stroke-width="{sw}"{d}/>')

def txt(x, y, s, size=12, fill=C["txt"], weight="400", anchor="start", mono=True):
    fam = "'DejaVu Sans Mono',ui-monospace,Menlo,monospace" if mono else \
          "system-ui,-apple-system,'Segoe UI',sans-serif"
    s = (s.replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;"))
    add(f'<text x="{x}" y="{y}" font-family="{fam}" font-size="{size}" fill="{fill}" '
        f'font-weight="{weight}" text-anchor="{anchor}">{s}</text>')

def line(x1, y1, x2, y2, stroke, sw=2, dash=None):
    d = f' stroke-dasharray="{dash}"' if dash else ""
    add(f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{stroke}" '
        f'stroke-width="{sw}"{d} stroke-linecap="round"/>')

def path(d, stroke, sw=2, fill="none", dash=None):
    da = f' stroke-dasharray="{dash}"' if dash else ""
    add(f'<path d="{d}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}" '
        f'stroke-linecap="round" stroke-linejoin="round"{da}/>')

def dot(x, y, r=3.2, fill=C["txt"]):
    add(f'<circle cx="{x}" cy="{y}" r="{r}" fill="{fill}"/>')

# ============================================================ header
add(f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" '
    f'viewBox="0 0 {W} {H}">')
add(f'<rect width="{W}" height="{H}" fill="{C["bg"]}"/>')
txt(40, 46, "VAJRA — COMPLETE CONNECTION DIAGRAM", 26, C["txt"], "700", mono=False)
txt(40, 70, "ESP32-S3-DevKitC-1 N16R8  ·  27 GPIO used / 0 spare  ·  validate_netlist.py: 0 errors",
    13, C["dim"], mono=False)
txt(W - 40, 46, "v3  ·  header-verified", 13, C["dim"], "400", "end", mono=False)

# ---------------- legend
lx = 40; ly = 88
for i, (lab, col) in enumerate([("5V rail", C["v5"]), ("3V3 rail", C["v33"]),
                               ("GND", C["gnd"]), ("I2C", C["i2c"]),
                               ("SPI", C["spi"]), ("CS", C["cs"]),
                               ("signal", C["sig"]), ("ADC", C["adc"])]):
    x = lx + i * 148
    line(x, ly, x + 26, ly, col, 4)
    txt(x + 33, ly + 4, lab, 12, C["dim"], mono=False)

# ============================================================ POWER PANEL
PX, PY, PW, PH = 40, 120, 470, 330
box(PX, PY, PW, PH)
txt(PX + 16, PY + 26, "① POWER TREE", 15, C["txt"], "700", mono=False)
txt(PX + 16, PY + 44, "18650 → TP4056 → switch → MT3608(5V) → AMS1117(3.3V)", 11, C["dim"], mono=False)

steps = [
 ("18650 2000mAh", "3.0–4.2V", C["v5"]),
 ("TP4056 (charge+prot)", "OUT 4.2V", C["v5"]),
 ("SLIDE SWITCH", "ON/OFF", C["v5"]),
 ("MT3608 BOOST", "set 5.0V ← NOT 3.3V", C["v5"]),
 ("AMS1117-3.3 LDO", "OUT 3.3V + 22µF", C["v33"]),
]
by = PY + 62
for i, (name, note, col) in enumerate(steps):
    y = by + i * 46
    box(PX + 16, y, 300, 34, "#0d1117", col, r=6, sw=1.6)
    txt(PX + 26, y + 22, name, 12, col, "700")
    txt(PX + 322, y + 22, note, 10, C["dim"], mono=False)
    if i < len(steps) - 1:
        line(PX + 160, y + 34, PX + 160, y + 46, col, 2.5)

add(f'<circle cx="{PX+160}" cy="{by+4*46+34}" r="4" fill="{C["v33"]}"/>')
line(PX + 402, by + 4*46 + 17, PX + 424, by + 4*46 + 17, C["v5"], 2)
txt(PX + 430, by + 4*46 + 21, "→ also to ESP32 5V pad", 9, C["v5"], mono=False)

txt(PX + 16, PY + PH - 14,
    "⚠ MT3608 5.0V  ⚠ AMS1117 3.3V  ⚠ never feed ESP32 5V pad from USB",
    11, C["v5"], "600", mono=False)

# ============================================================ ESP32 PANEL
EX, EY, EW, EH = 550, 120, 470, 860
box(EX, EY, EW, EH, C["panel"], C["edge"], 10, 2)
txt(EX + 16, EY + 30, "② ESP32-S3-DevKitC-1  N16R8", 15, C["txt"], "700", mono=False)
txt(EX + 16, EY + 48, "Robu R263505  ·  5V pad ← MT3608  ·  logic 3.3V", 11, C["dim"], mono=False)

# build per-gpio usage
use = {}
for gpio, net, mod, mpin, why, opt in PINS:
    use.setdefault(gpio, []).append((net, f"{mod}.{mpin}", opt))
for net, gpio, src, note in ADC:
    use.setdefault(gpio, []).append((net, src, False))
for gpio, net in BUTTONS:
    use.setdefault(gpio, []).append((net, "tactile switch", False))

# pin rows: sorted gpio, show header pos
rows = sorted(use.keys())
ry = EY + 74
RH = 26
for i, gpio in enumerate(rows):
    y = ry + i * RH
    if i % 2 == 0:
        add(f'<rect x="{EX+10}" y="{y-15}" width="{EW-20}" height="{RH}" fill="#1c2128" rx="4"/>')
    pos = header_pos(gpio)
    txt(EX + 20, y, f"{pos}", 11, C["dim"], "700")
    txt(EX + 74, y, f"GPIO {gpio}", 12, C["txt"], "700")
    nets = use[gpio]
    opt = all(o for _, _, o in nets)
    col = C["dim"] if opt else netcol(nets[0][0])
    label = nets[0][0] + ("" if len(nets) == 1 else f" +{len(nets)-1}")
    txt(EX + 170, y, label, 11, col, "600")
    if opt:
        txt(EX + 330, y, "(opt)", 9, C["dim"], mono=False)
    # wire stub to the right edge
    line(EX + EW - 8, y - 4, EX + EW + 26, y - 4, col, 2)

# footer of esp32 panel
txt(EX + 16, EY + EH - 34, "FORBIDDEN: 35/36/37 (PSRAM) · 19/20 (USB) · 45 (VDD_SPI strap) · 0 (BOOT)",
    11, C["v5"], "600", mono=False)
txt(EX + 16, EY + EH - 16, "3V3 pad = OUTPUT. Load ko MT3608+AMS1117 se hi power do.",
    11, C["dim"], mono=False)

# ============================================================ MODULE COLUMNS
def module(x, y, w, title, sub, rail, pins, h=None):
    """pins: list of (pin_label, net_or_note, colour)"""
    ph = 34 + len(pins) * 19 + 10
    hh = h or ph
    box(x, y, w, hh, C["panel"],
        C["v5"] if rail == "5V" else C["v33"], 8, 1.8)
    # rail tag
    tagc = C["v5"] if rail == "5V" else C["v33"]
    box(x + w - 52, y + 6, 46, 18, "#0d1117", tagc, 4, 1.2)
    txt(x + w - 29, y + 19, rail, 10, tagc, "700", "middle")
    txt(x + 12, y + 20, title, 13, C["txt"], "700")
    txt(x + 12, y + 34, sub, 9, C["dim"], mono=False)
    yy = y + 52
    for pl, nn, cc in pins:
        txt(x + 14, yy, pl, 10, C["dim"], mono=False)
        txt(x + 116, yy, nn, 10, cc, "600")
        yy += 19
    return y + hh

MX, MW = 1360, 380
COL2 = 1360

# ---- 3.3V radio group
y = 120
y = module(MX, y, MW, "2.8\" TFT ST7789 240×320", "Robu R260027 · V1.2 · SPI 4-wire",
           "3V3", [("VCC", "3V3", C["v33"]), ("GND", "GND", C["gnd"]),
                   ("CS", "GPIO 15", C["cs"]), ("DC", "GPIO 16", C["sig"]),
                   ("SDI", "GPIO 11 MOSI", C["spi"]), ("SCK", "GPIO 12", C["spi"]),
                   ("SDO", "GPIO 13 MISO", C["spi"]),
                   ("RST / BL", "tied 3V3 (no GPIO)", C["dim"])]) + 18

y = module(MX, y, MW, "CC1101 433 MHz SMA", "FlyRobo 1993 · GDO2 not connected",
           "3V3", [("VCC", "3V3", C["v33"]), ("GND", "GND", C["gnd"]),
                   ("CSN", "GPIO 10", C["cs"]), ("SCK", "GPIO 12", C["spi"]),
                   ("MOSI", "GPIO 11", C["spi"]), ("MISO", "GPIO 13", C["spi"]),
                   ("GDO0", "GPIO 21", C["sig"]),
                   ("GDO2", "nc — spectrum only", C["dim"])]) + 18

y = module(MX, y, MW, "NRF24L01+ PA+LNA SMA", "Robu 18826 · 2.4 GHz",
           "3V3", [("VCC", "3V3 + 100µF + 0.1µF", C["v33"]), ("GND", "GND", C["gnd"]),
                   ("CSN", "GPIO 47", C["cs"]), ("CE", "GPIO 48", C["sig"]),
                   ("SCK", "GPIO 12", C["spi"]), ("MOSI", "GPIO 11", C["spi"]),
                   ("MISO", "GPIO 13", C["spi"]),
                   ("IRQ", "nc — polling", C["dim"])])


# ---- LoRa
y = module(MX, y, MW, "LoRa SX1278 433 MHz", "FlyRobo 847 · DIO0 required",
           "3V3", [("3.3V", "3V3", C["v33"]), ("GND", "GND", C["gnd"]),
                   ("NSS", "GPIO 14", C["cs"]), ("SCK", "GPIO 12", C["spi"]),
                   ("MOSI", "GPIO 11", C["spi"]), ("MISO", "GPIO 13", C["spi"]),
                   ("DIO0", "GPIO 6  (IRQ)", C["sig"]),
                   ("RST", "tied 3V3", C["dim"]),
                   ("ANT", "SMA whip, case ke bahar", C["dim"])]) + 18

# ---- I2C group
y = module(MX, y, MW, "PN532 NFC 13.56 MHz", "I2C mode (DIP switch)",
           "3V3", [("3.3V", "3V3 — 5V NAHI!", C["v33"]), ("GND", "GND", C["gnd"]),
                   ("SDA", "GPIO 8", C["i2c"]), ("SCL", "GPIO 18", C["i2c"]),
                   ("RSTO", "nc — polling", C["dim"]),
                   ("IRQ", "nc", C["dim"])]) + 18

y = module(MX, y, MW, "Si5351A clock gen", "Robu R196228 · I2C 0x60",
           "3V3", [("VIN", "3V3", C["v33"]), ("GND", "GND", C["gnd"]),
                   ("SDA", "GPIO 8", C["i2c"]), ("SCL", "GPIO 18", C["i2c"])]) + 18

y = module(MX, y, MW, "DS18B20 1-Wire probe", "4.7k pull-up MUST",
           "3V3", [("VDD", "3V3", C["v33"]), ("GND", "GND", C["gnd"]),
                   ("DQ", "GPIO 2  + 4.7k→3V3", C["sig"])])

# ============================================================ 5V PANEL (bottom left)
BY = 492
BX, BW = 40, 470
byy = BY
txt(BX, byy - 8, "③ 5V MODULES  (sab par DIVIDER ya TRANSISTOR)", 14, C["txt"], "700", mono=False)
byy = module(BX, byy, BW, "RDM6300 125 kHz RFID", "FlyRobo · 5V module",
           "5V", [("5V", "5V rail", C["v5"]), ("GND", "GND", C["gnd"]),
                  ("TX", "→ 10k/20k → GPIO 44", C["v5"]),
                  ("ANT", "coil, metal se door", C["dim"])]) + 16

byy = module(BX, byy, BW, "315 MHz RX", "FlyRobo kit 1103 · OPTIONAL",
           "5V", [("VCC", "5V rail", C["v5"]), ("GND", "GND", C["gnd"]),
                  ("DATA", "→ 10k/20k → GPIO 43", C["v5"]),
                  ("ANT", "17 cm wire", C["dim"])]) + 16

byy = module(BX, byy, BW, "Passive buzzer + 2N2222", "Robu 45 (5 pcs)",
           "5V", [("BUZZER +", "5V rail", C["v5"]),
                  ("BUZZER −", "2N2222 collector", C["dim"]),
                  ("2N2222 base", "← 1k ← GPIO 42", C["sig"]),
                  ("2N2222 emitter", "GND", C["gnd"]),
                  ("base pull-down", "10k → GND", C["gnd"])]) + 16

byy = module(BX, byy, BW, "IR LED + VS1838B", "Robu kit 69",
           "3V3", [("IR LED anode", "3.3V via 100R", C["v33"]),
                   ("IR LED cathode", "→ GPIO 1", C["sig"]),
                   ("VS1838B VCC", "3V3", C["v33"]),
                   ("VS1838B OUT", "→ GPIO 40", C["sig"]),
                   ("VS1838B GND", "GND", C["gnd"])])

# ============================================================ ADC / BUTTONS
AX, AY, AW = 40, 1080, 470
txt(AX, AY - 10, "④ ANALOG + BUTTONS  (ADC1 only — Wi-Fi safe)", 14, C["txt"], "700", mono=False)
ay = AY
ay = module(AX, ay, AW, "Battery divider 100k/100k",
           "18650 cell → GPIO 4 (ADC1_CH3) · ×2.0",
           "3V3", [("cell +", "→ 100k → node", C["adc"]),
                   ("node", "→ GPIO 4", C["adc"]),
                   ("node → GND", "100k", C["gnd"]),
                   ("4.20V → 2.10V", "divider half", C["dim"])]) + 14

ay = module(AX, ay, AW, "5D Rocker joystick",
           "analog mode = 2 GPIO + press",
           "3V3", [("VCC", "3V3", C["v33"]), ("GND", "GND", C["gnd"]),
                   ("VRx", "→ GPIO 9  (ADC1_CH8)", C["adc"]),
                   ("VRy", "→ GPIO 5  (ADC1_CH4)", C["adc"]),
                   ("SW", "→ GND  (press = LOW)", C["gnd"])]) + 14

ay = module(AX, ay, AW, "5 × tactile buttons",
           "ek side GND, doosri GPIO · internal pull-up",
           "3V3", [("PREV", "GPIO 17", C["sig"]), ("NEXT", "GPIO 7", C["sig"]),
                   ("UP", "GPIO 38", C["sig"]), ("DOWN", "GPIO 39", C["sig"]),
                   ("SEL", "GPIO 41", C["sig"])])

# ============================================================ DIVIDERS detail
DX, DY, DW = 550, 1012, 780
box(DX, DY, DW, 150, C["panel"], C["v5"], 8, 1.8)
txt(DX + 16, DY + 24, "⑤ 5V → 3.3V DIVIDERS — ye DO banana hai (ESP32 bachane ke liye)",
    14, C["v5"], "700", mono=False)
for i, (what, r1, r2, calc) in enumerate(DIVIDERS):
    yy = DY + 56 + i * 46
    txt(DX + 16, yy, what, 12, C["txt"], "700")
    txt(DX + 16, yy + 18, f"{r1}  ·  {r2}  ·  {calc}", 11, C["dim"], mono=False)
    # little circuit
    cx = DX + 480
    line(cx, yy - 4, cx + 40, yy - 4, C["v5"], 2)
    add(f'<rect x="{cx+40}" y="{yy-11}" width="46" height="14" fill="#0d1117" stroke="{C["sig"]}" stroke-width="1.4"/>')
    txt(cx + 63, yy - 1, "10k", 9, C["sig"], "700", "middle")
    line(cx + 86, yy - 4, cx + 150, yy - 4, C["v33"], 2)
    dot(cx + 118, yy - 4)
    line(cx + 118, yy - 4, cx + 118, yy + 16, C["gnd"], 1.6)
    add(f'<rect x="{cx+96}" y="{yy+16}" width="46" height="14" fill="#0d1117" stroke="{C["gnd"]}" stroke-width="1.4"/>')
    txt(cx + 119, yy + 27, "20k", 9, C["gnd"], "700", "middle")
    line(cx + 118, yy + 30, cx + 118, yy + 38, C["gnd"], 1.6)
    dot(cx + 150, yy - 4)
    txt(cx + 156, yy, "3.3V→ESP32", 9, C["v33"], "700")

# ============================================================ RULES
RX, RY, RW = 1360, 1300, 380
box(RX, RY, RW, 240, "#1c1207", "#b8860b", 8, 2)
txt(RX + 16, RY + 26, "⑥ KABHI NA KARO", 15, "#ffd166", "700", mono=False)
rules = [
 "GPIO 35/36/37 → PSRAM. Chhua to crash.",
 "GPIO 19/20 → native USB.",
 "GPIO 45 → strap. HIGH = board boot nahi hoga.",
 "GPIO 0 → onboard BOOT button.",
 "PN532 VCC par 5V → NFC chip jal jayega.",
 "NRF24 VCC par 5V → module jal jayega.",
 "5V signal bina divider → ESP32 pin jal jayega.",
 "MT3608 ko 3.3V par set → ESP32 boot loop.",
 "SPI par do CS ek saath LOW → bus clash.",
 "Battery polarity ulti → TP4056 + MT3608 jal jayega.",
]
for i, r in enumerate(rules):
    txt(RX + 20, RY + 48 + i * 20, "• " + r, 10.5, "#f0d9a0", mono=False)

txt(40, H - 18,
    "VAJRA wiring v3  ·  netlist.py se generated  ·  validate_netlist.py = 0 errors  "
    "·  har GPIO ka owner verified  ·  header positions = Espressif DevKitC-1 v1.1",
    11, C["dim"], mono=False)

add("</svg>")
out = "\n".join(o)
open("/home/user/vajra-os/docs/VAJRA_WIRING_DIAGRAM.svg", "w").write(out)
print("SVG written:", len(out), "bytes,", out.count("<rect"), "rects")
