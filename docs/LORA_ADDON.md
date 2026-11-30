# LoRa add-on — the link, the wiring, and the honest caveats

## Buy this — and put it on your FlyRobo cart

### ⭐ Best option: FlyRobo already has the antenna

> **LoRa SX1278 433 MHz Long Range RF Wireless Module — ₹340, SKU 847, In Stock**
> https://www.flyrobo.in/lora-sx1278-433mhz-long-range-rf-wireless-module

**This one comes with a 433 MHz spring antenna in the box.** The product photos show the blue SX1278
board with the spring antenna lying next to it, and the spec sheet lists `Antenna Type · Spring
Antenna` in the package. FlyRobo's own CC1101 listing for the same family states *"Spring Antenna
Included: Comes with a pre-tuned 433MHz spring antenna"*, so this is their normal practice.

**That solves the antenna problem for ₹0 extra — and it goes on a cart you already have.**

| FlyRobo price (live) | Qty |
|---|---|
| **₹340** | 1–6 |
| ₹319 | 7–29 |
| ₹306 | 30+ |

Free shipping above ₹499, so add it to your existing FlyRobo order.

**One caveat, stated honestly:** the buy box on that page is visible, but the page footer also
contains FlyRobo's generic out-of-stock email form. Their stock flags can be stale. Confirm the
**Add to Cart** button is live before you check out. If it is not, fall back to Robu below.

### Fallback A — Robu, no antenna in the box

**SX1278 LoRa Module Ra-02 433 MHz — ₹349, SKU 1150780, In Stock**
https://robu.in/product/sx1278-lora-module-ra-02-433mhz-wireless-spread-spectrum-transmission/

This is the classic **Ai-Thinker Ra-02**: it has a **U.FL / IPEX socket**, and Robu's page and all four
reviews confirm **no antenna is included**.

### Fallback B — Robu's own Ai-Thinker Ra-02 board

**₹749, SKU 319670 — OUT OF STOCK.** Listed for reference only; do not plan around it.

### What the page actually says (verified)

| Spec | Value |
|---|---|
| Chip | Semtech **SX1278** |
| Frequency | 433 MHz (410–525 MHz range) |
| Sensitivity | **−148 dBm** |
| Output power | **+20 dBm / 100 mW** |
| Modulation | LoRa, FSK, GFSK, MSK, GMSK, **OOK** |
| Interface | half-duplex **SPI** |
| Supply | **1.8–3.7 V** → run from 3V3, never 5 V |
| Packet engine | CRC, up to 256 bytes |
| Package includes | **1 × module only** |

### ⚠️ "433" is not an antenna — it is a frequency

To be completely clear, because this trips everyone up:

| | What it is | Where it is |
|---|---|---|
| **433** | A **frequency**, 433 MHz — the radio band the module transmits on | Printed on the module |
| **Antenna** | A **separate physical part** that radiates the signal | **Not in the box** |

The antenna is not optional and it is not included. It must also be **tuned for 433 MHz** — an antenna
cut for 2.4 GHz Wi-Fi will not work, and it is the wrong physical length.

### Which board has which antenna connector

The two boards are **not the same shape**, so do not assume:

| Board | Antenna connection | Antenna included? |
|---|---|---|
| **FlyRobo SX1278, ₹340** | **solder pad** at the board edge — the spring antenna's tail is soldered straight on | **YES — spring antenna in the box** |
| **Robu Ra-02, ₹349** | **U.FL / IPEX** socket, a 2 mm press-fit | **NO** |

### If you buy the Robu board, you need this antenna

> **433 MHz Antenna with uFL connector — ₹50, Robocraze**
> https://robocraze.com/products/433mhz-antenna-with-ufl-connector
>
> 3 dBi · 50 Ω · 26 mm spiral element · 150 mm total · **uFL (I-PEX) plug — goes straight into the module**

**I checked FlyRobo for the same part — they do not stock a 433 MHz uFL antenna.** What they do have:

| FlyRobo item | Price | Why it does not solve it |
|---|---|---|
| 35cm IPEX to PCB Antenna for WiFi/Bluetooth | ₹79 | Tuned for **2.4 GHz**. Wrong band — will not work at 433 MHz. |
| Quadband L-Type GSM Antenna 4 inch | ₹279 | **SMA** connector, not U.FL, and 850/900/1800/1900 MHz bands. Wrong on both counts. |
| CC1101 433 MHz module + spring antenna | ₹348 | The antenna is 433 MHz and correct, but it is bundled with a radio you do not need |

So on FlyRobo, the **module with the antenna included (₹340)** is the only thing that works in one
purchase.

