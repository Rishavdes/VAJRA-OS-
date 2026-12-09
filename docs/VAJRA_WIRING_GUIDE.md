# 🔌 VAJRA WIRING GUIDE — ZERO-ERROR BUILD PLAN

**Board:** ESP32-S3-DevKitC-1 **v1.1 N16R8** (Robu R263505)
**Validator:** `python3 build/validate_netlist.py` → **0 errors, 0 warnings**
**Diagram:** `docs/VAJRA_WIRING_DIAGRAM.svg` (+ `.png`)

---

## 🚨 SABSE PEHLE: 2 BADI GALTIYAN jo pichle pin map mein thi

Aapne jo board kharida hai wo **DevKitC-1 (44-pin dev board)** hai — *EdgeHax S3-PRO nahi*. Iska matlab:

### ❌ Galti 1 — GPIO 26, 27, 28–32 header par hi nahi hain
Pehle maine LoRa ko **CS 3 / IRQ 26 / RST 27** aur rocker ko **28–32** diya tha.
DevKitC-1 par **GPIO 26–32 bilkul broken out nahi hain** (module ke andar flash/PSRAM se juda hai).
👉 **Wo plan kaam hi nahi karta.** Ab sab kuch header-verified hai.

### ❌ Galti 2 — GPIO 48 par ADC nahi hai
Battery sense **GPIO 48** par tha. ESP32-S3 mein **ADC sirf GPIO1–20** par hai:
- **ADC1 = GPIO1–10** (Wi-Fi ON hone par bhi chalta hai) ✅
- **ADC2 = GPIO11–20** (Wi-Fi ON hote hi mar jata hai) ⚠️
- **GPIO21–48 par ADC channel hi nahi hai** ❌

👉 Battery GPIO 48 par lagate to `analogRead()` **0 ya garbage** deta → battery gauge hamesha dead.
**Fix: battery ab GPIO 4 (ADC1_CH3) par hai.**

---

## 📋 DevKitC-1 KA HEADER (yehi asli hai)

```
J1 (antenna ke paas se)                 J3 (antenna ke paas se)
 1  3V3   ┌──────┐                       1  GND
 2  3V3   │      │                       2  43  (UART0 TX)
 3  RST   │      │                       3  44  (UART0 RX)
 4  4     │      │                       4  1
 5  5     │ USB  │                       5  2
 6  6     │  C   │                       6  42
 7  7     │      │                       7  41
 8  15    │      │                       8  40
 9  16    │      │                       9  39
10  17    │      │                      10  38
11  18    │      │                      11  37  ❌ PSRAM
12  8     │      │                      12  36  ❌ PSRAM
13  3     │      │                      13  35  ❌ PSRAM
14  46    │      │                      14  0   BOOT button
15  9     │      │                      15  45  ❌ strap — KABHI NAHI
16  10    │      │                      16  48
17  11    │      │                      17  47
18  12    │      │                      18  21
19  13    │      │                      19  20  ❌ USB D+
20  14    │      │                      20  19  ❌ USB D-
21  5V    └──────┘                      21  GND
22  GND                                 22  GND
```

**Usable GPIO = 27** · **Used = 27** · **Spare = 0**

---

## 📌 FINAL PIN TABLE — har connection

