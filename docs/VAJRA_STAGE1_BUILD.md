# VAJRA — STAGE 1 BUILD (Robu box only)

**Yehi file follow karo, step-by-step. Har step ke baad rukna.**

---

# PART A — 4 rules jo damage rok dete hain

Aap ne kaha: *"short circuit, module damage, code error, galat connection, galat power — kabhi na ho."*
Har rule ke saath **ek concrete check** hai. Rule yaad rakhne ki zarurat nahi — **check kar lena** hai.

### Rule 1 — SHORT CIRCUIT na ho
**Check:** Power dene se **pehle** multimeter ko **continuity (beep)** mode par rakho.
- **+5V pad aur GND pad** ke beech probe → **beep nahi aani chahiye**
- **+3.3V pad aur GND pad** → **beep nahi**
- Beep aayi = **short hai. Power mat do.** Pehle wire dhundo.

### Rule 2 — MODULE DAMAGE na ho
**Check:** Har module ka **VCC** pehle multimeter se naapo ki wahi rail hai jo chahiye.

| Module | VCC kitna? | Galat diya to |
|---|---|---|
| TFT (R260027) | **5V** (J1 open) | 5V + J1 **closed** = jal jayega |
| PN532 | **3V3** | 5V = chalega par garam |
| Si5351 | **3V3** ya 5V (regulator hai) | safe |
| NRF24L01+**PA+LNA** | **3V3 sirf** | **5V = turant mar jaayega** |
| ESP32-S3 | 5V (USB ya 5V pin) | 3V3 pin par 5V = **mar jaayega** |

### Rule 3 — GALAT CONNECTION na ho
**Check:** Har wire lagane se pehle **"ek wire, ek photo"** — ek waqt par ek hi wire.
10 wire ek saath lagane par galti pakadni namumkin hai.

### Rule 4 — POWER sahi bate
**Check:** Baad mein power budget (Part D). Pehle sirf **ESP32 akela** — koi module nahi.

---

# PART B — PRE-FLIGHT (aaj, power ke bina)

### Chahiye
| Tool | Kyun | Hai? |
|---|---|---|
| **Multimeter** (₹150 wala bhi chalega) | Har step ka gate. **Iske bina shuru mat karo** | ? |
| Soldering iron | AMS1117 unsoldered aata hai; headers | ? |
| Small screwdriver / plier | jumper wire nikalne ke liye | ? |

> **Agar multimeter nahi hai:** pehle wo lo. Multimeter ke bina ye build **jua khelna** hai —
> aap ko pata hi nahi chalega ki 5V rail 5V hai ya 5.8V, ya koi short hai ya nahi.

### Pehla check — board ka silkscreen (photo se confirm ho gaya)

Aapki bheji photo se ye **pakka** hua:

| Cheez | Status |
|---|---|
| **ESP32-S3-WROOM-1** module | ✅ silkscreen par saaf |
| **2× USB-C** | ✅ |
| **RESET** aur **BOOT** button | ✅ dono physical buttons hain |
| **4-pin header** | ✅ label **`SCL SDA VCC GND`** (board ke kinare se) |
| **BATT pads** | ⚠️ photo mein nahi dikhe — bottom side dekhna |
| **SD slot** | ✅ board par hai |

**`SCL SDA VCC GND` ka matlab:** ye **I2C connector** hai — PN532 aur Si5351 seedha yahan
plug ho sakte hain (jumper wire ke saath). Bahut acha — I2C ke liye header se pin lene ki
zarurat nahi.

⚠️ **Par `VCC` kitna volt deta hai — ye photo se pata NAHI chalta.**
**Multimeter se naapo:** `VCC` aur `GND` ke beech → **3.3V aana chahiye**.
Agar **5V** aa raha hai to **PN532 chalega, Si5351 chalega** — par dhyaan se.
**Ye naapna zaroori hai. Iske bina aage mat badho.**

---

# PART C — STEP 1 (aaj ka kaam, ~30 min)

**Is step mein koi module nahi lagega. Sirf battery + MT3608 + AMS1117 + ESP32.**

## 1.1 — Multimeter seekho (5 min)
Black probe → **COM**, red probe → **VΩmA**. Dial ghumao:
- **Continuity (🔊/ diode symbol)** = beep — **connection check** ke liye
- **DC voltage `V⎓ 20`** = voltage naapne ke liye

**Test:** dono probe aapas mein touch karo → **beep aani chahiye**.
Beep nahi aayi = probe ya dial galat. **Yahan tak theek karo, aage nahi.**

## 1.2 — 18650 polarity (5 min) 🔴 SABSE BADA RISK