### If you would rather not open a second cart

Solder a **17.3 cm** piece of wire to the centre pad of the U.FL socket.

- 433 MHz quarter-wave = 300 / 433 / 4 ≈ **17.3 cm**
- Costs ₹0, works immediately
- Expect roughly **a tenth** of the range of a real antenna

**Never power the module's transmitter with no antenna connected.** The power amplifier has nowhere to
put the energy and will overheat.

### About those 868 MHz antennas on Robu — do not buy this one

Robu sells a "Lora Antenna 868mhz" for ₹69. Two things wrong with it:

1. It is **868 MHz**, so it is the wrong band for the 433 MHz module.
2. A reviewer on that exact page says: *"The antenna is tuned to 1120 MHz and not 868 MHz."*
   Robu's own QnA confirms peak gain is only **0.6 dBi**. It is a Wi-Fi/Raspberry Pi rubber duck,
   mis-sold as a LoRa antenna.

Robu's proper **433 MHz antenna TX433-XPA100 (₹459)** is an SMA-male whip and is **out of stock**.
Even if it were in stock you would need the U.FL→SMA pigtail as well. Skip it.

### Full shopping list

**Path 1 — one cart, cheapest, antenna included (recommended)**

| Item | Price | Link |
|---|---|---|
| LoRa SX1278 433 MHz + spring antenna, SKU 847 | **₹340** | https://www.flyrobo.in/lora-sx1278-433mhz-long-range-rf-wireless-module |
| **Total** | **₹340** | Your existing FlyRobo cart |

**Path 2 — Robu module + Robocraze antenna (two carts)**

| Item | Price | Link |
|---|---|---|
| Ra-02 433 MHz, SKU 1150780 | ₹349 | https://robu.in/product/sx1278-lora-module-ra-02-433mhz-wireless-spread-spectrum-transmission/ |
| 433 MHz antenna, uFL plug | ₹50 | https://robocraze.com/products/433mhz-antenna-with-ufl-connector |
| **Total** | **₹399** | |

**Path 3 — free antenna**

Any of the above boards, then solder a **17.3 cm** wire to the antenna pad / U.FL centre pin.
433 MHz quarter-wave = 300 ÷ 433 ÷ 4 ≈ **17.3 cm**. Works, roughly a tenth of the range of a real
antenna.

**₹49 cheaper and one less cart: go with FlyRobo's ₹340 module.**

### What else is actually in stock on Robu (checked, live)

| Product | Price | Band | Verdict |
|---|---|---|---|
| **Ra-02 433 MHz, SKU 1150780** | **₹349** | 433 | **Buy this.** Cheapest, SPI, exactly what the code expects |
| EBYTE E32-433T30D-V8, 1 W, SMA antenna included | ₹1311 | 433 | In stock, but it is a **UART** module — the wrong interface, and 1 W is illegal to run |
| M5Stack LoRa 868 MHz v1.2 (SX1262, SMA) | ₹2049 | 868 | In stock, **legal band in India**, but 6× the price and an M5Stack form factor |
| SeeedStudio Grove LoRa Radio 868 MHz | ₹2119 | 868 | In stock, legal band, but Grove connector and expensive |
| Ra-02 433 MHz, SKU 1121428 / SKU 319670 | ₹519 / ₹749 | 433 | **Out of stock** |
| E32-868T30D | ₹1870 | 868 | **Out of stock** |

**So the only cheap, in-stock, India-buyable, SPI LoRa option right now is the ₹349 Ra-02 at 433 MHz.**

If the legal 868 MHz band matters more to you than ₹1700, the M5Stack module at ₹2049 is the
in-stock path. Your call.

### ⚠️ The legal point, honestly

Robu's QnA has this exact question unanswered: *"this module operates in LoRa 433 MHz band, but in
India the permissible licence-free band is 868 MHz — is this permitted in India?"*

That question is **right**. In India the licence-free LoRa band is **865–867 MHz**. 433 MHz is
allowed only at very low power under the general exemption and is congested — it is the band every
gate remote, car fob and weather sensor already uses.

**What to do:**

| If you want | Buy |
|---|---|
| To talk to friends' Meshtastic nodes legally | **Ra-02 868 MHz** variant — search "Ra-02 868" on Robu; it appears and goes out of stock |
| Long range, accepted risk, cheaper | 433 MHz module above (₹349) |
| Legal *and* cheap | 433 MHz module, but set `frequency = 866.0e6`… **which will not work** — an SX1278 tuned for 433 has a narrow matching network and will not transmit properly at 868. Buy the right band. |

