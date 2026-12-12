# VAJRA — Multimeter kaise use karein (zero se)

**Chart dekho:** `docs/VAJRA_MULTIMETER.png`

---

## 0. Pehle ye samajh lo — multimeter se kuch jalta nahi

Multimeter **khud reading leta hai**. Aap sirf **2 probe** (kaali aur laal chhadi) chhuote ho.
Andar se wo bahut kam current bhejta hai — **aap ko jhatka nahi lagega**, board ko nuksan nahi
hoga. **3.7V, 5V, 3.3V — teeno insaan ke liye bilkul safe hain.**

Sirf **ek** cheez se dhyaan: **battery ka direct short** (plus aur minus bina kisi cheez ke
mil jaye) — wo garam hota hai. Warna sab safe.

---

## 1. Multimeter ki shakal

| Hissa | Kya karta hai |
|---|---|
| **Screen** | reading dikhata hai |
| **Dial** (bada round knob) | **setting chunte hain** — OFF / Vdc / Vac / Ohm / A |
| **COM socket** | **kaali (black) probe** yahan |
| **VΩmA socket** | **laal (red) probe** yahan |
| 10A socket | **iski zarurat nahi** — chhod do |

**Sabse pehle:** kaali probe **COM** mein, laal probe **VΩmA** mein. Bas.

---

## 2. Dial ke symbols

| Dial par | Matlab | Kab |
|---|---|---|
| **OFF** | band | kaam khatam |
| **V⎓** ya **DCV** | **DC voltage** | battery, 5V, 3.3V naapne |
| **V~** ya **ACV** | AC voltage | **VAJRA mein kabhi nahi** |
| **Ω** ya **🔊** ya **→|** | **continuity / beep** | "ye do point jude hain?" |
| **A** | current | **zarurat nahi** |

**V⎓ ke saath number** (2, 20, 200) = **range**. **20 chuno** (5V ke liye perfect).
Agar **auto** wala meter hai — range ki tension nahi, seedha V⎓ par ghumao.

---

## 3. TEST 1 — BEEP (continuity) — "jude hain ya nahi?"

### Dial
**🔊 (beep) symbol** par ghumao.

### Kaise
1. Kaali probe **ek point** par, laal probe **doosre point** par
2. Dekho + suno

### Result
| Screen | Awaaz | Matlab |
|---|---|---|
| **0** (ya 0.0) | **beep aayi** | **jude hue hain** (connected) |
| **1** ya **OL** | chup | **kate hue hain** (not connected) |

### Sabse pehla test (ye zaroor karo)
**Dono probe aapas mein touch karo** → **beep aani chahiye**.
- Beep aayi ✅ → meter theek hai, aage badho
- Beep nahi aayi ❌ → dial galat hai, ya probe kharab. **Yahan theek karo, aage nahi.**

### VAJRA mein iska use
| Kahan | Beep chahiye? | Kyun |
|---|---|---|
| **GND ↔ GND** (do ground points) | ✅ **haan** | dono ek hi hain |
| **+5V ↔ GND** | ❌ **nahi** | beep = **SHORT**. Power mat do |
| **+3.3V ↔ GND** | ❌ **nahi** | beep = **SHORT** |
| AMS1117 `IN−` ↔ `OUT−` | ✅ **haan** | dono GND |
| AMS1117 `IN+` ↔ `OUT+` | ❌ **nahi** | beep = regulator bypass = sab jal jayega |

---

## 4. TEST 2 — DC VOLTAGE — "kitna volt hai?"

### Dial
**V⎓ (DC volt)** par, **20** range par.

### Kaise
1. **Kaali probe ko GND par tika do** — chhod do, wahi rakho
2. **Laal probe se ek-ek pad chhuo**
3. **Screen padho**

> **Probe ko dabao mat** — bas **touch** karo. Dabane se pad toot sakta hai.

### Result
| Screen | Matlab |
|---|---|
| **3.30** | 3.3V ✅ |
| **5.00** | 5V ✅ |
| **3.70** | 18650 cell ✅ |
| **0.00** | board OFF hai, ya galat pad |
| **negative (−5.00)** | probe ulti hai — **kuch nahi bigda**, bas swap karo |

---

## 5. Aaj ke 3 measurement (worksheet)

Neche wali table bharo. **Yehi mera input hoga** — main inhi numbers par aage badhunga.

| # | Kya naapna hai | Kaise | Chahiye | Aapka reading |
|---|---|---|---|---|
| 1 | **18650 cell** | red wire ↔ cell ka **+** | **3.7 V** | `______ V` |
| 2 | **MT3608 output** | VOUT+ ↔ VOUT− | **5.0 V** | `______ V` |
| 3 | **AMS1117 output** | OUT+ ↔ OUT− | **3.3 V** | `______ V` |
| 4 | **Board ka `VCC` pad** (I2C 4-pin) | VCC ↔ GND, board **ON** | **3.3 V ya 5 V** | `______ V` |
| 5 | **SHORT check** | +5V ↔ GND (beep mode, board **OFF**) | **beep nahi** | `beep / no beep` |

---

## 6. Do galtiyan jo sab karte hain

| Galti | Kya hota hai | Fix |
|---|---|---|
| **Dial V⎓ par chhoda** aur beep test kiya | Screen 0 dikhayega, beep nahi — lagega "kata hua hai" | Dial **🔊** par ghumao |
| **Red probe 10A socket mein** | Voltage naapne par galat reading / meter ka fuse ud sakta hai | Red **VΩmA** mein |

---

## 7. Aur ek baat — aapke sawaal ka

Aapne poocha *"TFT touch + SD card stage 2 mein kyun?*"

**Iska jawab alag file mein hai:** `docs/VAJRA_TFT_AND_SD_TRUTH.md`

**Chhota jawab:** aap **sahi** ho — **SD slot board par HAI**. Main galat tha jab maine
"Stage 2" likha. Wo sirf **ek missing wire (CS pin)** ki wajah se tha, slot ki nahi.
Aur **TFT ka touch** — ab pata chala wo **free ho sakta hai** (ek pin jo aap already
use kar rahe ho). Detail us file mein.
