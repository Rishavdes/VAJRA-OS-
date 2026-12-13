# 🔒 VAJRA — FINAL PIN MAP (Rule 5) — **aapka OK chahiye**

**Date:** 2026-12-13 · **Board:** EdgeHax S3-PRO (ESP32-S3-WROOM-1 N16R8)
**Status:** proposed, awaiting user OK. Code changes start only after approval.

---

## 🚨 Pehle: repo mein **4 alag pin maps** hain jo aapas mein ladte hain

Yehi wajah hai ki "code error" ka risk hai. Rule 10 kehta hai guess mat karo —
toh maine chaaron nikaal ke compare kiye:

| GPIO | ① `interface.cpp` (compiled) | ② `vajra_pinbus.h` | ③ `VAJRA_PIN_BUDGET_LOCKED.md` | ④ `vajra-s3.ini` comment |
|---|---|---|---|---|
| 1 | IR TX | TFT CS | — | IR TX |
| 2 | OneWire | TFT DC | — | — |
| 15 | **TFT CS** | IR RX | — | TFT CS |
| 16 | **TFT DC** | IR TX | — | TFT DC |
| 21 | CC1101 GDO0 | PN532 RSTO + LoRa RST | — | — |
| 40 | **IR RX** | btn_up | — | IR RX |
| 41 | btn_sel | btn_down | — | — |
| 42 | buzzer | btn_push | — | — |
| 46 | — | vibro | — | — |
| 47 | NRF24 CSN | buzzer | — | — |
| 48 | NRF24 CE | batt_sense | 315 TX (old) | batt_sense |

### 🔴 Sirf `interface.cpp` **compile hoti hai** — baaki 3 sirf documents hain

`platformio.ini` ka `build_src_filter` sirf `board/vajra-s3/interface.cpp` uthata hai.
`vajra_pinbus.h` ka `static_assert` **kahin include hi nahi hota**, isliye wo galat
table ke saath bhi build pass kar deta hai.

**Matlab:** jo mere pichle documents ne kaha (15/16 = IR, 40 = LED, 47 = buzzer) —
wo `vajra_pinbus.h` se aaya tha, jo **dead code** hai. **Compiled sach = `interface.cpp`.**

---

## ✅ FINAL MAP — proposed (yehi ek sach hoga)

### SPI bus (shared, 5 chip-selects)
| Signal | GPIO | Kab |
|---|---|---|
| SCK | **12** | Phase 1 |
| MISO | **13** | Phase 1 |
| MOSI | **11** | Phase 1 |

### TFT 2.8" (Robu R260027 V1.2)
| Signal | GPIO | Note |
|---|---|---|
| CS | **15** | Phase 1 ← aaj set karna hai |
| DC | **16** | Phase 1 ← aaj set karna hai |
| MOSI / SCLK / MISO | 11 / 12 / 13 | shared SPI |
| RST | **3V3** (tie) | GPIO nahi chahiye |
| BL / LED | **3V3** (tie) | GPIO nahi chahiye |
| VCC | **3V3** | 🔴 5V **kabhi nahi** |

### I2C bus (3 devices, 3 alag address)
| Signal | GPIO |
|---|---|
| SDA | **8** |
| SCL | **18** |

PN532 = `0x24` · Si5351 = `0x60` · OLED = `0x3C`

### Buttons (5) — internal pull-ups, no resistors
| Button | GPIO | Note |
|---|---|---|
| Left | **38** | input only — PSRAM pin par safe |
| Right | **39** | input only |
| Up | **40** | input only — 🔴 **par ye RED LED bhi hai** |
| Down | **41** | input only — WHITE LED |
| OK | **42** | input only — GREEN LED |

> LED pins ko input maangne se LED ka glow **halka** ho sakta hai. **Koi damage nahi.**
> Buttons sabse pehle test honge (Step 3) — agar LED interfere kare to hum 40/41/42 ko
> khaali pins par shift kar denge.

### Modules
| Module | Signal | GPIO | Phase |
|---|---|---|---|
| PN532 NFC | SDA / SCL | **8 / 18** | 1 (I2C, SW1=ON SW2=OFF) |
| PN532 NFC | RSTO | **3V3** tie | 1 |
| Si5351 | SDA / SCL | **8 / 18** | 1 |
| NRF24L01+PA+LNA | CSN | **47** | 1 |
| NRF24L01+PA+LNA | CE | **48** | 1 |
| NRF24L01+PA+LNA | VCC | **3V3 + 100µF cap** | 1 |
| Buzzer (passive) | drive | **6** → 1k → 2N2222 | 1 🔴 **resistor chahiye** |
| IR receiver (VS1838B) | OUT | **17** | 1 |
| IR LED | drive | **9** → resistor → 2N2222 | 1 🔴 **resistor chahiye** |
| CC1101 433MHz | CS | **10** | 2 |
| CC1101 433MHz | GDO0 | **5** | 2 |
| CC1101 433MHz | GDO2 | **NC** | — |
| LoRa SX1278 | CS | **3** | 2 |
| LoRa SX1278 | DIO0 | **14** | 2 |
| LoRa SX1278 | RESET | **3V3** tie | 2 |
| RDM6300 125kHz | RX | **45** | 2 🔴 **divider chahiye** |
| 315 MHz RX | DATA | **21** | 2 🔴 **divider chahiye** |
| DS18B20 / RW1990 | DQ | **7** | 2 🔴 **4.7k pull-up chahiye** |
| Battery sense | ADC | **4** | 🔴 **100k/100k divider chahiye** |
| Vibro motor | — | **none** | aapke paas motor hi nahi |

