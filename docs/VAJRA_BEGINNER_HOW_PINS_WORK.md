# 🧑‍🎓 VAJRA — Pin map kaise kaam karta hai (bilkul shuru se)

**Aapka pehla hardware project hai — koi baat nahi. Ye page zero se samjhata hai.**

---

## 1️⃣ GPIO kya hai?

**GPIO = General Purpose Input/Output.** Bas ek **chhota switch** jo ESP32 chala
sakta hai.

| Kaam | Matlab |
|---|---|
| **Output** | ESP32 khud us pin par voltage deta hai (LED jalao, data bhejo) |
| **Input** | ESP32 padhta hai ki wahan voltage aaya ya nahi (button daba, signal) |

Aapke board par **45 GPIO hain** — `GPIO 0` se `GPIO 48` tak (kuch missing).

---

## 2️⃣ "Pin map" kya hai?

Sochain ek **phone directory**:
- **Naam** = "TFT ka CS" (kaam kya hai)
- **Number** = "GPIO 15" (kahan hai)

**Pin map = yehi directory.** Har component ko ek number milta hai taaki code ko
pata ho **kaunsa hole** chhoona hai.

> **Zaroori kyun:** ESP32 nahi jaanta ki aapne wire kahan lagaayi. Aapko code ko
> **batana padta hai**. Code `15` kehta hai par wire `16` par hai → **kuch kaam
> nahi karega**. Bas isi liye map chahiye.

---

## 3️⃣ Ek pin do kaam nahi kar sakta

**Sabse important rule.**

Agar TFT ka CS `15` par hai aur IR receiver bhi `15` par laga do → **dono kharab.**

Isliye har component ko **apna alag GPIO** chahiye (kuch exceptions ke saath,
jinhe "sharing" kehte hain).

---

## 4️⃣ SPI bus kya hai? (3 wire sab share karte hain)

Ye ajeeb lagta hai par simple hai — sochain **ek hi road** jis par 4 gaadiyan chalti hain:

| Wire | Kaam | Kis-kis ka |
|---|---|---|
| **SCK** (clock) | "abhi data aa raha hai" ka rhythm | **sab share** |
| **MOSI** | board → device, data | **sab share** |
| **MISO** | device → board, data | **sab share** |

**Par har gaadi ka apna "gate" hota hai — usko CS kehte hain.**

| Device | CS (apna gate) |
|---|---|
| TFT | **15** |
| Touch | **2** |
| CC1101 | 10 |
| NRF24 | 47 |
| LoRa | 3 |

**Ek waqt par sirf ek CS active hota hai.** ESP32 pehle TFT ka gate kholta hai,
data bhejta hai, band karta hai — phir NRF24 ka. **Isliye takraav nahi hota.** ✅

---

## 5️⃣ 3.3V vs 5V — ye jaan bacha sakta hai

| Voltage | Kya hota hai |
|---|---|
| **3.3 V** | ESP32 ka ghar. **Sab kuch isi par chalta hai** ✅ |
| **5 V** | **ESP32 ka GPIO 5V nahi jhelta — turant jal jaata hai** 🔴 |

### 🔴 SABSE BADI GALTI
TFT module par **`VCC`** likha hai. **Wahan 5V mat dena.**
TFT ko **3.3V** do. Aapke board par **`3V3`** pin hai — wahi use karo.

**Board ka `5V` pin chhoona hi mat** — jab tak main saaf na bataun.

---

## 6️⃣ Apne board par GPIO number kaise dhoondhein

Board par **chhote safed akshar** mein numbers likhe hain. **Aankh se mushkil**,
par **phone camera se zoom karke** dikhte hain.

### Sabse aasan tareeka — `RST` dhoondho

Board par ek row hai jis par **`RST`** saaf chhapa hai. Wahan se ginti karo:

```
G   5V   3V3   RST   4   5   6   7   15   16   17   18   3   46   9   10   11   12   13   14   G   5V
1    2    3     4    5   6   7   8    9   10   11   12  13  14   15  16   17   18   19   20  21   22
```

