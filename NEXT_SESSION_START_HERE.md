# 🧠 NEXT_SESSION_START_HERE.md — VAJRA memory card

> **Agar tum AI ho aur naya session start ho raha hai: ye poora file padho, phir user se baat karo.**
> **Agar tum user ho (Rishav): ye file tumhare liye bhi hai — jo bhi ho, status yahan hai.**

**Last updated:** 2026-12-12 · **Repo HEAD:** `fef2d53` · **Netlist:** `0 errors / 0 warnings`

---

## 0. PROGRESS LOG — har turn yahan add hota hai

> **Rule: har chat turn ke baad is file mein ek line add karo. Naya session sabse pehle ye padhega.**

| Date | Kya hua |
|---|---|
| 2026-11-29 | SD correction, component audit, 4K map v4 |
| 2026-11-29 | Invoice se 4 galtiyan pakdi (TFT SKU, RESET, BL, MT3608) — 4K map v5, HEAD `e0756e4` |
| 2026-11-29 | `NEXT_SESSION_START_HERE.md` bana, `build/` exclusion ka pata chala, HEAD `ffa57fe` |
| 2026-11-29 | Stage plan (Robu → Stage 1, FlyRobo → Stage 2), HEAD `ab7070f` |
| 2026-12-12 | **Robu box aa gaya.** Board photo mili → S3-PRO confirm, 4-pin header `SCL SDA VCC GND`, RESET/BOOT buttons. Stage 1 build guide, HEAD `66c0abe` |
| 2026-12-12 | Multimeter guide + **TFT touch/SD correction** (user sahi tha — SD Stage 1 mein chal sakta hai) |
| 2026-12-12 | 🔴 **CORRECTION — main over-claim kar raha tha.** Photo mein sirf **bade labels** padhte hain (`RST`, `TX`, `RX`, `UART`, `PROG`, `BOOT`, `RESET`, `SCL SDA VCC GND`, `B+`, `B-`). **2-digit GPIO numbers NAHI padhte** (~8 px tall hain). Jo "order" maine diya tha wo **PDF se bharा hua estimate** tha, reading nahi |
| 2026-12-12 | ✅ **PANEL A PAKKA (code se):** TFT 11/12/13/15/16, I2C 8/18, CC1101 10/21, nRF24 47/48, LoRa 3/6, RDM 44, BAT 4, IR_TX 1. **3 CONFLICTS:** IR_RX=40 (RED LED), RF_RX=43 (UART0 TX), RDM=44 (UART0 RX), buttons 38-42 |
| 2026-12-12 | 🟢 **13 SPARE PINS:** `5, 6, 7, 9, 14, 17, 2, 33, 34, 45, 46, 21, 48`. **GPIO 35/36/37 = NC** (use nahi ho sakte) |
| 2026-12-12 | 📄 **`docs/VAJRA_PIN_MAP_AND_NEXT.md`** + **`docs/VAJRA_PIN_MAP_HONEST.png`** |
| 2026-12-12 | 🎯 **PIN LABELS BOARD PAR HAIN — bas 4x zoom chahiye.** User ke Drive folder ka `vajra robu cart items (1).pdf` (19 photos, text layer nahi) ka **page 0 = board front**. Native JPEG 3453x1671 ko 5x zoom karke silkscreen padha |
| 2026-12-12 | ✅ **ASLI RST ROW (22 pin):** `G, 5V, 3V3, RST, 4, 5, 6, 7, 15, 16, 17, 18, 3, 46, 9, 10, 11, 12, 13, 14, G, 5V`. **UART ROW (18 pin):** `G, TX, RX, 1, 2, 42, 41, 40, 39, 38, NC, 0, 45, 48, 47, 21, 20, 19` |
| 2026-12-12 | 🔴 **DO CORRECTIONS:** ① **GPIO 35/36/37 header par NAHI hain (NC)** — PSRAM crash risk khatam ② **pin1 = G, 5V nahi** — pichla anchor galat tha. Naya anchor = **`RST` (row 1 ka 4th pin)** |
| 2026-12-12 | 📦 **SAARE PARTS MIL GAYE** (19 pages): board front/back, TFT 2.8" 240x320 SPI V1.2 (back par **microSD slot**), PN532 black+red HW-147C, CC1101 x2 + SMA, breadboard, MT3608, TP4056, battery holder, Si5351, RDM6300 + tags |
| 2026-12-12 | ✅ **"PIN PAR NUMBER NAHI HAI" SOLVED** — Edgehax board ke header par **GPIO number chhapa hi nahi** (sirf kaale hole). `uploads/esp32_pinout.pdf` (pymupdf se nikala) ke order se poora table bana. **`docs/VAJRA_PIN_FINDER.png`** = 2200x1500 diagram, `docs/VAJRA_NO_PINS_PRINTED.md` = dono header ka numbered order |
| 2026-12-12 | 📋 **LEFT header (22):** 1=5V, 2=RST, 3=3V3, **8=GPIO15(CS), 9=GPIO16(DC), 17=GPIO11(MOSI), 18=GPIO12(SCLK), 19=GPIO13(MISO)**, 21=5V, 22=GND. **RIGHT (22):** 1=GND, **2=TX, 3=RX (anchor)**, 6=42, 7=41, 8=40, 21/22=GND. **35/36/37 = PSRAM = crash** |
| 2026-12-12 | ⚠️ **BOARD KI PHOTO UPLOADS MEIN NAHI HAI** — `IMG_20261212_195957.jpg` = MAS830 multimeter, `IMG_20261130_160111.JPG` = signature. Pin-order **PDF se** nikala, board photo se cross-check **pending** |
| 2026-12-12 | ✅ **FLASH v3 SUCCESS in 43.40 s** (pehla 1582 s tha — HDD fix proven, 36× tez) |
| 2026-12-12 | 📄 **`docs/VAJRA_TFT_WIRING_NEXT.md`** = agla wall, wire-by-wire; `test/tft_test/` = 2 env (`tft-ili9341` pehle, `tft-st7789` fallback) |
| 2026-12-12 | ⚠️ **NAYA CONFLICT detected:** repo `IR_RX=40` par **RED LED** hai (aaj confirm), aur `RF_RX=43`/`RDM6300=44` = **UART0 console pins**. VAJRA OS flash se pehle resolve karna hai |
| 2026-12-12 | ✅ **LED MAP CONFIRMED** — PWR=BLUE(fixed), **40=RED, 41=WHITE, 42=GREEN**. Manufacturer ke LED sample mein bhi sirf `LED1 40 / LED2 41 / LED3 42`. **KOI WS2812/RGB LED NAHI** |
| 2026-12-12 | 🔴 **CORRECTION: "rainbow = WS2812 GPIO 48" GALAT tha.** Rainbow = wahi 3 LED (40/41/42) tezi se cycle. **GPIO 48 FREE hai — NRF24_CE conflict khatam, pin map jaisa hai waisa valid** |
| 2026-12-12 | 🟢 **WALL #1 CLOSED** — `esptool --no-stub flash_id`: ESP32-S3 QFN56 rev v0.2, PSRAM 8MB, **flash 16MB**, 40MHz, MAC `b8:1f:3f:db:34:3c`, port `/dev/ttyUSB0` (CH340). Kali ka apt esptool adhoora hai (stub json gayab) — **PIO apna esptool laata hai, isliye fix zaroori nahi** |
| 2026-12-12 | 🔧 **User OS = KALI LINUX** (Windows nahi!) — sab instructions Linux ke hisaab se do. Cable = original data cable. Board par **6 LED** (sheet par 3). Data test guide: `docs/VAJRA_KALI_DATA_TEST.md` |
| 2026-12-12 | 🎉 **BOARD ZINDA** — user ne USB lagaya, LED rainbow + blink. Power ✅, data ❓ (COM port abhi confirm nahi). Board par pehle se firmware hai (Robu ne "TESTED OK" sticker lagaya tha) |
| 2026-12-12 | 🔴 **Meter DEAD** (fault report) → 7 walls ka audit `docs/VAJRA_WALLS.md`. Asli rukawat = **board kabhi ON hi nahi hua**. USB cable + 30 min software |
| 2026-12-12 | ✅ **Board `VCC` = 3.3V CONFIRMED** (Edgehax pinout PDF ka `3V3` + Robu R263505 page). Measurement #4 drop |
| 2026-12-12 | ⚠️ **Meter fault report** — 200k par `1`/no beep, 10A+200 par beep. `docs/VAJRA_METER_FAULT_DIAGNOSIS.md` |
| 2026-12-12 | ⚠️ **Workspace se PNG gayab ho gaya** — GitHub se `git clone` karke wapas laaya. Rule: koi bhi file missing mile to pehle repo se restore karo, regenerate mat karo |
| 2026-12-12 | **Meter confirm: UNITY MAS830L** (clone of Mastech MAS830L). Annotated chart `docs/VAJRA_MAS830L.png`, steps `docs/VAJRA_METER_MAS830L_STEPS.md`. **Gmail se 19-page cart PDF mila** → `docs/VAJRA_CART_PHOTO_AUDIT.md`. **SD decision** `docs/VAJRA_SD_WHICH_SLOT.md` |

