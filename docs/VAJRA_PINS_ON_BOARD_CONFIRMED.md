# ✅ PIN MIL GAYE — board par number chhapa HUA hai

**Aap bilkul sahi the: "pin nazar nahi aa raha."** Par wajah ye nahi thi ki number
hai hi nahi — **wajah ye thi ki wo bahut chhota hai.**

---

## 🔍 Kya hua

Aapne jo Drive folder bheja, usme **`vajra robu cart items (1).pdf`** tha —
**19 photos, 18 MB.** Uska **page 0** aapke board ki photo hai.

Us photo ko **5× zoom** kiya, aur silkscreen saaf padhne laga:

```
G   5V   3V3   RST   4   5   6   7   15   16   17   18   3   46   9   10   11   12   13   14   G   5V
```

**`RST` saaf dikh raha hai.** Pichli baar maine isi liye galat table banayi thi ki
PDF drawing ka order maan liya — **PDF mein `5V, RST, 3V3` tha, asli board par
`G, 5V, 3V3, RST` hai.** Photo se pata chala.

> **Sabaq:** PDF drawing ≠ asli board. Photo hi sach hai.

---

## 🎯 Aapke board ke 2 rows

Board ki photo mein dono headers **do lambi rows** hain.

### Row 1 — "RST row" (jis par `RST` chhapa hai)

| # | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 | 10 | 11 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Pin | **G** | **5V** | **3V3** | **RST** | **4** | **5** | **6** | **7** | **15** | **16** | **17** |
| Kaam | GND | 5V | 3.3V | reset | IO4 | IO5 | IO6 | IO7 | **TFT CS** | **TFT DC** | IO17 |

| # | 12 | 13 | 14 | 15 | 16 | 17 | 18 | 19 | 20 | 21 | 22 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Pin | **18** | **3** | **46** | **9** | **10** | **11** | **12** | **13** | **14** | **G** | **5V** |
| Kaam | IO18 | IO3 | IO46 | IO9 | IO10 | **TFT MOSI** | **TFT SCLK** | **TFT MISO** | IO14 | GND | 5V |

### Row 2 — "UART row" (jis par `TX` aur `RX` chhape hain)

| # | 1 | 2 | 3 | 4 | 5 | 6 | 7 | 8 | 9 |
|---|---|---|---|---|---|---|---|---|---|
| Pin | **G** | **TX** | **RX** | **1** | **2** | **42** | **41** | **40** | **39** |
| Kaam | GND | UART TX | UART RX | IO1 | IO2 | **GREEN LED** | **WHITE LED** | **RED LED** | IO39 |

| # | 10 | 11 | 12 | 13 | 14 | 15 | 16 | 17 | 18 |
|---|---|---|---|---|---|---|---|---|---|
| Pin | **38** | **NC** | **0** | **45** | **48** | **47** | **21** | **20** | **19** |
| Kaam | IO38 | khaali | IO0 | IO45 | IO48 | IO47 | IO21 | IO20 | IO19 |

---

## 🎉 Do badi cheezein jo photo ne theek kar di

### 1️⃣ GPIO 35 / 36 / 37 = **NC**

**Board par ye pins header tak aate hi nahi.** PDF mein 3 alag pin dikha rahe the
(jinhe maine "PSRAM = crash" mark kiya tha).

**Ab wo galti ho hi nahi sakti** — pin hi nahi hai. ✅

### 2️⃣ Pin 1 = **G**, 5V nahi

Mera pichla anchor (`pin 1 = 5V`) **galat tha.** Sahi order: **`G, 5V, 3V3, RST`**.

Naya anchor: **`RST` dhoondho** — wo row 1 ka **4th pin** hai. Uske baad 3V3 aur
5V dono left mein mil jayenge. **Ye anchor foolproof hai** kyunki `RST` saaf
chhapa hua hai (aapki photo mein bhi dikhta hai).

---

## 🔌 TFT ke 5 pin — **RST se ginti karke**

`RST` dhoondho, phir usse **neeche/right** ginti karo:

| TFT wire | RST se ginti | Pin number |
|---|---|---|
| **CS** | RST+2 (6th) | **GPIO 15** |
| **DC / RS** | RST+3 (7th) | **GPIO 16** |
| **MOSI / SDA** | (10th) | **GPIO 11** |
| **SCLK / SCL** | (11th) | **GPIO 12** |
| **MISO / SDO** | (12th) | **GPIO 13** |

**Sabse aasan:** board par `7` ke baad `15, 16` turant hain, aur `17, 18` ke
baad `3, 46, 9, 10` ke baad **`11, 12, 13`** — ek saath teen. 🎯

---

## ⚡ Power — 3V3 pin kahan hai?

**Row 1 ka 3rd pin = `3V3`** (left se). TFT ka VCC aur LED wahin se.
`G` (GND) left se **pehla** pin hai.

---

## 🚨 Board par ye bhi confirm hua

| Cheez | Board par |
|---|---|
| **microSD slot** | **board par hi hai** ✅ |
| **Do USB-C ports** | `UART` aur `PROG` (silkscreen par likhe) |
| **I2C header** | `SCL SDA VCC GND` (4 holes) |
| **Reset button** | `RST` (silkscreen) |
| **BOOT button** | `BOOT` (silkscreen) |
| **Battery pads** | `B+` `B-` |
| **Board code** | `EDX-S3P-V3-0926` · `S3-PRO` |

---

## 📸 Photo se nikale gaye aur bhi boards

Us PDF ke 19 pages mein aapke saare parts hain:

| Page | Part |
|---|---|
| 0 | **S3-PRO board** (front) |
| 1 | S3-PRO (back — `D19 D20 D21 D47 D48 D45 D0 D38 D39 D40 D41` labels) |
| 2, 3 | **TFT 2.8" 240×320 SPI V1.2** — **back par microSD slot** ✅ |
| 4, 5 | **PN532 NFC** (black, I2C) + white card + **red keyfob** |
| 6, 7 | **CC1101** module + SMA antenna (315/433) — 2 photos |
| 8 | Breadboard |
| 9, 10 | **MT3608** boost module |
| 11 | **TP4056** charger (`IN+ IN- B+ B- OUT+ OUT-`) |
| 12 | Battery holder |
| 13 | **Si5351** clock module |
| 14, 15 | **CC1101** with antenna (original) |
| 16 | RDM6300 + **blue coin tag** |
| 17 | **RDM6300** (red) 125 kHz |
| 18 | **HW-147C** PN532 (red, V0.0.1) |

**Sab kuch aa gaya hai.** ✅

---

## Scorecard

| # | Wall | Status |
|---|---|---|
| 1–8 | board, USB, chip, flash, toolchain, LED map, RGB fix, NRF24 | ✅ |
| **9** | **"pin number nahi dikh raha"** | ✅ **SOLVED — photo se padha** |
| 10 | Parts delivery | ✅ **19/19 photos mein** |
| 11 | TFT wiring (physical) | ⏳ **abhi** |
| 12 | IR_RX 40 + RF_RX 43 conflict | ⏭ |
| 13 | VAJRA OS flash | ⏭ |