### Free (kuch bhi kar sakte ho)
> **2, 33, 34, 44, 46**

---

## 🚫 NEVER USE (board hi nahi dega ya crash hoga)
| Pin | Kyun |
|---|---|
| **26–32** | headers par hain hi nahi |
| **35 / 36 / 37** | board par **NC** — PSRAM, use nahi ho sakte |
| **19 / 20** | native USB |

### ⚠️ "Avoid" list se hataye ja sakte hain (par soch ke)
| Pin | Rule kehta hai avoid | Asli baat |
|---|---|---|
| **3, 45, 46** | strapping | boot ke waqt pin state matter karti hai. Output ke liye risky, **par use ho sakte hain** — boot ke baad. |
| **0** | BOOT button | onboard button ka hai, chhedo mat |
| **43 / 44** | UART0 | is board par console **native USB** hai (`ARDUINO_USB_CDC_ON_BOOT=1`), isliye UART0 pads **free** hain ✅ |

---

## 🔴 2 BLOCKERS — aapke paas abhi nahi hain

### 1️⃣ RESISTORS — Phase 1 mein ek bhi nahi
Aapke list mein Phase 2 ke liye "50-piece resistor packs (220Ω, 1K, 4.7K, 10K)" hain.
**Abhi 0 hain.** Inke bina ye **nahi** ho sakta:

| Nahi kar sakte | Kyun |
|---|---|
| **IR LED** | GPIO → resistor → 2N2222 base. Bina resistor = LED ya GPIO jal jayega |
| **Buzzer** | wahi — 2N2222 ko base resistor chahiye |
| **DS18B20** | 4.7k pull-up mandatory |
| **Battery ADC** | 100k/100k divider mandatory (warna 4.2V GPIO par = **board dead**) |

**Toh Phase 1 mein jo CHAL SAKTA hai bina resistor:** TFT, buttons, PN532, Si5351, NRF24.
**Aur 4 cheezein wait karengi.**

> 👉 **Sasta ilaaj:** Robu ka **₹131 resistor kit** (250 pcs, 25 values, labelled).
> Ye aapke cart docs mein already recommended tha — **ab order karna padega.**
> Ye FlyRobo ka intezaar nahi hai; 2-3 din mein aa jayega.

### 2️⃣ TFT = **ST7789** (touch nahi), aapne **ILI9341 (touch ke saath)** kharida
| | Repo likhta hai | Robu SKU |
|---|---|---|
| Board | ST7789 | V1.2 |
| Aapka order | — | **ILI9341 + touch** |

**Dono ek saath sahi nahi ho sakte.** Step 2 mein ek test se pata chal jayega
(`test/tft_test` mein dono env hain). **Jo bhi ho, sirf firmware ki 1 line badlegi — hardware safe.**
Aapke module par **touch controller (XPT2046)** hai jo repo use nahi karta — wo extra rahega.

---

## 📊 Phase 1 mein kya ho sakta hai (aaj se)

| Step | Kaam | Resistor chahiye? |
|---|---|---|
| 1 | USB + blink test | ❌ nahi ✅ **ready** |
| 2 | **TFT bring-up + VAJRA menu** | ❌ nahi ✅ **ready** |
| 3 | 5 buttons (internal pull-up) | ❌ nahi ✅ **ready** |
| 4 | PN532 NFC (I2C) | ❌ nahi ✅ **ready** |
| 5 | Si5351 clock | ❌ nahi ✅ **ready** |
| 6 | NRF24 + 100µF cap | ❌ nahi ✅ **ready** |
| — | IR RX **receiver** (3.3V, no resistor) | ❌ nahi ✅ |
| ⛔ | IR **LED** / buzzer | ✅ **chahiye — blocked** |
| ⛔ | Battery sense / DS18B20 | ✅ **chahiye — blocked** |
| ⛔ | Power chain (TP4056 + MT3608) | meter chahiye, resistor optional |

---

## ✅ Aapka OK chahiye

Rule 5: **"Before writing code, produce or confirm a pin map table and get the user's OK."**

**Ye table theek hai?** OK do, phir main:
1. `interface.cpp` ko is table ke hisaab se fix karunga (TFT 15/16, IR RX 17, buzzer 6)
2. `vajra_pinbus.h` ki galat table theek karunga + usko build mein include karunga
   taaki `static_assert` asli mein chale
3. `docs/VAJRA_PIN_BUDGET_LOCKED.md` ko is table se replace karunga
4. **Phir** Step 2 (TFT) shuru

**Ya kuch badalna hai?** Batao — table pehle final, code baad mein.