| Header | GPIO | Signal | Kahan jaata hai | Note |
|---|---|---|---|---|
| **J1.4** | **4** | ADC_BATT | 18650 divider (100k/100k) | **ADC1** — Wi-Fi safe |
| **J1.5** | **5** | ROCKER_Y | 5D rocker VRy | **ADC1** |
| **J1.6** | **6** | LORA_DIO0 | LoRa SX1278 DIO0 | IRQ — zaroori |
| **J1.7** | **7** | BTN_NEXT | tactile button | pull-up, active LOW |
| **J1.8** | **15** | CS_TFT | TFT CS | |
| **J1.9** | **16** | TFT_DC | TFT DC | |
| **J1.10** | **17** | BTN_PREV | tactile button | |
| **J1.11** | **18** | I2C_SCL | PN532 + Si5351 | 4.7k pull-up |
| **J1.12** | **8** | I2C_SDA | PN532 + Si5351 | 4.7k pull-up |
| **J1.13** | **3** | — | **FREE** | strap, chhoda |
| **J1.14** | **46** | — | **FREE** | strap, chhoda |
| **J1.15** | **9** | ROCKER_X | 5D rocker VRx | **ADC1** |
| **J1.16** | **10** | CS_CC1101 | CC1101 CSN | |
| **J1.17** | **11** | SPI_MOSI | TFT SDI + CC1101 + NRF24 + LoRa | shared |
| **J1.18** | **12** | SPI_SCK | TFT SCK + CC1101 + NRF24 + LoRa | shared |
| **J1.19** | **13** | SPI_MISO | TFT SDO + CC1101 + NRF24 + LoRa | shared |
| **J1.20** | **14** | CS_LORA | LoRa NSS | |
| **J1.21** | — | **5V** | MT3608 VOUT+ | ⚠️ USB se nahi |
| **J3.2** | **43** | RF315_OUT | 315 RX (divider ke through) | optional |
| **J3.3** | **44** | RDM_RX | RDM6300 TX (divider ke through) | divider MUST |
| **J3.4** | **1** | IR_TX | IR LED cathode (100R series) | |
| **J3.5** | **2** | ONEWIRE | DS18B20 DQ | 4.7k pull-up |
| **J3.6** | **42** | BUZZER | 2N2222 base (1k) | 10k pull-down |
| **J3.7** | **41** | BTN_SEL | tactile button | |
| **J3.8** | **40** | IR_RX | VS1838B OUT | |
| **J3.9** | **39** | BTN_DOWN | tactile button | |
| **J3.10** | **38** | BTN_UP | tactile button | |
| **J3.16** | **48** | NRF24_CE | NRF24 CE | |
| **J3.17** | **47** | CS_NRF24 | NRF24 CSN | |
| **J3.18** | **21** | CC1101_GDO0 | CC1101 GDO0 | |

---

## ⚡ POWER TREE

```
18650 (3.0–4.2V) ──► TP4056 B+ ──► TP4056 OUT+ ──► SWITCH ──► MT3608 VIN+
                                                                 │
                                                         [5.0V set karo]
                                                                 ▼
                                                           5V RAIL ──┬──► ESP32 5V (J1.21)
                                                                     ├──► RDM6300 5V
                                                                     ├──► 315 RX VCC
                                                                     ├──► Buzzer +
                                                                     └──► AMS1117 IN
                                                                              │
                                                                        3.3V RAIL (22µF)
                                                                              ├──► ESP32 3V3
                                                                              ├──► TFT, CC1101, NRF24
                                                                              ├──► LoRa, PN532, Si5351
                                                                              └──► DS18B20, IR RX
```

**Current:** 3.3V rail ≈ 1.15 A · 5V rail ≈ 0.35 A · total ≈ **2.3 W → 0.62 A from 18650 → ~3.2 h**

### 🔴 4 POWER RULES
1. **MT3608 ko 5.0 V par set karo** — USB se pehle multimeter laga ke confirm karo
2. **ESP32 ke 3V3 pad se load mat uthao** — wo OUTPUT hai (board ka apna LDO)
3. **PN532 VCC par 5V kabhi nahi** — NFC chip 3.3V ka hai, jal jayega
4. **NRF24 VCC par 5V kabhi nahi** — 3.3V max, warna pakka jayega

---

## ⚡ 5V → 3.3V DIVIDERS (2 zaroori)

| line | series R1 | shunt R2 | output |
|---|---|---|---|
| RDM6300 **TX** → GPIO 44 | **10k** | **20k** → GND | 5×20/30 = **3.33 V** ✅ |
| 315 RX **DATA** → GPIO 43 | **10k** | **20k** → GND | 5×20/30 = **3.33 V** ✅ |

```
  5V signal ──[ 10k ]──┬──► ESP32 GPIO
                       │
                     [ 20k ]
                       │
                      GND
```

**Buzzer alag hai** — transistor se chalta hai, divider nahi:
```
GPIO 42 ──[ 1k ]──► 2N2222 base
                       ├──[ 10k ]── GND   (pull-down MUST)
2N2222 emitter ──► GND
2N2222 collector ──► buzzer (−)
buzzer (+) ──► 5V rail
```

