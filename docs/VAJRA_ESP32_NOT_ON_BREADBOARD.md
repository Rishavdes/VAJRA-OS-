# 🔧 ESP32-S3 breadboard par nahi baith raha — ye fix hai

**Date:** 2026-12-13 · **Situation:** ESP32-S3 ke pins MB102 mein theek se nahi jaate

---

## 🔴 Pehle: ZOR MAT LAGAO

| Zor lagane se | Nateeja |
|---|---|
| Pin **mud** jata hai | board **hamesha ke liye** kharab |
| Breadboard ka **spring** stretch | wo column **dead** — `a`/`b` row khatam |
| Pin **toot** jata hai | dobara solder karna padega (mushkil) |

> **Agar halke dabav mein andar nahi jaata → tareeka galat hai, pin nahi atka.**

**Aap sahi ho ki rok rahe ho.** 👍

---

## ✅ SOLUTION — **ESP32-S3 ko breadboard par rakhna hi mat**

### Aapke paas pehle se ilaaj hai: **M-F jumper wires**

```
   male end              female end
  ┌──────┐            ┌────────────┐
  │ ▬▬▬▬ │────────────│  (socket)  │
  └──────┘            └────────────┘
      ↓                     ↓
  breadboard           ESP32 ka pin
  ke hole mein          PAKADTA hai
```

| End | Kaam |
|---|---|
| **Female** (socket) | **ESP32 ka pin pakadta hai** ✅ |
| **Male** (pin) | **breadboard ke hole mein jaata hai** ✅ |

**Breadboard = junction box** (jahan wires milte hain), **board holder nahi.**

> Aapke Robu order mein **M-F jumpers hain** — yehi use karo.

---

## 🔌 3V3 ke 3 wire ka solution

Aapne kaha: sirf `a` row khaali hai. **Aur rail bhi free hai (`-,+` left aur right).**

### Breadboard row ka rule
**Ek row ke 5 holes aapas mein jude hote hain.**

```
row a:  [1] [2] [3] [4] [5]  ← ye 5 CONNECTED hain (ek hi net)
```

### Option A — **`a` row use karo** ⭐ (sabse aasan)

| Kahan se | Kahan |
|---|---|
| **ESP32 3V3** (M-F) | **row a, hole 1** |
| **TFT VCC** (M-F) | **row a, hole 2** |
| **TFT LED** (M-F) | **row a, hole 3** |
| **TFT RESET** (M-F) | **row a, hole 4** |

**4 hole, ek hi 3.3 V.** ✅ **Rail ki zarurat hi nahi.**

### Option B — **rail use karo**
- **ESP32 3V3** → **`+` rail**
- **TFT VCC, LED, RESET** → **`+` rail** se
- **ESP32 G** → **`-` rail**
- **TFT GND** → **`-` rail** se

**Dono theek hain.**

---

## 🚨 EK ZAROORI CHEEZ — `+` rail ka 3.3V kahan se

Aapka MB102 **khud 3.3V nahi banata.**

`+` rail par **3.3V sirf tab** aata hai jab **ESP32 ke 3V3 pin** ko `+` rail se jodo.

### ⚠️ Aur ek khatra
Kuch MB102 boards par **jumper** hota hai jo `+` rail ko **5V** input se jodta hai.

> **Check karo:** MB102 ke `+` rail ke paas koi **power module / jumper** to nahi?
> Agar hai → **usse nikaal do.**
> Warna `+` rail par **5V** aa jayega = **2.8" TFT jal jayega.** 🔴

---

## 📐 Practical setup

```
  ┌──────────────────┐            ┌─────────────────────────┐
  │  ESP32-S3        │            │  MB102 breadboard       │
  │  (desk par       │            │                         │
  │   FLAT leta hua) │            │  a  o o o o o o o o     │
  │                  │  M-F       │  b  o o o o o o o o     │
  │  3V3 ●───────────┼──jumper───→│  a1                     │
  │  3V3 ●───────────┼──jumper───→│  a1  (same row)         │
  │  15  ●───────────┼──jumper───→│  b1                     │
  │  16  ●───────────┼──jumper───→│  b2                     │
  │  11  ●───────────┼──jumper───→│  b3                     │
  │  12  ●───────────┼──jumper───→│  b4                     │
  │  5V  ●  (KHAALI) │            │                         │
  │  G   ●───────────┼──jumper───→│  b5                     │
  └──────────────────┘            └─────────────────────────┘
```

### Rule
1. **ESP32-S3 desk par FLAT** rakho — breadboard par **nahi**
2. **M-F jumper** ka **female** end ESP32 ke pin par
3. **Male** end breadboard ke hole mein
4. **2.8" TFT V1.2** desk par paas rakho
5. Uske pin par bhi **M-F jumper** ka female end

---

## 📋 8 wire — kahan kahan

| # | ESP32-S3 | Breadboard | 2.8" TFT |
|---|---|---|---|
| 1 | **G** | **b5** | **GND** |
| 2 | **3V3** (pin 1) | **a1** | — |
| 3 | **3V3** (pin 2) | **a1** *(same row)* | — |
| 4 | **TFT VCC** | **a2** | **VCC** |
| 5 | **TFT LED** | **a3** | **LED** |
| 6 | **TFT RESET** | **a4** | **RESET** |
| 7 | **15** | **b1** | **CS** |
| 8 | **16** | **b2** | **DC** |
| 9 | **11** | **b3** | **SDI** |
| 10 | **12** | **b4** | **SCK** |

> `a` row ke **saare holes** ek hi net hain — toh `a1` mein 3.3V daala,
> aur `a2`, `a3`, `a4` se **TFT ke 3 power pin** nikaal liye. ✅

---

## 🔍 Har jumper lagane se pehle

| Check | Kaise |
|---|---|
| **Female end theek pakad raha?** | halka khinch ke dekho |
| **Male end poora andar?** | upar se dikhna nahi chahiye |
| **5V (pin 21) chhoo to nahi raha?** | GND aur **5V bagal-bagal** hain |
| **Do bare wire touch to nahi?** | upar se dekho |

---

## ❌ Ye mat karo

| ❌ | Kyun |
|---|---|
| ESP32 par **zor** lagana | pin mud / spring toot |
| **Male-Male** jumper ESP32 par | ESP32 ka pin **male** hai — M-M fit nahi hota |
| ESP32 ko **tape/glue** se chipkana | pin contact phir bhi nahi banega |
| Bare pin **haath se** pakadna | short circuit ka khatra |

---

## ❓ Pata nahi kaun sa M-F hai?

Do jumper pakad ke dekho:

| Jumper | End dikhta hai |
|---|---|
| **M-F** | ek end **pin** (nikla hua), ek end **hole** (socket) |
| **M-M** | **dono** end **pin** |
| **F-F** | **dono** end **socket** |

**ESP32 ke liye `F` end chahiye. Breadboard ke liye `M` end chahiye.**
**Toh M-F perfect hai.** ✅

---

## 📋 Ab 3 kaam

1. **ESP32-S3** desk par flat rakho — breadboard par **mat daalo**
2. **M-F jumpers** nikalo
3. **10 connection** upar wali table se jodo

**Phir USB lagao aur `test/tft_test` flash karo.**
