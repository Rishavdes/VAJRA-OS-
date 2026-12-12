# VAJRA — asli rukawatein (walls), rank ke saath

Aapne poochha: *"what wall is standing between our VAJRA device creation?"*

Multimeter kharab ho gaya — par **wo sirf 1 rukawat thi, aur 4 mein se 3
kaam uske bina ho jaate hain**.

Neeche **har wall** hai: asli hai ya nahi, aur **kitne minute mein tootegi**.

---

## 0. Ek line ka jawab

**Sabse badi rukawat meter nahi hai — wo ye hai ki humne abhi tak board ko
ON hi nahi kiya.**

Aaj tak hum sirf **kagaz par** kaam kar rahe hain (pin map, wiring, photos,
datasheet). **Board ek baar USB par laga ke, LED jal gayi — uske baad hi
pata chalega ki plan sach mein kaam karta hai ya nahi.**

Aur us test ke liye **kisi multimeter ki zarurat nahi**. Sirf **USB cable** aur
**laptop**.

---

## 1. 🟥 WALL #1 — Board aaj tak ON nahi hua (ASLI, sabse badi)

| | |
|---|---|
| **Kya ruk raha** | Pata nahi board zinda hai, boot hota hai, ya dead |
| **Kya chahiye** | **USB-C data cable** + laptop |
| **Kitna time** | **2 minute** |
| **Meter chahiye?** | ❌ **nahi** |

**Kaise todna hai:**

1. USB-C cable se board laptop mein lagao.
2. Laptop mein **naya COM port** aaya? (Windows: Device Manager → Ports)
3. Board par **teen chhote LED** hain — `GPIO 40` orange, `GPIO 41` white,
   `GPIO 42` green. Ye **kisi wire ke bina** jal sakte hain.

> ⚠️ **Cable data wali honi chahiye.** Market mein sirf-charging cables milti
> hain jinme data ke 2 taar nahi hote. Agar COM port na aaye — **pehle cable
> badlo**, board ko dosh mat do.

**Iske baad hum "guess" nahi kar rahe honge — hum dekh rahe honge.**

---

## 2. 🟥 WALL #2 — Software install nahi hai (ASLI)

| | |
|---|---|
| **Kya ruk raha** | Code likha hai par chalane ki jagah nahi |
| **Kya chahiye** | **Arduino IDE** (aasaan) ya **PlatformIO** (better) |
| **Kitna time** | **20–30 min** (download slow ho sakta hai) |
| **Meter chahiye?** | ❌ nahi |

**Board ka naam:** `ESP32-S3-WROOM-1 N16R8` — **16 MB flash + 8 MB PSRAM**.
Arduino IDE mein board **"ESP32S3 Dev Module"** chunna hai, aur settings:

| Setting | Value | Kyun |
|---|---|---|
| Flash Size | **16MB (128Mb)** | board 16MB ka hai |
| PSRAM | **OPI PSRAM** | N16**R8** = octal PSRAM |
| USB CDC On Boot | **Enabled** | serial native USB se aayega |
| Upload Mode | UART0/HW CDC | default theek |

> ⚠️ **Ye 4 settings galat hui to board boot hi nahi hoga** aur aapko lagega
> board kharab hai. Ye ek line baar-baar padho.

---

## 3. 🟨 WALL #3 — Multimeter dead (ASLI, par chhoti)

| | |
|---|---|
| **Kya ruk raha** | 3 voltage readings + short test |
| **Meter ke bina ho sakta?** | ✅ **haan — 80%** |

**Kaise:** Stage 1 mein **sab kuch USB se chalega**. USB 5V deta hai → board ka
apna AMS1117 3.3V banata hai → wahi 3.3V TFT aur modules ko jaata hai.

**Isliye in teeno ki zarurat Stage 1 mein hi nahi:**

| Cheez | Stage 1 mein chahiye? | Kyun |
|---|---|---|
| 18650 cell | ❌ nahi | USB se power |
| **MT3608** (5V boost) | ❌ nahi | USB 5V de raha hai |
| **AMS1117** (3.3V) | ❌ nahi | board par pehle se hai |
| Fuse/beep test | ❌ nahi | board apne aap bata dega |

