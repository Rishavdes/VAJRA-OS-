# VAJRA — Stage Plan (Robu pehle, FlyRobo baad mein)

**Sawaal:** "Robu ke items se VAJRA bana sakte hain? FlyRobo baad mein add kar sakte hain?"

**Jawab: HAAN. Aur Stage 1 (Robu-only) asal mein aasaan hai, mushkil nahi.**

---

## Kyun aasaan hai — ek line mein

Poora build ka mushkil hissa **GPIO budget** hai (27/27, zero spare). Stage 1 mein
FlyRobo ke 8 module **nahi** honge → **wo 8 GPIO khaali honge**. Isliye Stage 1 mein
**TFT ka RESET problem bhi hal ho jaata hai** (jo full build mein hal nahi tha).

---

## STAGE 1 — Robu box se (aaj hi bana sakte hain)

### Kya lagega

| Module | Robu SKU | GPIO |
|---|---|---|
| ESP32-S3 S3-PRO board | R263505 | — |
| 2.8" TFT ILI9341 | R260027 | 11, 12, 13, 15, 16, **14** |
| PN532 NFC | 699611 | 8, 18 |
| Si5351 clock gen | R196228 | 8, 18 *(shared I2C)* |
| NRF24L01+PA+LNA | 18826 | 47, 48 + 11, 12, 13 |
| IR receiver VS1838B | 43987 | 40 |
| IR LED | 43987 | 1 |
| 5× tactile button | 618182 | 17, 7, 38, 39, 41 |
| Battery ADC | — | 4 |
| **Total** | | **18 GPIO / 27** |

**Power (poora, kuch baaki nahi):**
```
18650 → TP4056 → slide switch → MT3608 (5.0V) → 5V rail
                                        └──→ AMS1117-3.3 → 3V3 rail (22µF)
```

### Stage 1 mein kya KAAM karega

| Feature | Status |
|---|---|
| Display UI (240×320) | ✅ |
| 5 buttons navigation | ✅ |
| **NFC / RFID 13.56 MHz** (Mifare, NTAG, phone) | ✅ PN532 |
| **2.4 GHz** scan / sniffer / mousejacker | ✅ NRF24 |
| **Si5351** — clock generator, VNA sweep, signal source | ✅ |
| **IR** receive + transmit | ✅ |
| Battery level on screen | ✅ |
| Device power, charge, switch | ✅ |

**Ye khud mein ek poora kaam karta hua device hai.** Flipper Zero ke bahut se kaam cover.

---

## STAGE 2 — FlyRobo box aane par (plug-in, dobara nahi banana)

| Module | FlyRobo SKU | Naya GPIO |
|---|---|---|
| CC1101 433 MHz | 1993 | 10 (CS), 21 (GDO0) |
| LoRa SX1278 | 847 | 6 (DIO0) |
| **315 MHz RX** | 1103 | 43 |
| **RDM6300 125 kHz RFID** | 1124 | 44 |
| 5D rocker joystick | 2955 | 5, 9 |
| DS18B20 temp | 1124→temp | 2 |
| **Total naya** | | **8 GPIO** |

**Plus 1 reassignment:** GPIO 14 abhi **TFT RESET** hai → Stage 2 mein wo **LoRa CS** banega.
TFT ka RESET phir **3V3 par tie** ho jaayega (option A — soft-reset nahi, par kaam karta hai).

```
Stage 1: 18 GPIO
Stage 2: +8 naye, 1 rename  =  27 GPIO   ← full build
```

**Kuch bhi dobara nahi banana padega.** Bas 8 module breadboard par add honge + TFT ki
ek wire 3V3 par shift hogi.

---

## Stage 1 mein jo NAHI hoga (aur kyun — honest list)

| Cheez | Kyun nahi | Kab aayega |
|---|---|---|
| Sub-GHz 433/315 MHz **transmit** | CC1101 FlyRobo mein hai | Stage 2 |
| **LoRa** long range | FlyRobo | Stage 2 |
| **125 kHz RFID** (EM4100 cards) | RDM6300 FlyRobo | Stage 2 |
| **Joystick** (analog) | Robu box mein nahi | Stage 2 — tab tak 5 buttons |
| **Buzzer** | 2N2222 driver ko **1k + 10k** chahiye, aur **resistor kit FlyRobo mein hai** | Stage 2 |
| **DS18B20** temp | 4.7k pull-up chahiye = FlyRobo | Stage 2 (ya internal pull-up se try) |

