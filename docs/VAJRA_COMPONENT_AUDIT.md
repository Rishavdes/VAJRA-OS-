# 🔍 COMPONENT-BY-COMPONENT AUDIT — "kahan kahan main galat ho sakta hoon"

**Date:** 29 Nov 2026
**Rule:** jahan mujhe **100% yakeen nahi**, wahan likha hai `⚠️ VERIFY`. Jahan pakka hai, `✅ CONFIRMED`.

> **Kyun ye file:** pichle kuch turns mein maine 3 baar pin map badla — har baar kyunki maine ek component ke baare mein **assume** kiya tha. Ab har component par saaf likha hai: mujhe kitna pata hai, aur kya galat ho sakta hai.

---

## 🚨 SABSE BADI AMBIGUITY — kaunsa board aapke haath mein aayega?

**Do alag products hain, dono "ESP32-S3 N16R8" kehte hain:**

| | EdgeHax **S3-PRO** | EdgeHax **S3 DevKit** (₹750) |
|---|---|---|
| microSD slot | ✅ hai | ✅ hai |
| **Battery connector** | ✅ hai (2-pin 1.27mm) | ❌ page par nahi likha |
| **I2C connector** | ✅ hai (4-pin 1.27mm) | ❌ page par nahi likha |
| USB | 2× Type-C | 1× Type-C |
| Price | ₹849 (Robu R263505) | ₹750 |
| Pinout PDF | shared | shared |

**Aapne Robu se ₹849 wala liya** — Robu ka SKU R263505.

Aur **dikkat ye hai:** jo pinout PDF maine padhi (`ESP32-S3-WROOM-N16R8-Pinout.pdf`), usme **"S3-PRO"** likha hai aur wo **"Battery Connector on-board"** + **"I2C on-board connector"** dikhati hai. Par **₹750 wale page par ye dono nahi likhe hain.**

👉 **Matlab:** PDF **PRO variant** ki ho sakti hai, aapke board ki nahi.

### ✅ Isko 100% settle karne ka ek hi tarika
**Apne board ki 2 photo bhejo:**
1. **Top side** — poora board, SD slot dikhe
2. **Bottom side** — poora board, silkscreen padho

Main usse exact confirm kar dunga: SD slot hai ya nahi, battery connector hai ya nahi, I2C connector hai ya nahi, kitne pins hain.

**Jab tak wo nahi aata, main is audit mein board ko "PRO" maan raha hoon** (kyunki PDF wahi hai), par `⚠️` laga raha hoon.

---

## 📋 HAR COMPONENT KA AUDIT

### 1. ESP32-S3 N16R8 board — ⚠️ VERIFY
| | |
|---|---|
| Order kiya | Robu R263505, ₹849, **EdgeHax S3-PRO** |
| Jo mujhe pakka pata | 44-pin header, N16R8, qio_opi, microSD slot, 27 usable GPIO |
| Jo **nahi** pata | kya battery connector hai · kya I2C 4-pin connector hai · SD kaunsa GPIO |
| Galat ho sakta hai | Agar ₹750 wala **non-PRO** aaya to batery/I2C connector nahi honge (par header se to kaam ho jayega) |
| **Risk** | 🟡 medium — wiring ka core plan badal nahi sakta (header pins same hain) |

**Mere pichle galtiyan:** (1) kaha "SD nahi hai" — galat. (2) LoRa/rocker ko GPIO 26-32 diya — galat, header par nahi. Dono corrected.

---

### 2. 2.8" TFT ST7789 240×320 **V1.2** — ⚠️ VERIFY (pin order!)
| | |
|---|---|
| Order kiya | Robu R260027, ₹779, "2.8 inch TFT LCD Display Module 240x320 SPI V1.2" |
| Jo pakka pata | Controller **ST7789**, 240×320, 3.3V logic, SPI, `TFT_RGB_ORDER=TFT_BGR` |
| Jo **nahi** pata | **kaunse order mein pin hain** (VCC/GND/CS/RESET/DC/SDI/SCK/BL/SDO?) |
| **Risk** | 🔴 **HIGH** — V1.2 boards ke 2 variants market mein hain, pin order alag. **Ulta lagaya to display jal jayega.** |