**Meter ka kaam sirf 2 jagah bacha:**
- **Short test** → isko **firmware se** karenge (pin ko pull-up karke padho — 0V = short)
- **Voltage verify** → ESP32 khud voltmeter ban jata hai (10K+10K divider,
  code `docs/VAJRA_METER_FAULT_DIAGNOSIS.md` mein)

✔️ **Board `VCC` ka 3.3V already confirm ho chuka** (Robu page + pinout PDF) —
wo reading kabhi chahiye hi nahi thi.

---

## 4. ✅ WALL #4 — TFT ka `J1` jumper (**YE WALL NAHI HAI**)

Pehle main isko rukawat bata raha tha. **Galti thi.** Simple rule se ye khatam:

> ## 🟢 TFT ko hamesha **3.3V** do. **5V kabhi nahi.**

**Kyun ye safe hai — dono haalaton mein:**

| J1 ki halat | 3.3V dene par | 5V dene par |
|---|---|---|
| **Closed** (solder blob) | ✅ perfect — panel ko seedha 3.3V | 🔥 **jal jayega** |
| **Open** | regulator 3.3V ko aur neeche gira dega → display **blank/dim**, **kuch nahi jalega** | ✅ chalta |

**Yaani 3.3V = dono case mein safe.** Aur agar 3.3V par display **blank** aaye,
to iska matlab **J1 open hai** — tab 5V dena safe hai (kyunki closed hota to
3.3V par chal jata).

**Isliye:** `J1` ki photo, beep, kuch nahi chahiye. **Bas "3.3V pehle, 5V kabhi
nahi" ka rule follow karo.** J1 khud bata dega.

---

## 5. ✅ WALL #5 — I2C ka 1.27mm connector (**YE BHI WALL NAHI**)

Board par **4-pin I2C header 1.27mm pitch** ka hai. Aapke PN532 ke cables
**2.54mm** hain — wo usme nahi ghusenge.

**Par iski zarurat hi nahi:**
- Board ke **dono taraf 2.54mm pin headers** hain (foto mein peele headers)
- I2C = **`SDA` GPIO 8**, **`SCL` GPIO 18** — **dono side header par hain**
- Wahan se **normal dupont jumper** lag jayegi

**1.27mm connector ko chhod do.** Wo sirf tab kaam aayega jab case banega.

---

## 6. ✅ WALL #6 — Board ka SD slot ka mapping (**Stage 1 mein zarurat nahi**)

SD card Stage 1 mein **optional** hai. Pehle board + display chale, phir SD.
Mapping ka masla baad mein — `docs/VAJRA_SD_WHICH_SLOT.md`.

---

## 7. 🔴 WALL #7 — NAYA MILA: onboard LED vs hamare pins (**ASLI, par Stage 1 mein nahi**)

Pinout PDF padhte hue ye mila:

| Board par LED | GPIO | Hamare plan mein wo pin |
|---|---|---|
| Orange LED | **40** | `IR_RX` |
| White LED | **41** | `BTN_SEL` |
| Green LED | **42** | `BUZZER` |

**Matlab:** jab aap buzzer bajayenge, **green LED bhi jalegi**. Aur `BTN_SEL`
dabane par **white LED** jalegi.

**Ye khatarnak nahi hai** (LED ke saath resistor lagaa hai), par ye **badsoorat**
hai aur pin par extra load daalta hai.

**Stage 1 mein ye faayda hai:** inhi LEDs se test karenge — **kisi wire ke bina**.
**Stage 2 se pehle** decide karna hoga: LED rakhein ya signal. Ye ek chhoti
trade-off hai, main us waqt 2 option dunga.

---

## 8. Summary — walls ka scoreboard

| # | Wall | Asli? | Time | Meter? |
|---|---|---|---|---|
| 1 | Board ON nahi hua | 🟥 **haan** | **2 min** | ❌ |
| 2 | Software install nahi | 🟥 **haan** | 20–30 min | ❌ |
| 3 | Meter dead | 🟨 thodi | — | — |
| 4 | TFT `J1` | ✅ **nahi** — 3.3V rule | 0 | ❌ |
| 5 | I2C 1.27mm connector | ✅ **nahi** — side header use karo | 0 | ❌ |
| 6 | SD mapping | ✅ **nahi** (Stage 1 mein) | 0 | ❌ |
| 7 | LED vs pins | 🟨 baad ki baat | — | ❌ |