Aapke paas 18650 **cell** hai (holder aapke paas pehle se hai).

- Cell ka **flat/chamakdar side = MINUS (−)**
- **Ubhra hua nub wala side = PLUS (+)**
- Holder ke **red wire = +**, **black wire = −**

**Check:** cell holder mein daalo → **red wire se `+` par probe** → **+3.7V** aana chahiye.
**Minus aa raha hai = ULTA HAI. Turant nikaalo.**

> ⚠️ **TP4056 abhi mat lagao.** Pehle sirf cell → MT3608.

## 1.3 — MT3608 ko 5.0V par set karo (10 min) 🔴

**Koi load nahi. Sirf multimeter.**

```
18650 (+) ──→ MT3608 VIN+
18650 (−) ──→ MT3608 VIN−
              MT3608 VOUT+ ──→ multimeter RED
              MT3608 VOUT− ──→ multimeter BLACK
```

1. Multimeter **DC 20V** par
2. Reading dekho (2V–28V kuch bhi ho sakta hai)
3. **Pot ko CCW (ulti taraf) ghumao → voltage BADHTA hai**
   *(Robu page: "Turning the pot CW decreases the output voltage, CCW increases")*
4. **5.0 V** par rok do (4.95–5.05 chalega)
5. **12V se zyada hone se pehle hi rokna** — warna TFT jal jayega

**Worksheet mein likho:** `MT3608 output = _____ V`

## 1.4 — AMS1117 module solder karo (10 min)

Module **unsoldered** aata hai. 4 pin: **IN+ / IN− / OUT+ / OUT−** (ya IN/OUT/GND).

**Solder ke baad continuity test:**
- `IN+` aur `OUT+` ke beech → **beep NAHI** (warna regulator bypass, 5V seedha 3V3 rail par = sab jal)
- `IN−` aur `OUT−` ke beech → **beep AANI chahiye** (dono GND hain)

## 1.5 — 3V3 rail test

```
MT3608 VOUT+ ──→ AMS1117 IN+
MT3608 VOUT− ──→ AMS1117 IN−
AMS1117 OUT+ ──→ multimeter RED  (3.3V expected)
AMS1117 OUT− ──→ multimeter BLACK
```

- **3.3 V** aana chahiye (3.25–3.35)
- Module par **red LED** jalni chahiye
- Agar **5V** aa raha hai → **OUT pad galat hai, turant hatao**

**Worksheet:** `3V3 rail = _____ V`

## 1.6 — ESP32 akela chalao (sabse safe test)

**Kuch bhi module mat lagao. Sirf USB-C cable se laptop/charger se jodo.**

> **Kaunsa USB port?** Board par 2 hain. Ek par chip hai (USB-serial), ek seedha ESP32 ka.
> **Dono try karo** — jo port par computer `COM`/`tty` dikhaye, wahi **UART** port hai.
> *(Aap bottom side ki photo bhejo to main label confirm kar dunga.)*

1. Cable lagao → **power LED** jalni chahiye
2. Windows/Linux par **naya COM port** dikhna chahiye
3. `power` (ya `idf.py`) se flash karo:

```bash
cd build/tft_probe      # ya koi bhi simple blink sketch
pio run -t upload
pio device monitor
```

**Success = Serial par kuch print hua.**
**Fail = aage mat badho.** Pehle ye theek karo (boot mode: BOOT dabao → RESET dabao → BOOT chhodo).

## 1.7 — Battery se chalao (aakhri test)

USB nikaalo. `BATT` pads par **3.7V** do (polarity check karke).

- Board boot hona chahiye
- **3V3 rail par 3.3V** rehna chahiye (load ke saath)

**Bas. Step 1 khatam.** Ab TFT lagega — par uske liye driver confirm karna hai pehle.

---

# PART D — POWER BUDGET (Step 2 se pehle padho)

| Rail | Kaun leta hai | Current |
|---|---|---|
| **5V** | TFT VCC + TFT backlight | 55–100 mA |
| **5V** | ESP32 board | 100–250 mA (Wi-Fi par spike 500 mA) |
| **3.3V** | PN532 | 100–150 mA (peak) |
| **3.3V** | NRF24 PA+LNA | 15 mA idle, **115 mA transmit** |
| **3.3V** | Si5351 | 30 mA |
| **3.3V** | IR receiver | 1 mA |

**3.3V total ≈ 300 mA peak** → AMS1117 se aaram se (800 mA rating) ✅
**5V total ≈ 350 mA** → MT3608 se ✅