**Kyun high risk:** TFT modules 8-pin ya 9-pin hote hain, aur VCC/GND ki jagah badal jaati hai. Agar VCC aur GND ulta lage → **turant jal jayega**.

**Solution:** photo bhejo (pin labels ke saath), ya multimeter se check karo: **GND pin se shield/thead tak continuity** aati hai. Wahi GND hai.

**Note:** V1.2 par **RST aur BL dono onboard 3V3 se tied nahi hote** — unhe khud wire karna padta hai. Mera plan mein "tied to 3V3" likha tha — **wo assume tha.** ⚠️

---

### 3. CC1101 SMA 433 MHz — ✅ CONFIRMED
| | |
|---|---|
| Order kiya | FlyRobo SKU 1993, ₹577, SMA antenna included |
| Pins (8) | `GND · VCC · GDO0 · CSN · SCK · MOSI · MISO · GDO2` — standard, sab par same |
| Voltage | **3.3V only** — 5V = jal jayega |
| Band | 387–464 MHz (433 variant) — **315 / 868 nahi** |

**Risk:** 🟢 low. Ye module sabse standard hai.

---

### 4. NRF24L01+ PA+LNA SMA — ✅ CONFIRMED (par ek catch)
| | |
|---|---|
| Order kiya | Robu 18826, ₹169, SMA antenna included |
| Pins (8) | `GND · VCC · CE · CSN · SCK · MOSI · MISO · IRQ` — standard |
| Voltage | **3.3V only** — 5V = jal jayega |
| **Catch** | PA+LNA version **115 mA peak** kheenchta hai. Bina **100µF + 0.1µF** ke random reset hoga |

**Risk:** 🟢 low (pinout), 🟡 medium (power) — capacitor MUST.

---

### 5. LoRa SX1278 433 MHz — ⚠️ VERIFY (antenna)
| | |
|---|---|
| Order kiya | FlyRobo SKU 847, ₹340 |
| Pins | `GND · 3.3V · RESET · DIO0..DIO5 · CLK · MISO · MOSI · NSS` (Ra-02 style) |
| Voltage | **3.3V only** |
| **Catch** | In boards par **SMA connector nahi hota** — sirf ek pad hota hai jahan **spring/wire antenna** solder karte hain |
| **Aapke paas** | 2× SMA 433 antenna + 1× SMA bulkhead |

**⚠️ Problem:** SMA antenna ko is module par **seedha nahi laga sakte**. IPEX/U.FL → SMA pigtail chahiye, **ya** module ke ANT pad se bulkhead tak taar solder karni padegi.

**Maine pehle kaha tha "spring antenna → SMA pigtail"** — wo sahi hai, par **pigtail aapke cart mein nahi hai.** ⚠️ Ye ek **missing item** hai.

👉 **Confirm karo:** FlyRobo 847 ki photo bhejo — SMA connector hai ya sirf ANT pad?

---

### 6. PN532 NFC V3 — ⚠️ VERIFY (2 cheezein)
| | |
|---|---|
| Order kiya | Robu PN532 V3 kit, ₹279 |
| Interface | SPI / I2C / UART — **DIP switch se chunte hain** |
| **Catch 1** | **DIP switch setting** karni padegi. I2C = SW1 **ON**, SW2 **OFF** (Elechouse V3) |
| **Catch 2** | Board par **5V aur 3.3V dono pin** hote hain. **3.3V use karo** — 5V par VCC dene se logic 5V ho sakta hai |
| **Catch 3** | V3 revision mein **RSTO aur IRQ** pin order badal sakta hai |

**Risk:** 🟡 medium. **DIP switch galat = module kaam nahi karega** (jalega nahi, bas detect nahi hoga).

---

