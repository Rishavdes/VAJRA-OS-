# LoRa add-on

**Out of the box: no.** Not a firmware limit — a physics limit. LoRa is chirp spread spectrum and
needs a dedicated radio chip (SX1276/78). The CC1101 cannot generate chirps, so no amount of code
turns it into LoRa.

It is the one capability a Flipper can never have: 2–15 km line-of-sight messaging with no SIM and no
tower, Meshtastic, sensor telemetry, APRS beacons.

### Wiring — 3 pins, and this board does not have 3 spare

LoRa is SPI like everything else, so clock and data are shared with the CC1101. It needs three
GPIOs of its own.

**The obvious choice does not work.** GPIO 22–25 are the usual LoRa pins on other boards, but they
are **not broken out** on an ESP32-S3-WROOM-1 N16R8 — they are inside the module, reserved for flash
and octal PSRAM. Wiring there does nothing.

The pin budget after the main build:

| | Pin | Consequence |
|---|---|---|
| Free | **3** | comes from the old external-SD chip-select, no longer needed |
| Trade | **21** | PN532 RSTO — the PN532 enumerates on power-up without it, so no real loss |
| Trade | **6** | RDM6300 — **this one costs you 125 kHz RFID entirely** |

So:

| Signal | GPIO |
|---|---|
| NSS | **3** |
| RESET | **21** |
| DIO0 | **6** |

**The honest price: adding LoRa removes 125 kHz RFID.** The RDM6300 is a read-only UART device on a
single pin; give that pin to LoRa and there is nowhere left to put it. There is no clever trade that
keeps both — the board is full.

If 125 kHz matters more than long range, do not add LoRa.

### Two traps

1. **"433" is a frequency, not an antenna.** The module's antenna is a separate part; whether it is
   included depends entirely on which board you buy. Check the package list before you assume.
2. **The licence-free LoRa band in India is 865–867 MHz, not 433.** 433 MHz is congested with every
   gate remote and weather sensor in the country. Plan for 868 if legality matters.

Board choices, antenna options, range table and a RadioLib sketch:
[`docs/LORA_ADDON.md`](docs/LORA_ADDON.md)