---

### ✅ UPDATE (2026-12-12, late) — meter, cart photos, SD decision

**(a) Meter:** user ka meter **UNITY MAS830L** hai — Mastech MAS830L ka clone,
wahi dial aur wahi 2000-count display. Chart `docs/VAJRA_MAS830L.png` par user
ki **apni photo** ke upar 1–8 number lage hain (200 px grid se coordinates
verify kiye). Steps: `docs/VAJRA_METER_MAS830L_STEPS.md`.

Meter ke sach jo yaad rakhne hain:
- Dial ke 3 block VAJRA mein **kabhi nahi**: `A⎓` (current), `V~` (AC), `10 A` socket.
- Sirf 2 position: **`V⎓` → 20** (volt) aur **Ω/beep block** (beep).
- `10 A` socket mein **fuse nahi hota** — wahan probe lagana = meter ke andar short.
- MAS830L ka beep threshold **~70 Ω** (manual: 70±30 Ω).
- Beep symbol ki position us photo par **glare ke neeche** hai — chart par
  "ohl + beep block" box hai; user dial ghumate hue `🔊`/Ω dhoondh lega.

**(b) Gmail — cart photos mil gayi.** Email **"vajra robu cart items.pdf"**
(12 Dec 2026 18:24, 19 page, 18 MB, photo-only PDF). Poore audit:
`docs/VAJRA_CART_PHOTO_AUDIT.md`. Photo se naye facts:
- **CC1101 par pin labels nahi chhape** (page 14) → pin order board ki shape se, guess nahi
- **NRF24 par labels HAIN** (`CE CSN SCK MOSI MISO IRQ`, `VCC GND`) ✅
- **TFT ke peeche 2 header + 4 SD pad** — touch (`T_CLK T_CS T_DIN T_DO T_IRQ`)
  aur SD (`SD_CS SD_MOSI SD_MISO SD_SCK`) dono ke pin board par nikle hue hain
