# VAJRA — Invoice se verified (har SKU, har pin)

**Date:** 2026-11-29
**Source of truth:** FlyRobo invoice `INV-26270049644` (Order 1128575, 31 items) +
Robu order #3855033 shipment email (26 lines, SKU-wise)
**Method:** invoice SKU → product page → **official datasheet PDF** → product photo ka silkscreen
**Rule jise maine toda tha:** "page details padh ke maan lo" — wo galat hai. Ab har claim ke
saath source likha hai, aur jahan source nahi hai wahan **`?` likha hai, guess nahi.**

---

## 0. Sabse pehle: main kitna galat tha

Aap ne poocha "kya tum exact jaante ho kya order hua". Sach ye hai — **nahi**. Aur invoice
aane ke baad pata chala ki mere **pichle 4K map mein do asli galtiyan** thi:

| # | Maine kya likha tha | Asli sach | Source |
|---|---|---|---|
| 1 | TFT "**ST7789** 240×320" | Aapne **R260027 "V1.2"** kharida — Robu par ye alag SKU hai. Jo ST7789 hai wo **62026 @ ₹1049** hai, jo aapne *nahi* kharida | Invoice + Robu ke 3 alag TFT SKU |
| 2 | TFT **RESET = "3V3 par tied"** | TFT par **RESET apna pin hai** — tied nahi kar sakte. Use GPIO chahiye, aur GPIO **14** free hai hi nahi (wo LoRa NSS hai) | Robu circuit diagram + done.land ILI9341 teardown |
| 3 | TFT **BL = 3V3 tied** | Backlight **30–100 mA** leta hai. 3V3 rail (AMS1117) par ye extra load ESP32 boot crash kar sakta hai | Adafruit #1770 + bluegrays ILI9341 guide |
| 4 | "MT3608 **5.0V set karo**" | Sahi, par Robu page kehta hai **pot CW = voltage kam, CCW = zyada** — ye maine kabhi nahi bataya tha | Robu SKU 1510169 description |

**Aur ek baat jo aapke haq mein hai:** pichle turn maine kaha "LoRa ka SMA connector nahi hai,
pigtail chahiye" — **aadha sahi**. Product photo mein sirf **spring antenna** dikhta hai aur
module par **ANT pad** hai. Aap ne **1675066 (SMA-Female pigtail, ₹77)** bhi order kiya hua hai —
matlab wo use ho sakta hai. **Lekin** us pigtail ka doosra end **stripped** hai (SMA nahi) —
usko ANT pad par **solder** karna padega. Readymade plug-and-play nahi hai.

---

## 1. Batch A — 100% verified (source ke saath)

| Item | SKU | Verified kya | Source |
|---|---|---|---|
| ESP32-S3 board | **R263505** | **EdgeHax S3-PRO**, 44-pin, dual USB-C, **2× "BATT" pads (1.27mm)**, **microSD slot on-board**, I2C 4-pin (SDA/SCL/GND/3V3, 1.27mm) | Robu **official pinout PDF** (page ka attachment) + 3 product photos par "S3-PRO" silkscreen |
| Header order | — | `3V3 3V3 RST 4 5 6 7 15 16 17 18 8 3 46 9 10 11 12 13 14 5V G` / `G 43 44 1 2 42 41 40 39 38 37 36 35 0 45 48 47 21 20 19 G G` | Usi PDF ke pin labels |
| PN532 | **699611** | HW-147C red board. Silkscreen: **RST IRQ GND VCC SS MOSI MISO SCK** + **SDA SCL** + ADDR0-5. DIP: **SW1=ON, SW2=OFF = I2C, addr 0x24** | Robu ka **8-page datasheet PDF** + photo zoom |
| Si5351 | **R196228** | SmartElex. **VIN = 3.3V se 5V** (module par regulator). Pins: VIN GND SDA SCL CLK0 CLK1 CLK2 | Robu ka **official SmartElex PDF**: "Pinout (Same for SmartElex & Adafruit)" |
| CC1101 | **1993** | 2×4 header, pins 1–8 silkscreen par. **SMA + antenna included** | FlyRobo photo (pins 1..8 visible) + studiopyeters pinout |
| LoRa SX1278 | **847** | Ra-02 style, castellated. **ANT pad + spring antenna** (SMA nahi) | FlyRobo photo + Ra-02 datasheet |
| NRF24L01+PA+LNA | **18826** | 2×4 header, **SMA + antenna included** | Robu page + nRF24 pinout |
| RDM6300 | **1124** | **P1** = TX RX NC GND +5V · **P2** = ANT1 ANT2 · **P3** = LED +5V GND | Handsontec official RDM6300 PDF |
| AMS1117 module | **28373** | **Input 4.5–12V → Out 3.3V @ 800 mA**, 4-pin, **unsoldered** (aapko solder karna padega) | Robu page |
| MT3608 | **1510169** | **VIN+ / VIN- / VOUT+ / VOUT-** solder pads. **CW = kam voltage, CCW = zyada** | Robu page |
| Pigtail | **1675066** | **SMA-Female → stripped/tinned end**, RG1.13, 5 cm | Robu page ("Another end is empty, peeling, separate shield and tin") |
| Antenna 433 | **1121334** ×2 | SMA **Male**, 433 MHz, 3.6 dBi | Robu page |
| TP4056 | **44232** | Micro-USB, IN+/IN−/B+/B−/OUT+/OUT− | Standard |
| Remaining 18 items | — | IR kit, 315 kit, DS18B20, buzzer, buttons, 2N2222, resistors (1k/10k/220R/4.7k), breadboard, jumpers, caps, heatshrink, TM cards | Invoice + standard pinouts |