**`RST` = 4th hole.** Uske baad ginti karo — `15` aur `16` **9th aur 10th** hain.

> ⚠️ **Ye ginti confirm karni hai.** Aapke phone se ek seedhi photo chahiye.
> Neeche "photo kaise lena hai" dekho.

---

## 7️⃣ Ab aapko sirf 8 wire jodne hain (TFT ke liye)

Aapki TFT par **ye naam chhape hain** (aapki hi photo se padha):

| TFT par likha | Board par | Voltage |
|---|---|---|
| **VCC** | **3V3** | 🔴 **3.3V — 5V nahi** |
| **GND** | **G** | 0 V |
| **CS** | **GPIO 15** | signal |
| **RESET** | **3V3** | tie (GPIO nahi chahiye) |
| **DC** | **GPIO 16** | signal |
| **SDI (MOSI)** | **GPIO 11** | signal |
| **SCK** | **GPIO 12** | signal |
| **LED** | **3V3** | backlight |

### ❌ Ye 6 wire **NAHI** jodne (touch step 2b mein)
`SDO (MISO)`, `T_CLK`, `T_CS`, `T_DIN`, `T_DO`, `T_IRQ`

> **Touch mein sirf 1 extra wire lagega** (`T_CS` → GPIO 2), kyunki T_CLK / T_DIN / T_DO
> hamare SPI bus par already hain. Wo Step 2b hai — **abhi nahi.**

### ❌ SD ke 4 alag pads — ye bhi nahi
`SD_CS`, `SD_MOSI`, `SD_MISO`, `SD_SCK` — **panel ke back par alag pads hain**,
display header se share nahi. **Achhi khabar:** isliye screen jodne se SD galti se
bus par nahi aa sakta.

---

## 8️⃣ Multimeter se kya check karein (wire jodne se pehle)

Aapka multimeter abhi kaam nahi kar raha — **koi baat nahi**, ye check baad mein.

| Check | Kaise | Expected |
|---|---|---|
| **3V3 rail** | red probe `3V3`, black probe `G`, DC 20 V | **3.2 – 3.4 V** |
| **Short check** | power OFF, red `3V3`, black `G`, continuity | beep **nahi** hona chahiye |

> 🔴 **Sabse pehle `3V3` naapo.** Agar 3.3 ki jagah 5 aa raha hai → **TFT mat jodo.**

---

## 9️⃣ Photo kaise lena hai (2 minute, ye zaroori hai)

1. Board ko **mez par flat** rakho
2. **Din ki roshni** — bulb nahi, khidki ki roshni
3. Phone ka **flash OFF**
4. Header ke **bilkul saamne** se, **seedha** (angle nahi)
5. **Jitna paas focus kare** — 10–15 cm
6. Photo bhejo

Us photo se main **har GPIO number confirm** kar dunga. **Guess nahi.**

---

## 🔟 Ye 4 cheezein abhi NAHI ho sakti (resistor nahi hai)

| Cheez | Kyun ruki |
|---|---|
| **IR LED** | resistor + 2N2222 chahiye |
| **Buzzer** | resistor + 2N2222 chahiye |
| **DS18B20** | 4.7k pull-up chahiye |
| **Battery voltage** | 100k/100k divider chahiye |

**Inke bina jo chalta hai:** TFT, 5 buttons, touch, PN532 NFC, Si5351, NRF24.

> Buzzer ko **seedha GPIO se mat jodo** — wo GPIO jala dega. (Rule 7)

---

## 📋 Ab 3 kaam

| # | Kaam | Time |
|---|---|---|
| **1** | **Board ki seedhi photo** bhejo (header saaf) | 2 min |
| **2** | **TFT ke 8 wire** jodo — 🔴 **USB nikaal ke** | 10 min |
| **3** | `cd test/tft_test && pio run -e tft-ili9341 -t upload` | 1 min |

**Wire jodte waqt USB nikala hua ho.** Jodne ke baad **dobara check** karo, phir USB lagao. 🔴
