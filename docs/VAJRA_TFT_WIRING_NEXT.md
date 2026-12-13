# 🔌 VAJRA — TFT wiring (agla wall), wire by wire

**Rule #1 — is page ka sabse important line:**
> ## ⚠️ TFT ko **sirf 3.3 V** do. **5 V kabhi nahi.**
> 5 V dene se ILI9341 ka controller **turant jal jaata hai** — wapas nahi aata.

---

## Kya chahiye

| # | Item | Note |
|---|---|---|
| 1 | TFT module **R260027 V1.2** (240×320, ILI9341-style) | aapke paas |
| 2 | **8 male-to-female** jumper wires | breadboard se TFT tak |
| 3 | Breadboard | solderless |

---

## ⚡ Power — 2 alag raaste, galti mat karo

| TFT pin | Kahan jaata hai | Kyun |
|---|---|---|
| **VCC** | **3.3 V rail** (AMS1117 ka output) | panel ka logic + backlight |
| **GND** | **GND rail** | common |
| **LED / BL** | **3.3 V rail** (VCC ke saath hi) | backlight — bina iske screen **kaali** rahegi |

> 🔴 **`VCC` ko 5 V rail par KABHI nahi.** Ye VAJRA ka sabse mehnga mistake hai.

### Module par `J1` jumper check karo
ILI9341 modules par ek chhota **J1** solder jumper hota hai:

| J1 | Matlab |
|---|---|
| **Closed** (soldered) | onboard regulator **bypass** — **3.3 V direct** ✅ |
| **Open** | 5 V → regulator → 3.3 V |

**Hum 3.3 V de rahe hain, isliye J1 closed hona chahiye.**
Agar J1 open hai aur aap 3.3 V de rahe hain → panel ko 3.3 V se ~2.5 V milega → **dim ya blank**.
**J1 open ho to usse closed karo (solder blob), ya accept karo ki screen dim rahegi.**

---

## 🔗 Signal — 6 wires, exact GPIO

| TFT pin | Board GPIO | Kaam |
|---|---|---|
| **SDA / MOSI** | **GPIO 11** | data board → TFT |
| **SCL / SCK** | **GPIO 12** | clock |
| **SDO / MISO** | **GPIO 13** | data TFT → board (read, optional) |
| **CS** | **GPIO 15** | chip select |
| **DC / RS** | **GPIO 16** | data vs command |
| **RESET / RST** | **GPIO 3.3 V** ya **khali chhodo** | repo `TFT_RST = -1` |
| **LED / BL** | **3.3 V** | backlight |

**Total = 8 wires** (VCC, GND, LED + 5 signal).

### `RST` ka kya karein?
Repo `TFT_RST = -1` set karta hai, matlab **software reset nahi, hardware reset nahi**.
Do options:
1. **RST ko 3.3 V par tie karo** (panel hamesha "released" rehta hai) — **isko recommend karta hoon**
2. Khali chhodo — kai modules par internal pull-up hota hai

**Agar screen blank aaye** → RST ko **GPIO 17** par le jao aur test sketch mein `-DTFT_RST=17` kar do (GPIO 17 VAJRA plan mein khaali hai).

---

## ✅ Board par GPIO number kaise pehchane

Edgehax board par har pin ke saath **GPIO number likha hai** (silkscreen).
**Silkscreen ka number padho, header ki position se guess mat karo.** 🔍

---

## 🧪 Test sketch — VAJRA OS se PEHLE

Wiring ke baad **seedha VAJRA OS mat flash karo.** Pehle chhota test:

```bash
cd "/run/media/hacker/New Volume/vajra/VAJRA-OS-"
git pull
cd test/tft_test
pio run -e tft-ili9341 -t upload
```

**Kya dekhna hai:** screen par colour walk — RED → GREEN → BLUE → WHITE → YELLOW → CYAN, har colour par naam likha hua.

### Result table

| Screen par kya dikha | Matlab | Fix |
|---|---|---|
| Colour walk + naam | ✅ **wiring 100% sahi** | seedha VAJRA OS |
| **Backlight jali, kuch draw nahi hua** | panel zinda, **driver galat** | `pio run -e tft-st7789 -t upload` |
| **Poori kaali, backlight bhi nahi** | power / LED pin | VCC aur LED dono 3.3 V par hain? |
| **Safed screen** | reset nahi hua | RST → GPIO 17 |
| **Colour aa rahe hain par naam tedhe/khaali** | data line galat | MOSI 11 aur SCLK 12 check |
| **Colour shift / aadhi screen** | DC ya CS galat | DC 16, CS 15 check |

---

## 🚨 Ye galtiyan kabhi nahi

1. **VCC par 5 V** → panel dead
2. **VCC ke bina signal** → controller latch-up
3. **Breadboard ki power rail mein 5 V aur 3.3 V mix** → board dead
4. **TFT ke pin ko GPIO 35/36/37** → **PSRAM crash** (wo pins PSRAM ke hain)
5. **USB lagbhag laga hua + battery bhi** → dono supply takraayengi

---

## ⚠️ Ek asli conflict jo VAJRA OS mein hai (baad mein dekhna)

`interface.cpp` kehta hai:
- **IR_RX = GPIO 40**
- par **GPIO 40 = RED LED** (aapne aaj confirm kiya)

Aur:
- **RF_RX = GPIO 43** = **UART0 TX** (serial console) 
- **RDM6300 = GPIO 44** = **UART0 RX**

**Ye TFT se related nahi hai** — par VAJRA OS flash karne se pehle inko resolve karna padega. Abhi sirf note kar raha hoon, TFT ke baad.

---

## Scorecard

| # | Wall | Status |
|---|---|---|
| 1–5 | Board, USB, chip, flash, toolchain, pehla flash | ✅ |
| 6 | LED map | ✅ **40 RED / 41 WHITE / 42 GREEN** |
| 7 | RGB theory | ❌→✅ corrected, 48 free |
| 8 | NRF24 pin plan | ✅ no conflict |
| **9** | **TFT wiring** | ⏳ **abhi** |
| 10 | IR_RX 40 + RF_RX 43 conflict | ⏭ |
| 11 | VAJRA OS flash | ⏭ |