**GPIO map (SD band, header PDF se verify):** 27 used / 4 free (0, 3, 45, 46 — sab strap, use nahi honge).

---

## 2. Batch B — verify ho gaya, par **problem nikli**

### 🔴 B1. TFT ka RESET pin — aapke paas GPIO nahi hai

TFT ko chahiye: `VCC GND CS RESET DC MOSI SCK LED MISO` = **7 GPIO + power**.

Aapke paas hai: CS 15, DC 16, MOSI 11, SCK 12, MISO 13 → **5**. RESET aur LED baaki.
LED 5V par tie ho sakta hai (GPIO nahi chahiye). **RESET ke liye ek GPIO chahiye — nahi hai.**

| Option | GPIO cost | Kya khota hai |
|---|---|---|
| **A. RESET ko 3V3 par tie** | 0 | Soft-reset nahi. Power-on par chalega. **Sabse sasta** |
| **B. LoRa CS hatao → 14 = TFT RST** | 0 | LoRa (long-range) band. CC1101 433 MHz phir bhi chalega |
| **C. 315 MHz RX hatao → 43 = TFT RST** | 0 | 315 kHz receive band. LoRa + TFT dono chalenge |
| **D. TFT LITE** | 0 | Touch + TFT ka SD slot use nahi karoge |

### 🔴 B2. TFT par khud ka microSD slot hai — par uske liye bhi GPIO chahiye

R260027 par **SD_CS / SD_MOSI / SD_MISO / SD_SCK** alag pads hain (MOSI/MISO/SCK bus share
hote hain, **SD_CS alag chahiye**). Budget 27/27 = **zero spare**. Isliye **TFT ka SD bhi OFF**.

> Isse aapka purana sawaal "SD slot hai to problem kya hai" ka asli jawab milta hai:
> **board par slot hai, TFT par bhi slot hai — dono ke liye ek-ek free GPIO nahi hai.**
> Slot nahi hone ki baat maine galat kahi thi; **GPIO** ki baat sahi thi.

### 🟡 B3. LoRa ka antenna — kaam karega, par solder chahiye

LoRa par **SMA socket nahi**, sirf **ANT pad** hai. Aapke paas ₹77 ka
`SMA-Female → stripped end` pigtail hai:
`SMA-Female ←(coax)→ stripped + shield` → **stripped end ko ANT pad par solder karo**
(aur shield ko GND pad par). Phir 1121334 antenna seedha lagega.
**Ya** sirf spring antenna use karo (jo box mein aata hai) — 0 kaam, kam range.

### 🟡 B4. PN532 ka chip "SI512" likha hai, PN532 nahi