**Toh asli rukawatein sirf 2 hain: USB cable, aur 30 minute ka software install.
Baaki sab multimeter ke bina ho jata hai.**

---

## 9. Pehla ghanta — exact steps (koi meter nahi)

### Step 1 (2 min) — Board zinda hai?
- USB-C data cable se laptop mein lagao
- Naya **COM port** dikha? → board zinda ✅
- Nahi dikha → **dusri cable** try karo (data wali)

### Step 2 (20–30 min) — Software
- Arduino IDE install karo
- Boards Manager → **esp32 by Espressif** install
- Board: **ESP32S3 Dev Module**
- Settings: **Flash 16MB · PSRAM OPI · USB CDC On Boot = Enabled**

### Step 3 (5 min) — Pehla test, **zero wire**
```cpp
// VAJRA smoke test — board ke 3 onboard LED, koi wire nahi
// Orange = GPIO 40, White = GPIO 41, Green = GPIO 42
const int LEDS[3] = {40, 41, 42};

void setup() {
  for (int i = 0; i < 3; i++) pinMode(LEDS[i], OUTPUT);
  Serial.begin(115200);
  delay(500);
  Serial.println("VAJRA board alive");
}

void loop() {
  for (int i = 0; i < 3; i++) {
    digitalWrite(LEDS[i], HIGH);
    Serial.printf("LED on GPIO %d\n", LEDS[i]);
    delay(400);
    digitalWrite(LEDS[i], LOW);
  }
  delay(600);
}
```

**Screen par teen LED ek-ek karke jalengi = board 100% theek hai.** ✅

### Step 4 (10 min) — TFT, sirf **3.3V**
- TFT ka `VCC` → board ka **`3V3`** pin (**5V nahi!**)
- `GND` → `GND`
- Baaki wiring main us waqt dunga jab Step 3 pass ho jaye

> **Step 3 pass hone se pehle Step 4 mat karo.** Ek cheez ek baar.

---

## 10. Isliye aaj ka kaam

**Meter ko bhool jao — wo baad mein theek hoga ya naya aayega.**
**Aaj sirf ek cheez karo: board ko USB par lagao aur batao kya hua.**

| Aap batao | Main dunga |
|---|---|
| "COM port aaya" | Step 2 + blink code |
| "COM port nahi aaya" | cable/port troubleshoot |
| "port aaya par upload fail" | BOOT+RESET trick (hold BOOT, tap RESET, release) |

**Wahi ek jawab 7 walls mein se 5 ko tod dega.**

---

# WALL #1 — poora detail (board ON karna)

> Ye section user ke sawaal ke jawab mein likha gaya: *"board means esp32 s3?
> can I connect type-c cable in esp32 and other USB in laptop?"*

## W1.1 "Board" ka matlab kya hai

**Haan — board = ESP32-S3-PRO.** Ye ek PCB hai jiske upar:

| Cheez | Kya hai |
|---|---|
| Bada silver module | `ESP32-S3-WROOM-1` — **asli dimaag** (chip + 16MB flash + 8MB PSRAM + antenna) |
| Green PCB | "carrier board" / breakout — module ko pin headers, USB, power, SD slot deta hai |
| Silkscreen | `S3-PRO` · `EDX-S3P-V3-0926` · `edgehax.com` |

Jab hum "board" bolte hain to **poori green PCB** matlab hoti hai, sirf silver
module nahi. USB cable **green PCB** mein lagti hai.

## W1.2 Haan — cable aise lagti hai

```
[Laptop ka USB port] ──── USB-C cable ──── [Board ka USB-C port]
        ^                                        ^
        ek sire par                            doosra sire par
```

**Bilkul wahi karna hai jo aap soch rahe ho.** Koi extra adapter, koi power
supply, koi wire nahi. **Bas ek USB-C cable.**

**Doosra sira laptop ka kaunsa port?** Koi bhi **normal USB-A / USB-C** port
chalega. **Phone charger se na karo** (power milega par COM port nahi banega).