> ⚠️ **Note:** aapke paas Robu box mein **ek bhi resistor nahi** hai. Isliye Stage 1 mein
> koi bhi cheez jo resistor maangti hai — skip. Ye **koi problem nahi**, bas Stage 2 ka kaam hai.

---

## Stage 1 ka exact pin map (18 pins)

```
4  = BATT_ADC       1  = IR_TX        7  = BTN_NEXT     8  = I2C_SDA
9  = (KHAALI)       5  = (KHAALI)     6  = (KHAALI)     2  = (KHAALI)
10 = (KHAALI)       11 = SPI_MOSI     12 = SPI_SCK      13 = SPI_MISO
14 = TFT_RST        15 = CS_TFT       16 = TFT_DC       17 = BTN_PREV
18 = I2C_SCL        21 = (KHAALI)     38 = BTN_UP       39 = BTN_DOWN
40 = IR_RX          41 = BTN_SEL      43 = (KHAALI)     44 = (KHAALI)
47 = CS_NRF24       48 = NRF24_CE
```
**9 pin Stage 2 ke liye aarakhe hue** — chhuona nahi.

**TFT ki baaki 2 wire:**
- `LED / BL` → **5V** (3V3 nahi — backlight 30-100 mA leta hai)
- `VCC` → **5V** (TFT ka J1 jumper **OPEN** rakhna)

---

## Order — Stage 1 kya pehle

| # | Step | Test |
|---|---|---|
| 0 | MT3608 ko **5.0V set** karo, koi load nahi. *(CCW = zyada voltage — ulta hai!)* | Multimeter: 5.0 V |
| 1 | 3V3 rail banao (AMS1117). **AMS1117 unsoldered aata hai** — pehle solder | Multimeter: 3.3 V |
| 2 | ESP32 board lagao, USB-C se ON, `blink` chalao | LED blink |
| 3 | TFT — **sirf TFT**, baaki kuch nahi. `tft_probe` sketch chalao | Serial: driver name |
| 4 | PN532 (SW1=ON SW2=OFF) + Si5351 → I2C scan | **0x24** aur **0x60** |
| 5 | NRF24 (+100µF cap VCC-GND par) | SPI detect |
| 6 | IR RX + 5 buttons | Serial par button names |
| 7 | 18650 + TP4056 + switch → poora battery se chalao | 3.2 h backup |

**Har step ke baad rukna. Ek saath sab mat lagana.** Agar kuch jale to pata rahe kaun.

---

## Ek risk jo abhi bhi hai

**TFT ka driver:** Robu ka SKU R260027 "V1.2" hai, controller **ILI9341** hona chahiye
(red board). Par Robu ke **3 TFT SKU ka description same copy-paste hai**, isliye page se
confirm nahi hota.

**Isliye:** `build/tft_probe/` sketch chalao — wo ILI9341 aur ST7789 **dono** try karta hai
aur Serial par bata deta hai. **Tab hi** firmware ka board config lock karo.

Bruce firmware mein dono boards hain:
`esp32s3-ili9341` aur `esp32s3-st7789` — jo milega wahi use karenge.

---

## Bottom line

| Sawaal | Jawab |
|---|---|
| Robu items se VAJRA ban sakta hai? | **HAAN** — 18 GPIO, poora power, display + NFC + 2.4GHz + IR + buttons |
| FlyRobo baad mein add ho sakta hai? | **HAAN** — 8 GPIO aarakhe hue hain, kuch dobara nahi banana |
| Stage 1 mein koi compromise? | **Nahi** — TFT RESET ko pin mil jaata hai (full build mein nahi milta tha) |
| Kab tak? | **Aaj hi shuru** — bas MT3608 5.0V par set karo aur AMS1117 solder karo |
