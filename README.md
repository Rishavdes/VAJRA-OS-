<div align="center">

# VAJRA OS

### forge your own signal

**Firmware for a handheld you build yourself — an ESP32-S3 N16R8 that does what a Flipper Zero does, plus three things it cannot.**

[![Build](https://img.shields.io/badge/build-passing-00e000?style=flat-square)](https://github.com/)
[![Env](https://img.shields.io/badge/env-vajra--s3-ffa600?style=flat-square)](boards/vajra-s3/)
[![Chip](https://img.shields.io/badge/ESP32--S3-N16R8-ffa600?style=flat-square)](#hardware)
[![Base](https://img.shields.io/badge/base-Bruce%20AGPL--3.0-ffa600?style=flat-square)](https://github.com/BruceDevices/firmware)
[![License](https://img.shields.io/badge/license-AGPL--3.0-ffa600?style=flat-square)](#licence)

<img src="docs/mascot.png" width="180" alt="VAJRA mascot">

</div>

---

## What this is

VAJRA OS is a fork of [Bruce](https://github.com/BruceDevices/firmware). Every Bruce tool is still
in here — all the Sub-GHz work, all the RFID, all the Wi-Fi screens. Nothing was taken away. On top
of that sit a board definition for this exact hardware, a new look, and a handful of VAJRA-only
modules.

```
VAJRA OS  =  Bruce  (all radios, all protocols, all screens)
           + vajra-s3 board      our pin map, 16 MB flash, octal PSRAM, 5 buttons
           + Forge theme         amber-on-black, three palettes
           + mascot boot         our own character, 96x96 sprite in flash
           + hardware self-test  live I2C/SPI probe at 0x24, 0x60, CC1101
           + signal generator    Si5351A, 8 kHz - 160 MHz   <- Flipper cannot do this
           + haptics             vibration motor on GPIO 46 <- Flipper cannot do this
           + 300-928 MHz         full Flipper band, not the 433-only shortcut
```

### The mascot

The character is the VAJRA itself — a living thunderbolt. Same job as the Flipper's dolphin, our own
identity. It is a genuine 96×96 RGB565 sprite stored in
[`src/modules/vajra/vajra_mascot.h`](src/modules/vajra/vajra_mascot.h), drawn pixel by pixel on the
boot screen. Source art in [`docs/mascot.png`](docs/mascot.png); regenerate the array any time with
`python3 tools/mascot_to_c.py`.

---

## See it before you build it

| File | What it is |
|---|---|
| [`docs/VAJRA_OS_Live_UI.html`](docs/VAJRA_OS_Live_UI.html) | **Interactive simulator** — a real 240×320 screen you can drive with the on-screen buttons or the arrow keys. 21 screens, three live themes. Open it in any browser, no install, no internet. |
| [`docs/VAJRA_OS_UI_Gallery.html`](docs/VAJRA_OS_UI_Gallery.html) | Every screen as a still image, one page. |

---

## Hardware

| Part | Notes |
|---|---|
| **MCU** | ESP32-S3-WROOM-1 **N16R8** — 16 MB flash, 8 MB **octal** PSRAM. Dual USB-C board preferred. |
| **Display** | 2.8" ST7789, 240×320, SPI, **with CS pin** |
| **Sub-GHz** | CC1101 module, SMA antenna, 300–928 MHz |
| **2.4 GHz** | NRF24L01+ with PA+LNA and external antenna, through a 3.3 V adapter |
| **NFC** | PN532 (I²C mode: DIP SW1 ON, SW2 OFF) |
| **125 kHz** | RDM6300 |
| **IR** | 38 kHz receiver + 940 nm emitter |
| **Signal gen** | Si5351A breakout |
| **Input** | 5 push buttons + optional rotary encoder |
| **Feedback** | buzzer on GPIO 47, vibration motor on GPIO 46 |
| **Power** | 18650 cell + 5 V power bank module |

### Pin map

Single source of truth: [`boards/vajra-s3/interface.cpp`](boards/vajra-s3/interface.cpp).

| Function | Pins |
|---|---|
| TFT ST7789 | CS **1** · DC **2** · MOSI 11 · SCLK 12 · RST + BL tied to 3V3 |
| I²C bus | SDA **8** · SCL **18** — PN532 at `0x24`, Si5351 at `0x60` |
| Shared SPI | MOSI **11** · MISO **13** · SCK **12** |
| CC1101 | CS **10** · GDO0 **9** |
| NRF24 | CSN **5** · CE **4** (through a 3.3 V adapter — its VCC goes to 5 V) |
| PN532 | IRQ **17** · RSTO **21** |
| IR | RX **15** · TX **16** via 1 kΩ → 2N2222 |
| Buttons | Prev **38** · Next **39** · Up **40** · Down **41** · Sel **42** |
| Buzzer | **47** via 1 kΩ → 2N2222 |
| Vibration motor | **46** — 10 kΩ pull-down to GND is **mandatory** (strapping pin) |
| 1-Wire (DS18B20, RW1990) | **7** with a 4.7 kΩ pull-up to 3V3 |
| RDM6300 | RX **6** through a 1 kΩ / 2 kΩ divider |
| 315 MHz pair | RX **14** · TX **48** |

> **Pins to never touch on an N16R8:** 26–32 flash, 33–37 the in-package octal PSRAM, 19–20 native
> USB, 43–44 serial console, 0/45/46 strapping. After assembly there are **zero** free GPIOs.

---

## Build

```sh
# one-time
pip install platformio

git clone https://github.com/<you>/vajra-os.git
cd vajra-os

# compile
pio run -e vajra-s3
```

The first build pulls the ESP32-S3 toolchain and about thirty libraries — give it 10–15 minutes. After
that it is incremental.

Output: `.pio/build/vajra-s3/firmware.bin`

> Bruce keeps seven libraries as git submodules and they arrive **empty** in a plain clone — that is
> the single most common build failure. Here they are committed as ordinary folders, so a plain
> `git clone` gives a complete, buildable tree with no `--recursive`.

### Flash — identical to Bruce

```sh
pio run -e vajra-s3 -t upload
```

or straight with esptool, the same command Bruce uses:

```sh
esptool.py --chip esp32s3 --port /dev/ttyACM0 --baud 921600 \
  write_flash -z 0x0 releases/VAJRA_OS_v1.0_vajra-s3.bin
```

Same chip, same `0x0` offset, same `custom_16Mb.csv`, same `qio_opi`. To enter download mode hold
**BOOT**, tap **RST**, release both.

### If it does not boot

| Symptom | Cause |
|---|---|
| Boot-loops immediately | N16R8 needs **octal** PSRAM: `board_build.arduino.memory_type = qio_opi`. `qio_qspi` crashes before USB comes up. |
| "partition table" error | Must be `board_build.partitions = custom_16Mb.csv` |
| Blank screen, board alive | TFT CS must be GPIO 1 and DC GPIO 2 |
| Nothing over USB | `esptool.py --chip esp32s3 erase_flash`, then reflash |

---

## What every menu does

### Main menu

| Item | What it does in real life | Example |
|---|---|---|
| **Sub-GHz** | Records and replays 300–928 MHz remote signals — gates, car fobs, doorbells, sensors | Clone your own gate remote so a second one opens it |
| **2.4 GHz** | Scans and talks to NRF24 traffic | Check whether your wireless mouse is encrypted |
| **RFID 125 kHz** | Reads EM4100-family tags | Read the ID of an old office fob you own |
| **NFC 13.56 MHz** | Reads, writes and emulates MIFARE / NTAG / FeliCa | Back up your own access tag before you lose it |
| **Infrared** | Learns and replays IR commands | One device instead of five remotes on the table |
| **Signal Gen** | Outputs a real RF sine wave, 8 kHz–160 MHz | Feed a signal into a radio you are testing |
| **BadUSB** | Plugs in as a USB keyboard and types a script | Type a long command sequence on a locked-down PC |
| **Wi-Fi** | Scans, analyses and audits Wi-Fi | Find out how weak your own router's password really is |
| **Bluetooth** | BLE scan, spam, HID | Locate a lost BLE tracker |
| **iButton** | Reads, writes, emulates 1-Wire keys | Copy your own RW1990 key |
| **Config** | Brightness, sound, haptics, theme, self-test | Turn the motor off in a quiet room |
| **About** | Board, flash, PSRAM, uptime, heap | Confirm you flashed the right build |

### Sub-GHz

| Item | What it does | Example |
|---|---|---|
| **Record** | Captures a raw signal and saves it to flash | Learn the remote for your building's gate |
| **Replay** | Sends a saved signal back out | Open the gate with the VAJRA instead of the remote |
| **Saved Signals** | List, rename, delete captures | Keep gate / car / doorbell in separate slots |
| **Frequency Scan** | Sweeps the three bands and shows RSSI | Find which band your neighbour's sensor uses |
| **Spectrum** | Live bar graph of the whole band | See whether the 433 band is busy before recording |
| **Brute Force** | Tries every code in a protocol family | Recover a remote whose code you lost, on **your own** device |
| **Jammer** | Transmits noise on one frequency | Testing only — legally restricted in most places |

### NFC

| Item | What it does | Example |
|---|---|---|
| **Read Tag** | Type, UID, ATQA, SAK, sectors | Identify an unknown card |
| **Saved Dumps** | Stored dumps in flash | Keep a backup of your own tag |
| **Write** | Writes a blank NTAG / MIFARE | Make a spare copy of your own tag |
| **Emulate** | Pretends to be a card | Use VAJRA as the card, no phone needed |
| **MIFARE** | Key recovery with default + nested keys | Check your own tag's security |
| **EMV / Bank** | Reads public data only, stores nothing | Check what a contactless card exposes |

### Wi-Fi

| Item | What it does | Example |
|---|---|---|
| **Scan APs** | Lists networks, channels, encryption | Survey your own neighbourhood |
| **Deauther** | Disconnects clients from **your** AP | Prove your network is vulnerable to a client kick |
| **Evil Portal** | Captive-portal page for awareness training | Show staff how easy a fake login looks |
| **Karma** | Answers probe requests | See which networks your phone keeps asking for |
| **Packet Sniffer** | Captures 802.11 frames | Diagnose your own network |
| **Wifite** | Automates handshake capture | Audit your own WPA password strength |
| **Netcut** | ARP flood on **your** network | Demonstrate ARP spoofing on a lab network |

---

## LoRa — the honest answer

**No. VAJRA cannot do LoRa, and it never will with the parts in this build.**

Not a firmware limit — a physics limit. LoRa is a chirp-spread-spectrum modulation handled by a
dedicated radio chip (SX1276 / SX1262 / RFM95). The CC1101 cannot generate chirps, so no amount of
code turns it into LoRa. The NRF24 cannot either — it is GFSK at 2.4 GHz only.

**You can add it, for about ₹400, without touching the firmware build:**

| Part | Approx. | Note |
|---|---|---|
| RFM95W 868 MHz or 915 MHz breakout | ₹350–450 | SPI |
| Antenna (usually included or a 8 cm wire) | ₹0–80 | 868 with a wire works fine |

Wiring is 6 wires, and every one is already free on paper:

```
RFM95  ->  ESP32-S3
VCC    ->  3V3
GND    ->  GND
SCK    ->  12
MOSI   ->  11
MISO   ->  13
NSS    ->  a free GPIO
RST    ->  a free GPIO
DIO0   ->  a free GPIO
```

**But** — after assembly there are no free GPIOs. You would give up one of: the RDM6300 (frees 6), the
315 MHz pair (frees 14 and 48), or the optional OLED. Then LoRa gets three pins: CS, RST, DIO0.

Then it needs software: `RadioLib` (already a Bruce dependency) supports SX1276 in about fifteen
lines. That is a real module to write, roughly a day's work — not a config flag.

**What LoRa would actually let you do:**

- **Range that Wi-Fi and BLE cannot reach.** 2–15 km line of sight versus ~100 m. You could send a
  message to a friend across a village with no network, no SIM, no tower.
- **Meshtastic.** The entire mesh-messaging ecosystem — dozens of hobbyists in India already run it.
- **LoRaWAN sensors.** Read soil moisture, water tanks, weather stations in your own field.
- **APRS / tracking.** Beacons at very low power.
- **Legal on 865–867 MHz in India** under a 5 W licence-free allowance, unlike most of the aggressive
  Wi-Fi tools in this firmware.

**Is it worth it for you?** If you want long-range messaging and sensors — yes, and it is the single
best addition to this build. If you only want to open gates and clone tags — no, skip it, the CC1101
already covers every consumer remote in India.

---

## What VAJRA adds that Flipper does not have

| | Flipper Zero | VAJRA |
|---|---|---|
| Sub-GHz range | 300–928 MHz | 300–928 MHz — **same** |
| 125 kHz RFID | read/write/emulate (T5577) | read/write/emulate |
| NFC | read/write/emulate | read/write/emulate |
| IR | yes | yes |
| iButton | read/write/emulate | read/write/emulate |
| BadUSB | yes | yes |
| **Wi-Fi** | **not possible** (no Wi-Fi radio) | **full suite** |
| **Bluetooth** | BLE 5.0 only | **BLE + classic** |
| **Signal generator** | **no** | **8 kHz – 160 MHz** |
| **Haptics** | no (sound only) | **vibration motor** |
| **SD card** | yes (microSD) | **no** — flash only, GPIOs are buttons |
| **Audio** | speaker + tone | buzzer + speaker |
| **Battery gauge** | calibrated | **no** — 5 V power bank, no divider |
| **Hardware self-test** | no | **yes, live I²C/SPI probe at boot** |
| **Built-in web UI** | no | **yes** |
| **Scripting** | no | **JS interpreter (mJS)** |

**Anything VAJRA cannot do that a Flipper can:** just two things.
1. **SD card** — because GPIO 39/40/41 are your Up/Down/Sel buttons. Captures live in 16 MB of flash instead, which holds thousands of signals.
2. **Battery percentage** — an 18650 power bank outputs a regulated 5 V, so there is nothing to measure. Add a 100k/100k divider on the cell to enable it.

Everything else in the Flipper feature list is covered, and five areas are covered better.

---

## Repository layout

```
boards/vajra-s3/
    vajra-s3.ini          PlatformIO env: 16 MB, qio_opi, 5 buttons, TFT_eSPI config
    interface.cpp         the board's only C++ file - every module's pins

src/modules/vajra/
    vajra_hw.{h,cpp}      Si5351 driver, haptics, buzzer, minimal SSD1306 driver
    vajra_menu.{h,cpp}    VajraMenu - a MenuItemInterface, same pattern as RFMenu
    vajra_ui.{h,cpp}      Forge palette, boot splash, self-test, header, gauges
    vajra_mascot.h        96x96 RGB565 sprite (generated)

docs/                     screenshots, live UI simulator, mascot source art
releases/                 prebuilt firmware.bin
tools/mascot_to_c.py      regenerate the sprite from docs/mascot_96.png
```

### The only seven hooks into Bruce's own files

Every one is guarded by `#if defined(VAJRA_BUILD)`, so this repository still builds stock Bruce for
all of its existing boards:

| File | Change |
|---|---|
| `platformio.ini` | `default_envs` starts with `vajra-s3` |
| `src/core/main_menu.h` | include + `#if` a `VajraMenu vajraMenu;` member |
| `src/core/main_menu.cpp` | `#if` `&vajraMenu` as the first item |
| `src/main.cpp` | `#if` include, and `uiBootTheme()` + `uiBootSplash()` after `begin_tft()` |

`boards/vajra-s3/` and `src/modules/vajra/` are pure additions.

---

## Build status

```
Environment    vajra-s3        SUCCESS
RAM            39.5%   (129,560 / 327,680 bytes)
Flash          24.8%   (4,166,802 / 16,777,216 bytes)
Binary         4.0 MB
```

---

## Known limitations

- Only tested against the 2.8" ST7789 panel. Other panels need different `TFT_*` flags.
- No on-board SD (see above).
- No battery percentage (see above).
- No wake-from-deep-sleep on buttons: the ESP32-S3 only wakes on RTC GPIOs 0–21 and the buttons are
  on 38–42.
- LoRa needs extra hardware and a new module — see above.

---

## Legally — read this

Some tools in this firmware are legal to own and illegal to use on someone else's property. Using a
jammer, deauthenticating a stranger's Wi-Fi, or replaying a signal that is not yours is a criminal
offence in most countries, including India under the IT Act.

**Read your own cards. Test your own network. Clone your own remotes.** Nothing else.

VAJRA OS will not help you clone a government or transit pass, and that is deliberate.

---

## Licence

Base firmware: **[Bruce](https://github.com/BruceDevices/firmware)** by BruceDevices — **AGPL-3.0**.
Bruce itself builds on TFT_eSPI (Bodmer), Adafruit-PN532, RF24, RadioLib, FastLED, mquickjs and about
thirty other libraries; see `THIRD_PARTY.md`.

VAJRA OS additions are released under the **same AGPL-3.0 licence**, as the AGPL requires.

> **Because this is AGPL-3.0, if you distribute a device running VAJRA OS you must also make this
> source available.** Building it for yourself is free. Selling flashed units is not, unless the
> source stays published.

<div align="center">

---

**VAJRA OS 1.0** · ESP32-S3 N16R8 · forge your own signal

</div>