### 7. Si5351A (SmartElex) — ✅ CONFIRMED
| Pins | `VIN · GND · SDA · SCL · CLK0 · CLK1 · CLK2` |
|---|---|
| Voltage | 3.3–5V (onboard LDO hai), I2C **0x60** |

**Risk:** 🟢 low. SmartElex board 3.3V aur 5V dono chalega.

---

### 8. RDM6300 125 kHz — ✅ CONFIRMED (par divider MUST)
| Pins | `5V · GND · TX · RX · ANT1 · ANT2` |
|---|---|
| Voltage | **5V module** |
| **Catch** | **TX 5V TTL hai** → GPIO 44 par **10k/20k divider MUST**, warna ESP32 pin jalega |
| Antenna | coil **included** hai |

**Risk:** 🟡 medium — divider bhool gaye to ESP32 jalega.

---

### 9. 315 MHz Tx/Rx kit — ✅ CONFIRMED
| Rx pins | `VCC(5V) · DATA · GND` (3 pin) |
|---|---|
| Rx voltage | **5V** — DATA output 5V → **divider MUST** |
| Antenna | 17 cm wire (khud lagana hai) |
| Tx | 3 pin (VCC, DATA, GND) — **main sirf RX laga raha hoon** |

**Risk:** 🟡 medium (divider). Ye superregenerative receiver hai — **noise zyada**, 315 MHz par ghar ke remotes pakdega.

---

### 10. IR kit (Robu 69) — ✅ CONFIRMED
| IR LED | anode → 100–220Ω → GPIO (ya 3.3V), cathode → GND/GPIO |
|---|---|
| VS1838B | `OUT · GND · VCC` — VCC **3.3V**, OUT 3.3V safe, **100Ω + 100µF** supply par recommended |
| Remote | 38 kHz NEC |

**Risk:** 🟢 low.

---

### 11. TP4056 (1A, micro-USB, protection) — ✅ CONFIRMED
| Pins | `IN+ · IN− · B+ · B− · OUT+ · OUT−` |
|---|---|
| **Catch** | **OUT+ = battery voltage (3.0–4.2V), 5V NAHI** |
| Charge current | 1A default (R_prog 1.2k). 2000 mAh cell ke liye **1A theek hai** |
| **Catch 2** | micro-USB hai — phone charger chahiye, Type-C nahi |

**Risk:** 🟢 low.

---

### 12. MT3608 boost — ⚠️ VERIFY (setting)
| Pins | `VIN+ · VIN− · VOUT+ · VOUT−` |
|---|---|
| Input | 2–24V |
| Output | up to 28V — **pot se set karna hai** |
| **Catch** | **Pehle output set karo, PHIR load lagao.** Factory setting 28V ho sakti hai → sab jal jayega |

**🚨 Ye sabse khatarnak step hai.** Multimeter laga ke, bina load ke, 5.0V par set karo.

**Risk:** 🔴 **HIGH** agar setting bhool gaye.

---

### 13. AMS1117-3.3 module — ✅ CONFIRMED
| Pins | `IN · GND · OUT` |
|---|---|
| **Catch** | Dropout ~1.1V → input **4.4V+** chahiye. 5V theek hai |

**Risk:** 🟢 low.

---

### 14. 18650 2000mAh (no BMS) + holder — ✅ CONFIRMED
| **Catch** | Cell **no-BMS** hai — par **TP4056 mein protection hai** (DW01) → theek |
|---|---|
| **Catch 2** | **Aapke paas holder already hai** — cart mein add nahi kiya ✓ |

---

### 15. 5D Rocker — ✅ CONFIRMED
| Pins (5) | `GND · VCC · VRx · VRy · SW` |
|---|---|
| **Catch** | Analog mode mein **3 pin** kaafi (VCC, GND, VRx/VRy) + SW→GND |
| Note | SW pin internally pull-up nahi hai — **10k pull-up resistors laga sakte ho** (aapke paas 10k hain) |

---

