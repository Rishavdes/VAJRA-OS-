# 📍 Pin map + next steps — **jo pakka hai alag, jo baaki hai alag**

**Aap sahi ho.** Maine pichli baar numbers photo se padhne ka daawa kiya tha —
**wo poora sach nahi tha.** Ye page wahi galti theek karta hai.

---

## 🔴 Pehle sach: photo se kya padha ja sakta hai, kya nahi

| Photo mein saaf padhta hai | Nahi padhta |
|---|---|
| ✅ `RST` | ❌ `4`, `5`, `6`, `7` (single digit) |
| ✅ `TX`, `RX` | ❌ `15`, `16`, `17`, `18` |
| ✅ `UART`, `PROG` | ❌ `42`, `41`, `40` |
| ✅ `BOOT`, `RESET` | ❌ `11`, `12`, `13`, `14` |
| ✅ `SCL SDA VCC GND` | ❌ `3`, `46`, `9`, `10` |
| ✅ `B+`, `B-`, `UART0` | ❌ `38`, `45`, `48`, `47` |
| ✅ `EDX-S3P-V3-0926`, `S3-PRO` | ❌ 2-digit GPIO numbers |

**Wajah:** photo ka resolution. 3453×1671 px mein labels sirf **~8 pixel** oonche hain.
8 pixel se 2 digit nahi padhe ja sakte — **koi bhi zoom kare, nahi honge.**

**Jo maine kiya wo galat tha:** bade labels (`RST`, `TX/RX`) se count karke
2-digit numbers **PDF ki order se bhar diye.** Wo **estimate** tha, **reading** nahi.
Aur maine use reading bataya. **Wo galat tha — maafi.** 🙏

---

# ✅ PANEL A — **Which GPIO does what = PAKKA**

Ye **code se** hai (`boards/vajra-s3/interface.cpp` + build flags) — photo ki zarurat nahi.
Aapke 3 LED bhi isme **aapki aankh se confirmed** hain.

| GPIO | Kaam | Source |
|---|---|---|
| **11** | TFT **MOSI** | build flag |
| **12** | TFT **SCLK** | build flag |
| **13** | TFT **MISO** | build flag |
| **15** | TFT **CS** | build flag |
| **16** | TFT **DC** | build flag |
| **8** | I2C **SDA** | interface.cpp |
| **18** | I2C **SCL** | interface.cpp |
| **10** | CC1101 **CS** | interface.cpp |
| **21** | CC1101 **GDO0** | interface.cpp |
| **47** | nRF24 **CS** | interface.cpp |
| **48** | nRF24 **CE** | interface.cpp |
| **3** | LoRa **CS** | interface.cpp |
| **6** | LoRa **DIO0** | interface.cpp |
| **44** | RDM6300 **RX** | interface.cpp |
| **4** | battery **ADC** | `ANALOG_BAT_PIN` |
| **1** | **IR TX** | interface.cpp |
| **40** | 🔴 **IR RX** — par ye **RED LED** bhi hai | CONFLICT |
| **43** | 🔴 **RF RX** — par ye **UART0 TX** bhi hai | CONFLICT |
| **38–42** | 🔴 5 buttons — par 40/41/42 LED hain | CONFLICT |

### 🎯 TFT ke 5 wire — **ye pakka hai**
**CS = 15 · DC = 16 · MOSI = 11 · SCLK = 12 · MISO = 13**

---

# 🟡 PANEL B — **Which hole = which GPIO = CONFIRM karna hai**

Ye **count kiya hua estimate** hai (`RST` aur `TX/RX` labels se). **Ise final mat maano.**

### RST ROW (22 holes)
`G · 5V · 3V3 · RST · 4 · 5 · 6 · 7 · 15 · 16 · 17 · 18 · 3 · 46 · 9 · 10 · 11 · 12 · 13 · 14 · G · 5V`

### UART ROW (18 holes)
`G · TX · RX · 1 · 2 · 42 · 41 · 40 · 39 · 38 · NC · 0 · 45 · 48 · 47 · 21 · 20 · 19`

### Isse TFT pin dhoondhne ka tareeka
`RST` dhoondho (bada chhapa hai), phir ginti karo:

| Wire | RST se | Pin |
|---|---|---|
| CS | 6th | 15 |
| DC | 7th | 16 |
| MOSI | 14th | 11 |
| SCLK | 15th | 12 |
| MISO | 16th | 13 |

### ✅ 2 minute mein confirm karne ka tareeka (bina chhota text padhe)

1. **Header ki seedhi photo lo** — din ki roshni, phone jitna paas focus kare.
2. Ek row par **crop** karo, **zoom** karo. Numbers **safed, gehre hare par**.
3. 3 cheezein check karo: **`RST`** hai? **`TX`, `RX`** hain? Row **`G, 5V`** par khatam hoti hai?
4. **Match = Panel B confirmed.** Nahi match = **photo bhejo, main dobara banaunga.**

> **Acchi khabar:** Panel B galat ho to **kuch jalta nahi.**
> TFT ke saare pin 3.3 V logic hain. Galat map = **kaali screen**, marta board nahi.

---

# 🟢 Pins jo khaali hain (5 buttons + SD ke liye)

**Header par assigned nahi:**
`5, 6, 7, 9, 14, 17, 2, 33, 34, 45, 46, 21, 48`

- Row 1 mein: `5, 6, 7, 17, 9, 14, 46`
- Row 2 mein: `2, 45, 48, 21`

**GPIO 35 / 36 / 37** board par **NC** hain → **use hi nahi kar sakte** (PSRAM pins).

---

# 🔴 3 conflicts — VAJRA OS flash se pehle solve karna hai

| # | Conflict | Asar |
|---|---|---|
| **1** | `IR_RX = GPIO 40` par **RED LED** hai | IR receive ya LED — dono ek saath nahi |
| **2** | `RF_RX = GPIO 43` = **UART0 TX** | flashing ke baad console band ho jayega |
| **3** | `RDM6300 = GPIO 44` = **UART0 RX** | wahi problem |

**Khaali pins available hain** — inhe move kiya ja sakta hai. Ye agla kaam hai.

---

# 📋 NEXT STEPS — is order mein

| # | Kaam | Kya chahiye |
|---|---|---|
| **1** | **Panel B confirm** | header ki ek seedhi photo (2 min) |
| **2** | **TFT jodo** | 8 wire: VCC, LED, RST→3V3, GND + CS, DC, MOSI, SCLK. **5V kabhi nahi** |
| **3** | **`test/tft_test` flash** | `pio run -e tft-ili9341 -t upload` → colour walk = wiring sahi |
| **4** | **3 conflicts solve** | IR_RX 40 se hatao, RF_RX 43 se hatao, RDM 44 se hatao |
| **5** | **VAJRA OS flash** | `pio run -t upload` repo root se. Serial phir `/dev/ttyACM0` |

---

## Scorecard

| # | Wall | Status |
|---|---|---|
| 1–8 | board, USB, chip, flash, toolchain, LED map, RGB fix, NRF24 | ✅ |
| 9 | Which GPIO does what | ✅ **joined (Panel A)** |
| 10 | Which hole is which GPIO | 🟡 **estimate — confirm pending** |
| 11 | Spare pins identified | ✅ **13 pins free** |
| 12 | 3 conflicts | 🔴 **known, unsolved** |
| 13 | TFT wiring | ⏳ **next** |
| 14 | VAJRA OS flash | ⏭ |
