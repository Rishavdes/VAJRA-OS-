# 📍 STEP A — Male wire kahan lagayein (6 columns)

**Date:** 2026-12-13 · **Sthiti:** ESP32-S3 par saare M-F jumper lage hue (3V3 se G tak)

---

## 🔴 PEHLE — meri ek galti theek karo

Maine pehle kaha tha *"ek **row** ke 5 holes jude hote hain"* — **wo galat tha.**

### ✅ Asli baat
Breadboard **COLUMN** (upar se neeche) ke holes jodta hai — **row ke nahi.**

```
     col 1   col 2   col 3
  a    ●       ●       ●
  b    ●       ●       ●     ← ye 5 (ek column) CONNECTED hain
  c    ●       ●       ●
  d    ●       ●       ●
  e    ●       ●       ●
       ↑       ↑       ↑
     alag   alag    alag    ← different columns CONNECTED NAHI
```

**Agar main galat batata to 3.3V aur GND bagal-bagal aa jaate = short circuit.** ✅ Ab theek hai.

---

## 📊 6 COLUMN — yahan male wire daalo

Board ke **left kinare se column ginti** shuru karo. **Sirf ye 6 column use honge.**

| Column | Naam | Kaunse rows bharne hain | Kitne wire |
|---|---|---|---|
| **col 1** | **GND** | row **a** aur row **e** | 2 |
| **col 3** | **3.3 V** 🔴 | row **a, b, c, d, e** — **saare 5** | 5 |
| **col 5** | **CS** | row **a** aur row **b** | 2 |
| **col 7** | **DC** | row **a** aur row **b** | 2 |
| **col 9** | **MOSI** | row **a** aur row **b** | 2 |
| **col 11** | **SCK** | row **a** aur row **b** | 2 |

### Kul = 15 wire

> **Har column ke beech ek khaali column chhodo** (col 2, 4, 6, 8, 10 khaali)
> taaki galti se do net touch na ho.

---

## 🔌 ABHI (Step A) — ESP32 ke jumper kahan

**Sirf 7 wire abhi lagao** (TFT baad mein — Step B):

| # | ESP32-S3 pin | → | Breadboard |
|---|---|---|---|
| 1 | **G** (pin 22) | → | **col 1, row a** |
| 2 | **3V3** (pin 1) | → | **col 3, row a** |
| 3 | **3V3** (pin 2) | → | **col 3, row b** |
| 4 | **15** (pin 8) | → | **col 5, row a** |
| 5 | **16** (pin 9) | → | **col 7, row a** |
| 6 | **11** (pin 17) | → | **col 9, row a** |
| 7 | **12** (pin 18) | → | **col 11, row a** |

### 🚫 `5V` (pin 21) ka jumper
**Kahin nahi lagao.** Bag mein wapas rakh do.
**Ye ek hi wire hai jo kuch jala sakta hai.**

---

## ✅ CHECK KAISE KAREIN — bina multimeter

### Check 1 — Column ginti
1. Board ke **left kinare** se ginti shuru
2. Pehla column jahan wire hai = **col 1** (GND)
3. Uske baad **ek khaali**, phir **col 3** (3.3V) — **2 holes ka gap**
4. Wahi pattern: **col 5, 7, 9, 11** — har baar **ek khaali column**

### Check 2 — 3.3V column pehchano
**col 3 mein hi 5 wire honge** (a, b, c, d, e saare).
Koi doosre column mein 5 wire nahi. **Ye sabse aasan pehchan.** 🔴

### Check 3 — khaali rows dekho
| Column | Khaali rows |
|---|---|
| col 1 (GND) | b, c, d |
| col 3 (3.3V) | — (saare bhare) |
| col 5-11 | c, d, e |

### Check 4 — rails chhoo to nahi rahe
**`-` aur `+` rail bilkul KHAALI hone chahiye.**
Koi wire unme nahi jaani chahiye.

### Check 5 — koi net share to nahi
Har column **ek hi net**. Agar ek column mein do alag naam ke wire hue
(jaise 3V3 aur 15) → **galat.** Wahan se wire nikaalo.

---

## 🚨 MB102 power module — aapka sawaal

### Kaise pehchano
MB102 ke **ek kinare par chhota board** laga hota hai jis par:
- **Gol DC socket** (adapter wala)
- **Jumper cap** jis par `3V3` / `5V` likha hota hai
- Ya ek **slide switch**

**Agar aisa kuch dikhe → wo power module hai.**

### Kya karna hai
| Sthiti | Kya karo |
|---|---|
| **Power module hai** | **Jumper cap nikaal do** (ya module ko power hi mat do) |
| **Power module nahi hai** | ✅ **kuch nahi karna** |

### 🎉 Aur sabse achhi khabar
**Is build mein hum rail use hi nahi kar rahe.**

Saare 6 net **columns** mein hain, rails khaali hain.
Toh **rail par 5V aa bhi gaya to TFT tak nahi pahunchega** — wahan kuch juda hi nahi hai.

> **Ye sabse safe design hai. Koi measurement ki zarurat nahi.** ✅

---

## 📋 Ab kya karo

1. **GND jumper** → **col 1, row a**
2. **3V3 jumper (pin 1)** → **col 3, row a**
3. **3V3 jumper (pin 2)** → **col 3, row b**
4. **15** → **col 5, row a**
5. **16** → **col 7, row a**
6. **11** → **col 9, row a**
7. **12** → **col 11, row a**
8. **5V jumper** → **bag mein**
9. **5 checks** upar wale — ek-ek karo

**Ho gaya to batao — main Step B (TFT ke wire) dunga.**

---

## 🔍 Next: Step B preview (TFT ke 8 wire)

| TFT pin | Breadboard |
|---|---|
| **GND** | col 1, row **e** |
| **VCC** | col 3, row **c** |
| **LED** | col 3, row **d** |
| **RESET** | col 3, row **e** |
| **CS** | col 5, row **b** |
| **DC** | col 7, row **b** |
| **SDI** | col 9, row **b** |
| **SCK** | col 11, row **b** |

**Abhi mat karo** — pehle Step A verify karo. 🔴