- **TFT ka `J1` jumper abhi bhi UNVERIFIED** — photo mein glare, solder blob dikhta nahi
- PN532 = **HW-147C V0.0.1**, DIP switch + `ADR0 ADR1`, card + fob box mein hain

**(c) SD — final decision.** User ne poochha "SD board ke slot par kyun nahi".
Sach: **board ka slot GPIO mapping public nahi hai** (Edgehax pinout sheet,
GitHub repo, Robu page — teeno mein nahi). Isliye:
- **Aaj ka raasta:** TFT ke peeche wala slot (mapping silkscreen se known) —
  `SD_CS = GPIO 43`, `MOSI 11 / SCK 12 / MISO 13` share. Touch → `T_CS = GPIO 44`.
- **Board ka slot:** Option C = Edgehax se schematic maango; Option B = test sketch
  (4 candidate sets, sirf board + USB laga ke). Detail: `docs/VAJRA_SD_WHICH_SLOT.md`.

**Nayi files is turn:** `docs/VAJRA_METER_MAS830L_STEPS.md`,
`docs/VAJRA_MAS830L.png`, `build/make_meter_mas830l.py`,
`docs/VAJRA_CART_PHOTO_AUDIT.md`, `docs/VAJRA_SD_WHICH_SLOT.md`

