#!/usr/bin/env python3
"""
VAJRA — 4K wiring map (3840x2160).
Reads build/netlist.py. Output: docs/VAJRA_WIRING_4K.svg + .png
"""
import sys
from netlist import (PINS, ADC, BUTTONS, header_pos, J1, J3,
                     MEMORY, NATIVE_USB, STRAPPING)

W, H = 3840, 2760
C = dict(bg="#0a0e14", card="#11171f", card2="#161d27", edge="#2a3543",
         txt="#e6edf3", dim="#8b98a8", v5="#ff5252", v33="#ff9f43",
         gnd="#5c6a7a", i2c="#3d9bff", spi="#43d17a", cs="#b06cf5",
         sig="#f5c542", adc="#ff6fb5", warn="#ff4d6d")

NC = {"I2C_SDA": C["i2c"], "I2C_SCL": C["i2c"],
      "SPI_SCK": C["spi"], "SPI_MISO": C["spi"], "SPI_MOSI": C["spi"],
      "CS_TFT": C["cs"], "CS_CC1101": C["cs"], "CS_NRF24": C["cs"], "CS_LORA": C["cs"],
      "ADC_BATT": C["adc"], "ROCKER_X": C["adc"], "ROCKER_Y": C["adc"]}
def ncol(n): return NC.get(n, C["sig"])

o = []
A = o.append
def esc(s): return s.replace("&","&amp;").replace("<","&lt;").replace(">","&gt;")

def rect(x,y,w,h,fill=C["card"],stroke=C["edge"],r=14,sw=2,dash=None):
    d=f' stroke-dasharray="{dash}"' if dash else ""
    A(f'<rect x="{x}" y="{y}" width="{w}" height="{h}" rx="{r}" fill="{fill}" '
      f'stroke="{stroke}" stroke-width="{sw}"{d}/>')

def T(x,y,s,size=20,fill=C["txt"],w="400",anchor="start",mono=False):
    fam = "'JetBrains Mono','DejaVu Sans Mono',monospace" if mono else \
          "'Inter','Segoe UI',system-ui,sans-serif"
    A(f'<text x="{x}" y="{y}" font-family="{fam}" font-size="{size}" fill="{fill}" '
      f'font-weight="{w}" text-anchor="{anchor}">{esc(s)}</text>')

def L(x1,y1,x2,y2,stroke,sw=3,dash=None):
    d=f' stroke-dasharray="{dash}"' if dash else ""
    A(f'<line x1="{x1}" y1="{y1}" x2="{x2}" y2="{y2}" stroke="{stroke}" '
      f'stroke-width="{sw}"{d} stroke-linecap="round"/>')

def dot(x,y,r=6,fill=C["txt"]):
    A(f'<circle cx="{x}" cy="{y}" r="{r}" fill="{fill}"/>')

A(f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}">')
A(f'<rect width="{W}" height="{H}" fill="{C["bg"]}"/>')

# ================================================== TITLE
T(80, 92, "VAJRA — COMPLETE WIRING MAP", 58, C["txt"], "800")
T(80, 142, "ESP32-S3 N16R8 (EdgeHax S3-PRO)  ·  27 GPIO used / 0 spare  ·  validate_netlist.py: 0 errors",
  22, C["dim"])
T(W-80, 92, "4K  ·  v4  ·  header-verified", 22, C["dim"], "400", "end")

# legend
lx, ly = 80, 186
for i,(lab,col) in enumerate([("5V rail",C["v5"]),("3V3 rail",C["v33"]),("GND",C["gnd"]),
                              ("I2C",C["i2c"]),("SPI (shared)",C["spi"]),("chip select",C["cs"]),
                              ("GPIO signal",C["sig"]),("ADC (analog)",C["adc"])]):
    x = lx + i*260
    L(x, ly, x+46, ly, col, 7)
    T(x+56, ly+7, lab, 20, C["dim"])

# ================================================== (1) POWER TREE
PX,PY,PW,PH = 80, 240, 780, 620
rect(PX,PY,PW,PH)
T(PX+28, PY+46, "① POWER TREE", 30, C["txt"], "800")
T(PX+28, PY+76, "18650 → TP4056 → switch → MT3608 (5V) → AMS1117 (3.3V)", 17, C["dim"])

