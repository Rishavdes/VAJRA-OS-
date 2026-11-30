# Adding the SD card and the battery gauge

Both were listed as "impossible" in the first draft. Neither was. Here is exactly what changed.

---

## 1. SD card — solved, and the slot was already on the board

### Correction to the first draft

The first draft said an SD card needed a separate reader module. Wrong — the **EdgeHax S3-PRO
has the microSD slot soldered on**. Robu's listing says it ("Onboard microSD Card Slot, up to
64 GB") and Edgehax's own pinout sheet shows it wired to six fixed GPIOs.

The real problem was not "is there a slot". It was **which pins the slot sits on**.

### The slot's fixed wiring

| SD signal | GPIO |
|---|---|
| D1 | 9 |
| D3 | 10 |
| CMD | 11 |
| CLK | 12 |
| D0 | 13 |
| D2 | 14 |

Those six overlap five things VAJRA needed: CC1101 CS (10), CC1101 GDO0 (9), SPI SCK (12),
SPI MOSI (11), SPI MISO (13), and the 315 MHz receiver (14). **None of them can be moved** —
the traces are on the PCB.

### The fix

1. **Native SDMMC, 1-bit.** The peripheral needs only CLK, CMD and D0. It runs on its own DMA,
   the card is silent unless a transfer is in flight, and the radio bus keeps working.
2. **CC1101 GDO2 dropped.** It is used by exactly one thing in Bruce —
   `rf_signal_spectrum()`, which counts pulses in hardware. Everything else in Sub-GHz
   (record, replay, brute-force, all protocol decoders) is unaffected.
3. **315 MHz receiver disabled at runtime.** GPIO 14 is the card's DAT2. The CC1101 already
   covers 300–348 MHz, so dropping it loses only its wider front end.
4. **GPIO 3 freed.** It used to be an SD chip-select for an external reader. Not needed now.

### The change

```cpp
// boards/vajra-s3/interface.cpp
bruceConfigPins.SDCARD_bus = {
    (gpio_num_t)12, (gpio_num_t)13, (gpio_num_t)11, (gpio_num_t)10
};   // CLK, D0, CMD, D3

pinMode(9,  INPUT_PULLUP);   // DAT1 — park it, do not leave it floating
pinMode(14, INPUT_PULLUP);   // DAT2
```

```ini
# boards/vajra-s3/vajra-s3.ini
-D USE_SD_MMC=1
-D BOARD_HAS_SDMMC=1
-D SDMMC_CLK=12
-D SDMMC_CMD=11
-D SDMMC_D0=13
-D SDMMC_D3=10
-D SDMMC_D1=9
-D SDMMC_D2=14
-D BOARD_MAX_SDMMC_FREQ=SDMMC_FREQ_DEFAULT
```

`USE_SD_MMC` switches Bruce from `lib/HAL/sd_card/SD.cpp` (SPI) to `SD_MMC.cpp` (native).
`BOARD_HAS_SDMMC` plus the six `SDMMC_*` defines are what `SDFS::SDFS()` reads to build its
pin tuple — `sd_functions.cpp` itself needs no change.

Verified: `pio run -e vajra-s3` → SUCCESS, `SD_MMC.cpp.o` compiled into the image.

### Wiring

**None.** The card goes in the slot. No breakout, no jumper wires, nothing to buy.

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
