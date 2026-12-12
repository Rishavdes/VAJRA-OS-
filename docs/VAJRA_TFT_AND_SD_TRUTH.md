# TFT touch + SD card — aap sahi ho, main galat tha

Aapne poocha:

> *"you saying TFT touch + SD card in stage 2 but i have tft screen and sd slot on esp32 so why not"*

**Aap bilkul sahi ho. Do alag cheezein hain jinko maine mila diya tha.**

---

## 1. SD CARD — slot HAI, sirf WIRE nahi

| Kya | Sach |
|---|---|
| **Board (S3-PRO) par microSD slot** | ✅ **HAI** — Robu ke PDF mein likha: *"microSD Card Slot on-board, Upto 64GB (Class 10)"* |
| **TFT ke peeche bhi SD slot** | ✅ **HAI** — R260027 par `SD_CS / SD_MOSI / SD_MISO / SD_SCK` pads |
| **Toh "Stage 2" kyun likha?** | ❌ **Meri galti.** Wajah slot nahi thi — **wire** thi |

**Asli wajah:** SD card ko kaam karne ke liye **4 wire** chahiye.
- `MOSI`, `MISO`, `SCK` → **already hamare paas hain** (SPI bus, 11 / 13 / 12)
- `CS` → **alag pin chahiye. Ek hi bacha tha, aur wo khatam ho gaya.**

Matlab: **slot ready hai, bas ek "switch" (CS pin) ki kami hai.**

### Ab kya karein — 3 options

| Option | Kaise | Kya khota hai |
|---|---|---|
| **A. Abhi SD off** | USB-C se PC ko data, 8 MB PSRAM buffer | SD file storage |
| **B. 315 MHz RX hatao** | GPIO 43 → SD_CS | 315 MHz receive band |
| **C. Stage 1 mein hi SD chalao** | Stage 1 mein GPIO 43 **khaali hai** — wahan SD_CS lagao | kuch nahi! Stage 2 mein hatana padega |

> **⭐ Option C best hai:** Stage 1 mein **GPIO 43, 44, 5, 6, 9, 10, 21, 2 sab khaali hain**
> (FlyRobo ke modules abhi nahi hain). Inme se **ek SD_CS ke liye** le lo — **Stage 1 mein SD
> chalega**, aur Stage 2 mein jab RDM6300/315 aayenge tab wo pin wapas de dena.

**Isliye:** *"SD Stage 2 mein"* bilkul galat tha. **SD aaj chal sakta hai.**

---

## 2. TFT TOUCH — ye sach mein extra pin maangta hai, par shayad free ho jaye

TFT ka touch (XPT2046) **4 pin** maangta hai: `T_CLK`, `T_CS`, `T_DIN`, `T_DO`, aur optional `T_IRQ`.

**Par yahan ek baat hai jo mujhe pehle nahi pata thi:**

`T_CLK`, `T_DIN`, `T_DO` — ye **SPI bus hi hain** (SCK, MOSI, MISO). **Wo already wire hain**
display ke liye. Toucher unhi taaron ko share karta hai.

**Sirf `T_CS` naya chahiye** — aur `T_IRQ` optional hai (polling se kaam chal jaata hai).

```
Touch ke liye sirf 1 naya pin:  T_CS
```

Aur **`T_CLK` ko literally display ke `SCK` se hi jodna hai** — ye datasheet ke table mein bhi
likha hai (`T_CLK | D13 | GPIO 18` jahan display ka `SCK` bhi `GPIO 18` hai).

### Toh touch kab chalega?

| Stage | Touch | Kyun |
|---|---|---|
| **Stage 1** | ✅ **Chal sakta hai** | 8 pin khaali hain (43, 44, 5, 6, 9, 10, 21, 2) |
| **Stage 2 (full)** | ⚠️ Mushkil | 27/27 full. Tab ek trade-off karna padega |

**Brief answer:** **Stage 1 mein touch bhi chala lo. Fauran.** Stage 2 mein priority
tay karni padegi (jaise "315 MHz chahiye ya touch chahiye").

---

## 3. Ek aur cheez jo aapne pakdi

Aap likha: *"i have tft screen"*

**Aur aap sahi ho.** TFT **screen ke saath aaya** hai — maine pehle "touch" ko "screen"
samajh ke confuse kar diya tha. **Screen toh hai hi** (display is the whole point) —
sawaal sirf uske **touch layer** ka tha.

---

## 4. Corrected Stage table

| Cheez | Stage 1 (Robu) | Stage 2 (FlyRobo) |
|---|---|---|
| **TFT display** | ✅ | ✅ |
| **TFT touch** | ✅ **ho sakta hai** (1 pin) | ⚠️ priority |
| **SD card (TFT ka slot)** | ✅ **ho sakta hai** (1 pin) | ⚠️ priority |
| **SD card (board ka slot)** | ❌ GPIO mapping unknown | ❌ wahi |
| Buzzer / DS18B20 / dividers | ❌ resistor nahi | ✅ |
| Sub-GHz / LoRa / 125 kHz | ❌ | ✅ |

**Pehle maine "Stage 2" likh diya tha — wo galat tha. Aapne sahi pakda.**

---

## 5. Board ka SD slot (S3-PRO wala) — ye alag mamla hai

Ye **TFT ke SD slot se alag** hai.

Board ka slot **soldered hai** par **kaunse GPIO par, ye public pinout mein nahi likha**.
ESP32-S3 ka SDMMC **sirf GPIO 33–48** par kaam karta hai, aur wo range **PSRAM (35/36/37),
UART0 (43/44), strap (45/46), aur hamare devices** se bhari hui hai.

**Isliye board ka slot abhi OFF hai** — slot ki kami nahi, **GPIO mapping unknown** hone ki wajah se.

Agar aap chahte ho, to `build/sd_scan/sd_scan.ino` sketch chala kar **experimental** pata
laga sakte hain — par ye **guess** hai, isliye main isko default nahi rakh raha.

---

## 6. Bottom line

| Aapka sawaal | Jawab |
|---|---|
| "SD slot hai to Stage 2 kyun?" | **Galat tha.** SD Stage 1 mein **chal sakta hai** — sirf 1 CS pin chahiye, aur Stage 1 mein pin khaali hai |
| "TFT touch kyun nahi?" | Touch ko **1 naya pin** chahiye (`T_CS`), baaki SPI share hai. **Stage 1 mein wo pin available hai** |
| "Screen to hai hi" | **Haan**, display Stage 1 ka core hai. Main "touch" aur "screen" mila gaya tha |

**Aage se:** Stage 1 = **TFT + touch + SD + PN532 + Si5351 + NRF24 + IR + buttons**.
Ye kaafi zyada hai. 👌
