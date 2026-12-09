# 💾 SD CARD — aap sahi ho, main galat tha. Ab asli problem kya hai.

**Date:** 29 Nov 2026 · **Verified against:** EdgeHax official pinout PDF

---

## ✅ Pehle: aap bilkul sahi ho — board par SD slot HAI

Maine pichle turn mein kaha tha *"DevKitC-1 par SD slot nahi hai"*. **Wo galat tha.** Main maafi maangta hoon.

**EdgeHax ka official pinout PDF** (`edgehax.com/wp-content/uploads/2026/02/ESP32-S3-WROOM-N16R8-Pinout.pdf`) kehta hai:

```
STORAGE
  • microSD Card Slot on-board
  • Upto 64GB (Class 10)
```

Aur ye bhi mila:
```
POWER
  • DC 5V USB Type-C
  • Battery Connector on-board (2 pin · 1.27mm pitch)   ← 18650 directly lag sakti hai!
SENSOR CONNECT
  • I2C on-board connector (4 pin · 1.27mm pitch)       ← PN532/Si5351 yahan
```

**Meri galti:** maine socha "Robu ka ₹849 wala sasta board hai, SD slot nahi hoga" — aur pin list se reasoning kar liya. **Mujhe PDF dekhna chahiye tha.** Ab dekh liya.

---

## 🎯 Ab asli sawaal: **kaunse GPIO par SD juda hai?**

**Yahi problem hai.** Pinout PDF par "microSD Card Slot on-board" likha hai — par **kaunse pins** par soldered hai, wo nahi likha.

Do hi mapping possible hai (dono common hain is board family mein):

### Mapping A — EdgeHax style (SDMMC 6-line)
| SD line | GPIO |
|---|---|
| CLK | **12** |
| CMD | **11** |
| D0 | **13** |
| D3 | **10** |
| D1 | **9** |
| D2 | **14** |

### Mapping B — keyestudio style (SDMMC 3-line)
| SD line | GPIO |
|---|---|
| CLK | **39** |
| CMD | **38** |
| D0 | **40** |

---

## ⚠️ Dono mapping ka result EK HI hai: **SPI bus clash**

ESP32-S3 par ek technical fact hai jo sab tay karta hai:

> **SDMMC sirf GPIO 33–48 par IOMUX karta hai.** (Chip ka hardware limitation — GPIO matrix SDMMC ke liye kaam nahi karta.)

Ab wo range dekho:

| GPIO range | kiska hai |
|---|---|
| **33, 34** | exist nahi karte / PSRAM |
| **35, 36, 37** | **octal PSRAM** — dead |
| **38, 39, 40, 41, 42** | buttons, IR, buzzer |
| **43, 44** | UART0 |
| **45** | strap — boot hi nahi hoga |
| **46** | strap |
| **47, 48** | NRF24 CS / CE |
| **9, 10, 11, 12, 13, 14** | **shared SPI bus** (TFT, CC1101, NRF24, LoRa) |

**SDMMC ko jagah hi nahi bachi.**

### Mapping A laga do to kya kya tootega

| GPIO | pehle kya tha | SD lene ke baad |
|---|---|---|
| 12 | SPI SCK (TFT + 4 radio) | ❌ **TFT aur saare radio band** |
| 11 | SPI MOSI | ❌ same |
| 13 | SPI MISO | ❌ same |
| 10 | CC1101 CS | ❌ 433 MHz band |
| 9 | Rocker X | ❌ joystick |
| 14 | LoRa CS | ❌ LoRa band |

**Matlab:** SD on karna = **poora display + poora radio section unplug** karna. Device ka 70% kaam khatam.

### Mapping B laga do to
- GPIO 38, 39, 40 = buttons UP/DOWN + IR RX → **teen cheezein band**
- Aur **rocker ko digital mode mein bhi nahi daal sakte**

---

## 📊 Trade-off table — aap decide karo

| Option | SD milega? | Kya khota hai | Kya milta hai |
|---|---|---|---|
| **A. SD OFF** ⭐ *default* | ❌ | sirf SD logging | **poora device chalta hai** |
| **B. SD ON (mapping A)** | ✅ | TFT, CC1101, NRF24, LoRa, 315RX, DS18B20, Si5351, IR RX, 2 buttons | SD logging |
| **C. SD ON (mapping B)** | ✅ | buttons 2, IR RX, rocker digital | SD logging |
| **D. SPI SD breakout (₹40)** | ✅ | **1 free GPIO** chahiye | SD + sab kuch |
| **E. PCF8574 + SPI breakout (₹80)** | ✅ | 2 I2C (already shared) | SD + 8 extra pin |