---

## 🔧 SOLDERLESS BREADBOARD POWER BUS

MB102 par 4 rails hote hain (2 upar, 2 neeche), har rail 2 halves mein bati hoti hai.

```
UP-LEFT  (+) = 5V     UP-LEFT  (−) = GND
DOWN-LEFT (+) = 3V3   DOWN-LEFT (−) = GND
```

**MUST:**
- **Left aur right halves ko jumper se jodo** — warna 3.3V sirf aadhe board tak pahunchega (aur tab "module dead" lagega, par asal mein power hi nahi)
- **5V aur 3V3 kabhi aapas mein na jodo** — MT3608 jal jayega
- **GND ek hi point par sab** (star ground) — NRF24 ke current spikes se ESP32 reset ho sakta hai
- **NRF24 ke VCC–GND pin par hi 100µF + 0.1µF** — breadboard ke doosre end par nahi

---

## 🎯 MODULE KE APNE PINS (product ke hisaab se)

### 2.8" TFT ST7789 V1.2 (Robu R260027)
| module pad | jaye |
|---|---|
| VCC | 3V3 |
| GND | GND |
| **CS** | GPIO 15 |
| **DC** (ya RS) | GPIO 16 |
| **SDI** (MOSI) | GPIO 11 |
| **SCK** | GPIO 12 |
| **SDO** (MISO) | GPIO 13 |
| RST / RESET | **3V3 par tied** (GPIO nahi) |
| BL / LED | **3V3 par tied** (always ON) |

### CC1101 SMA 433 (FlyRobo 1993)
| pad | jaye |
|---|---|
| VCC / 3V3 | 3V3 |
| GND | GND |
| **CSN** | GPIO 10 |
| **SCK** | GPIO 12 |
| **MOSI** | GPIO 11 |
| **MISO** | GPIO 13 |
| **GDO0** | GPIO 21 |
| **GDO2** | **nc** (jaan bujh kar) |
| ANT | SMA stub (included) |

### NRF24L01+ PA+LNA SMA (Robu 18826)
| pad | jaye |
|---|---|
| VCC | 3V3 **+ 100µF + 0.1µF** |
| GND | GND |
| **CSN** | GPIO 47 |
| **CE** | GPIO 48 |
| **SCK** | GPIO 12 |
| **MOSI** | GPIO 11 |
| **MISO** | GPIO 13 |
| IRQ | nc |

### LoRa SX1278 433 (FlyRobo 847)
| pad | jaye |
|---|---|
| 3.3V | 3V3 |
| GND | GND |
| **NSS** | GPIO 14 |
| **SCK** | GPIO 12 |
| **MOSI** | GPIO 11 |
| **MISO** | GPIO 13 |
| **DIO0** | GPIO 6 ← **IRQ, code ke bina start nahi hoga** |
| RST | **3V3 par tied** (RadioLib rst = -1) |
| ANT | SMA whip (case ke bahar) |

### PN532 NFC V3
**DIP switch → I2C mode** (pehle ye karo, warna 3.3V/5V galat mode mein ja sakta hai)
| pad | jaye |
|---|---|
| **3.3V** | 3V3 ← **5V NAHI** |
| GND | GND |
| **SDA** | GPIO 8 |
| **SCL** | GPIO 18 |
| RSTO | nc |
| IRQ | nc |

### Si5351A (Robu R196228)
| pad | jaye |
|---|---|
| VIN | 3V3 |
| GND | GND |
| SDA | GPIO 8 |
| SCL | GPIO 18 |

### RDM6300 (5V)
| pad | jaye |
|---|---|
| 5V | 5V rail |
| GND | GND |
| **TX** | divider → GPIO 44 |
| ANT | coil, metal se door |

### 315 MHz RX (5V, optional)
| pad | jaye |
|---|---|
| VCC | 5V rail |
| GND | GND |
| **DATA** | divider → GPIO 43 |

### DS18B20
| pad | jaye |
|---|---|
| VDD | 3V3 |
| GND | GND |
| **DQ** | GPIO 2 **+ 4.7k pull-up to 3V3** |