### 16. Tactile buttons 6×6×5 — ✅ CONFIRMED
| Pin | 4-pin, 2 pairs shorted. Diagonal pairs |
|---|---|
| Wiring | ek pair → GND, doosra pair → GPIO |

---

### 17. DS18B20 1m probe — ✅ CONFIRMED
| Wires | Red = VDD, Black = GND, Yellow = DATA |
|---|---|
| **Catch** | **4.7k pull-up** DATA → 3.3V MUST |

---

### 18. Buzzer (5V passive) + 2N2222 — ✅ CONFIRMED
| **Catch** | Passive = **PWM tone chahiye** (Bruce karta hai). Active nahi |
|---|---|
| Transistor | 2N2222: base ← 1k ← GPIO, emitter → GND, collector → buzzer −, 10k base pulldown |

---

### 19. Resistors 1k/10k/220R/4.7k — ✅ CONFIRMED
| Chahiye | 10k ×2 (dividers) · 20k ×2 (**aapke paas 20k hai?**) · 1k ×2 (buzzer/IR) · 100R ×1 (IR) · 4.7k ×1 (DS18B20) · 10k ×2 (base pulldown) |
| **⚠️ Gap** | **20k** resistors — kit mein 1k/10k/220R/4.7k hai. **20k nahi hai!** |
| **Fix** | 10k+10k series = 20k ✓ (aapke paas 10k hain). Divider: R1=10k, R2=**2×10k series** = 20k |

---

## 🔴 MISSING / RISKY ITEMS — jo maine pehle miss kiye

| # | kya | kyun chahiye | cost |
|---|---|---|---|
| 1 | **SMA pigtail (IPEX→SMA)** **ya** co-ax taar | LoRa module par SMA nahi hai, sirf ANT pad | ₹50–90 |
| 2 | **20k resistors** | 2 dividers ke liye (10k+10k series se bana lo) | ₹0 (aapke paas 10k hain) |
| 3 | **RC for 2 RST lines** (10k + 100nF) | PN532 RSTO + LoRa RST power-on reset | ₹4 |
| 4 | **100nF ceramic ×3** | IR receiver, dividers, decoupling | ₹5 |
| 5 | **0.1µF + 100µF** | NRF24 — cart mein 100µF hai, 0.1µF chahiye | ₹2 |
| 6 | **Heat-shrink 3/5/8mm** | ✅ hai |
| 7 | **MicroSD card** | agar SD use karna hai (FAT32) | ₹200 |

---

## 📸 AAPKO PHOTO BHEJNI HAI — 6 items

Ye 6 cheezein 100% settle kar dengi. Har photo mein **pin labels dikhne chahiye**:

1. ⬜ **ESP32-S3 board** — top + bottom
2. ⬜ **2.8" TFT V1.2** — pin header, labels
3. ⬜ **LoRa SX1278** — SMA hai ya ANT pad
4. ⬜ **PN532 V3** — DIP switch position + pin labels
5. ⬜ **RDM6300** — pin labels
6. ⬜ **MT3608** — pot + pin labels

Photo bhejo → main 100% exact 4K wiring map bana dunga, **zero assumption**.

---

## 📊 CONFIDENCE SUMMARY

| Component | Confidence | Risk |
|---|---|---|
| CC1101, NRF24, Si5351, RDM6300, 315 kit, IR kit, TP4056, AMS1117, DS18B20, buzzer, buttons, resistors | **✅ 95–100%** | 🟢 |
| 5D rocker | ✅ 95% | 🟢 |
| 18650 + holder | ✅ 100% | 🟢 |
| PN532 V3 | ⚠️ 80% (DIP switch) | 🟡 |
| LoRa SX1278 | ⚠️ 75% (SMA vs pad) | 🟡 |
| MT3608 | ⚠️ 90% (setting) | 🔴 |
| **2.8" TFT V1.2** | ⚠️ **65% (pin order)** | 🔴 |
| **ESP32-S3 board variant** | ⚠️ **70%** | 🟡 |

**2 red flags, 3 yellow. Baaki 13 items pakka.**
