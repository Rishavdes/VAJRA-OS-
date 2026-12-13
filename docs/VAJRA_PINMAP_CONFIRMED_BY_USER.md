# ✅ PIN MAP **CONFIRMED** — aapki aankhon se

**Date:** 2026-12-13 · **Confirm kiya:** user ne apni board par numbers padh ke

---

## 🔴 Meri 2 galtiyan — aapne pakdi

| Maine (galat) | **Asli board (sahi)** |
|---|---|
| `G, 5V, 3V3, RST...` | **`3V3, 3V3, RST...`** |
| end mein `G, 5V` | **end mein `5V, G`** |

**Mera estimate PDF drawing se tha. Aapki reading board se hai. Board jeeta.** ✅

---

## 🔒 BOTTOM ROW — 22 pin, **left → right** (USB-C right side)

| # | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 |
|---|---|---|---|---|---|---|---|---|
| **Pin** | **3V3** | **3V3** | **RST** | 4 | 5 | 6 | 7 | **15** ⭐ |

| # | 9 | 10 | 11 | 12 | 13 | 14 | 15 | 16 |
|---|---|---|---|---|---|---|---|---|
| **Pin** | **16** ⭐ | 17 | 18 | 8 | 3 | 46 | 9 | 10 |

| # | 17 | 18 | 19 | 20 | 21 | 22 |
|---|---|---|---|---|---|---|
| **Pin** | **11** ⭐ | **12** ⭐ | 13 | 14 | **5V** 🔴 | **G** |

⭐ = 2.8" TFT V1.2 ke pin

---

## ✅ TFT WIRING — **FINAL, CONFIRMED**

| # | **ESP32-S3 (S3-PRO)** | → | **2.8" TFT V1.2** |
|---|---|---|---|
| 1 | **G** (pin 22, aakhri) | → | **GND** |
| 2 | **3V3** (pin 1 ya 2) | → | **VCC** ⚠️ |
| 3 | **3V3** (same rail) | → | **LED** |
| 4 | **3V3** (same rail) | → | **RESET** |
| 5 | **GPIO 15** (pin 8) | → | **CS** |
| 6 | **GPIO 16** (pin 9) | → | **DC** |
| 7 | **GPIO 11** (pin 17) | → | **SDI (MOSI)** |
| 8 | **GPIO 12** (pin 18) | → | **SCK** |

**Koi guess nahi. Aapne padha, main likh raha hoon.** ✅

---

## 🎁 2 `3V3` pin hone ka faayda

Aapke paas **2 `3V3`** hain, toh **2 wire seedha** laga sakte ho:

| TFT pin | Kahan |
|---|---|
| **VCC** | **3V3 pin 1** |
| **RESET** ya **LED** | **3V3 pin 2** |

Teesra wire **red rail** se. **Ya teeno rail se** — jo aasan lage.

---

## 🚨 NAYA KHATRA — `5V` aur `G` bagal-bagal

```
... 13 | 14 | 5V 🔴 | G
              ↑       ↑
           pin 21   pin 22
```

**GND wire lagate waqt ek hole zyada left = 5V par chala jayega = TFT jal jayega.**

> **GND lagane se pehle bolo:** *"ye 22nd hole hai, left wala 21st = 5V hai."*

**Ye poore build ka SIRF EK khatra hai.** Baaki koi galti hardware nahi jala sakti.

---

## ❓ PCB ka jawab — **haan, par ABHI NAHI**

### Aapka sawaal
> *"Kya ESP32 aur TFT PCB board par laga ke jumper se jod sakta hoon?"*

### Jawab: **Haan — par Rule 6 kehta hai pehle breadboard.**

Aapka hi rule: *"Only solder permanently after the whole system works on the breadboard."*

| Abhi PCB kyun nahi | Kyun |
|---|---|
| TFT test nahi hua | driver ILI9341/ST7789 abhi confirm nahi |
| Koi module test nahi hua | PN532, NRF24, Si5351 sab baaki |
| Resistors nahi hain | IR/buzzer/battery ka pin map badal sakta hai |
| Pin map badla to | **desolder** karna padega — board kharab ho sakta hai |
| Multimeter kharab | 3.3V check nahi kar sakte |

**Breadboard = reversible.** Galat wire 30 second mein badal do.
**PCB = permanent.** Galat jagaah → desoldering station chahiye.

