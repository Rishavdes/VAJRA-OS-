# Adding the SD card and the battery gauge

Both were listed as "impossible" in the first draft. Neither was. Here is exactly what changed.

---

## 1. SD card — solved, works from GPIO 3

### Why it was called impossible

The first pin budget assumed the microSD slot needed four dedicated pins. It does not.

An SD card in SPI mode shares **MOSI, MISO and SCK with everything else on the bus**. All it needs
of its own is **CS (chip select)**. When its CS is HIGH the card is not listening, so the CC1101 and
the NRF24 can use the bus freely. This is how every multi-radio ESP32 board in the world does it.

That turns a 4-pin problem into a 1-pin problem — and there was exactly one pin left.

### The change

```cpp
// boards/vajra-s3/interface.cpp
bruceConfigPins.SDCARD_bus = {
    (gpio_num_t)12, (gpio_num_t)13, (gpio_num_t)11, (gpio_num_t)3
};   // sck, miso, mosi, cs
```

| Signal | Pin | Shared with |
|---|---|---|
| SCK | 12 | CC1101, NRF24, TFT |
| MISO | 13 | CC1101, NRF24 |
| MOSI | 11 | CC1101, NRF24, TFT |
| **CS** | **3** | **nobody — this is the pin we freed** |

### About GPIO 3

GPIO 3 is a **strapping pin** (JTAG source select). Three rules and it is completely safe:

1. It has an internal pull-up. Leave it alone at boot — **do not** add an external pull-down.
2. The firmware parks it OUTPUT/HIGH inside `_setup_gpio()` before anything else touches SPI, so the
   card deselects immediately.
3. Never drive it LOW until you intend to talk to the card.

### Wiring

```
microSD breakout        ESP32-S3
  VCC  ────────────────  3V3
  GND  ────────────────  GND
  SCK  ────────────────  GPIO 12
  MISO ────────────────  GPIO 13
  MOSI ────────────────  GPIO 11
  CS   ────────────────  GPIO 3   <-- the only new wire
```

Use a **3.3 V** microSD breakout. A bare socket soldered straight to the pins also works.

### What it unlocks

- Captures, IR remotes, NFC dumps, scripts and config all live on the card instead of the 16 MB flash
- Card can be pulled and read on a PC — no serial cable needed
- Bruce's own file manager and web UI both see it
- `pio run -e vajra-s3 -t uploadfs` is no longer the only way to get files on

---

## 2. Battery percentage — solved, GPIO 48

### Why it was called impossible

The 18650 power-bank module outputs a **regulated 5 V**. Measuring that tells you nothing about the
cell. Correct. But the *cell itself* is right there, and it is 0–4.2 V — perfectly measurable.

### The divider

```
   18650 cell +
        |
      [100k]
        |
        +──────── GPIO 48   (ADC1)
        |
      [100k]
        |
   18650 cell -
```

4.20 V full charge → **2.10 V at the pin**, comfortably under the 3.3 V limit.
Draw is 21 µA — less than the cell's own self-discharge.

### The flags

Already in `boards/vajra-s3/vajra-s3.ini`:

```
-D ANALOG_BAT_PIN=48
-D ANALOG_BAT_MULTIPLIER=2.0f
-D ANALOG_BAT_MIN_MV=3300
-D ANALOG_BAT_MAX_MV=4100
```

`MULTIPLIER 2.0` undoes the divider, so the firmware sees real cell volts.
3.30 V reads 0 %, 4.10 V reads 100 %. Bruce's own `hal_gauge` does the rest — no new code.

**Not fitting the divider?** Delete those four lines. The gauge hides itself and nothing else changes.

### Why GPIO 48, and what was traded away

GPIO 48 used to drive the separate **315 MHz transmitter**. That is now gone, on purpose:

- The **CC1101 already transmits across 300–348 MHz**, which includes 315 MHz. Two transmitters for
  one band is a duplicate radio path.
- The **315 MHz receiver (GPIO 14) is kept** — its wideband front end catches some cheap remotes the
  CC1101's narrower front end misses. Receive coverage did not change.
- GPIO 48 is **ADC1**, which keeps working while Wi-Fi is on. (ADC2 does not — a classic ESP32 trap.)

Net result: you lose a redundant transmitter and gain a real battery reading. Nothing you could
actually do before has become impossible.

### If you would rather keep the 315 TX

Put a 3-pin jumper between the 315 TX data line and GPIO 48. Bridge it = transmitter, remove it =
accurate battery. Do not try to use both at once; the ADC would read the transmitter's output.

---

## Final pin budget

27 pins assigned, **zero duplicates, zero reserved-pin violations**.

| Free GPIOs remaining | 22, 23, 24, 25 |
|---|---|
| These are **not** broken out on an N16R8 header — they do not exist as pads. | So the board is, for practical purposes, full. |

That is the honest answer: the design is now at 100 % pin utilisation.