**⚠️ Do cheezein:**
1. **NRF24 ke VCC par 100µF + 0.1µF capacitor** — aapke paas **100µF hai** (Rubycon).
   Ye optional nahi hai. Iske bina NRF24 random reset karega.
2. **AMS1117 garam hoga** — 5V→3.3V par (5−3.3)×0.3 = **0.5W**. Normal hai.

---

# PART E — ROBU BOX SE VAJRA KYA KAR SAKTA HAI

Ye **Bruce firmware** ke asli features hain jo **aapke Robu items se** chalte hain.

## ✅ Abhi (Stage 1) — 18 GPIO

### Wi-Fi (ESP32 ka built-in radio)
| Feature | Note |
|---|---|
| Wi-Fi scan / signal graph | access points, RSSI |
| **Beacon spam** | fake SSID flood |
| **Deauth** | ⚠️ sirf apne network par, kanooni nahi |
| **Evil portal / captive portal** | login page clone |
| Packet monitor | raw 802.11 frames |
| **WebUI** | phone se device control Wi-Fi par |

### BLE (built-in)
| Feature | Note |
|---|---|
| BLE scan | devices + services |
| **Bad-BLE** | BLE keyboard se keystroke injection |
| BLE spam | Apple/Samsung/Google popup flood |

### BadUSB (native USB-C)
| Feature | Note |
|---|---|
| **DuckyScript** payload | device = USB keyboard |
| `.txt` payloads | LittleFS se load |

### RFID / NFC 13.56 MHz — **PN532** ⭐
| Feature | Note |
|---|---|
| **Read tag** | MIFARE Classic, NTAG — UID + sectors |
| **Clone** | clonable cards |
| **Emulate** | saved tag present karna (NDEF + ISO14443-4) |
| **Write NDEF** | NFC tag par URL/text |
| Save / load dumps | LittleFS |

### 2.4 GHz — **NRF24L01+PA+LNA** ⭐
| Feature | Note |
|---|---|
| Spectrum / scanner | channel activity |
| **MouseJack** | vulnerable wireless mouse/keyboard |
| 2.4 spam | adv flood |
| Jammer | ⚠️ illegal, sirf lab |

### IR — IR LED + VS1838B ⭐
| Feature | Note |
|---|---|
| **TV-B-Gone** | TV/AC band |
| Custom IR codes | NEC, SIRC, RC5, RC6, Samsung32 |
| **IR read / capture** | remote ka signal seekhna |
| IR jammer | ⚠️ |

### Si5351 — clock generator ⭐
| Feature | Note |
|---|---|
| 8 kHz – 160 MHz output | 3 independent channels |
| **"Poor man's VNA"** | SWR/antenna sweep |
| Signal source | testing ke liye |

### UI / system
| Feature | Note |
|---|---|
| 240×320 colour display | 5 buttons se navigate |
| Battery gauge | ADC se %, screen par |
| QR code generator | |
| File manager (LittleFS) | |
| JS scripting + serial commands | |

---

## ❌ Stage 1 mein NAHI (FlyRobo aane par)

| Feature | Module | Kab |
|---|---|---|
| **Sub-GHz 315/433/868 transmit + receive** | CC1101 | Stage 2 |
| **LoRa long range** | SX1278 | Stage 2 |
| **125 kHz RFID** (EM4100, office cards) | RDM6300 | Stage 2 |
| Temperature logging | DS18B20 | Stage 2 |
| Analog joystick | 5D rocker | Stage 2 |
| Sound / buzzer | 2N2222 + resistors | Stage 2 |
| **TFT touch** | 1 extra GPIO | Stage 2 |
| **SD card** | 1 extra GPIO | Stage 2 |

**Ye koi kami nahi** — Stage 1 khud mein poora kaam karta device hai. Sub-GHz aur 125 kHz
Stage 2 mein **bina kuch dobara banaye** add ho jayenge.

---

# PART F — AGLA STEP (mujhe kya chahiye)

1. **Multimeter hai ya nahi?** — Jawab do. Nahi hai to pehle wo lena hai.
2. **`VCC` pad ka voltage** (I2C 4-pin header par) — 3.3V ya 5V?
3. **Board ki BOTTOM photo** — BATT pads dhoondhne ke liye
4. **TFT ki back side photo** — **J1 jumper** (sabse zaroori, TFT jalne se bachata hai)

---

*Stage 1 plan: `docs/VAJRA_STAGE_PLAN.md` · Photo list: `docs/VAJRA_PHOTO_CHECKLIST.md`*
*Har number jo aap naapte ho — worksheet mein likho. Wahi mera input hoga.*