## W1.3 Board par DO USB-C port hain

Photo mein saaf do port dikh rahe hain (ek doosre ke upar). Dono ke paas
chhota silkscreen label hai:

| Port | Label | Kaam |
|---|---|---|
| Ek port | **`UART`** | USB-serial bridge ke through — **pehli baar isi se karo**, COM port pakka banega |
| Doosra port | **`PROG`** | ESP32 ka **native USB** — programming + USB device (BadUSB) |

> **Dono se board ON ho jata hai aur dono se flash hota hai.**
> **Pehli koshish `UART` wale port se karo.**
> Agar us se COM port na aaye → **doosra port try karo**.

**Photo se ye labels 100% saaf nahi padh rahe** — board haath mein hai, ek baar
khud dekh lo. Jo bhi ho: **ek se na chale to doosra.**

## W1.4 Kya hona chahiye (pass/fail)

Cable lagane ke **5 second** baad:

| Kya dekho | Pass | Fail |
|---|---|---|
| Board par koi LED | **kam se kam ek LED jalni chahiye** | **koi LED nahi** |
| Laptop mein naya port | Windows: Device Manager → **Ports (COM & LPT)** → `COM3` jaisa kuch | kuch nahi |
| Windows ki awaaz | "ding" | chup |

**Device ka naam kuch bhi ho sakta hai** — `USB-SERIAL CH340`, `Silicon Labs
CP210x`, `USB JTAG/serial debug unit`, ya `USB Serial Device`. **Naam se mat
darо. COM number hona chahiye, bas.**

## W1.5 Fail ho to — order mein ye karo

| # | Kya karo | Kyun |
|---|---|---|
| 1 | **Doosra USB-C port** try karo | dono alag chip par hain |
| 2 | **Doosri cable** try karo | **sabse common wajah** — charge-only cable mein data ke taar nahi hote |
| 3 | **Doosra laptop port** (peeche wala, direct motherboard) | front-panel hub flaky hota hai |
| 4 | Koi **USB hub** beech mein ho to hatao | hub power de deta hai, data nahi |
| 5 | `BOOT` dabao → `RESET` dabao → `BOOT` chhodo | agar chip bootloader mein atka hai |

**In 5 ke baad bhi nahi?** Tab board ka dosh ho sakta hai — par 90% cases mein
**cable** hoti hai.

## W1.6 Safety — is step mein kuch jal nahi sakta

- USB **5V** deta hai, board ka regulator usko **3.3V** banata hai
- **Koi wire nahi lagi hui** — isliye galti ki gunjaish zero
- **18650 / MT3608 / TFT abhi mat lagao.** Sirf board + cable.

> **Ye step isliye pehla hai:** jab tak board akela theek na chale, uske saath
> kuch bhi jodna = do cheezein ek saath debug karna. Wo sabse bada time-waster hai.

## W1.7 ✅ WALL #1 — CLOSED (2026-12-12)

`esptool --chip esp32s3 -p /dev/ttyUSB0 --no-stub flash_id` ka **poora output**:

```
Chip is ESP32-S3 (QFN56) (revision v0.2)
Features: WiFi, BLE, Embedded PSRAM 8MB (AP_3v3)
Crystal is 40MHz
MAC: b8:1f:3f:db:34:3c
Manufacturer: 46
Device: 4018
Detected flash size: 16MB
Flash type set in eFuse: quad (4 data lines)
```

| Cheez | Confirm |
|---|---|
| Chip | **ESP32-S3 QFN56, rev v0.2** |
| PSRAM | **8MB** = N16R8 ✅ |
| Flash | **16MB** (manuf 46, device 4018) ✅ |
| Crystal | 40 MHz ✅ |
| Port | `/dev/ttyUSB0` (CH340, `1a86:7523`) ✅ |
| MAC | `b8:1f:3f:db:34:3c` |

### Kali ka esptool bug — kaam ka nahi, ignore karo

`/usr/bin/esptool` (apt package 4.7.0) mein **stub file gayab** hai:

```
FileNotFoundError: .../targets/stub_flasher/stub_flasher_32s3.json
```