### 5D Rocker (analog mode — 5 pin nahi, 4 pin)
| pad | jaye |
|---|---|
| VCC | 3V3 |
| GND | GND |
| **VRx** | GPIO 9 (ADC1) |
| **VRy** | GPIO 5 (ADC1) |
| **SW** | GND (press = LOW) ← **GPIO ki zarurat nahi**, pull-up internal |

### Buttons (5 × tactile 6×6×5)
Har button ke 2 pin: **ek → GND, doosra → GPIO**. Internal pull-up.
`PREV 17 · NEXT 7 · UP 38 · DOWN 39 · SEL 41`

### IR (kit 69)
- IR LED: anode → **3.3V via 100Ω**, cathode → **GPIO 1**
- VS1838B: VCC → 3V3, GND → GND, OUT → **GPIO 40**

---

## ⚠️ FIRMWARE KO UPDATE KARNA HOGA

Mere pichle commit ke pins ab **purane** ho gaye (header par nahi the). Naya map:
`build/netlist.py` — isse `vajra-s3.ini` + `interface.cpp` regenerate karna hoga.
**Aap bolo to main ye update + push kar deta hoon.**

---

## 🧪 POWER-ON CHECKLIST (is order mein!)

### Step 0 — kuch bhi connect karne se pehle
1. **Multimeter continuity** — 5V rail aur GND rail ke beech **short nahi** hona chahiye (beep nahi aana chahiye)
2. **5V aur 3V3 rail ke beech short nahi** (beep nahi)
3. Battery polarity — **+ red, − black**, ulti = TP4056 jal jayega

### Step 1 — power only
4. TP4056 OUT+ → switch → MT3608 VIN+
5. MT3608 ko **5.0V** par set karo (pot ghuma ke, multimeter se confirm)
6. AMS1117 IN → 5V, OUT par **3.3V** aana chahiye
7. **Abhi koi module mat lagao** — sirf rails check karo

### Step 2 — ESP32 alone
8. ESP32 5V pad ← 5V rail, GND ← GND
9. USB cable lagao → **device enumerate hona chahiye** (`ls /dev/ttyUSB*` / `ttyACM*`)
10. `pio run -e vajra-s3 -t upload` → boot message aaye
11. **Agar boot loop** → MT3608 3.3V par set hai ya PSRAM setting galat (`qio_opi`)

### Step 3 — ek ek module
12. **TFT pehle** → screen par kuch dikhna chahiye
13. **I2C scan** → PN532 (0x24) + Si5351 (0x60) mile
14. **CC1101** → spectrum screen
15. **NRF24** → scan mode
16. **LoRa** → "LoRa pins configured" aaye, error nahi
17. **5V modules LAST** (divider ke saath) → RDM6300, 315 RX

### Step 4 — final
18. Battery + USB dono lagao → TP4056 charge karega, device chalta rahega
19. Battery voltage multimeter se **GPIO 4** par check karo → ~2.1V aana chahiye (4.2V ka half)

---

## 🚫 KABHI NA KARO

| ❌ | kyun |
|---|---|
| GPIO **35 / 36 / 37** use karna | N16R8 ka **octal PSRAM** — board crash |
| GPIO **45** par kuch lagana | strap pin, HIGH = **board boot hi nahi hoga** |
| GPIO **19 / 20** use karna | native USB |
| GPIO **0** use karna | onboard **BOOT button** already hai |
| PN532 VCC par 5V | NFC chip jal jayega |
| NRF24 VCC par 5V | module jal jayega |
| 5V signal bina divider GPIO par | ESP32 pin jal jayega |
| MT3608 ko 3.3V par set karna | AMS1117 dropout → ESP32 boot loop |
| SPI par 2 CS ek saath LOW | bus clash, data corrupt |
| Breadboard ke rail halves na jodna | aadhe modules ko power nahi milegi |
| Battery ulti lagana | TP4056 + MT3608 jal jayenge |

---

## 📁 FILES

| file | kya |
|---|---|
| `docs/VAJRA_WIRING_DIAGRAM.svg` / `.png` | **ye diagram** |
| `docs/VAJRA_WIRING_GUIDE.md` | **ye document** |
| `build/netlist.py` | single source of truth — pins yahan |
| `build/validate_netlist.py` | `0 errors` check |
| `build/make_diagram.py` | diagram generator |
