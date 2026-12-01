# Cart audit — verified 29 Nov 2026

Two carts, checked line by line against what VAJRA OS actually drives.
**Not a wishlist. Zero duplicate modules.**

---

## The correction first

I said the CC1101 cannot transmit on 433.92 MHz and that a separate 433 TX module was needed.
**That was wrong.** The FlyRobo page says it in the first sentence:

> "CC1101 **is mainly intended for the ISM and SRD frequency bands at 433 MHz** ... Separate
> 64-byte **RX and TX** data FIFO buffer ... Programmable output power up to **+10 dBm**"

And the firmware confirms it: `rf_send.cpp` line 469 calls `ELECHOUSE_cc1101.SetTx()`.
VAJRA already transmits on 433.92 today.

**No extra 433 MHz module. Do not buy one.**

The line I got wrong was probably about **C1101 pins** — not this part. That misread cost you
nothing this time; it would have cost ₹120 and a week of waiting.

---

## What is missing from both carts

| Part | Why it is needed | Link | Price |
|---|---|---|---|
| **5V Passive Buzzer, pack of 5** | VAJRA has a buzzer on GPIO 47 — `vajraBuzzer.tone()`. **There is no buzzer in either cart.** Every haptic confirmation, every error tone, is silent without it. | [robu.in/product/5v-passive-buzzer-5pcs/](https://robu.in/product/5v-passive-buzzer-5pcs/) | **₹45** |

Passive, not active — a passive buzzer takes a frequency, which is what lets VAJRA make
different tones for confirm and error. Active buzzers only beep once.

**That is the only missing part.** Everything else needed is already in a cart.

---

## Flags on what you already have

These are **not** things to buy. They are things to know before you solder.

| Item | Flag |
|---|---|
| **NRF24L01 Mini, ₹94** | Correct part, **but it is the mini variant with a PCB antenna** — not the PA+LNA version with the SMA connector. It works, at maybe a third of the range. You are **also** buying the PA+LNA SMA version (₹169). **Keep both:** SMA for range, mini for when you want a small footprint. Not a duplicate — a long-range and a short-range radio. |
| **315 MHz kit, ₹85** | Correct, and it is the **only 315 MHz radio in either cart**. Not redundant. Used by `Self-verify TX`. |
| **IR kit ₹69 + IR LEDs ₹33** | Both fine. The kit gives the receiver and a small LED; the 5-pack gives spares for the 2N2222 driver. |
| **DS18B20 ₹99** | Needed for the LoRa field logger and shares the 1-Wire pin with the RW1990. Correct. |
| **RW1990 ×2 ₹52** | These are the blank iButton keys you write to. Correct — but note **you cannot emulate an iButton**, because Dallas 1-Wire has no card-emulation mode. Read and write only. That is physics, not a missing part. |
| **Power bank case ₹169** | **"You can buy only 1 Qty"** — Robu's own limit. That is fine; one is all you need. The 18650 ₹349 goes inside it. |
| **Heat shrink 3mm ×2 ₹12** | Robu minimum 2. Fine. FlyRobo's 3mm is ₹12 for a full metre — **if you want more, buy it there, not here.** |
| **Header 3-pack ×2 ₹18** | Correct. Robu needs ₹10 minimum per line; at qty 1 this line is ₹9 and would be rejected. Do not reduce it. |

---

## Robu — 26 items, ₹3,286.94

Every line checked. Nothing duplicated. This cart is correct as it stands, plus the buzzer.

| # | Item | Qty | Price |
|---|---|---|---|
| 1 | ESP32-S3 DevKit N16R8 | 1 | 849.00 |
| 2 | PN532 NFC/RFID V3 | 1 | 279.00 |
| 3 | NRF24L01 Mini | 1 | 94.00 |
| 4 | Si5351A Clock Generator | 1 | 249.00 |
| 5 | 18650 2000mAh cell | 1 | 349.00 |
| 6 | Tactile switch 6×6×5, pack of 10 | 1 | 19.00 |
| 7 | IR module kit | 1 | 69.00 |
| 8 | 2N2222, pack of 20 | 6 | 11.94 |
| 9 | MB102 breadboard | 1 | 69.00 |
| 10 | M-M jumper 40 | 1 | 79.00 |
| 11 | M-F jumper 40 | 1 | 71.00 |
| 12 | Power bank case 18650 | 1 | 169.00 |
| 13 | 1×40 header, 3-pack | 2 | 18.00 |
| 14 | Heat shrink 3mm | 2 | 12.00 |
| 15 | DS18B20 probe | 1 | 99.00 |
| 16 | RW1990 blank ×2 | 2 | 52.00 |
| 17 | NRF24L01+PA+LNA SMA | 1 | 169.00 |
| 18 | 2.8" TFT 240×320 | 1 | 629.00 |
| | **Total** | | **₹3,286.94** |
| | **+ buzzer** | 1 | **₹45.00** |
| | **New total** | | **₹3,331.94** |

Free delivery above ₹999 — already met.

---

## FlyRobo — 14 items, ₹1,496

Checked. Two lines are worth a second look, both **optional**.

| Item | Qty | Price | Verdict |
|---|---|---|---|
| Heat shrink 5mm 1m | 1 | 22.00 | fine |
| Heat shrink 8mm 1m | 1 | 28.00 | fine |
| **LoRa SX1278 433 MHz** | 1 | 340.00 | **keep** — the only LoRa radio, needed for the field logger |
| **3.3 V adapter for NRF24** | 1 | 37.00 | **required** — the PA+LNA module dies instantly on 5 V. Needs its own regulator. |
| 315 MHz TX+RX kit | 1 | 85.00 | keep — only 315 MHz radio |
| RDM6300 125 kHz | 1 | 266.00 | keep — 125 kHz reader |
| 1 kΩ ×50 | 1 | 27.00 | needed for the 2N2222 base |
| 10 kΩ ×50 | 1 | 27.00 | needed for the GPIO 46 pull-down |
| 220 Ω ×50 | 1 | 27.00 | needed for LEDs |
| 4.7 kΩ ×50 | 1 | 27.00 | needed for 1-Wire pull-up |
| CC1101 SMA | 1 | 577.00 | keep — **transmits too**, see above |
| 5mm IR LED 10-pack | 3 | 33.00 | fine |
| | **Total** | | **₹1,496.00** |

**Combined: ₹4,827.94 with the buzzer.**

---

## Optional — wiring convenience only

Not needed. Buy only if you dislike jumper spaghetti.

| Part | Price | What it replaces |
|---|---|---|
| 8-channel 3.3–5 V logic level converter | [robu.in](https://robu.in/product/8-channel-3-3v-to-5v-bidirectional-logic-level-converter-module/) | the 2N2222 + 1 kΩ stack for every 5 V device, done in one board |

**Skip it.** You already have 2N2222 ×20 and a 1 kΩ pack. The transistor is two parts and it
teaches you what is happening.

---

## What you do NOT need

| Thing | Why not |
|---|---|
| separate 433 MHz TX module | the CC1101 transmits |
| a second NRF24 PA+LNA | you already have one |
| microSD card or reader | the ESP32-S3 board has the slot, and you own a card |
| USB cables | you own them |
| an iButton reader module | the DS18B20 and RW1990 share the plain 1-Wire bus already on GPIO 7 |
| a real-time clock module | the ESP32 keeps time over Wi-Fi |
| any "Flipper Zero" accessory | different pinout, different firmware, will not fit |

---

## Order list, in order

**Robu:** add `5V Passive Buzzer-5Pcs` ₹45 → checkout → **₹3,331.94**

**FlyRobo:** nothing to change → checkout → **₹1,496.00**

**Grand total: ₹4,827.94.** Free shipping on both.
