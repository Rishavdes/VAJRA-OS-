# VAJRA — cart photos ka audit (Gmail, 12 Dec 2026)

Aapne poochha: *"can you see my vajra cart component images from email — what I
sent recently?"*

**Haan.** Gmail mein email mila:
**"vajra robu cart items.pdf"** — 12 Dec 2026, 18:24, aapki hi ID se
`shivangdeshwal521@gmail.com` ko bheja gaya. PDF 19 pages, 18 MB, photos
"Image to PDF Converter" se banayi gayi hain (isliye PDF mein text nahi hai —
sirf photos). Saath mein FlyRobo ka **invoice PDF** bhi workspace mein hai.

Maine saari 19 pages kholi, aur jahan zarurat thi wahan **zoom karke** padha.

---

## 1. Page-by-page: kya mila

| Page | Kya | Photo se verify |
|---|---|---|
| 1 | **ESP32-S3-PRO board, upar se** | `ESP32-S3-WROOM-1` module · 2× USB-C · `RESET` + `BOOT` · `SCL SDA VCC GND` header · microSD slot · AMS1117-type regulator (`1117`) dikh raha hai |
| 2 | **wahi board, neeche se** | `S3-PRO` · `EDX-S3P-V3-0926` · `edgehax.com` · **`BATT`** pads · poore pin labels (`IO1…IO48, 5V, 3V3, GND, RST, TX, RX`) |
| 3 | **2.8" TFT, aage se** | 240×320 panel, `TP408-2.8` ribbon, header ek side |
| 4 | **TFT, peeche se** ⭐ | `2.8" TFT SPI 240×320 V1.2` · `VCC GND CS RESET DC SDI(MOSI) SCK LED SDO(MISO)` · `T_CLK T_CS T_DIN T_DO T_IRQ` · **SD slot** + `SD_CS SD_MOSI SD_MISO SD_SCK` |
| 5 | sensor module + **IR LED** | module par `S` `S` `-` + ek chip — **ye DS18B20-type temperature board lagta hai** (3 pin: S, S, −) |
| 6 | **IR receiver** + IR LED | 3-pin black module, dome = **IR receiver (38 kHz)** |
| 7 | **Si5351A** (SmartElex) | `Si5351A Clock Generator` · `VIN 3V3 GND SCL SDA` + SMA · saath 6-pin header |
| 8 | wahi Si5351 + 6-pin dupont cable | `CLK0 CLK1 CLK2` SMA side |
| 9 | **breadboard 830-point** | standard, power rails dono taraf |
| 10 | **MT3608 boost** (upar se) | `VIN- VIN+ VOUT+ VOUT-` + **MT3608** chip · 22µH inductor |
| 11 | **MT3608** (neeche se) | `MT3608` silkscreen |
| 12 | **TP4056 module** | `IN+ IN- B+ B- OUT+ OUT-` · Type-C · `TP4056` + DW01 protection |
| 13 | **CC1101 board, neeche se** | 8 solder pads, SMA side — plain back, koi silkscreen nahi |
| 14 | **CC1101, upar se** | SMA + 2 header (8+8) — **pure black PCB, pin labels nahi chhape** ⚠️ |
| 15 | **CC1101 + SMA antenna** | dono saath — **antenna included ✅** |
| 16 | **NRF24L01+ PA/LNA** | black PCB + SMA + `CE CSN SCK MOSI MISO IRQ` + `VCC GND` labels **silkscreen par hain** ✅ |
| 17 | **PN532 (HW-147C) + card + fob** | red board, blue keyfob, white card, 2 cables, 2 headers |
| 18 | **PN532, neeche se** | `HW-147C V0.0.1` · DIP switch (`1 2`, `HSU I2C SPI`) · pin labels |
| 19 | **PN532, upar se** ⭐ | `SCK MISO MOSI SS VCC GND RST` (upar) + `SDA SCL` + **`ADR0 ADR1`** + `HW-147C` |

---

## 2. 🔎 3 cheezein jo photos se nayi pata chali

### (a) CC1101 par pin labels nahi hain
Page 14 par board ka upar wala hissa **bilkul kaala** hai — `VCC GND ...` kuch
nahi chhapa. Sirf 2×8 pads dikh rahe hain.
**Matlab:** pin order **module ki shape se** decide hoga, silkscreen se nahi.
→ Isliye CC1101 ko **antenna laga ke, 3.3V par, ek-ek karke** test karenge —
aur `VCC`/`GND` **multimeter se pehle confirm** karenge (footprint ke andar
`GND` usually ek kone par hota hai jahan copper pour juda hota hai).
Aapke paas 2 CC1101 hain — **ek ko pehle test karo, doosre ko backup rakho**.

### (b) NRF24 par labels HAIN
Page 16 saaf: `CE CSN SCK MOSI MISO IRQ` + `VCC GND`. Iska matlab wiring
silkscreen dekh ke hi ho jayegi — koi guess nahi.

