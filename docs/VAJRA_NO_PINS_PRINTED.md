# 🔍 "Mujhe pin par number nahi dikh raha" — ye solve ho gaya hai

**Problem:** Board ke header par **koi GPIO number chhapa hi nahi hai.**
Sirf kaale hole hain. Silkscreen par dhoondhne se kuch nahi milega.

**Solution:** Number **ginti se** pata chalega. Edgehax ki apni pinout PDF
mein har pin ka order diya hai — humne use table bana diya, aur ek
**achhe se bada diagram** (`VAJRA_PIN_FINDER.png`) bhi.

---

## 🎯 Do anchors — bas ye pehchano, baaki ginti

### Anchor 1 — TX / RX
Board par **`TX` aur `RX` silkscreen par likha hua hai** (right header, upar).
Wo **right header ke 2nd aur 3rd pin** hain (top se).

### Anchor 2 — 5V / GND
**Left header** mein **pin 1 = `5V`** (sabse upar), aur **aakhri do pin 21 = `5V`, 22 = `GND`**.
Ye dono bhi PDF se verified hain.

> Ye do anchors kaafi hain. Koi bhi pin ginti se pakad sakte ho.

---

## 📋 LEFT HEADER — poora order (top → bottom, 22 pins)

| # | Pin | # | Pin |
|---|---|---|---|
| **1** | **5V** ⚡ | 12 | GPIO 8 |
| **2** | **RST** | 13 | GPIO 3 |
| 3 | **3V3** ⚡ | 14 | GPIO 46 |
| 4 | GPIO 4 | 15 | GPIO 9 |
| 5 | GPIO 5 | 16 | GPIO 10 |
| 6 | GPIO 6 | **17** | **GPIO 11** ← TFT MOSI |
| 7 | GPIO 7 | **18** | **GPIO 12** ← TFT SCLK |
| **8** | **GPIO 15** ← TFT CS | **19** | **GPIO 13** ← TFT MISO |
| **9** | **GPIO 16** ← TFT DC | 20 | GPIO 14 |
| 10 | GPIO 17 | **21** | **5V** ⚡ |
| 11 | GPIO 18 | **22** | **GND** |

### 👉 TFT ke 5 signal pin, ginti se

| TFT wire | Left header pin # |
|---|---|
| MOSI / SDA | **17** |
| SCLK / SCL | **18** |
| MISO / SDO | **19** |
| CS | **8** |
| DC / RS | **9** |

**Bas 8, 9, 17, 18, 19 — yaad rakho.** 🎯

---

## 📋 RIGHT HEADER — poora order (top → bottom, 22 pins)

| # | Pin | # | Pin |
|---|---|---|---|
| **1** | **GND** | 12 | GPIO 36 ⚠️ |
| **2** | **TX** ← anchor | 13 | GPIO 35 ⚠️ |
| **3** | **RX** ← anchor | 14 | GPIO 0 |
| 4 | GPIO 1 | 15 | GPIO 45 |
| 5 | GPIO 2 | 16 | GPIO 48 |
| **6** | **GPIO 42** 🟢 LED | 17 | GPIO 47 |
| **7** | **GPIO 41** ⚪ LED | 18 | GPIO 21 |
| **8** | **GPIO 40** 🔴 LED | 19 | GPIO 20 ⚠️ |
| 9 | GPIO 39 | 20 | GPIO 19 ⚠️ |
| 10 | GPIO 38 | 21 | GND |
| 11 | GPIO 37 ⚠️ | 22 | GND |

**Aapki LEDs: pin 6 = GREEN (42), pin 7 = WHITE (41), pin 8 = RED (40).**
Top se 6, 7, 8 — bas.

---

## 🚨 Ye pin kabhi chhuo mat

| Pin | Kyun |
|---|---|
| **GPIO 35 / 36 / 37** | **PSRAM ke hain** — HIGH karne se board **crash** |
| **GPIO 19 / 20** | native USB D-/D+ — port mar jayega |
| **GPIO 43 / 44** | UART0 console — serial log band |
| **GPIO 0** | BOOT strap — sirf reset ke waqt |
| **GPIO 45 / 46** | strapping — boot ke waqt chhodo |

---

## 🛠️ Hardware trick — number bhoolne ka pakka ilaaj

**TFT 5 wire ke liye 5 kagaz ke chhote tape:** wire par `8`, `9`, `17`, `18`, `19` likh ke chipka do.
Aapke rules mein wire label already hai — isko follow karo. 📝

---

## ⚠️ Ye diagram PDF se banaya gaya hai, haath se nahi

Source: Edgehax ki apni `ESP32 S3 WROOM N16R8 Dev Kit Pinout` PDF
(aapke paas `uploads/esp32_pinout.pdf` mein hai).

**Lekin ek baat:** PDF par tirachha/tedha print **ho sakta hai**. Isliye:

> **Ek baar cross-check karo:** left header ka **pin 1 par `5V` likha hona chahiye**
> (ya board par 5V ka nishaan). Agar wahan 5V hai → **poora table sahi hai.**
> Agar nahi → **photo bhejo, main turant correct kar dunga.**

Aur ek cross-check: **`TX` / `RX` right header ke 2nd/3rd pin par hona chahiye.**

---

## Scorecard

| # | Wall | Status |
|---|---|---|
| 1–8 | board, USB, chip, flash, toolchain, LED map, RGB fix, NRF24 | ✅ |
| **9** | **"pin number nahi dikh raha"** | ✅ **solved — ginti se** |
| 10 | TFT wiring (physical) | ⏳ **abhi** |
| 11 | IR_RX 40 + RF_RX 43 conflict | ⏭ |
| 12 | VAJRA OS flash | ⏭ |