---

## 1. TL;DR — ek line mein

VAJRA ek **handheld ESP32-S3 device** hai (Flipper Zero jaisa + 3 extra cheez).
Saara hardware **order ho chuka hai** (₹5,043.91). Main kaam ab **pin map ko 100% verified
banana** hai. **27 GPIO used / 0 spare** — budget full. Agla step: **user 5 photo bhejega**,
phir main pin map final lock karunga.

---

## 2. State — exactly kahan hain abhi

| Cheez | Status |
|---|---|
| Hardware order | ✅ **Done** — Robu #3855033 (24 items) + FlyRobo #1128575 (12 items) |
| Delivery | 🚚 Shipped (Bluedart 77347509061, dispatched 09-12-2026) |
| Pin map | ✅ 27/27 GPIO, validator clean — **par 5 photo par depend karta hai** |
| 4K wiring map | ✅ `docs/VAJRA_WIRING_4K.png` (v5) |
| Firmware | ✅ builds (Bruce fork) |
| **Ruki hui cheez** | 🟢 board zinda — ab **PlatformIO + LED scan** (`test/led_scan/`) |
| **Stage plan** | ✅ `docs/VAJRA_STAGE_PLAN.md` — Robu box se **Stage 1 shuru ho sakta hai** |

### ✅ UPDATE (2026-12-12) — board photo se confirm

User ne board ki top photo bheji (PDF screenshot). Confirm hua:

| Cheez | Status |
|---|---|
| ESP32-S3-WROOM-1 module | ✅ silkscreen par saaf |
| 2× USB-C | ✅ |
| **RESET + BOOT** buttons | ✅ dono physical |
| **4-pin header** | ✅ label **`SCL SDA VCC GND`** = I2C connector |
| SD slot board par | ✅ |
| BATT pads | ⚠️ photo mein nahi dikhe — **bottom photo chahiye** |
| **`VCC` pad ka voltage** | ✅ **3.3V — CONFIRMED** (pinout PDF `3V3` + Robu page 3.0–3.6V) |

**Nayi files is turn:**
- `docs/VAJRA_STAGE1_BUILD.md` — step-by-step, 4 rules = 4 checks
- `docs/VAJRA_MULTIMETER_HOWTO.md` + `.png` — multimeter zero se
- `docs/VAJRA_TFT_AND_SD_TRUTH.md` — **SD aur touch Stage 1 mein chal sakte hain**

### 🔴 CORRECTION (2026-12-12) — SD/touch par main galat tha

Maine "TFT touch + SD = Stage 2" likha tha. **Galat.** Wajah slot nahi thi, **wire (CS pin)** thi.
Stage 1 mein **8 GPIO khaali** hain → **SD aur touch dono aaj chal sakte hain.**

| Cheez | Stage 1 | Kyun |
|---|---|---|
| SD (TFT slot) | ✅ chal sakta hai | sirf 1 CS pin chahiye (GPIO 43 khaali) |
| TFT touch | ✅ chal sakta hai | sirf `T_CS` naya; `T_CLK/T_DIN/T_DO` SPI share |

### ✅ UPDATE (2026-11-29) — Robu box aa gaya

