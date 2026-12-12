# Meter ka problem — diagnosis (UNITY MAS830L)

Aapne bataya:

| Dial position | Probes | Screen | Awaaz |
|---|---|---|---|
| **200k** | **touch kiye hue** | **`1`** | beep nahi |
| **10A** | **alag alag** | ? | **beep lagatar** |
| **200 (middle)** | **alag alag** | ? | **beep lagatar** |

**Ye normal nahi hai.** Do alag problem lag rahi hain. Neeche 3 test hain —
5 minute mein pata chal jayega ki meter kharab hai ya sirf fuse/probe.

---

## Pehle ek baat jo sabko confusion mein daalti hai

**`1` ka matlab "1 volt" nahi hai.**
`1` = **"out of range / circuit khula hai"** (OL).

200k range par probes touch karne se **`000.0` ya `0.2`** aana chahiye.
`1` aaya matlab meter ko lagta hai ki **circuit juda hi nahi**.

---

## Test 1 — Probe ki jack sahi jagah hai? (10 second, free)

| Probe | Socket |
|---|---|
| Kaali | **COM** (beech) |
| Laal | **VΩmA** (daayein) |

**Laal probe 10 A socket mein hai?** → wahan se resistance naap hi nahi sakte.
**10 A socket sirf current ke liye hai.** Agar laal galat socket mein hai to
`1` aana **bilkul expected** hai — meter kharab nahi, bas galat jack.

> Chart par #2 = COM, #3 = VΩmA, #1 = 10A (kabhi nahi).

---

## Test 2 — Probe theek hai ya toota hua? (1 minute)

Ye sabse common kharabi hai — cheap probes ke andar ka taar toot jata hai,
bahar se bilkul theek dikhta hai.

1. Dono probe **jaise hain waise hi** meter mein lage rehne do.
2. **Dono nok (tips) ko aapas mein touch karo** aur **halka hilaao**.
   - Screen par `000` aata hai / beep aati hai? → **probe theek** ✅
   - `1` hi rehta hai? → aage badho
3. Ab **probe ki nok ki jagah, plug ke dhaatu wale hisse** (jo meter mein
   ghusa hai, uske peeche ka chamakdar dhaatu) ko **ek chaabi / pin / paper clip**
   se **dono ko jod do**.
   - Ab `000` aaya? → **probe ka taar toota hua hai** ❌ → naya probe (₹80–150)
   - Ab bhi `1`? → **meter ke andar ka problem** → Test 3

---

## Test 3 — Battery aur fuse (5 minute, meter kholna padega)

### (a) 9V battery
Meter ke **peeche ka screw** kholo. Andar **9V battery** (chhoti, chaukor) hai.
- **Battery nikaal ke dekh lo** — agar sookhi/leak ho gayi hai to badlo.
- **Sabse sasta test: ₹40 ki nayi 9V battery daal do.** Cheap meter low battery
  par ajeeb behave karta hai — galat reading, ya bekaar beep.

### (b) Fuse — ye sabse bada suspect hai
Andar ek **glass fuse** hoga, jispar likha hoga **`0.2A` / `200mA` / `250V`**
(chhota cylinder, dono sire chamakdar).

**Fuse ko aankh se dekho** — andar ka patla taar:
- **Judaa dikh raha hai** → fuse theek
- **Kata hua / kaala / taar gayab** → **fuse uda hua hai** ❌

**Fuse uda hua = `1` par `1` aata hai, beep kabhi nahi aati, voltage phir bhi
kaam karta hai.** Ye aapki situation se **bilkul match** karta hai.

> Fuse badalna ₹10 ka kaam hai — lekin **same rating** ka lagana
> (`200mA` / `0.2A`, **250V**). Usse zyada rating ka **kabhi nahi** — warna
> agla fuse meter ka IC hoga.

---

## "Bina probe chhue beep" — ye kya hai?

Ek theek meter par **sirf `🔊` (continuity) position** par hi beep aati hai.
`10A` ya `V⎓ 200` par beep aana = **switch ya buzzer ka fault**.

**Do cheezein check karo:**