steps = [("18650 2000mAh","3.0 – 4.2 V", C["v5"]),
         ("TP4056","charge + protection · OUT = 4.2V", C["v5"]),
         ("SLIDE SWITCH","ON / OFF", C["v5"]),
         ("MT3608 BOOST","set to 5.0 V  ← NOT 3.3 V", C["warn"]),
         ("AMS1117-3.3","5V in → 3.3V out + 22µF", C["v33"])]
sy = PY+104
for i,(n,s,col) in enumerate(steps):
    y = sy + i*84
    rect(PX+28, y, 470, 62, "#0b1118", col, 10, 3)
    T(PX+48, y+40, n, 22, col, "700")
    T(PX+516, y+40, s, 17, C["dim"])
    if i < 4:
        L(PX+263, y+62, PX+263, y+84, col, 4)
# 5V takeoff
L(PX+506, sy+3*84+31, PX+560, sy+3*84+31, C["v5"], 4)
L(PX+560, sy+3*84+31, PX+560, sy+4*84+31, C["v5"], 4)
dot(PX+560, sy+4*84+31, 7, C["v5"])



rect(PX+28, PY+PH-96, PW-56, 68, "#2a0d10", C["warn"], 10, 3)
T(PX+48, PY+PH-52, "⚠  MT3608 output 5.0V par set karo — pehle bina load, multimeter se", 19, C["warn"], "700")

# ================================================== (2) ESP32
EX,EY,EW,EH = 920, 240, 900, 1230
rect(EX,EY,EW,EH,C["card"],C["edge"],18,3)
T(EX+28, EY+48, "② ESP32-S3 N16R8  ·  44-pin", 30, C["txt"], "800")
T(EX+28, EY+80, "EdgeHax S3-PRO  ·  5V pad ← MT3608  ·  all logic 3.3V", 17, C["dim"])

use={}
for g,n,m,p,w_,opt in PINS: use.setdefault(g,[]).append((n,f"{m}.{p}",opt))
for n,g,s,note in ADC: use.setdefault(g,[]).append((n,s,False))
for g,n in BUTTONS: use.setdefault(g,[]).append((n,"button",False))

rows = sorted(use.keys())
ry, RH = EY+112, 40
for i,g in enumerate(rows):
    y = ry + i*RH
    if i%2==0:
        A(f'<rect x="{EX+20}" y="{y-27}" width="{EW-40}" height="{RH}" fill="#0f1620" rx="7"/>')
    nets = use[g]
    opt = all(x[2] for x in nets)
    col = C["dim"] if opt else ncol(nets[0][0])
    # header badge
    A(f'<rect x="{EX+34}" y="{y-20}" width="112" height="28" rx="6" fill="#0b1118" stroke="{col}" stroke-width="2"/>')
    T(EX+90, y, header_pos(g), 17, col, "700", "middle", mono=True)
    T(EX+164, y, f"GPIO {g}", 21, C["txt"], "700", mono=True)
    lab = nets[0][0] + ("" if len(nets)==1 else f"  +{len(nets)-1}")
    T(EX+330, y, lab, 19, col, "600", mono=True)
    if opt: T(EX+760, y, "optional", 15, C["dim"])
    L(EW+EX-18, y-9, EW+EX+46, y-9, col, 4)

rect(EX+28, EY+EH-118, EW-56, 88, "#2a0d10", C["warn"] if False else "#3a1116", 10, 2)
T(EX+48, EY+EH-84, "❌ NEVER: 35/36/37 (PSRAM) · 19/20 (USB) · 45 (VDD_SPI strap) · 0 (BOOT)", 19, C["warn"], "700")
T(EX+48, EY+EH-52, "Analog ONLY on ADC1 = GPIO 1-10  (ADC2 dies when Wi-Fi starts)", 18, C["dim"])

# ================================================== MODULE CARDS
def card(x,y,w,title,sub,rail,pins,risk=None):
    base = 140 if risk else 104
    h = base + len(pins)*29 + 18
    edge = C["v5"] if rail=="5V" else C["v33"]
    rect(x,y,w,h,C["card"],edge,14,3)
    A(f'<rect x="{x+w-104}" y="{y+16}" width="88" height="32" rx="7" fill="#0b1118" stroke="{edge}" stroke-width="2"/>')
    T(x+w-60, y+40, rail, 18, edge, "700", "middle")
    T(x+26, y+42, title, 26, C["txt"], "800")
    T(x+26, y+72, sub, 16, C["dim"])
    if risk:
        A(f'<rect x="{x+26}" y="{y+84}" width="{w-52}" height="26" rx="6" fill="#2a0d10"/>')
        T(x+38, y+103, risk, 15, C["warn"], "700")
    yy = y+140 if risk else y+108
    for pl,nn,cc in pins:
        T(x+28, yy, pl, 17, C["dim"])
        T(x+250, yy, nn, 17, cc, "600", mono=True)
        yy += 29
    return y+h