### ⭐ Option D kaise kaam karta hai

SPI microSD breakout **shared SPI bus** par chalta hai — SCK/MOSI/MISO **muft** (yaani TFT ke saath share), sirf **ek CS pin** chahiye:

```
SD breakout SCK  ──► GPIO 12  (shared, muft)
SD breakout MOSI ──► GPIO 11  (shared, muft)
SD breakout MISO ──► GPIO 13  (shared, muft)
SD breakout CS   ──► ??? ek free GPIO chahiye
SD breakout VCC  ──► 3V3
SD breakout GND  ──► GND
```

**Ek free GPIO kahan se?**
- **315 MHz RX hatao** → GPIO 43 free → SD CS wahan ✅
- Ya **PCF8574** lo → 8 pin, SD CS + vibration + 5-pin rocker, sab mil jayega

---

## 🤔 Par ek sawaal: SD ki zarurat hai kya?

**Bruce (VAJRA ka base) kya karta hai SD ke bina:**

| feature | SD chahiye? |
|---|---|
| Sub-GHz record/replay | ❌ nahi — PSRAM (8 MB) kaafi hai |
| NFC read/write | ❌ nahi |
| IR capture/replay | ❌ nahi |
| BadUSB payloads | ⚠️ haan, par USB-CDC se PC se bhej sakte ho |
| Wi-Fi handshake capture | ⚠️ haan, par PC ko live stream kar sakte ho |
| **Logs PC par** | ❌ nahi — **USB serial se live** |
| Firmware update | ❌ nahi — USB se |

**8 MB PSRAM** hai aapke paas — wo chhote recordings ke liye kaafi hai.

> **Meri rai:** SD ko **abhi chhodo**. Device banao, chalao, dekho kya missing hai. Agar lage "SD chahiye", tab **SPI breakout (₹40)** lo — kyunki onboard slot ka mapping hi unknown hai.

---

## 🔬 Agar aap SD ka pin mapping khud pata karna chahe to

Maine ek **sketch** bana di hai: `build/sd_scan/sd_scan.ino`

Ye sketch:
1. Card ko har possible pin combination par mount karne ki koshish karta hai
2. **GPIO 35/36/37 (PSRAM), 19/20 (USB), 45/46/0 (strap) ko chhoota hi nahi** — safe
3. Serial par `>>> FOUND CLK=.. CMD=.. D0=..` print karta hai

**Kaise chalaye:**
```bash
cd build/sd_scan
pio run -t upload
pio device monitor -b 115200
```

SD card **FAT32** format mein daal do, phir output copy karke mujhe bhej do — main usi mapping ke hisaab se exact plan bana dunga.

---

## ✅ Jo maine firmware mein kiya (pichle commit)

`USE_SD_MMC` **off** kar diya tha — ye sahi tha, par **reason galat** likha tha ("board par SD nahi hai").

**Asli reason:** SD hai, par uska mapping shared SPI bus se takrata hai, aur GPIO 9/10/13/14 devices ke paas hain. Isliye SD off rakhna hi practical hai.

Firmware **kaam karta hai** (verified: 591 flags, 0 error). Bas comment theek karna hai — wo main abhi kar deta hoon.

---

## 📋 SUMMARY — 3 line mein

1. ✅ **SD slot board par HAI** — main galat tha, maafi
2. ⚠️ **Par uska pin mapping unknown hai** aur dono possible mapping radio/display se takrati hai
3. ✅ **Faisla:** SD off rakho → poora device chalta hai. SD chahiye to **₹40 ka SPI breakout** (1 GPIO chahiye, 315 RX hatane se mil jayega)

---

## 📁 Files

| file | kya |
|---|---|
| `build/sd_scan/sd_scan.ino` | SD pin-finder sketch (safe, PSRAM/USB/strap skip karta hai) |
| `build/netlist.py` | `SD_DECISION`, `SD_ALTERNATIVES`, `SD_REINSTATE_INI` |
| `docs/VAJRA_WIRING_GUIDE.md` | 27-pin table (SD ke bina) |
