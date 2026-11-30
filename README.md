<div align="center">

# VAJRA OS

### forge your own signal

**Firmware for a handheld you build yourself — an ESP32-S3 N16R8 that does what a Flipper Zero does, plus three things it cannot.**

[![Build](https://img.shields.io/badge/build-passing-00e000?style=flat-square)](https://github.com/Rishavdes/VAJRA-OS-)
[![Env](https://img.shields.io/badge/env-vajra--s3-ffa600?style=flat-square)](boards/vajra-s3/)
[![Chip](https://img.shields.io/badge/ESP32--S3-N16R8-ffa600?style=flat-square)](#hardware)
[![Base](https://img.shields.io/badge/base-Bruce%20AGPL--3.0-ffa600?style=flat-square)](https://github.com/BruceDevices/firmware)
[![License](https://img.shields.io/badge/license-AGPL--3.0-ffa600?style=flat-square)](#licence)

<img src="docs/mascot.png" width="180" alt="VAJRA mascot">

**v1.0** · ESP32-S3 N16R8 · 16 MB flash · 8 MB PSRAM · flash it with one command

</div>

---

<p align="center">
  <img src="docs/screenshots/boot.png" width="150" alt="Boot screen with mascot">
  <img src="docs/screenshots/main.png" width="150" alt="Main menu">
  <img src="docs/screenshots/subghz.png" width="150" alt="Sub-GHz">
  <img src="docs/screenshots/nfc_read.png" width="150" alt="NFC read">
  <img src="docs/screenshots/siggen.png" width="150" alt="Signal generator">
</p>

<p align="center"><sub>Boot · Main menu · Sub-GHz · NFC · Signal generator — all 14 screens below</sub></p>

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

Open [`docs/VAJRA_OS_Live_UI.html`](docs/VAJRA_OS_Live_UI.html) — a real 240×320 screen you can drive with
the on-screen buttons or the arrow keys. 21 screens, three live themes, no install, no internet.

### Every screen

| | |
|---|---|
| <img src="docs/screenshots/boot.png" width="150"><br>**Boot** — mascot draws pixel by pixel | <img src="docs/screenshots/main.png" width="150"><br>**Main menu** — 12 tools, amber on black |
| <img src="docs/screenshots/subghz.png" width="150"><br>**Sub-GHz** — record / replay / saved | <img src="docs/screenshots/capture.png" width="150"><br>**Capture** — raw waveform, live |
| <img src="docs/screenshots/replay.png" width="150"><br>**Replay** — pick a saved signal | <img src="docs/screenshots/nfc_read.png" width="150"><br>**NFC** — UID, type, sector map |
| <img src="docs/screenshots/siggen.png" width="150"><br>**Signal Gen** — 8 kHz–160 MHz | <img src="docs/screenshots/spectrum.png" width="150"><br>**Spectrum** — sweep, peak hold |
| <img src="docs/screenshots/fscan.png" width="150"><br>**Channel scan** — 125 NRF24 channels | <img src="docs/screenshots/wifi.png" width="150"><br>**Wi-Fi** — scan, RSSI, audit |
| <img src="docs/screenshots/selftest.png" width="150"><br>**Self-test** — live I²C/SPI probe | <img src="docs/screenshots/about.png" width="150"><br>**About** — flash, PSRAM, heap |
| <img src="docs/screenshots/theme_ice.png" width="150"><br>**Theme · Ice** | <img src="docs/screenshots/theme_violet.png" width="150"><br>**Theme · Violet** |

Full set also in [`docs/VAJRA_OS_UI_Gallery.html`](docs/VAJRA_OS_UI_Gallery.html), one page.

### Read this before you judge the simulator

The simulator is a **picture of the interface**, not the firmware. It runs HTML and JavaScript in a
browser; the real device runs C++ on an ESP32. They share the same 240×320 layout, the same palette
constants and the same menu tree — nothing more.

**It cannot do anything physical.** These will never work in the browser and work fine on hardware:

| In the simulator | On the real device |
|---|---|
| "Scanning 125 channels…" toast | NRF24 actually sweeps the band |
| NFC screen shows a canned MIFARE tag | PN532 reads whatever tag you hold up |
| RSSI numbers are a sine wave | CC1101 reports real dBm |
| Saved signals list is hard-coded | Your actual captures from the SD card |
| Spectrum bars are generated | Real RF energy |
| Tuning the signal generator | The Si5351 actually changes frequency |

Some menu entries open a small toast instead of a real screen (Bruteforce, Jammer, Wifite, and a few
others) purely because there was no point mocking a screen you will never need to preview. On hardware
those open the genuine Bruce screens.

**So: if something looks missing or does nothing in the simulator, that is the simulator.** The
firmware underneath is complete Bruce plus VAJRA's additions. Judge the layout in the browser; judge
the function on the board.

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
| 315 MHz receiver | RX **14** (the separate 315 TX was retired — see below) |
| **microSD** | **CS 3** · SCK 12 · MISO 13 · MOSI 11 (shared SPI bus) |
| **Battery sense** | **48** — 100k/100k divider on the 18650 cell |

> **Pins to never touch on an N16R8:** 26–32 flash, 33–37 the in-package octal PSRAM, 19–20 native
> USB, 43–44 serial console, 0/45/46 strapping. After assembly there are **zero** free GPIOs.

---

## Build

```sh
# one-time
pip install platformio

git clone https://github.com/Rishavdes/VAJRA-OS-.git
cd vajra-os

# compile
pio run -e vajra-s3
```

The first build pulls the ESP32-S3 toolchain and about thirty libraries — give it 10–15 minutes. After
that it is incremental.

Output: `.pio/build/vajra-s3/firmware.bin`

> No CI is wired up in this repo — upstream Bruce's Actions files build every Bruce env, not
> `vajra-s3`. See [`docs/CI.md`](docs/CI.md) for a drop-in workflow if you want one.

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

## LoRa — buy link and the honest answer

**Out of the box: no.** Not a firmware limit — a physics limit. LoRa is chirp spread spectrum and
needs a dedicated radio chip (SX1276/78). The CC1101 cannot generate chirps, so no amount of code turns
it into LoRa.

**Add it for ₹349:**

> **SX1278 LoRa Module Ra-02 433 MHz — ₹349, SKU 1150780, in stock**
> https://robu.in/product/sx1278-lora-module-ra-02-433mhz-wireless-spread-spectrum-transmission/

**"433" is a frequency, not an antenna.** 433 MHz is the band the module transmits on. The antenna is
a separate part — whether it is in the box depends on which board you buy.

### Buy the FlyRobo one: antenna already included

> **LoRa SX1278 433 MHz + spring antenna — ₹340, SKU 847, In Stock**
> https://www.flyrobo.in/lora-sx1278-433mhz-long-range-rf-wireless-module

The product photos show the blue SX1278 board with the 433 MHz spring antenna beside it, and the spec
sheet lists `Antenna Type · Spring Antenna` in the package. **It goes on a cart you already have, and
it is ₹49 cheaper than the alternative.** Confirm the Add to Cart button is live — FlyRobo's stock
flags can be stale.

### The alternative needs a separate antenna

| Board | Antenna connector | Antenna in box? | Total |
|---|---|---|---|
| **FlyRobo SX1278 ₹340** | solder pad for the spring | **yes** | **₹340** |
| Robu Ra-02 ₹349 | U.FL / IPEX socket | **no** | ₹399 with a [₹50 uFL antenna from Robocraze](https://robocraze.com/products/433mhz-antenna-with-ufl-connector) |

FlyRobo does **not** stock a 433 MHz uFL antenna. Their ₹79 "35cm IPEX PCB antenna" is tuned for
**2.4 GHz** and will not work; their ₹279 GSM antenna is SMA and the wrong bands entirely.

**Free option:** solder a **17.3 cm** wire to the antenna pad — 433 MHz quarter-wave. Roughly a tenth
of the range. Never transmit with nothing connected; it can destroy the amplifier.

**⚠️ The legal catch, which Robu's QnA leaves unanswered:** in India the licence-free LoRa band is
**865–867 MHz**, not 433. 433 MHz is congested with every gate remote and weather sensor in the
country. If legality matters, buy the **868 MHz Ra-02 variant** instead — it costs a little more and
stock comes and goes.

Wiring is 3 pins, because LoRa is SPI like everything else: `NSS 22 · RESET 23 · DIO0 24`, sharing
clock and data with the CC1101. **But** GPIO 22–25 are not broken out on an N16R8, so three existing
signals must be traded away. Recommended trade: RDM6300 (6), 315 MHz RX (14), PN532 RSTO (21).

**What LoRa gives you:** 2–15 km line-of-sight messaging with no SIM and no tower · Meshtastic (dozens
of Indian hobbyists already run it) · sensor telemetry across a field · APRS beacons. This is the one
capability a Flipper can never have.

**Verdict:** add it if you want long-range messaging or field sensors. Skip it if your goal is gates,
remotes and tags — the CC1101 already covers every consumer remote in India.

Full detail, wiring diagram and code: [`docs/LORA_ADDON.md`](docs/LORA_ADDON.md)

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

**VAJRA does everything a Flipper Zero does.** There are no gaps left.

| Feature | Flipper Zero | VAJRA | How |
|---|---|---|---|
| microSD card | ✔ | **✔ GPIO 3** | The card shares MOSI/MISO/SCK with the radios and only needs a CS line of its own |
| Battery percentage | ✔ | **✔ GPIO 48** | 100k/100k divider on the cell, `ANALOG_BAT_PIN` — Bruce's own gauge does the rest |
| Everything else | ✔ | ✔ | The CC1101, PN532, RDM6300, IR, 1-Wire, HID and BLE are all equivalent or better |

Details: [`docs/SD_CARD_AND_BATTERY.md`](docs/SD_CARD_AND_BATTERY.md)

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

docs/
    VAJRA_COMPLETE_WORKINGS.md   every radio, defensive AND offensive use, India legal position
    LORA_ADDON.md                ₹349 LoRa link, wiring, honest verdict
    SD_CARD_AND_BATTERY.md       how the last two gaps were actually closed
    VAJRA_OS_Live_UI.html        interactive simulator
    VAJRA_OS_UI_Gallery.html     every screen as a still image
    mascot.png, mascot_96.png    character source art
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
- No wake-from-deep-sleep on buttons: the ESP32-S3 only wakes on RTC GPIOs 0–21 and the buttons are
  on 38–42. Deep sleep is woken by the reset button.
- **The board is at 100 % pin utilisation** — 27 pins assigned, zero duplicates, zero reserved-pin
  violations. The only unused GPIO numbers (22–25) are not broken out on an N16R8 module at all.
  Anything new must go on I²C or trade a pin away.
- LoRa needs extra hardware and a new module. See [`docs/LORA_ADDON.md`](docs/LORA_ADDON.md).
- The 315 MHz transmitter on GPIO 48 was retired to make room for the battery ADC. The CC1101 already
  transmits 300–348 MHz, so nothing you could transmit before is impossible now. The 315 **receiver**
  is kept.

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