MX, MWD = 1900, 940
y = 240
y = card(MX,y,MWD,"2.8\" TFT ILI9341 240×320","Robu R260027 · V1.2 · SPI + touch + SD slot","5V",
  [("VCC","5V  (J1 open rakho)",C["v5"]),("GND","GND",C["gnd"]),("CS","GPIO 15",C["cs"]),
   ("DC / RS","GPIO 16",C["sig"]),("SDI (MOSI)","GPIO 11",C["spi"]),
   ("SCK","GPIO 12",C["spi"]),("MISO (SDO)","GPIO 13",C["spi"]),
   ("RESET","GPIO 15 ke baad 3V3? NAHI — neeche note",C["warn"]),
   ("LED / BL","5V  (3V3 par 30-100 mA extra)",C["v5"]),
   ("T_CLK..T_IRQ","nc — touch nahi",C["dim"]),
   ("SD_* (4 pin)","nc — SD nahi",C["dim"])],
  risk="🔴 MISO 3.3V-only hai (Adafruit #1770: no level shifter)")+16

y = card(MX,y,MWD,"TFT ke 3 CONFLICTS — pehle ye solve karo","mere pichle map mein galat tha","?",
  [("RESET","GPIO 14 chahiye",C["warn"]),("   par 14","LoRa NSS ka hai",C["warn"]),
   ("BL / LED","3V3 par tied NAHI kar sakte",C["warn"]),
   ("   kyunki","backlight 30-100 mA leta hai",C["warn"]),
   ("   aur 3V3 rail","AMS1117 par already tight hai",C["warn"]),
   ("SD slot TFT par","CS chahiye = aur ek GPIO",C["warn"]),
   ("   GPIO budget","27/27 — ZERO spare",C["warn"])],
  risk="⏸ ye 3 faisle aapke bina main nahi kar sakta")+16

y = card(MX,y,MWD,"CC1101 433 MHz SMA","FlyRobo SKU 1993 · antenna included","3V3",
  [("VCC","3V3",C["v33"]),("GND","GND",C["gnd"]),("CSN","GPIO 10",C["cs"]),
   ("SCK","GPIO 12",C["spi"]),("MOSI","GPIO 11",C["spi"]),("MISO","GPIO 13",C["spi"]),
   ("GDO0","GPIO 21",C["sig"]),("GDO2","nc — spectrum only",C["dim"]),
   ("ANT","SMA stub (included)",C["dim"])])+30

y = card(MX,y,MWD,"NRF24L01+ PA+LNA SMA","Robu 18826 · 2.4 GHz","3V3",
  [("VCC","3V3 + 100µF + 0.1µF",C["v33"]),("GND","GND",C["gnd"]),
   ("CSN","GPIO 47",C["cs"]),("CE","GPIO 48",C["sig"]),
   ("SCK","GPIO 12",C["spi"]),("MOSI","GPIO 11",C["spi"]),("MISO","GPIO 13",C["spi"]),
   ("IRQ","nc — polling",C["dim"])],
  risk="⚠ 100µF + 0.1µF VCC-GND par MUST")+30

y = card(MX,y,MWD,"LoRa SX1278 433 MHz","FlyRobo SKU 847","3V3",
  [("3.3V","3V3",C["v33"]),("GND","GND",C["gnd"]),("NSS","GPIO 14",C["cs"]),
   ("SCK","GPIO 12",C["spi"]),("MOSI","GPIO 11",C["spi"]),("MISO","GPIO 13",C["spi"]),
   ("DIO0","GPIO 6  (IRQ)",C["sig"]),("RST","3V3 par tied",C["dim"]),
   ("ANT","sirf ANT pad — SMA pigtail chahiye",C["warn"])],
  risk="🔴 SMA connector nahi — pigtail/coax MISSING")