Robu ka parcel mil gaya hai. **Stage 1 (Robu-only) aaj hi shuru ho sakta hai** —
poora plan `docs/VAJRA_STAGE_PLAN.md` mein. Short version:

| | GPIO |
|---|---|
| **Stage 1** (Robu: ESP32 + TFT + PN532 + Si5351 + NRF24 + IR + 5 buttons + battery) | **18 / 27** |
| **Stage 2** (FlyRobo: CC1101 + LoRa + 315 RX + RDM6300 + rocker + DS18B20) | **+8 = 27** full |

**Stage 1 mein TFT ka RESET problem KHATAM** — GPIO 14 free hai (LoRa abhi nahi hai).

⚠️ **Robu box mein ek bhi resistor nahi hai.** Isliye Stage 1 mein buzzer, DS18B20,
aur dono 5V dividers **skip** — wo Stage 2 ka kaam hai.

### ⏸ BLOCKER — yahi ruka hai
User **5 photo** bhejega (parcel aane ke baad). Uske bina main aage na badhna — warna wahi
galti hogi jo pichhle 9 turn mein hui.

**Photos chahiye** (detail: `docs/VAJRA_PHOTO_CHECKLIST.md`):
1. TFT ka 14-pin header (labels saaf)
2. TFT ka back side (**J1 jumper** + controller chip)
3. PN532 DIP switch close-up
4. S3-PRO board TOP
5. S3-PRO board BOTTOM

**Photo aane ke baad karne wale kaam:**
1. Har pin ka asli naam netlist mein lock
2. TFT driver final (ILI9341 vs ST7789) — `build/tft_probe/` sketch se
3. RESET + BL ka faisla — kaunsa GPIO kaatna hai
4. Naya 4K map — **zero `?`**
5. `validate_netlist.py` → 0 errors → GitHub + Drive push

---

## 3. Sabse zaroori niyam (inhe tod kar main galti kiya tha)

### 🔴 Rule 1 — Page mat padho, **PDF + photo** padho
Robu ke **3 alag TFT SKU** ka description **same copy-paste** hai. Page dekh ke controller
ka pata nahi chalta. **PDF aur photo hi sach bolte hain.**

### 🔴 Rule 2 — User ka observation > mera assumption
Do baar hua: (a) "board par SD slot nahi hai" — **slot tha**, (b) cart ka product — **user sahi tha.**

### 🔴 Rule 3 — `?` likho, guess mat karo
Jahan source nahi hai wahan `?` + "photo chahiye". Chup-chaap guess karna = yahi 9 turn ka
sabab bana.

### 🔴 Rule 4 — Ek jagah badlo to doosri jagah bhi
`.ini` mein pin badla aur `interface.cpp` mein nahi = silent mismatch.

### 🔴 Rule 5 — Har badlav ke baad `python3 build/validate_netlist.py`

---

## 4. Board — jo asli mein hai

**EdgeHax S3-PRO**, ESP32-S3-WROOM-1 **N16R8** · Robu **R263505** · ₹849

**Robu ke official pinout PDF se verified:**
- **44 pin** (22 + 22), **2× USB-C**, dual USB
- **BATT pads** — 2 pin, 1.27 mm pitch (18650 connector ke liye)
- **microSD slot on-board** (64 GB tak)
- **I2C 4-pin** connector (SDA/SCL/GND/3V3, 1.27 mm)

### Header order (ASLI)
```
J1: 3V3 3V3 RST 4 5 6 7 15 16 17 18 8 3 46 9 10 11 12 13 14 5V G
J3: G 43 44 1 2 42 41 40 39 38 37 36 35 0 45 48 47 21 20 19 G G
```

### KABHI NAHI
| Pin | Kyun |
|---|---|
| 35 / 36 / 37 | Octal PSRAM — chhuo to boot crash |
| 19 / 20 | Native USB |
| 45 | VDD_SPI strap |
| 0 | Onboard BOOT button |
| 26–32 | Board par broken out hi nahi |

