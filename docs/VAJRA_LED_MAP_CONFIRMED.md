# 🔴 VAJRA — LED map CONFIRMED (aur ek badi galti ka correction)

**Date:** 2026-12-12 · **Board haath mein, code chal raha hai**

---

## Jo CONFIRM ho gaya (aapne aankh se dekha)

| LED | GPIO | Rang | Kaam |
|---|---|---|---|
| **PWR** | — (fixed) | **BLUE** | power aayi |
| **LED1** | **40** | **RED** | user LED |
| **LED2** | **41** | **WHITE** | user LED |
| **LED3** | **42** | **GREEN** | user LED |
| **? (dim)** | ? | **DIM RED** | green ke paas — **charging status** lagta hai |

**3 LED = 100% confirmed.** Aapne blink pattern se pehchana.

---

## ✅ Manufacturer ka apna code bhi yahi kehta hai

`edgehax/esp32-s3-wroom1-n16r8` repo ka **LED splash sample**:

```c
#define LED1 40
#define LED2 41
#define LED3 42
```

**Sirf 3 LED. Koi WS2812, koi NeoPixel, koi RGB — poore repo mein nahi.**

---

## 🔴 CORRECTION — mera "WS2812 GPIO 48" theory GALAT tha

**Pehle maine kaha:** "rainbow LED = WS2812 = GPIO 48, isliye NRF24_CE conflict hoga."

**Ab pata chala:**
- GPIO 48 / 38 / 47 par WS2812 color **nahi aaya** (full brightness, RGBW, dono pins)
- Manufacturer ka code mein bhi koi RGB LED nahi
- **Board par WS2812 hi nahi hai**

### Toh factory "rainbow" tha kya?

**Wahi 3 LEDs (40/41/42)** — factory test firmware unhe tezi se
red → white → green cycle kar raha tha. Door se ya camera par wo **rainbow**
jaisa dikhta hai. **Maine use RGB LED samajh liya — galti.**

---

## 🎉 Iska matlab — **GPIO 48 FREE hai**

| Pehle | Ab |
|---|---|
| ~~GPIO 48 = RGB LED, NRF24_CE conflict~~ | ✅ **GPIO 48 khaali hai** |
| ~~NRF24_CE ko move karna padega~~ | ✅ **NRF24 plan jaisa hai waisa chalega** |
| ~~2 option dene padenge~~ | ✅ **koi trade-off nahi** |

**`interface.cpp` ka pin map 100% valid hai. Kuch change nahi karna.** 🎯

---

## "Dim red" LED — ye kya hai?

Aapne kaha: *"other red light (very dim) next to 42=green light"*, aur wo
48/38/47 blink ke dauraan flicker hui.

**Sabse sambhavit: CHOOSING/CHRG LED** — charger IC se judi, battery na hone par
ya charging ke dauraan **dim** jal sakti hai. Flicker ka matlab: 48/38/47 par
WS2812 data bhejne se supply rail par halka load aaya.

**Vaise bhi iska koi pin nahi hoga jise hum control karein.** Test v3 se confirm
hoga (`PART 1` sweep).

---

## Ab kya (v3 sketch)

`test/led_scan/src/main.cpp` **v3** ho gaya hai. Wo:

1. **PART 1** — har bacha hua safe pin (33, 34, 38, 39, 45, 46, 47, 48) ko
   1.2s HIGH karega. **Jo LED badle, wo us pin par hai.** (dim red bhi check hoga)
2. **PART 2** — 48 aur 38 par WS2812 **RGBW full brightness** dobara try
3. **PART 3** — 43/44 sabse **aakhir** mein (wahan serial band ho jayega — expected)

**Pins jo kabhi touch nahi honge:**
- `26-32` headers par hain hi nahi
- `35-37` **PSRAM** — chhuo to board crash
- `19-20` native USB D±

---

## Scorecard

| # | Cheez | Status |
|---|---|---|
| 1–5 | Board, USB, chip, 16MB flash, toolchain, pehla flash | ✅ |
| 6 | **LED map** | ✅ **DONE** (40/41/42 + PWR) |
| 7 | RGB LED theory | ❌ **galat thi — correct ho gayi, 48 free** |
| 8 | NRF24 pin plan | ✅ **koi conflict nahi** |
| 9 | TFT wiring | ⏭ **agla** |
| 10 | VAJRA OS flash | ⏭ |