# ================================================== RIGHT COLUMN 2
MX2 = 2880
y2 = 240
y2 = card(MX2,y2,MWD-40,"PN532 NFC V3","I2C mode · DIP switch pehle set karo","3V3",
  [("3.3V","3V3 — 5V NAHI!",C["v33"]),("GND","GND",C["gnd"]),
   ("SDA","GPIO 8",C["i2c"]),("SCL","GPIO 18",C["i2c"]),
   ("RSTO","3V3 (RC 10k+100nF)",C["dim"]),("IRQ","nc",C["dim"])],
  risk="⚠ DIP switch I2C mode mein hona chahiye")+30

y2 = card(MX2,y2,MWD-40,"Si5351A clock gen","SmartElex · R196228 · I2C 0x60","3V3",
  [("VIN","3V3",C["v33"]),("GND","GND",C["gnd"]),
   ("SDA","GPIO 8",C["i2c"]),("SCL","GPIO 18",C["i2c"])])+30

y2 = card(MX2,y2,MWD-40,"DS18B20 1-Wire","probe · red=VDD black=GND yellow=DQ","3V3",
  [("VDD","3V3",C["v33"]),("GND","GND",C["gnd"]),
   ("DQ","GPIO 2 + 4.7k → 3V3",C["sig"])],
  risk="⚠ 4.7k pull-up MUST")+30

y2 = card(MX2,y2,MWD-40,"IR LED + VS1838B","Robu kit 69 · 38 kHz","3V3",
  [("IR LED anode","3.3V via 100Ω",C["v33"]),("IR LED cathode","GPIO 1",C["sig"]),
   ("VS1838B VCC","3V3 + 100nF",C["v33"]),("VS1838B OUT","GPIO 40",C["sig"]),
   ("VS1838B GND","GND",C["gnd"])])+30

y2 = card(MX2,y2,MWD-40,"5D Rocker (analog)","3 pin kaafi + press→GND","3V3",
  [("VCC","3V3",C["v33"]),("GND","GND",C["gnd"]),
   ("VRx","GPIO 9  (ADC1_CH8)",C["adc"]),("VRy","GPIO 5  (ADC1_CH4)",C["adc"]),
   ("SW","GND + 10k pull-up",C["gnd"])])+30

y2 = card(MX2,y2,MWD-40,"5 × tactile buttons","ek side GND, doosri GPIO","3V3",
  [("PREV","GPIO 17",C["sig"]),("NEXT","GPIO 7",C["sig"]),
   ("UP","GPIO 38",C["sig"]),("DOWN","GPIO 39",C["sig"]),
   ("SEL","GPIO 41",C["sig"])])

# ================================================== 5V MODULES
BXX, BYY, BW = 80, 880, 780
T(BXX, BYY, "③ 5V MODULES — har ek par DIVIDER ya TRANSISTOR", 28, C["txt"], "800")
byy = BYY+30
byy = card(BXX,byy,BW,"RDM6300 125 kHz","FlyRobo · 5V module","5V",
  [("5V","5V rail",C["v5"]),("GND","GND",C["gnd"]),
   ("TX","→ 10k/20k → GPIO 44",C["v5"]),("ANT","coil (included)",C["dim"])],
  risk="🔴 divider bina ESP32 jal jayega")+24

byy = card(BXX,byy,BW,"315 MHz RX","FlyRobo kit 1103 · optional","5V",
  [("VCC","5V rail",C["v5"]),("GND","GND",C["gnd"]),
   ("DATA","→ 10k/20k → GPIO 43",C["v5"]),("ANT","17 cm wire",C["dim"])],
  risk="🔴 divider MUST")+24

byy = card(BXX,byy,BW,"Buzzer + 2N2222","Robu 45 (5 pcs) · passive","5V",
  [("BUZZER +","5V rail",C["v5"]),("BUZZER −","2N2222 collector",C["dim"]),
   ("2N2222 base","← 1k ← GPIO 42",C["sig"]),("2N2222 emitter","GND",C["gnd"]),
   ("base pulldown","10k → GND",C["gnd"])])