### 👉 Sahi order
1. **Breadboard par sab test karo** ← abhi yahan ho
2. Sab kaam kare + 1 hafta chale
3. **Phir** PCB (perfboard ya custom)

---

## 📍 Breadboard par kahan rakhein — `docs/VAJRA_BREADBOARD_LAYOUT.png`

### **ESP32-S3 (S3-PRO)**
- **MB102 ke beech wale channel par AADA rakho**
- **Channel ke dono taraf ek-ek row** — isse koi 2 pin short nahi hote
- **USB-C ports right side** mein rakho (jaisa aapne kaha)

### **2.8" TFT V1.2**
- **Breadboard par MAT rakho** — 50×70 mm hai, sockets dhak jayenge
- **Desk par paas rakho**, **screen aapki taraf**
- Uske header se **8 jumper** nikalenge

### **Red / Blue rails**
- ESP32-S3 **pin 1 ya 2 (3V3)** → **RED rail**
- ESP32-S3 **pin 22 (G)** → **BLUE rail**
- TFT ka **VCC, LED, RESET** → **RED rail** se
- TFT ka **GND** → **BLUE rail** se

---

## 📋 STEPS — exact (module names ke saath)

### STEP 1 — 8 wire jodo (10 min)

1. 🔴 **ESP32-S3 (S3-PRO) se USB cable NIKALO**
2. **ESP32-S3 (S3-PRO)** → **MB102 breadboard** ke channel par aada rakho
3. **2.8" TFT V1.2** → desk par paas, screen aapki taraf
4. **Wire 1:** ESP32-S3 **`G` (pin 22)** → 2.8" TFT **`GND`** *(ground pehle)*
5. **Wire 2:** ESP32-S3 **`3V3` (pin 1)** → **RED rail** → 2.8" TFT **`VCC`**
6. **Wire 3:** **RED rail** → 2.8" TFT **`LED`**
7. **Wire 4:** **RED rail** → 2.8" TFT **`RESET`**
8. **Wire 5:** ESP32-S3 **pin 8 (`15`)** → 2.8" TFT **`CS`**
9. **Wire 6:** ESP32-S3 **pin 9 (`16`)** → 2.8" TFT **`DC`**
10. **Wire 7:** ESP32-S3 **pin 17 (`11`)** → 2.8" TFT **`SDI`**
11. **Wire 8:** ESP32-S3 **pin 18 (`12`)** → 2.8" TFT **`SCK`**
12. **8 wire ek-ek check karo** — koi `5V` (pin 21) par nahi gaya?

### STEP 2 — Confirm karo kuch jala nahi (1 min)

1. **USB wapas lagao**
2. **2.8" TFT V1.2** ki screen **jali**? → Haan = power sahi ✅
3. Kuch **garam** / **jalne ki badbu**? → **turant USB nikaalo**, mujhe batao

### STEP 3 — Test sketch (1 min)

```bash
cd "/run/media/hacker/New Volume/vajra/VAJRA-OS-"
git pull
cd test/tft_test
pio run -e tft-ili9341 -t upload
```

**Dikhna chahiye:** RED → GREEN → BLUE → WHITE → YELLOW → CYAN, har colour par naam.

| Screen par | Matlab | Aage |
|---|---|---|
| Colour + naam | ✅ **sab sahi** | Step 4 — VAJRA menu |
| Backlight jali, kuch nahi | driver galat | `pio run -e tft-st7789 -t upload` |
| **Poori kaali** | wire galat | 8 wire dobara check |
| **Safed** | reset nahi hua | `RESET` wire (RED rail) check |

---

## ❌ Kya NAHI jodna (2.8" TFT V1.2 par)

`SDO (MISO)` · `T_CLK` · `T_CS` · `T_DIN` · `T_DO` · `T_IRQ`
Back par: `SD_CS` · `SD_MOSI` · `SD_MISO` · `SD_SCK`

**10 pin khaali.** Touch baad mein — sirf **1 wire** (`T_CS` → GPIO 2).

---

## 🚫 Resistor ke bina abhi nahi

IR receiver · IR LED · Buzzer · DS18B20 · 18650 voltage · TP4056+MT3608

**Abhi chalta hai:** 2.8" TFT V1.2 · 5 buttons · touch · PN532 NFC · Si5351 · NRF24L01+PA+LNA
