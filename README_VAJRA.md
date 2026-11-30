# VAJRA OS

Firmware for the **VAJRA** handheld — an ESP32-S3-WROOM-1 **N16R8** (16 MB flash + 8 MB PSRAM)
multi-tool built to do everything a Flipper Zero does, plus a few things it cannot.

VAJRA OS is a fork of [Bruce](https://github.com/BruceDevices/firmware) (AGPL-3.0). It keeps every
one of Bruce's tools and screens, adds a VAJRA board definition, its own palette and boot sequence,
a hardware self-test, and two features Bruce does not have: an **Si5351 RF signal generator** and
**haptic feedback**.

```
VAJRA OS  =  Bruce (all radios, all protocols, all screens)
           + VajraMenu        (signal generator, self-test, haptics, I2C scan)
           + VAJRA palette    (amber on black, "Forge")
           + VAJRA boot       (own splash + live hardware probe)
           + vajra-s3 board   (exact pin map for this build)
```

---

## 1 · What is in the box

| Capability | Driver | Status |
|---|---|---|
| Sub-GHz 300–928 MHz | CC1101 (SPI) | Bruce's full RF suite: record, replay, scan, spectrum, waterfall, bruteforce, jammer, ProtoPirate |
| 315 MHz band | XY-MK-5V TX + RX | covers the 300–348 MHz slice Flipper also has |
| 125 kHz RFID | RDM6300 (UART) | read EM4100-family cards |
| 13.56 MHz NFC/RFID | PN532 (I²C) | MIFARE, NTAG, FeliCa, EMV, read + write + emulate |
| 2.4 GHz | NRF24L01 (SPI) | Mousejack, spectrum, sniffer |
| IR | 38 kHz receiver + emitter | record, replay, decode all common protocols |
| Wi-Fi | native ESP32-S3 | full Bruce suite: deauth, evil portal, karma, sniffer, wifite, netcut, responder |
| BLE | native ESP32-S3 | scan, spam, BadBLE, HID |
| BadUSB | USB-CDC | ducky-script, HID keyboard/mouse |
| iButton | 1-Wire | read, write, emulate (RW1990) |
| Signal generator | Si5351A (I²C) | **8 kHz – 160 MHz**, 3 outputs — *Flipper cannot do this* |
| Haptics | vibration motor | **not on Flipper Zero** — it has only audio |
| Storage | 16 MB flash LittleFS | captures, scripts, config |
| Web UI + serial CLI | native | Bruce's web interface and command line |

---

## 2 · Build it

### One-time setup

```sh
# PlatformIO Core (or use the VS Code extension)
pip install platformio

git clone <your-repo-url> vajra-os
cd vajra-os
```

### Compile

```sh
pio run -e vajra-s3
```

First build downloads the ESP32-S3 toolchain and ~30 libraries — expect 10–15 minutes.
After that it is incremental and takes well under a minute.

Output: `.pio/build/vajra-s3/firmware.bin`

### Flash over USB

```sh
pio run -e vajra-s3 -t upload
```

Or flash the `.bin` directly — **exactly the same way as Bruce**:

```sh
esptool.py --chip esp32s3 --port /dev/ttyACM0 --baud 921600 \
  write_flash -z 0x0 .pio/build/vajra-s3/firmware.bin
```

On Windows use the port that appears as `COM…`; on Linux/Mac it is usually `/dev/ttyACM0`
or `/dev/cu.usbmodem*`.

> **Same procedure as Bruce, no differences.** Same `esptool` command, same `0x0` address, same
> `board = esp32s3` / `custom_16Mb.csv` / `qio_opi`. If you have flashed Bruce before, you already
> know how to flash VAJRA OS.

### If the board boot-loops after flashing

That is always one of two things:

1. **Wrong flash size.** This build must use `custom_16Mb.csv`. Check `board_build.partitions`.
2. **Wrong PSRAM mode.** An N16R8 needs `board_build.arduino.memory_type = qio_opi`.
   `qio_qspi` boot-loops on octal-PSRAM parts.

Erase and retry:

```sh
esptool.py --chip esp32s3 erase_flash
pio run -e vajra-s3 -t upload
```

---

## 3 · Pin map (single source of truth: `boards/vajra-s3/interface.cpp`)

| Function | Pins |
|---|---|
| Display — 2.8" ST7789, 240×320, SPI | CS 1 · DC 2 · MOSI 11 · SCLK 12 · RST/BL tied to 3V3 |
| I²C (PN532 0x24, Si5351 0x60) | SDA 8 · SCL 18 |
| SPI bus (shared by CC1101, NRF24, TFT) | MOSI 11 · MISO 13 · SCK 12 |
| CC1101 | CS 10 · GDO0 9 |
| NRF24 (through 3.3 V adapter) | CSN 5 · CE 4 |
| PN532 | IRQ 17 · RSTO 21 · **SW1 ON, SW2 OFF for I²C** |
| IR | RX 15 · TX 16 (via 1 kΩ → 2N2222) |
| Buttons Prev / Next / Up / Down / Sel | 38 / 39 / 40 / 41 / 42 |
| Buzzer + speaker | 47 (via 1 kΩ → 2N2222) |
| Vibration motor | 46 — **10 kΩ pull-down to GND is mandatory** (strapping pin) |
| 1-Wire (DS18B20 + RW1990) | 7 + 4.7 kΩ pull-up to 3V3 |
| RDM6300 125 kHz | RX 6 through a 1 kΩ / 2 kΩ divider · TX unused |
| 315 MHz | RX 14 through a divider · TX 48 |

### GPIOs you must never touch on an N16R8

| Range | Why |
|---|---|
| 0, 45, 46 | strapping — boot mode. 46 is used for the motor, only as an output, with a pull-down |
| 19, 20 | native USB |
| 26–32 | SPI flash |
| 33–37 | **in-package octal PSRAM on N16R8** — not externally usable |
| 43, 44 | UART0 console |
| 3 | JTAG |

That leaves **1, 2** as the only genuinely free pins — and the TFT's CS and DC take both.
After assembly there are **zero** free GPIOs. Plan anything new around I²C or an expander.

---

## 4 · Repository layout

```
boards/vajra-s3/
    vajra-s3.ini          PlatformIO env: 16 MB, qio_opi, 5 buttons, TFT_eSPI config
    interface.cpp         the board's only C++ file — every module's pins

src/modules/vajra/
    vajra_hw.{h,cpp}      Si5351 driver, haptics, buzzer, minimal SSD1306 driver
    vajra_menu.{h,cpp}    VajraMenu — a MenuItemInterface, same pattern as RFMenu
    vajra_ui.{h,cpp}      VAJRA palette, boot splash, home/self-test screen

data/                     files copied to LittleFS on `-t uploadfs`
```

### The seven hooks into Bruce's own files

Every one is guarded by `#if defined(VAJRA_BUILD)`, so this repository still builds stock Bruce for
all of its existing boards:

| File | Change |
|---|---|
| `platformio.ini` | `default_envs = vajra-s3` |
| `src/core/main_menu.h` | include + `#if` a `VajraMenu vajraMenu;` member |
| `src/core/main_menu.cpp` | `#if` `&vajraMenu` as the first item |
| `src/main.cpp` | `#if` include, and `uiBootTheme()` + `uiBootSplash()` after `begin_tft()` |

(`boards/vajra-s3/` and `src/modules/vajra/` are pure additions.)

---

## 5 · What VAJRA OS actually adds

### The self-test screen

At boot each line is a **live I²C probe**, not a picture:

```
PN532  NFC   OK      <- answers at 0x24
Si5351 SIG   OK      <- answers at 0x60
OLED  STA    --      <- optional, fine to be absent
```

If the PN532's DIP switch is in the wrong position the module does not answer, and the screen says
so — before you start blaming the firmware.

### The signal generator

```
FREQUENCY
433.920 MHz
[UP]   +1 kHz
[DOWN] -1 kHz
[SEL]  change step
```

8 kHz → 160 MHz from the Si5351A, three independent outputs. This is a real RF source, not a
number on a label.

### Haptics

A vibration motor on GPIO 46 through a 2N2222, with a 1N4148 flyback. Bruce has no haptics concept
at all; VAJRA fires the motor and the buzzer together the way a Flipper does.

---

## 6 · Credits and licence

- Base firmware: **[Bruce](https://github.com/BruceDevices/firmware)** by BruceDevices — **AGPL-3.0**.
- Bruce itself builds on TFT_eSPI (Bodmer), Adafruit-PN532, RF24, RadioLib, FastLED, mquickjs and
  about thirty other libraries. See `THIRD_PARTY.md`.
- VAJRA OS additions are released under the **same AGPL-3.0 licence**, as the AGPL requires.

**Because this is AGPL-3.0, if you distribute a device running VAJRA OS you must also make this
source available.** Forking it for your own use is free; selling flashed units is not, unless you
publish the source.

---

## 7 · Known limitations

- Only tested against the 2.8" ST7789 panel in the BOM. Other panels need `TFT_*` flags changed.
- No on-board SD in the default build — GPIO 39/40/41 are the buttons. Captures live in flash.
- Battery percentage is not reported: the 18650 power-bank case outputs a regulated 5 V with no
  divider to measure. Add a 100 kΩ/100 kΩ divider plus `-D ANALOG_BAT_PIN` to enable it.
- No deep-sleep wake from the buttons: the ESP32-S3 only wakes on RTC GPIOs (0–21) and the buttons
  are on 38–42.