# ================================================== DIVIDERS
DX,DY,DW = 80, 1790, 780
rect(DX,DY,DW,290,C["card"],C["v5"],14,3)
T(DX+26, DY+44, "④ 5V → 3.3V DIVIDERS", 26, C["txt"], "800")
T(DX+26, DY+74, "10k series + 20k shunt", 15, C["dim"])
T(DX+26, DY+96, "(20k = 2× 10k series — cart mein 20k nahi hai)", 15, C["dim"])
for i,(what,pin) in enumerate([("RDM6300 TX","GPIO 44"),("315 RX DATA","GPIO 43")]):
    yy = DY+150+i*66
    T(DX+28, yy, what, 21, C["txt"], "700")
    cx = DX+70
    L(cx, yy-8, cx+56, yy-8, C["v5"], 4)                     # 5V in
    rect(cx+56, yy-24, 84, 32, "#0b1118", C["sig"], 6, 2)
    T(cx+98, yy-1, "10k", 17, C["sig"], "700", "middle")
    L(cx+140, yy-8, cx+330, yy-8, C["v33"], 4)               # to GPIO
    dot(cx+230, yy-8, 7, C["v33"])
    L(cx+230, yy-8, cx+230, yy+22, C["gnd"], 3)
    rect(cx+186, yy+22, 88, 30, "#0b1118", C["gnd"], 6, 2)
    T(cx+230, yy+44, "20k", 16, C["gnd"], "700", "middle")
    L(cx+230, yy+52, cx+230, yy+62, C["gnd"], 3)
    L(cx+214, yy+62, cx+246, yy+62, C["gnd"], 3)
    T(cx+300, yy, f"→ {pin}", 17, C["v33"], "700")
    T(DX+26, yy+30, "= 3.33 V", 14, C["dim"])

# ================================================== RULES
WX,WY,WW = 80, 2110, 780
rect(WX,WY,WW,530,"#1a1206","#b8860b",14,3)
T(WX+26, WY+46, "⑤ KABHI NA KARO", 26, "#ffd166", "800")
rules = [
 "GPIO 35/36/37 → octal PSRAM. Chhua to board crash.",
 "GPIO 19/20 → native USB (BadUSB/HID band ho jayega).",
 "GPIO 45 → VDD_SPI strap. HIGH = board boot hi nahi hoga.",
 "GPIO 0 → onboard BOOT button already laga hua.",
 "GPIO 26–32 → is board par broken out hi nahi.",
 "PN532 VCC par 5V → NFC chip jal jayega.",
 "NRF24 VCC par 5V → module jal jayega.",
 "5V signal bina divider → ESP32 pin jal jayega.",
 "MT3608 ko 3.3V par set → ESP32 boot loop.",
 "SPI par do CS ek saath LOW → bus clash.",
 "Battery ulti → TP4056 + MT3608 jal jayenge.",
 "TFT VCC=5V rakhna (J1 open). VCC 5V + J1 closed = jal jayega.",
]
for i,r in enumerate(rules):
    T(WX+30, WY+88+i*40, "•", 19, C["warn"], "800")
    T(WX+50, WY+88+i*40, r, 14, "#f0d9a0")

# ================================================== POWER-ON ORDER
OX,OY,OW = 900, 1520, 900
rect(OX,OY,OW,380,C["card"],C["edge"],14,3)
T(OX+26, OY+44, "⑥ POWER-ON ORDER", 26, C["txt"], "800")
T(OX+26, OY+88,  "0 · multimeter: 5V↔GND short nahi, 5V↔3V3 short nahi,", 15, C["dim"])
T(OX+26, OY+110, "     battery polarity sahi", 15, C["dim"])
T(OX+26, OY+146, "1 · TP4056 → switch → MT3608 (5.0V SET) → AMS1117.", 15, C["dim"])
T(OX+26, OY+168, "     KOI module mat lagao", 15, C["dim"])
T(OX+26, OY+204, "2 · ESP32 alone → USB enumerate → upload → boot msg", 15, C["dim"])
T(OX+26, OY+242, "3 · TFT → I2C scan (0x24,0x60) → CC1101 → NRF24 → LoRa", 15, C["dim"])
T(OX+26, OY+264, "     → 5V modules SABSE LAST", 15, C["dim"])
T(OX+26, OY+300, "4 · battery + USB dono → TP4056 charge karega.", 15, C["dim"])
T(OX+26, OY+322, "     GPIO 4 par ~2.1 V check karo", 15, C["dim"])

T(80, H-40, "VAJRA wiring 4K v4  ·  netlist.py se generated  ·  validate_netlist.py = 0 errors  ·  component audit: docs/VAJRA_COMPONENT_AUDIT.md",
  18, C["dim"])

A("</svg>")
out = "\n".join(o)
open("/home/user/vajra-os/docs/VAJRA_WIRING_4K.svg","w").write(out)
print("SVG:", len(out), "bytes")