1. **Probe meter se POORI TARAH nikaal do.**
   Dial `10A` par rakho aur 10 second ruko.
   - **Beep band** → beep probe ke through aa rahi thi (probe/lead short)
   - **Beep chalu** → **meter ka andar ka fault** ❌

2. **Dial `OFF` par karo.**
   - **`OFF` par bhi beep aaye** → **meter kharab hai**, 100%.
   - Beep band ho jaye → fault sirf kuch positions par hai

> Ek chhoti baat: kai cheap meters mein **dial ghumate waqt** beep aati hai
> (wiper continuity ke contact se guzarta hai). Wo normal hai.
> **Dial rukne ke baad bhi beep chalti rahe — wo fault hai.**

---

## Nateeja — decision table

| Jo mila | Matlab | Kya karo |
|---|---|---|
| Laal probe 10 A mein tha | Galti | VΩmA mein lagao, dobara test |
| Plug-jodne par `000` aaya | **Probe toota** | Naya probe ₹80–150 |
| Fuse ka taar kata hua | **Fuse uda** | 200mA/250V fuse ₹10 |
| Nayi 9V battery se theek | Battery | Ho gaya |
| `OFF` par bhi beep | **Meter kharab** | Naya meter (~₹250) |
| Sab theek, phir bhi `1` | Meter ka andar | Naya meter |

---

## Agar meter kharab nikla — build rukna nahi chahiye

Aapke paas **ESP32 board + 1K/10K resistors** hain. Unse **crude voltmeter**
ban jata hai. 10K + 10K ka divider lagao, GPIO 4 (ADC1_CH3) par padho:

```
5V  ──[10K]──┬──[10K]──  GND
             │
          GPIO 4
```

Divider voltage aadha kar deta hai: 5V → 2.5V, 3.3V → 1.65V.
ESP32 ka ADC **3.3V se zyada nahi le sakta** — isliye divider **zaroori** hai,
seedha 5V GPIO par mat lagao.

```cpp
// VAJRA crude voltmeter — 10K/10K divider on GPIO 4
#include <Arduino.h>

const int   PIN = 4;          // ADC1_CH3
const float RATIO = 2.0;      // (10K + 10K) / 10K
const int   N = 32;           // samples to average

void setup() {
  Serial.begin(115200);
  analogSetPinAttenuation(PIN, ADC_11db);   // ~0..3.1V range at the pin
  analogReadResolution(12);
  delay(300);
  Serial.println("VAJRA voltmeter: connect divider output to GPIO 4");
}

void loop() {
  // analogReadMilliVolts uses the chip's own eFuse calibration,
  // so we do not need to know VREF ourselves.
  uint32_t sum = 0;
  for (int i = 0; i < N; i++) {
    sum += analogReadMilliVolts(PIN);
    delay(2);
  }
  float pinV  = (sum / (float)N) / 1000.0;
  float lineV = pinV * RATIO;
  Serial.printf("pin %.3f V  ->  line %.2f V\n", pinV, lineV);
  delay(400);
}
```

**Accuracy:** ±0.1V ke aas paas. 3.3V aur 5.0V mein farq batane ke liye
**bahut kaafi** hai. (Sirf ye yaad rakho: **5V se zyada kabhi nahi**, aur
divider ke bina kuch nahi.)

**Kya naap sakte ho:** battery 3.7V ✅ · MT3608 output 5.0V ✅ ·
AMS1117 output 3.3V ✅ · board ka `VCC` ✅

**Kya nahi kar sakte:** short-circuit beep test ❌ (uske liye meter hi chahiye).
Wo test hum **firmware flash hone ke baad** kar lenge — board ki apni pins se
(pull-up/pull-down se continuity pata chalti hai). Ya naya meter aa jaye tab.

---

## Aaj ka faisla

1. **Test 1** karo (10 second) — jack
2. **Test 2** karo (1 minute) — probe
3. Fuse/battery dekho (5 minute) — **80% chance yahin sulajh jayega**
4. Natija batao — main agla step dunga

**Uske baad hi wiring map banaunga.** Adhoora meter leke wiring karna =
andhere mein wiring karna, aur wo aapke rule ke khilaaf hai.
