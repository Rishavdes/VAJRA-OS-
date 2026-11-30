# LoRa add-on — the link, the wiring, and the honest caveats

## Buy this

**SX1278 LoRa Module Ra-02 433 MHz — ₹349 (incl. GST), SKU 1150780, In Stock**

https://robu.in/product/sx1278-lora-module-ra-02-433mhz-wireless-spread-spectrum-transmission/

You need it on the **same Robu order** as the rest of the build. ₹349 crosses no threshold you are
not already over.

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

### ⚠️ The one thing nobody tells you

**No antenna is included.** All four customer reviews say it, and Robu's own QnA says it twice:
*"Please note that no antenna is provided with the module. Need to purchase separately."*

The board has a **U.FL / IPEX** connector. Options:

| Option | Cost | Verdict |
|---|---|---|
| 433 MHz **spring/whip antenna with IPEX** pigtail | ₹60–120 | **Buy this.** Only way you get the 2–15 km range. |
| Solder a 17.3 cm wire to the IPEX centre pad | ₹0 | Works for bench tests, roughly 1/10 the range |
| Nothing | ₹0 | **Do not transmit.** You can destroy the PA. |

Rule of thumb: 433 MHz quarter-wave = **17.3 cm**. That is your wire length if you improvise.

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

The module is SPI, like everything else on VAJRA, so **it costs 3 new GPIOs**, not 6.

```
Ra-02          ESP32-S3        Note
VCC    ──────  3V3            1.8-3.7 V only. NEVER 5 V.
GND    ──────  GND
SCK    ──────  GPIO 12        shared SPI clock
MISO   ──────  GPIO 13        shared SPI data in
MOSI   ──────  GPIO 11        shared SPI data out
NSS    ──────  GPIO 22        chip select   <- new pin
RESET  ──────  GPIO 23        reset         <- new pin
DIO0   ──────  GPIO 24        interrupt     <- new pin
ANT           U.FL antenna
```

### Why 22 / 23 / 24 work here

The ESP32-S3-WROOM-1 N16R8 **does not break out** GPIO 22–25 on its castellated pads — they are
internal to the module and unused on this part. So on a bare module those three pins are not
physically reachable, and you have to **remap** three of your existing signals.

Pick the least painful swap:

| Trade away | Frees | Cost |
|---|---|---|
| **RDM6300 125 kHz** (GPIO 6) | 1 pin | Lose 125 kHz RFID read. Its RX is the only pin that module needs. |
| **315 MHz receiver** (GPIO 14) | 1 pin | Lose the extra wideband receiver; CC1101 still covers 315. |
| **PN532 RSTO** (GPIO 21) | 1 pin | Hard-reset of the NFC chip goes away; it still works on power-up reset. |
| **Buzzer** (GPIO 47) | 1 pin | Keep haptics, lose the beep. |

**Recommended:** trade RDM6300 (6), 315 RX (14) and PN532 RSTO (21). You lose the least-used radio
and keep everything the Flipper actually does.

Full pin table after the swap lives in `docs/PIN_MAP.md`.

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

SX1278 radio = new Module(/*cs*/ 22, /*dio0*/ 24, /*reset*/ 23, /*dio1*/ RADIOLIB_NC);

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