### (c) TFT ke peeche **do alag header** hain
Page 4 par:
- Display header: `VCC GND CS RESET DC SDI(MOSI) SCK LED SDO(MISO)` — 9 pin
- **Touch header**: `T_CLK T_CS T_DIN T_DO T_IRQ` — 5 pin
- **SD side pads**: `SD_CS SD_MOSI SD_MISO SD_SCK` — 4 pad

Yaani **touch aur SD dono ke pin board par hi nikle hue hain**. Aap sahi the —
ina dono ko Stage 2 mein daalne ki koi wajah nahi thi.

---

## 3. 🔴 Ye cheez abhi bhi verify nahi hui

| Cheez | Kyun nahi hui | Kya chahiye |
|---|---|---|
| **TFT ka `J1` jumper** — closed ya open | Aapki photo mein jumper pads ke upar **glare** hai; solder blob hai ya nahi, saaf nahi dikh raha | **teezi (daylight) mein, flash OFF, board ke bilkul upar se** ek close-up — ya multimeter se: beep mode, dono jumper pads par probe → **beep = closed** |
| **Board ka SD slot ka GPIO mapping** | Manufacturer ne publish nahi kiya | Edgehax se poochho, ya test sketch (dekho `VAJRA_SD_WHICH_SLOT.md`) |
| ~~Board ke `VCC` pad ka voltage~~ | ✅ **CLOSED** — 3.3V confirm (dekho section 6) | — |
| **Robu box ka poora list** | Aapke PDF photo-cart hai; Robu ka 24-item invoice separately verify hua tha | — |

**J1 sabse zaroori hai.** Kyunki:
- J1 **closed** (solder blob) → TFT ke regulator bypass → **sirf 3.3V do**
- J1 **open** → TFT ko **5V do**

Galat diya to backlight/regulator jal sakta hai. Isliye ye ek photo
(ya ek beep test) bacha ke rakhta hai.

---

## 4. Photo se jo galat nikla — aur main theek kar raha hoon

Pichhle jawab mein maine likha tha *"TFT touch + SD card = Stage 2"*.
**Ye galat tha.**
- SD ko **1 pin** chahiye (CS), baaki SPI share — Stage 1 mein **GPIO 43** khaali hai.
- Touch ko bhi **1 pin** chahiye (`T_CS`), baaki share — Stage 1 mein **GPIO 44** khaali hai.

Detail: `VAJRA_SD_WHICH_SLOT.md`.

---

## 6. ✅ Board ka `VCC` pad = **3.3V** (confirm ho gaya)

Do alag sources, dono ek hi jawab:

| Source | Kya likha |
|---|---|
| **Edgehax pinout PDF** (aapke `esp32_pinout.pdf` mein hai) | I2C connector ke 4 pin: `SDA` `SCL` `GND` **`3V3`** |
| **Robu page R263505** (aapne screenshot bheja) | "Operating Voltage: **3.0V – 3.6V (3.3V typical)**" |
| Board ki photo | silkscreen par `VCC`, par PDF par `3V3` — **ek hi pin** |

**Matlab:** I2C header ka `VCC` = **3.3V**, 5V nahi. Ye ESP32-S3 ke GPIO
(3.3V max) ke saath consistent hai — 5V hota to har sensor jal jata.

**Iska seedha fayda:**

| Module | Chahiye | `VCC` pad se chalega? |
|---|---|---|
| PN532 (HW-147C) | 3.3V (5V bhi chalta hai) | ✅ **haan** |
| NRF24L01+ PA/LNA | **sirf 3.3V** | ✅ **haan — aur yahi sahi jagah hai** |
| CC1101 | 1.8–3.6V | ✅ haan |
| Si5351A | VIN 3.3–5V | ✅ haan |

**⚠️ Do cheezein jo ab bhi mana hain:**
- Is `VCC` pad par **5V kabhi nahi** (3.6V max)
- Kisi bhi GPIO par **5V kabhi nahi**
- 5V chahiye to board ke **`5V` pin** se lo (wo USB/MT3608 rail hai)

**Aur ek baat:** board par apna **AMS1117 3.3V regulator** hai (~800 mA).
ESP32 khud ~250 mA leta hai, baaki modules ~300 mA — **total ~550 mA, limit ke andar** ✅

---

## 5. Aage kya karna hai (photo ke hisaab se)

1. **TFT ka J1 close-up** ya beep reading bhejo → power decide ho jayega.
2. **Board ka `VCC` reading** bhejo → I2C header 3.3V hai ya 5V, pata chalega.
3. Uske baad main **wiring map** bana dunga (har wire par naam + colour +
   kahan se kahan), aur Stage 1 ka code.

> In dono ke bina jo wiring main banaunga wo **guess** hoga — aur aapka rule hai
> "0 error, no mistake". Isliye 2 reading, phir 100% pakka plan.
