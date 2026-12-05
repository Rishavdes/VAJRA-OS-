<div align="center">

# VAJRA OS

### forge your own signal

**Firmware for a handheld you build yourself — an ESP32-S3 N16R8 board that does what a Flipper Zero does, plus three things it cannot.**

[![Build](https://img.shields.io/badge/build-passing-00e000?style=flat-square)](https://github.com/Rishavdes/VAJRA-OS-)
[![Env](https://img.shields.io/badge/env-vajra--s3-ffa600?style=flat-square)](boards/vajra-s3/)
[![Chip](https://img.shields.io/badge/ESP32--S3-N16R8-ffa600?style=flat-square)](#hardware)
[![Base](https://img.shields.io/badge/base-Bruce%20AGPL--3.0-ffa600?style=flat-square)](https://github.com/BruceDevices/firmware)
[![License](https://img.shields.io/badge/license-AGPL--3.0-ffa600?style=flat-square)](#licence)

<img src="docs/mascot.png" width="180" alt="VAJRA mascot">

**v1.0** · EdgeHax S3-PRO · ESP32-S3 N16R8 · 16 MB flash · 8 MB PSRAM

</div>

---

<p align="center">
  <img src="docs/vajra_assembled.png" width="100%" alt="VAJRA assembled on a breadboard">
</p>
<p align="center"><sub>The build, assembled. Hardware is a photograph; the panel is rendered from
<a href="src/modules/vajra/vajra_ui.cpp">the palette constants</a>, so the screenshot cannot
disagree with the firmware.</sub></p>

<p align="center">
  <img src="docs/screenshots/boot.png" width="150" alt="Boot screen">
  <img src="docs/screenshots/main.png" width="150" alt="Main menu">
  <img src="docs/screenshots/combo_menu.png" width="150" alt="Combo menu">
  <img src="docs/screenshots/vna.png" width="150" alt="Poor man's VNA">
  <img src="docs/screenshots/rolling.png" width="150" alt="Rolling-code verdict">
</p>
<p align="center"><sub>Boot · Main menu · Combo · VNA sweep · Rolling code</sub></p>

---

## What this is

VAJRA OS is a fork of [Bruce](https://github.com/BruceDevices/firmware). Every Bruce tool is still
here — all the Sub-GHz work, all the RFID, all the Wi-Fi screens. On top of that sit a board
definition for this exact hardware, a new look, and a handful of VAJRA-only modules.

| Adds | What it is |
|---|---|
| **`boards/vajra-s3/`** | this board's pin map, 16 MB flash, octal PSRAM, 5 buttons |
| **Forge theme** | amber on black, three palettes, 240×320 |
| **Mascot boot** | a 96×96 RGB565 sprite in flash, drawn pixel by pixel |
| **Hardware self-test** | live I²C/SPI probe of PN532, Si5351, CC1101 and the panel |
| **Si5351 signal generator** | 8 kHz – 160 MHz |
| **Haptics** | vibration motor on GPIO 46 |
| **Combo mode** | six tools that need two or more parts working together |
| **RF Audit** | rolling-code verdict and a cross-radio evidence timeline |

The mascot is a living thunderbolt — the same job as the Flipper's dolphin. Sprite in
[`src/modules/vajra/vajra_mascot.h`](src/modules/vajra/vajra_mascot.h); source art in
[`docs/mascot.png`](docs/mascot.png); regenerate with `python3 tools/mascot_to_c.py`.

The mascot is a living thunderbolt — the same job as the Flipper's dolphin. Sprite in
[`vajra_mascot.h`](src/modules/vajra/vajra_mascot.h), source art in
[`docs/mascot.png`](docs/mascot.png), regenerate with `python3 tools/mascot_to_c.py`.

## Combo mode

Every other screen drives **one** part. These drive the whole cart. One radio can only report what
that radio hears; two radios on the same clock can report what **happened** — and that gap is where
the findings are.

<p align="center">
  <img src="docs/screenshots/combo.png" width="150" alt="VAJRA menu with Combo">
  <img src="docs/screenshots/combo_menu.png" width="150" alt="Combo menu">
  <img src="docs/screenshots/survey.png" width="150" alt="Site survey">
  <img src="docs/screenshots/vna.png" width="150" alt="VNA sweep">
  <img src="docs/screenshots/rolling.png" width="150" alt="Rolling code">
  <img src="docs/screenshots/timeline.png" width="150" alt="Cross-radio timeline">
</p>
<p align="center"><sub>VAJRA menu → Combo → site survey · VNA · rolling-code verdict · cross-radio timeline</sub></p>

| # | Tool | Parts it needs | The question it answers |
|---|---|---|---|
| 1 | **Site Survey** | CC1101 + NRF24 + Wi-Fi + BLE | "What is transmitting in this room?" — eight ISM bands stepped, one page, one CSV |
| 2 | **Poor man's VNA** | Si5351 sweep + CC1101 RSSI | "What is this antenna or filter actually doing?" — a real response curve, 48 points |
| 3 | **Self-verify TX** | CC1101 TX + 315 MHz RX | "Did my frame leave the antenna?" — the transmit chain proven end to end |
| 4 | **LoRa logger** | SX1278 + DS18B20 + SD | "What is it like 2 km away?" — a field reading that leaves the device |
| 5 | **NFC → Sub-GHz bridge** | PN532 + CC1101 | "Does this gate check anything?" — a badge tap drives a gate frame |
| 6 | **Badge + PIN seam** | PN532 + IR | "Are the badge and the keypad actually coupled?" — often they are not |
| 7 | **LAN recon** | ESP32-S3 Wi-Fi + SD | "What is on this network?" — subnet sweep of 445/22/80/554/23, results to CSV |

All of them write CSV to the SD card, because a measurement you cannot export is not evidence.
Worked walk-through, with real numbers and the ways each tool can mislead you:
[`docs/COMBO.md`](docs/COMBO.md).

## Screens

Open [`docs/VAJRA_OS_Live_UI.html`](docs/VAJRA_OS_Live_UI.html) — a 240×320 screen you can drive
with the on-screen buttons or the arrow keys. 21 screens, three themes, no install.

| | |
|---|---|
| <img src="docs/screenshots/boot.png" width="150"><br>**Boot** — mascot draws pixel by pixel | <img src="docs/screenshots/main.png" width="150"><br>**Main menu** — 12 tools, amber on black |
| <img src="docs/screenshots/subghz.png" width="150"><br>**Sub-GHz** — record / replay / saved | <img src="docs/screenshots/capture.png" width="150"><br>**Capture** — raw waveform, live |
| <img src="docs/screenshots/replay.png" width="150"><br>**Replay** — pick a saved signal | <img src="docs/screenshots/nfc_read.png" width="150"><br>**NFC** — UID, type, sector map |
| <img src="docs/screenshots/siggen.png" width="150"><br>**Signal Gen** — 8 kHz–160 MHz | <img src="docs/screenshots/spectrum.png" width="150"><br>**Spectrum** — sweep, peak hold |
| <img src="docs/screenshots/fscan.png" width="150"><br>**Channel scan** — 125 NRF24 channels | <img src="docs/screenshots/wifi.png" width="150"><br>**Wi-Fi** — scan, RSSI, audit |
| <img src="docs/screenshots/selftest.png" width="150"><br>**Self-test** — live I²C/SPI probe | <img src="docs/screenshots/about.png" width="150"><br>**About** — flash, PSRAM, heap |
| <img src="docs/screenshots/theme_ice.png" width="150"><br>**Theme · Ice** | <img src="docs/screenshots/theme_violet.png" width="150"><br>**Theme · Violet** |
| <img src="docs/screenshots/combo.png" width="150"><br>**VAJRA menu** — Combo and RF Audit on top | <img src="docs/screenshots/combo_menu.png" width="150"><br>**Combo** — six tools, each one multi-part |
| <img src="docs/screenshots/survey.png" width="150"><br>**Site survey** — every radio, one page | <img src="docs/screenshots/vna.png" width="150"><br>**VNA** — swept response, 48 points |
| <img src="docs/screenshots/rolling.png" width="150"><br>**Rolling code** — FIXED / WEAK / ROLLING | <img src="docs/screenshots/timeline.png" width="150"><br>**Timeline** — four radios, one clock |

The simulator is a layout mock, not the firmware: same screen size, palette and menu tree, but the
numbers are generated. Judge the layout in the browser and the function on the board.

## Phone console

The handheld is one way to drive VAJRA; the phone is the other. [`docs/VAJRA_CONSOLE_FINAL.html`](docs/VAJRA_CONSOLE_FINAL.html)
is a full dashboard — 34 tools behind one search box — that talks to the board over **BLE** (no network,
Chrome on Android) or **Wi-Fi** (`ws://192.168.4.1/ws`). Same newline-JSON protocol either way, and the
same code path the simulator uses, so nothing is rewritten when the radio arrives.

<p align="center">
  <img src="docs/VAJRA_CONSOLE_FINAL_MILK_HOME.png" width="190" alt="Console, milk theme">
  <img src="docs/VAJRA_CONSOLE_FINAL_INK_HOME.png" width="190" alt="Console, ink theme">
  <img src="docs/VAJRA_CONSOLE_FINAL_INK_SPECTRUM.png" width="190" alt="Live spectrum and waterfall">
  <img src="docs/VAJRA_CONSOLE_FINAL_INK_TRANSMIT.png" width="190" alt="Transmit panel">
</p>
<p align="center"><sub>Milk · Ink · live spectrum · transmit panel. The spectrum polls
<code>subghz.scan</code> every 700 ms over the link, so the bars are the board's own RSSI readings,
not an animation.</sub></p>

| Control | What it does |
|---|---|
| Live spectrum | Bars + waterfall + peak ladder; real CC1101 RSSI while RX is on, signal model when no board is attached |
| Transmit | Frame source, repeats 1/3/5/10, +10/+5/0 dBm — **locked until the device itself is armed** (hold PUSH 2 s) |
| 34-tool palette | `⌕` or `/`; every tool runs from one search field, blocked replies are spelled out in words |
| Playbook | Survey → tune → capture as one tap, each step timed |
| Case recorder | Every command and reply stamped, exportable as a JSON bundle — the evidence file |
| Themes | Milk (cream, daylight) and Ink (graphite, night) from one token set |

Firmware side: [`src/modules/vajra/vajra_phone_glue.cpp`](src/modules/vajra/vajra_phone_glue.cpp) binds the
protocol to the CC1101 — tune, scan, survey, arm-gated burst, radio park. Tools that Bruce already owns
(NFC, IR, NRF24, Wi-Fi, USB HID) answer `unsupported` until their hook is switched on: the console shows
that string rather than inventing data.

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

### Buttons

The five controls are GPIO 38–42. A 6 mm tact switch works but feels wrong in a handheld: no
detent, no way to find a button blind, and four identical keys to memorise. The fix that changes
nothing in firmware is a **5-way rocker module** — four directions plus a centre press on one
part, same five GPIOs, same mapping:

| Module pin | Goes to |
|---|---|
| COM | GND |
| UP / DOWN / LEFT / RIGHT | GPIO 40 / 41 / 38 / 39 |
| PUSH | GPIO 42 |

Part: FlyRobo *Five Direction Navigation Button Module*, SKU 2955, ₹95. The bare Alps SKQUCAA010
switch is a ₹480 import; this module is the same switch on a breakout. Other options (EC11
encoder, TTP223 touch, mechanical keypads) and the encoder's real cost — two GPIOs, and GPIO 6
takes 125 kHz RFID with it — are in [`docs/buttons.svg`](docs/buttons.svg).

### Pin map

Single source of truth: [`boards/vajra-s3/interface.cpp`](boards/vajra-s3/interface.cpp).

| Function | Pins |
|---|---|
| TFT ST7789 | CS **1** · DC **2** · MOSI 11 · SCLK 12 · RST + BL tied to 3V3 |
| I²C bus | SDA **8** · SCL **18** — PN532 at `0x24`, Si5351 at `0x60` |
| Shared SPI | MOSI **11** · MISO **13** · SCK **12** |
| CC1101 | CS **10** · GDO0 **9** · **GDO2 not wired** (GPIO 14 belongs to the SD card) |
| NRF24 | CSN **5** · CE **4** (through a 3.3 V adapter — its VCC goes to 5 V) |
| PN532 | IRQ **17** · RSTO **21** |
| IR | RX **15** · TX **16** via 1 kΩ → 2N2222 |
| Buttons | Prev **38** · Next **39** · Up **40** · Down **41** · Sel **42** |
| Buzzer | **47** via 1 kΩ → 2N2222 |
| Vibration motor | **46** — 10 kΩ pull-down to GND is **mandatory** (strapping pin) |
| 1-Wire (DS18B20, RW1990) | **7** with a 4.7 kΩ pull-up to 3V3 |
| RDM6300 | RX **6** through a 1 kΩ / 2 kΩ divider |
| 315 MHz | TX **45** · RX 14 is **disabled** — GPIO 14 is the SD card's DAT2 |
| **microSD** | **onboard slot, fixed wiring** — SDMMC 1-bit: CLK **12** · CMD **11** · D0 **13** · D3 **10** · D1 **9** · D2 **14** |
| **Battery sense** | **48** — 100k/100k divider on the 18650 cell |

> **Pins to never touch on an N16R8:** 26–32 flash, 33–37 the in-package octal PSRAM, 19–20 native
> USB, 43–44 serial console, 0/45/46 strapping. After assembly there are **zero** free GPIOs.

## Wiring

![VAJRA wiring diagram](docs/wiring.png)

Full resolution: [`docs/wiring.svg`](docs/wiring.svg) — vector, readable at any zoom.

**One pad per ESP32 pin.** Where three wires arrive at one pad, that pin is shared — and that is
the single most important thing to understand before you solder:

| Pin | Serves | Why |
|---|---|---|
| **GPIO 11 / 12 / 13** | TFT **and** CC1101 **and** NRF24 | SPI is a bus. Three devices, three separate chip selects, one set of data lines |
| **GPIO 8 / 18** | PN532 **and** Si5351 | I²C is a bus. Two devices, two addresses (0x24 and 0x60) |
| **GPIO 7** | DS18B20 **and** RW1990 | 1-Wire is a bus. One 4.7 kΩ pull-up serves both |

Read the diagram by colour:

| Colour | Bus |
|---|---|
| yellow | I²C |
| cyan | SPI |
| pink | chip select |
| green | control / interrupt |
| orange | infrared |
| white | 1-Wire |
| blue | 125 kHz |
| violet | 315 MHz |
| red | buttons |
| gold | buzzer / motor |
| orange-red | battery sense |

### The two conflicts

```
PN532 RSTO   GPIO 21   ⚔  LoRa SX1278 RESET     also GPIO 21
RDM6300 TX   GPIO 6    ⚔  LoRa SX1278 DIO0      also GPIO 6
```

**125 kHz RFID and LoRa cannot be connected at the same time.** That is the cost of the LoRa
option, and it is stated in [`docs/LORA_ADDON.md`](docs/LORA_ADDON.md) too. Everything else works
together with no trade-offs.

The **315 MHz receiver is deliberately not wired**. Its OUTPUT pin is unused — one-pin receivers
jam the CC1101's GDO line, and the receiver earns its place only for the self-verify test.

The whole diagram is generated by [`tools/make_wiring_diagram.py`](tools/make_wiring_diagram.py)
from the same connection list the firmware uses, so the picture cannot drift away from the code.

## Offensive use

![Offensive playbook](docs/offensive-playbook.png)

Full resolution: [`docs/offensive-playbook.svg`](docs/offensive-playbook.svg).

An engagement runs in five stages, and VAJRA has a real role in each: recon (radio survey,
LAN sweep), access (BadUSB HID, Evil Portal, handshake capture), exploit (weak-auth BLE GATT,
an owned set-top box's UART, a proof-of-concept card clone), persistence (a scheduled task the
client can read), and exfiltration (CSV to SD, a fake DNS beacon). The full attack matrix —
capability, hardware, range, prerequisite and the honest caveat — is in the card above.

**Bluetooth is not a back door.** Pairing is always the other device's decision, BLE makes the
phone the central, and an unsolicited connection grants nothing. The three real paths are a BLE
HID keyboard (after the user accepts the pair), writes to a device with unauthenticated GATT
(the door locks and bands that have it — phones do not), and BLE spam, which produces a pop-up
and nothing else. ESP32-S3 has **no** Bluetooth Classic radio, so A2DP and RFCOMM attacks do not
exist here.

Hard limits, in the same card: no 5 GHz Wi-Fi, no USB mass storage, no Linux tooling, no control
over a phone, and nothing above 1.766 GHz without an SDR.

## Build

```sh
pip install platformio
git clone https://github.com/Rishavdes/VAJRA-OS-.git
cd vajra-os

pio run -e vajra-s3                 # compile
pio run -e vajra-s3 -t upload       # flash
```

Output: `.pio/build/vajra-s3/firmware.bin`. Flashing is identical to Bruce — same chip, same `0x0`
offset, same `custom_16Mb.csv`, same `qio_opi`. CI builds every push and uploads the merged binary
as an artifact. The first build pulls the toolchain and about thirty libraries: 10–15 minutes.

Troubleshooting boot loops, partition errors and blank screens: [`docs/BUILD.md`](docs/BUILD.md).

## Flipper Zero comparison


| | Flipper Zero | VAJRA |
|---|---|---|
| Sub-GHz | 300–928 MHz | 300–928 MHz — same |
| NFC 13.56 MHz | read / write / emulate | read / write / emulate |
| RFID 125 kHz | read / write / emulate | **read only** — RDM6300 cannot write T5577 |
| IR | yes | yes |
| iButton 1-Wire | read / write / emulate | read / write / emulate |
| BadUSB | yes | yes |
| microSD | yes | yes — onboard slot, SDMMC 1-bit |
| Battery gauge | yes | yes — 100k/100k divider on GPIO 48 |
| **Wi-Fi** | not possible, no radio | **full suite** |
| **Bluetooth** | BLE 5.0 | **BLE + classic** |
| **Signal generator** | no | **8 kHz – 160 MHz** |
| **Haptics** | no, sound only | **vibration motor** |
| **Hardware self-test** | no | **live probe at boot** |

## Satellite dishes (optional add-on)

A Ku-band LNB is a one-way converter: 11 GHz in, 950–2150 MHz out, and nothing in it converts
the coax back up. VAJRA's radios stop at 928 MHz (CC1101) and 2.5 GHz (NRF24), so a dish cannot
be read or driven by the handheld itself — it becomes useful only with an RTL-SDR on the IF, or
as a passive 433 MHz reflector.

<p align="center"><img src="docs/dish-to-vajra.png" width="560" alt="Dish to VAJRA, part 1 - what a dish is and which wire to cut"></p>
<p align="center"><img src="docs/dish-to-vajra-part2.png" width="560" alt="Dish to VAJRA, part 2 - direction, talk-back, and which box is the LNB"></p>
<p align="center"><sub>Part 1: what a dish is and the wire that replaces the LNB. Part 2: why it hears far and
speaks short, and how to tell the LNB from the rest of the arm.</sub></p>

- **Dish on VAJRA:** LNB → bias-T (12 V / 18 V, 22 kHz) → RTL-SDR → laptop. Transponder map, LNB
  test, sun-noise alignment, cable loss.
- **Dish on the TV:** leave it alone; work on the set-top box instead. Its IR remote is the only
  door on your side of the wall.
- **Own video on your own TV:** pen drive in the box, HDMI capture card, or VAJRA as a Wi-Fi AP.
- **Not possible:** hearing 950–2150 MHz, decoding DVB-S2 on an RTL-SDR, or transmitting upward
  without a BUC and a licensed uplink.

Full write-up, with the capability table: [`docs/SATELLITE.md`](docs/SATELLITE.md).

## Status

```
Environment    vajra-s3        SUCCESS
RAM            39.6%   (129,848 / 327,680 bytes)
Flash          25.1%   (4,217,426 / 16,777,216 bytes)
Binary         4.0 MB
```

Known limitations:

- Only tested against the 2.8" ST7789 panel. Other panels need different `TFT_*` flags.
- No wake-from-deep-sleep on buttons: the ESP32-S3 only wakes on RTC GPIOs 0–21 and the buttons are on 38–42. Deep sleep is woken by the reset button.
- **The board is at 100 % pin utilisation** — 27 pins assigned, zero duplicates, zero reserved-pin violations. The only unused GPIO numbers (22–25) are not broken out on an N16R8 module at all. Anything new must go on I²C or trade a pin away.
- LoRa needs extra hardware and a new module. See [`docs/LORA.md`](docs/LORA.md).
- **315 MHz receiver is disabled** and CC1101 GDO2 is unwired — both pins belong to the onboard SD slot. The CC1101 already covers 300–348 MHz, so the receiver was redundancy; GDO2 only drove the spectrum screen's hardware pulse counter.
- **125 kHz is read-only.** The RDM6300 cannot write a T5577.

## Legally

Some tools in this firmware are legal to own and illegal to use on someone else's property. Using a
jammer, deauthenticating a stranger's Wi-Fi, or replaying a signal that is not yours is a criminal
offence in most countries, including India under the IT Act.

**That is not a reason to remove the offensive side of this device.** A security tool with only the
defensive half cannot find anything, and an authorised tester who cannot reproduce an attack cannot
prove a system is defended against it.

| Fine | Not fine |
|---|---|
| Reading your own cards | Reading someone else's |
| Auditing your own Wi-Fi | Deauthenticating a stranger's |
| Cloning your own gate remote | Opening a gate that is not yours |
| Telling an owner what you found and handing over the report | Using what you found |
| Testing on hardware you own or have written permission to test | Testing anything else |

**The device finds it. The owner fixes it. That is the whole workflow.**

What it will not do:

- extract a key the assessor was not given
- write to the original card (code guard 5 refuses if the UID matches)
- touch an ISO-DEP card — payment, transit, government. Those **cannot** be cloned by handheld
  equipment; the maths holds. Offering to "demonstrate" there would be selling a client reassurance
  about a door that is already locked.

The difference matters: a DESFire transit card is protected by cryptography, so the threat does not
exist. A MIFARE Classic building card is protected by nobody, and the only thing standing between
the owner and a clone is that they do not know.

The full engagement model is in [`docs/ENGAGEMENT.md`](docs/ENGAGEMENT.md); the threat model is in
[`docs/THREAT_MODEL.md`](docs/THREAT_MODEL.md).

## Documentation

| Page | What is in it |
|---|---|
| [`docs/VAJRA_BOM_AND_CAPABILITIES.html`](docs/VAJRA_BOM_AND_CAPABILITIES.html) | every cart line and its job, capability matrix rated by impact |
| [`docs/VAJRA_CART_AUDIT_AND_REUSE.md`](docs/VAJRA_CART_AUDIT_AND_REUSE.md) | what is missing from the cart, why NRF24-mini and the power-bank case are redundant; pin-budget and 18650-BMS risks; deep analysis of all 22 parts; 21 builds from the same parts |
| [`docs/VAJRA_ANSWERS_AND_PARTS.html`](docs/VAJRA_ANSWERS_AND_PARTS.html) | the four "no"s: what code fixes and what needs hardware |
| [`docs/VAJRA_CHIP_AND_PIN_FIX.html`](docs/VAJRA_CHIP_AND_PIN_FIX.html) | is there a better chip, what new Bluetooth versions change, and the pin-conflict fix |
| [`docs/VAJRA_PHONE_DASHBOARD.html`](docs/VAJRA_PHONE_DASHBOARD.html) | the phone console - open it on a phone, every control is live |
| [`docs/VAJRA_CONSOLE_FINAL.html`](docs/VAJRA_CONSOLE_FINAL.html) | **the final console** - 34 tools, arm-gated transmit, live spectrum polled from the CC1101, case recorder, milk + ink themes; the same code path runs against the board over BLE or Wi-Fi |
| [`docs/VAJRA_CONSOLE_FINAL_MILK_HOME.png`](docs/VAJRA_CONSOLE_FINAL_MILK_HOME.png) / [`INK_HOME.png`](docs/VAJRA_CONSOLE_FINAL_INK_HOME.png) | the console in both themes |
| [`docs/VAJRA_CONSOLE_FINAL_INK_SPECTRUM.png`](docs/VAJRA_CONSOLE_FINAL_INK_SPECTRUM.png) | live spectrum, waterfall and peak ladder |
| [`docs/VAJRA_CONSOLE_GLASS.html`](docs/VAJRA_CONSOLE_GLASS.html) | the same console, redesigned - milky glass, custom dropdowns, live spectrum |
| [`docs/COMBO.md`](docs/COMBO.md) | how each combo tool runs, and where it can lie |
| [`docs/USAGE.md`](docs/USAGE.md) | every menu and what it does in practice |
| [`docs/HARDWARE.md`](docs/HARDWARE.md) | the onboard microSD slot and the radio bus |
| [`docs/BUILD.md`](docs/BUILD.md) | toolchain, flashing, boot troubleshooting |
| [`docs/LORA.md`](docs/LORA.md) | LoRa wiring, the pin it costs, range, legal band |
| [`docs/BADUSB.md`](docs/BADUSB.md) | the 14-script payload library, graded |
| [`docs/SATELLITE.md`](docs/SATELLITE.md) | dishes, LNBs, set-top boxes, honest limits |
| [`docs/VAJRA_COMPLETE_WORKINGS.md`](docs/VAJRA_COMPLETE_WORKINGS.md) | every radio, defensive and offensive |
| [`docs/THREAT_MODEL.md`](docs/THREAT_MODEL.md) | what this device can do in the wrong hands |
| [`docs/ENGAGEMENT.md`](docs/ENGAGEMENT.md) | how a card assessment runs end to end |
| [`docs/GAPS.md`](docs/GAPS.md) | what is refused vs what is simply not written |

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

<div align="center">

---

**VAJRA OS 1.0** · ESP32-S3 N16R8 · forge your own signal

</div>