**Bottom line:** if legality matters to you, buy the 868 MHz board even if it costs ₹100 more and
waits for stock. If you only want to experiment across your own field, 433 at ₹349 is fine and is
what most Indian hobbyists use.

---

## Wiring

The module is SPI, like everything else on VAJRA, so it costs **3 GPIOs**, not 6.

### First: GPIO 22 / 23 / 24 do not exist on this board

Those are the standard LoRa pins on other ESP32 boards. On an **ESP32-S3-WROOM-1 N16R8** they are
not on the header at all — they are inside the module, reserved for the internal flash and octal
PSRAM. Wiring there does nothing whatsoever.

### What is actually available after the main build

| | Pin | Note |
|---|---|---|
| **Free** | **3** | came from the old external-SD chip-select, no longer needed |
| Tradeable | **21** | PN532 RSTO — the PN532 enumerates on power-up without it |
| Tradeable | **6** | RDM6300 — but this is the entire 125 kHz reader |

Everything else on the header is assigned, and 22–25 are not reachable. That is exactly three.

```
SX1278 / Ra-02        ESP32-S3
VCC    ──────  3V3          1.8-3.7 V only. NEVER 5 V.
GND    ──────  GND
SCK    ──────  GPIO 12      shared SPI clock
MISO   ──────  GPIO 13      shared SPI data in
MOSI   ──────  GPIO 11      shared SPI data out
NSS    ──────  GPIO 3
RESET  ──────  GPIO 21
DIO0   ──────  GPIO 6
ANT           433 MHz spring antenna, or a 17.3 cm wire
```

### The honest price

**Adding LoRa removes 125 kHz RFID.**

The RDM6300 is a read-only UART reader that needs one pin. Hand that pin to LoRa and there is nowhere
left to put it — the board is at 100 % utilisation and no pin-sharing trick gets both back.

If 125 kHz access fobs matter more to you than long-range messaging, **do not add LoRa**.

---

## What LoRa actually gives you

| Capability | Range | Why it matters to you |
|---|---|---|
| **Text messaging, no network** | 2–15 km line of sight | Message a friend across a village with no SIM, no tower, no internet |
| **Meshtastic** | 5–10 km per hop, mesh extends it | Dozens of Indian hobbyists already run it; you join an existing network |
| **Sensor telemetry** | 1–5 km | Soil moisture, water tank level, temperature in your own field |
| **APRS / position beacon** | 10 km+ | Low-power tracking |
| **Remote control beyond Wi-Fi/BLE** | 2 km+ | Gate, pump, light — where Wi-Fi will never reach |
| **Long-range packet sniffing** | — | See LoRa traffic in the air, with the right keys |
| **Replay / jam / audit LoRa** | — | Defensive testing of your own LoRaWAN deployment |

### Range, realistically

| Condition | 433 MHz @ 20 dBm |
|---|---|
| Open field, line of sight | 5–15 km |
| Village, low buildings | 1–3 km |
| Dense city, buildings | 300–800 m |
| Indoors, through walls | 100–300 m |
| **No antenna** | **~50 m, and you risk the PA** |

Robu's "15 KM" claim is the chip's datasheet best case, not a promise.

---

## Software

`RadioLib` is **already a Bruce dependency** — no new library to add. A minimal send looks like this:

```cpp
#include <RadioLib.h>

SX1278 radio = new Module(/*cs*/ 3, /*dio0*/ 6, /*reset*/ 21, /*dio1*/ RADIOLIB_NC);

void loraInit() {
    radio.begin(433.0);                    // 866.0 for the 868 MHz board
    radio.setSpreadingFactor(9);           // 7 = fast, 12 = long range
    radio.setBandwidth(125.0);
    radio.setCodingRate(5);
    radio.setOutputPower(20);              // +20 dBm, the chip maximum
}

void loraSend(const char *msg) { radio.transmit(msg); }
```

That is roughly a day's work to turn into a proper `VajraLoRa` module with a menu, a receive loop and
a Meshtastic-compatible packet format. It is **not** a config flag — it is new code.

---

## Honest verdict for your build

**Add it if** you want long-range messaging, sensors in a field, or to join Meshtastic. It is the
single best capability upgrade available to this device, and it is the one thing a Flipper Zero can
never do.

**Skip it if** your goal is gates, remotes and NFC tags — the CC1101 already covers every consumer
remote sold in India, LoRa adds nothing there, and you would be giving up the 125 kHz reader for it.

At ₹349 for the module plus ~₹100 for an antenna, the decision is genuinely close. The pin trade is
the real cost.
