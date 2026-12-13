# ✅ Clarified — 3 steps, module names, visual wiring

**Har jagah module ka naam likha hai.** "Board" jaisa vague shabd nahi.

---

## 📛 Is project ke modules ke naam (yaad rakho)

| Naam | Kaun sa part |
|---|---|
| **ESP32-S3 (S3-PRO)** | aapka green development board |
| **2.8" TFT V1.2** | red display module (240×320, touch ke saath) |
| **PN532 NFC** | black/red NFC reader module |
| **Si5351** | chhota blue clock generator |
| **NRF24L01+PA+LNA** | black radio module + silver antenna |
| **CC1101** | 433 MHz radio + SMA antenna |
| **MT3608** | blue boost converter |
| **TP4056** | charging module |
| **18650** | battery |
| **MB102 breadboard** | jis par sab jodte hain |

---

## 🔌 Visual wiring — `docs/VAJRA_VISUAL_WIRING_TFT.png`

Diagram mein **8 alag-alag rows** hain. Har row = **ek wire**.
Left = **ESP32-S3** ka hole. Right = **2.8" TFT V1.2** ka pin.
Beech mein number = **kaunsa wire pehle**.

| # | ESP32-S3 | → | 2.8" TFT V1.2 |
|---|---|---|---|
| 1 | **G** (ground) | → | **GND** |
| 2 | **3V3** | → | **VCC** ⚠️ |
| 3 | **3V3** | → | **LED** |
| 4 | **3V3** | → | **RESET** |
| 5 | **GPIO 15** | → | **CS** |
| 6 | **GPIO 16** | → | **DC** |
| 7 | **GPIO 11** | → | **SDI (MOSI)** |
| 8 | **GPIO 12** | → | **SCK** |

### 🔴 Kya NAHI jodna (2.8" TFT V1.2 par)
`SDO (MISO)` · `T_CLK` · `T_CS` · `T_DIN` · `T_DO` · `T_IRQ`
Aur back par: `SD_CS` · `SD_MOSI` · `SD_MISO` · `SD_SCK`

**Kul 10 pin khaali chhodne hain.**

---

## 🧵 3V3 par 3 wire kaise lagayein? — Breadboard rail

**ESP32-S3 par 3V3 ka sirf ek hole** hai. 3 wire chahiye. Toh:

```
ESP32-S3 "3V3"  →  MB102 breadboard ki RED line (+ rail)
                              ├── 2.8" TFT "VCC"
                              ├── 2.8" TFT "LED"
                              └── 2.8" TFT "RESET"

ESP32-S3 "G"    →  MB102 breadboard ki BLUE line (- rail)
                              └── 2.8" TFT "GND"
```

**Yehi standard tareeka hai.** Ek hole se 3 wire nahi — **rail se.**

---

## 📋 3 STEPS — exact

### STEP 1 — 2.8" TFT V1.2 ko 8 wire se jodo (10 min)

1. 🔴 **ESP32-S3 se USB cable NIKALO**
2. **MB102 breadboard** rakho
3. **ESP32-S3** ko breadboard par rakho (pins andar)
4. **2.8" TFT V1.2** paas rakho
5. Wire 1: **G → GND** *(pehle ground)*
6. Wire 2, 3, 4: **3V3 → VCC, LED, RESET** *(rail ke through)*
7. Wire 5-8: **15→CS, 16→DC, 11→SDI, 12→SCK**
8. **Sabhi 8 wire ek-ek karke check karo**

### STEP 2 — Confirm karo ki kuch jalа nahi (1 min)

1. **USB wapas lagao**
2. **2.8" TFT V1.2** ki screen **jali** — backlight safed/rangeen?
   - **Haan** → power sahi ✅
   - **Nahi** → `VCC` ya `LED` wire check karo
3. Kuch **garam** hai? Kuch **jalne ki badbu**? → **turant USB nikaalo**

### STEP 3 — Test sketch chalao (1 min)

Kali terminal mein, **exactly** ye:

```bash
cd "/run/media/hacker/New Volume/vajra/VAJRA-OS-"
git pull
cd test/tft_test
pio run -e tft-ili9341 -t upload
```

**Screen par kya dikhna chahiye:** RED → GREEN → BLUE → WHITE → YELLOW → CYAN,
har colour par uska naam likha hua.

| Screen par | Matlab | Aage |
|---|---|---|
| Colour + naam | ✅ **wiring sahi** | Step 4 (VAJRA menu) |
| Backlight jali, kuch nahi | driver galat | `pio run -e tft-st7789 -t upload` |
| **Poori kaali** | power/wire | 8 wire dobara check |
| **Safed screen** | reset nahi hua | `RESET` wire check karo |

**Koi signal wire galat ho to screen kaali aayegi — kuch jalta nahi.**
**Sirf `VCC` par 5V jaane se jalta hai. Isliye ek bhi 5V wire nahi hai.**

---

## ❓ Photo ki zarurat nahi — bas ye 4 cheezein batao

Aapne kaha: *"small character properly capture nahi hote"* — **sahi kaha.**
Toh photo ki jagah **4 chhote sawaal** — aap board dekh ke bata sakte ho:

| # | Sawaal | Kya dekhna |
|---|---|---|
| **1** | ESP32-S3 par **`3V3`** likha hua hai? | `RST` ke paas |
| **2** | `RST` ke **left** mein `3V3` hai ya **right** mein? | 2 hole dekhne hain |
| **3** | `3V3` ke **bilkul bagal** mein `5V` hai? | usi row mein |
| **4** | `ESP32-S3` par **`11`, `12`, `15`, `16`** chhape hain? | dhundhna padega |

Agar `3V3` mil gaya — **jo 8 wire upar diye hain, wo sahi hain.** `GPIO 15/16/11/12`
bas unhi ke saath jaate hain.

---

## 🚫 Abhi nahi (resistor nahi hai)

| Module | Kyun ruka |
|---|---|
| IR receiver / IR LED | resistor + 2N2222 |
| Buzzer | resistor + 2N2222 |
| DS18B20 | 4.7k pull-up |
| Battery voltage (18650) | 100k/100k divider |
| TP4056 + MT3608 + 18650 | **sabse aakhir** — pehle USB se sab test |

**Abhi jo chalta hai:** 2.8" TFT V1.2, 5 buttons, touch, PN532 NFC, Si5351, NRF24L01+PA+LNA.