- **Hardware ka dosh nahi** — chip identification stub se PEHLE hoti hai, isliye pass hui
- **`--no-stub` se sab kuch padh sakte ho** (`flash_id` chal gaya)
- **Flashing ke liye iski zarurat nahi** — **PlatformIO apna khud ka poora esptool laata hai**

## W1.7 (purana) Wall #1 kab CLOSED hoga

✅ **Jab laptop mein COM port dikh jaye.**

Uske baad hi hum Wall #2 (software) khate hain — aur uske liye wahi COM port
chahiye hoga jo ab mil chuka hoga.

## W1.8 ✅ RESULT (2026-12-12) — board LED jal gayi, **board ZINDA hai**

User ne report kiya: *"led blink and all like rainbow blue continue and other blink"*

**Iska matlab:**

| Cheez | Proof |
|---|---|
| USB 5V board tak pahunch raha hai | ✅ LED jalne ke liye power chahiye |
| Board ka regulator 3.3V bana raha hai | ✅ chip chal raha hai |
| ESP32 ka ROM bootloader chalu hai | ✅ LED pattern firmware chala raha hai |
| Chip dead nahi hai | ✅ **confirm** |

### Rainbow / blue LED kya hai?

**Ye ROM bootloader ka pattern NAHI hai** — wo slow blink hota hai. Rainbow
(default LED ke liye) ka matlab hai **board par pehle se koi firmware chala hua hai**.

Sabse sambhavit: **Robu ka factory test firmware.**
Aapki hi cart PDF ke **page 2** par SD slot par ek sticker chipka hai jispar
likha hai **"TESTED OK"** — yaani board **test hokar** bheja gaya, aur test
firmware andar chhod diya gaya.

**Ye achhi khabar hai:**
- Board **tested** hai
- Wo firmware **hum mita denge** jab apna code flash karenge (koi nuksan nahi)
- **Abhi usko rokne ki koshish mat karo** — bas chalta rehne do

### ⚠️ LED jalna = USB DATA kaam karta hai — **ye nahi**

Ye sabse important line:

| Kya | Kya prove karta hai |
|---|---|
| **LED jalna** | **POWER** aa raha hai ✅ |
| **COM port dikhna** | **DATA** aa raha hai ✅ |

**LED chal raha hai par COM port nahi = power aa raha hai, data nahi.**
Us case mein bhi 90% baar **cable** dosh hoti hai (charge-only cable).

**Wall #1 tabhi band hoga jab laptop mein COM port dikhe.**

### 🔍 Naya finding — RGB (WS2812) LED par ek pin ka conflict

"Rainbow" wala LED **WS2812 / NeoPixel** type ka lagta hai (ek hi LED jo rang
badalta hai). ESP32-S3 DevKit boards par ye **aksar GPIO 48** par hota hai.

**Problem:** hamare Stage 2 pin map mein **GPIO 48 = `NRF24_CE`** hai.

| Kya hoga | Kitna serious |
|---|---|
| NRF24 ka CE signal GPIO 48 par → RGB LED ko ajeeb data milega | **Khatarnak nahi** — LED bas random rang dikhayega, NRF24 theek chalega (LED data line high-impedance hai) |
| LED ko control karna ho to GPIO 48 chhodna padega | Stage 2 ka chhota trade-off |

**Par ye 100% confirm nahi hai** — Edgehax ke pinout sheet par sirf **teen** LED
likhi hain (`40` orange, `41` white, `42` green); GPIO 48 par kuch nahi likha.

> **UPDATE:** user ne bataya board par **6 LED** hain (sheet par 3). Sabse fit
> theory: **PWR**, **CHRG**, **40**, **41**, **42**, **48 (WS2812 RGB)**.
> "Rainbow" wala = WS2812 = GPIO 48. Confirm esptool ke baad code se karenge.
Yaani ya to board par ek **chautha RGB LED** hai jo sheet par nahi, ya aapki
photo/camera ne blink ko rainbow jaisa dikhaya.

**Confirm karne ka tareeka (jab firmware flash ho jaye):** GPIO 48 par
`digitalWrite` karo — LED badle to wahi hai.

Stage 2 tak ye khula sawaal reh sakta hai — Stage 1 ko isse farq nahi padta.