**Analog SIRF GPIO 1–10 (ADC1)** — ADC2 Wi-Fi ON hone par mar jaata hai.

---

## 5. Pin map (current, SD OFF)

```
4 = BATT_ADC      5 = ROCKER_Y      6 = LORA_DIO0    7 = BTN_NEXT
15 = CS_TFT       16 = TFT_DC       17 = BTN_PREV    18 = I2C_SCL
8 = I2C_SDA       9 = ROCKER_X      10 = CS_CC1101   11 = MOSI
12 = SCK          13 = MISO         14 = CS_LORA     21 = CC1101_GDO0
40 = IR_RX        1 = IR_TX         41 = BTN_SEL     42 = BUZZER
39 = BTN_DOWN     38 = BTN_UP       44 = RDM_RX      43 = RF315_RX
2 = ONEWIRE       47 = CS_NRF24     48 = NRF24_CE
```
**NC:** TFT RST/LED (conflict — neeche dekho) · PN532 RSTO+IRQ · LoRa RST · CC1101 GDO2

---

## 6. Jo abhi BHI khula hai (yahi agla kaam)

### 🔴 TFT ke 3 conflicts — **user ka faisla chahiye**

| Problem | Detail |
|---|---|
| **RESET** | TFT ko GPIO chahiye. GPIO 14 = LoRa NSS. **Free GPIO zero.** |
| **LED/BL** | 30–100 mA leta hai. 3V3 rail par daalna = ESP32 boot crash. **5V par jaana chahiye.** |
| **TFT ka SD slot** | Alag `SD_CS` chahiye = aur ek GPIO. Nahi hai. |

**Options (user chunega):**
| Option | Cost | Kya khota hai |
|---|---|---|
| A. RESET → 3V3 tie | 0 | Soft-reset nahi |
| B. LoRa hatao → 14 = TFT RST | 0 | LoRa band |
| C. 315 RX hatao → 43 = TFT RST | 0 | 315 MHz band |
| **D. TFT LITE** (SD + touch nahi) | 0 | **Recommended** |

### 🟡 Baaki khuli cheezein
- **LoRa ANT pad** — SMA socket nahi. ₹77 pigtail (1675066) ka stripped end **solder** karna hai
- **PN532** — chip "Si512" hai (PN532 nahi), par `Adafruit_PN532` se chalega. Test = I2C par **0x24**
- **PN532 DIP** = **SW1 ON, SW2 OFF** (I2C mode)
- **MT3608** — factory se 28V tak. **CCW = zyada voltage (ulta!)**. Pehle 5.0V set karo, load nahi
- **AMS1117 module** — **unsoldered** aata hai
- **Resistor kit mein 20k nahi** → 2× 10k series
- **100nF ceramic ×4** kharidna baaki

---

## 7. Power tree

```
18650 (2000 mAh) → TP4056 → slide switch → MT3608 (5.0V SET) → 5V rail
                                                  ↓
                                          AMS1117-3.3  → 3V3 rail (1.15 A)
```
3.3 V ≈ 1.15 A · 5 V ≈ 0.35 A · total ≈ 2.29 W → **~3.2 h**

---

## 8. Files — kahan kya hai