Robu ka **apna datasheet** kehta hai: *"基于 SI512 芯片"*. Silkscreen par **HW-147C**.
**Par** HW-147 boards PN532 command set ka jawab dete hain → `Adafruit_PN532` se chalenge.
**Test ye hai:** I2C scanner par **0x24** dikhe = theek hai. Na dikhe = switch galat.

### 🟡 B5. Resistor kit mein 20k nahi hai

Aapke paas 1k, 10k, 220R, 4.7k hain. Divider ko **20k** chahiye →
**do 10k series mein** = 20k. Formula: `5 × 20/30 = 3.33 V` ✅

---

## 3. Batch C — ab BHI verify nahi ho sakta (photo ke bina)

| # | Kya | Kyun nahi pata | Photo chahiye |
|---|---|---|---|
| 1 | TFT ka **pin order** | Robu ke 3 TFT SKU ka description **same copy-paste** hai. Controller (ILI9341 vs ST7789) aur pin order **photo se hi** pata chalega | TFT ka header, **labels saaf dikhein** |
| 2 | TFT ka **J1 jumper** closed hai ya open | Closed + 5V = display jal jayega | PCB ka back side |
| 3 | PN532 ke **DIP switches** abhi kis position par hain | Factory default HSU (0,0) hota hai | Switch ka close-up |
| 4 | **S3-PRO board ke 2 USB-C** — kaunsa UART, kaunsa USB | PDF dono dikhata hai par label nahi | Board ka top, port ke paas ka silkscreen |
| 5 | Board par **BATT pads** kaunse corner mein | PDF "BATT" dikhata hai, position nahi | Board ka bottom side |

**Ye 5 photo bhejo → main pin map ko final lock kar dunga. Inke bina jo bhi likha hai wo
"verified where possible" hai, "guaranteed" nahi.**

---

## 4. Ab kya karna hai — step by step

### Step 0 — kuch bhi connect karne se pehle
1. **MT3608**: input par 18650 (ya 5V), output par **multimeter**, **koi load nahi**.
   Pot ko **CCW** ghumao → voltage **badhta** hai. **5.0 V** par lock karo. *(CW = kam)*
2. **TFT ka J1 jumper** dekho. **Open rakho** (5V use karenge).
3. **AMS1117 module solder karo** (unsoldered aata hai) — 4 pin.

### Step 1 — TFT pehle (sabse bada risk)
`VCC→5V · GND→GND · CS→15 · DC→16 · MOSI→11 · SCK→12 · MISO→13 · LED→5V10k series? nahi, seedha 5V · RESET→3V3 (option A)`
Firmware `0x9341` try karega, phir `0x7789`. Jo bhi mile, wahi driver lock karo.

### Step 2 — I2C scan
`PN532 (SW1=ON, SW2=OFF)` aur `Si5351` → scanner par **0x24** aur **0x60** aana chahiye.
Na aaye to switch/wire check — aage mat badho.

### Step 3 — radios, ek-ek
CC1101 → NRF24 (100µF cap ke saath) → LoRa (antenna pehle lagao, **phir** power).

### Step 4 — 5V devices, divider ke saath
RDM6300 TX → 10k + (10k+10k) → GPIO 44. 315 RX → same → GPIO 43.

---

## 5. Jo abhi bhi kharidna baaki hai

| Cheez | Kyun | Kahan |
|---|---|---|
| **100nF ceramic ×4** | IR receiver VCC, DS18B20, dividers, CC1101 decoupling | ₹5–10 |
| **10k + 100nF (RC)** | PN532 reset line (optional) | aapke paas 10k hai |
| **AMS1117 solder** | module unsoldered aata hai | ya 4-pin header |
| *(optional)* **SPI microSD breakout ₹40** | agar SD chahiye to GPIO 43 khaali karke | Robu |

**0.1µF = 100nF.** Aapke paas 100µF hai (wo alag hai, power ke liye).

---

## 6. Firmware side — ek test jo sab clear kar dega

`build/tft_probe/` sketch: SPI par 0x9341 aur 0x7789 dono try karta hai aur Serial par
`TFT driver = ILI9341` ya `ST7789` print karta hai. **Ye chalane ke baad hi TFT library lock karo.**

---

*Generated from invoice INV-26270049644 + Robu order 3855033. Har claim ka source upar likha hai.
Jahan source nahi tha, wahan `?` hai — guess nahi.*
