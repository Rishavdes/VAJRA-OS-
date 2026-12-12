# VAJRA — SD card: kaunsa slot, kaunse pin (FINAL)

Aapne poochha: *"you think TFT have SD card so add on it is wrong because ESP32
have SD slot and we want add SD card on it."*

**Aap sahi ho. SD card board ke slot par lagana hai, TFT ke peeche wale par nahi.**
Ye file usi ka final, honest jawab hai.

---

## 1. Photo se kya pata chala

Aapke Gmail (12 Dec 2026) ke cart photos mein board ki **dono side** saaf hain:

| Photo | Kya dikha |
|---|---|
| Board, upar se | `ESP32-S3-WROOM-1` module · **2× USB-C** · `RESET` + `BOOT` button · `SCL SDA VCC GND` 4-pin header · **microSD slot** ek chhote steel cage mein |
| Board, neeche se | silkscreen `S3-PRO` · `EDX-S3P-V3-0926` · `edgehax.com` · **`BATT`** (battery pads) · saare pin labels (`IO1`…`IO48`, `5V`, `3V3`, `GND`, `RST`, `TX`, `RX`) |
| TFT, peeche se | `2.8" TFT SPI 240x320 V1.2` · `VCC GND CS RESET DC SDI(MOSI) SCK LED SDO(MISO)` · **doosra header** `T_CLK T_CS T_DIN T_DO T_IRQ` · **SD slot** + `SD_CS SD_MOSI SD_MISO SD_SCK` |

Toh **do slots** hain — board par bhi, TFT par bhi. Aap board wala use karna chahte ho. ✅

---

## 2. 🔴 Ek cheez jo main nahi jaanta — aur isliye guess nahi karunga

**Board ka SD slot andar se kaunse GPIO par juda hai — ye public nahi hai.**

Maine check kiya:
- Edgehax ka official pinout sheet (`esp32_pinout.pdf`, aapke paas hai) —
  microSD ki **internal wiring nahi likhi**. Wo sirf ye batata hai ki slot maujood hai.
- Edgehax ka GitHub repo — sirf pinout + LED sample. **Schematic nahi.**
- Robu ka product page — sirf "onboard microSD upto 64GB".

SD card ka kaam karne ke liye **4 pin** chahiye: `CLK`, `CMD` (=MOSI),
`D0` (=MISO), aur `CS`. Ye 4 pins **kis GPIO par gaye hain**, ye batane wala
koi document nahi mila.

**Agar main aaj "GPIO X par laga do" bol doon, aur wo galat hua, to card kaam
nahi karega — ya us pin par jo doosri cheez lagi hogi wo disturb hogi.**
Isliye main **guess nahi karunga** (aapka rule: "never make any mistake").

---

## 3. Toh aaj kya karna hai — 3 option

| # | Option | Kya chahiye | Sach |
|---|---|---|---|
| **A** | **TFT ke peeche wala slot use karo (aaj hi chal jayega)** | `SD_CS` → ek free GPIO. `SD_MOSI/MISO/SCK` → wahi SPI jo display use kar raha hai | ✅ **100% known**. TFT par silkscreen se pins saaf padh rahe hain |
| **B** | Board ka slot, **test karke** pata karo | firmware chale + ek-ek candidate pin try karo | ⚠️ kaam karega, par ek-ek karke try karna padega (1–2 shaam) |
| **C** | Board ka slot, **Edgehax se poochh ke** | ek email: "S3-PRO schematic / microSD GPIO mapping?" | ✅ sabse pakka — wo manufacturer hai |

**Meri salaah: A aaj karo (data bachana zaroori hai), C parallel mein bhej do.
B ki zarurat tabhi padegi jab A ki jagah na mile.**

> **Aur ek baat:** Option A mein bhi card **board ke slot mein hi** lagega nahi —
> TFT ke slot mein lagega. Data wahi save hoga. Bas slot doosra hai.
> Aapko "TFT wala slot" isliye chahiye kyunki uska pin mapping pata hai.

---

## 4. Option A ke exact pin (Stage 1)

Display already in pins par chal raha hai (netlist):

| Signal | GPIO | Kahan |
|---|---|---|
| SPI `MOSI` | **11** | TFT `SDI(MOSI)` + SD `SD_MOSI` — dono saath |
| SPI `SCK` | **12** | TFT `SCK` + SD `SD_SCK` |
| SPI `MISO` | **13** | TFT `SDO(MISO)` + SD `SD_MISO` |
| **`SD_CS`** | **43** | SD `SD_CS` — **ek hi naya pin** |

GPIO 43 Stage 1 mein khaali hai (wo Stage 2 mein 315 MHz receiver ke liye tha —
Stage 1 mein wo module lagta hi nahi). Stage 2 mein 43 wapas, aur SD ko doosra
pin milega — us waqt decide karenge.

**TFT touch ko bhi ek hi naya pin chahiye: `T_CS`.** Uske liye GPIO **44**
(Stage 1 mein bhi khaali, Stage 2 mein RDM6300 ke liye tha).
`T_CLK/T_DIN/T_DO` = wahi 12/11/13. `T_IRQ` **nahi** lagayenge (polling chalega).

---

## 5. Board ka slot — jab test karna ho (Option B ka plan)

Jab firmware chal jaye, ek chhota test sketch:

1. Ye 4 candidate sets ek-ek karke `SD.begin(cs, spi, freq, mountpoint)` mein daalo
   aur dekho ki card mount hota hai:
   - `CS=10, MOSI=11, MISO=13, SCK=12` (jo aaj display ke saath share hain)
   - `CS=9,  MOSI=11, MISO=13, SCK=12`
   - `CS=14, MOSI=11, MISO=13, SCK=12`
   - SDMMC 1-bit: `CLK=12, CMD=11, D0=13` (SDMMC mode, koi CS nahi)
2. Jo set mount kar de — wahi sach hai.
3. **Ye test tab karo jab baaki kuch na laga ho** (sirf board + USB), taaki
   galat pin se kisi doosre module ko nuksan na ho.

> Main ye test ka code likh ke de sakta hoon jab aap kaho — par pehle wala
> `SD.begin` **firmware flash** hone ke baad hi chalega.

---

## 6. Ek line mein

**Aap sahi ho — SD card board ke slot par hi lagega, TFT ki zarurat nahi.**
Par board ke slot ki **GPIO mapping manufacturer ne publish nahi ki**, isliye
aaj ka pakka raasta = **TFT ke slot ke pin use karo** (mapping known hai) ya
**Edgehax se mapping maango**. Aaj kisi pin par guess karke aapka card
kahin nahi pahunchega.