| File | Kya |
|---|---|
| **`NEXT_SESSION_START_HERE.md`** | ⭐ **yehi file** — memory card |
| `build/netlist.py` | ⭐ **source of truth** — PINS, ADC, BUTTONS, TIED, DIVIDERS, TFT_TRUTH/CONFLICTS/OPTIONS, PN532_TRUTH, SI5351_TRUTH, RF_TRUTH, SD_* |
| `build/validate_netlist.py` | 0 errors / 0 warnings |
| `build/make_wiring_4k.py` | 4K map builder → `docs/VAJRA_WIRING_4K.svg/.png` |
| `build/tft_probe/` | ILI9341 vs ST7789 detect sketch |
| `build/sd_scan/` | SD pin finder (safe) |
| `docs/VAJRA_VERIFIED_FROM_INVOICE.md` | ⭐ har SKU + source + meri 4 galtiyan |
| `docs/VAJRA_PHOTO_CHECKLIST.md` | ⭐ 5 photo + 3 safety checks |
| `docs/VAJRA_COMPONENT_AUDIT.md` | 19 items, confidence + risk |
| `docs/VAJRA_SD_CARD_EXPLAINED.md` | SD ka sach |
| `docs/VAJRA_PIN_LIMIT_EXPLAINED.md` | GPIO budget |
| `docs/VAJRA_PIN_BUDGET_LOCKED.md` | ⚠️ **STALE** — update karna hai |

### ⚠️ IMPORTANT — `build/` folder workspace se GAYAB ho jaata hai

Workspace snapshots **`build/` naam ka folder exclude** karte hain. Isliye `build/netlist.py`
naye session mein nahi milega. **Restore karne ka tarika:**

```bash
cd /home/user && rm -rf vajra-os
git clone https://github.com/Rishavdes/VAJRA-OS-.git vajra-os
# ab build/ wapas aa jayega (GitHub par safe hai)
```

`docs/`, `README.md`, aur ye file **persist hote hain** — sirf `build/` chhoot jaata hai.

**Build command:** `cd build && python3 make_wiring_4k.py` → phir
`python3 -c "import cairosvg; cairosvg.svg2png(url='../docs/VAJRA_WIRING_4K.svg', write_to='../docs/VAJRA_WIRING_4K.png', output_width=3840)"`
*(cairosvg by default installed nahi hota — `pip install cairosvg`)*

---

## 9. Meri 4 galtiyan jo dobara nahi karni

| # | Galat | Sahi |
|---|---|---|
| 1 | TFT "ST7789" | **R260027 "V1.2"** = ILI9341. ST7789 = SKU 62026 @₹1049 (jo kharida nahi) |
| 2 | "TFT RESET 3V3 par tied" | **Tied nahi hota** — GPIO chahiye, free nahi hai |
| 3 | "TFT BL 3V3 par tied" | **30–100 mA** — 5V par jaana chahiye |
| 4 | "MT3608 ko voltage **badhane** ke liye ghumao" | **CCW = zyada**, CW = kam |

**Aur ek:** maine kaha "SD slot nahi hai" — **tha.** User sahi tha.

---

## 10. Naye session ke liye — pehla message kaisa ho

Agar user sirf "continue" ya "kya kar rahe the" bole, to **ye padho aur seedha ye poocho:**

> "Photo aa gayi? Agar haan, 1-5 bhejo. Agar nahi, to kya main TFT ke 4 options
> (A/B/C/D) mein se ek final kar doon taaki map lock ho jaye?"

**Kabhi bhi ye mat karna:**
- ❌ Bina photo ke pin map "final" bolna
- ❌ Product page padh ke pinout confirm karna
- ❌ GPIO budget check kiye bina naya pin assign karna
- ❌ "Sab 100% verified hai" bolna — jab tak photo na aaye

---

## 11. Next actions — priority order

| # | Kaam | Kaun |
|---|---|---|
| 1 | 5 photo bhejna | **User** |
| 2 | TFT ke 4 options mein se ek chunna (A/B/C/D) | **User** |
| 3 | Photos ke hisaab se netlist lock | AI |
| 4 | `tft_probe` sketch chala kar driver confirm | User (board aane par) |
| 5 | Naya 4K map, zero `?` | AI |
| 6 | `VAJRA_PIN_BUDGET_LOCKED.md` update (stale hai) | AI |
| 7 | 100nF ×4 kharidna | User |

---

**GitHub:** `Rishavdes/VAJRA-OS-` · `main` · **HEAD `e0756e4`**
**Drive:** file `1UJ6xhVTIHOvsDAmsYb0luk7wfOqKXIfs` (folder)
