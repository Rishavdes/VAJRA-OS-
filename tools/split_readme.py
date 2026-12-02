#!/usr/bin/env python3
"""Rebuild a short, professional README from the long one, keeping every technical fact."""
import re
import pathlib

p = pathlib.Path("README.md")
old = pathlib.Path("/tmp/README_old.md").read_text()

parts = re.split(r"(?m)^## ", old)
secs = {}
for chunk in parts[1:]:
    lines = chunk.split("\n")
    secs[lines[0].strip()] = "\n".join(lines[1:]).rstrip()

D = pathlib.Path("docs")

# ---------------------------------------------------------------- derive blocks
what = secs["What this is"].split("| Adds | What it is |", 1)[1]
what_tbl = "| Adds | What it is |" + what.split("\n---", 1)[0].rstrip()

combo = secs["Combo mode"]
combo_shots = '<p align="center">' + combo.split('<p align="center">', 1)[1].split("</p>", 1)[0] + "</p>"
combo_sub = combo.split("</p>\n<p align=\"center\"><sub>", 1)[1].split("</sub></p>", 1)[0]
combo_tbl = "| # | Tool |" + combo.split("| # | Tool |", 1)[1].split("### Why the VNA", 1)[0].rstrip()

screens = secs["See it before you build it"]
screens_tbl = screens.split("### Every screen", 1)[1].split("Full set also in", 1)[0]
screens_tbl = "\n".join(l for l in screens_tbl.strip().split("\n")).strip()

hw = secs["Hardware"]
hw_core = re.split(r"(?m)^### The onboard", hw)[0].rstrip()

wiring = secs["Wiring — every wire, every pin"]

vs = secs["VAJRA vs Flipper Zero"].split("Flipper parity is complete", 1)[0].rstrip()
vs = "\n".join(l for l in vs.split("\n") if not l.startswith("## VAJRA vs Flipper"))

status_block = re.search(r"```\n(Environment.*?)```", secs["Build status"], re.S).group(1).rstrip()

lim = secs["Known limitations"].strip().split("\n")
limits = []
for line in lim:
    if line.startswith("- "):
        limits.append(line)
    elif limits and line.startswith("  ") and line.strip():
        limits[-1] += " " + line.strip()
limits_txt = "\n".join(limits)

legal = secs["Legally — and why this stays offensive"]
line_tbl = "| Fine | Not fine |" + legal.split("| Fine | Not fine |", 1)[1].split("**The device finds it.", 1)[0].rstrip()
wont = "What it will not do:\n\n" + legal.split("What it still will not do:", 1)[1].split("The difference matters:", 1)[0].strip()

licence = secs["Licence"]

sat = """## Satellite dishes (optional add-on)

A Ku-band LNB is a one-way converter: 11 GHz in, 950–2150 MHz out, and nothing in it converts
the coax back up. VAJRA's radios stop at 928 MHz (CC1101) and 2.5 GHz (NRF24), so a dish cannot
be read or driven by the handheld itself — it becomes useful only with an RTL-SDR on the IF, or
as a passive 433 MHz reflector.

<p align="center"><img src="docs/two-dish.png" width="620" alt="Two dishes: one on VAJRA, one on the TV"></p>

- **Dish on VAJRA:** LNB → bias-T (12 V / 18 V, 22 kHz) → RTL-SDR → laptop. Transponder map, LNB
  test, sun-noise alignment, cable loss.
- **Dish on the TV:** leave it alone; work on the set-top box instead. Its IR remote is the only
  door on your side of the wall.
- **Own video on your own TV:** pen drive in the box, HDMI capture card, or VAJRA as a Wi-Fi AP.
- **Not possible:** hearing 950–2150 MHz, decoding DVB-S2 on an RTL-SDR, or transmitting upward
  without a BUC and a licensed uplink.

Full write-up, with the capability table: [`docs/SATELLITE.md`](docs/SATELLITE.md)."""

readme = f"""<div align="center">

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

{what_tbl}

The mascot is a living thunderbolt — the same job as the Flipper's dolphin. Sprite in
[`vajra_mascot.h`](src/modules/vajra/vajra_mascot.h), source art in
[`docs/mascot.png`](docs/mascot.png), regenerate with `python3 tools/mascot_to_c.py`.

## Combo mode

Every other screen drives **one** part. These drive the whole cart. One radio can only report what
that radio hears; two radios on the same clock can report what **happened** — and that gap is where
the findings are.

{combo_shots}
<p align="center"><sub>{combo_sub}</sub></p>

{combo_tbl}

All of them write CSV to the SD card, because a measurement you cannot export is not evidence.
Worked walk-through, with real numbers and the ways each tool can mislead you:
[`docs/COMBO.md`](docs/COMBO.md).

## Screens

Open [`docs/VAJRA_OS_Live_UI.html`](docs/VAJRA_OS_Live_UI.html) — a 240×320 screen you can drive
with the on-screen buttons or the arrow keys. 21 screens, three themes, no install.

{screens_tbl}

The simulator is a layout mock, not the firmware: same screen size, palette and menu tree, but the
numbers are generated. Judge the layout in the browser and the function on the board.

## Hardware

{hw_core}

## Wiring

![VAJRA wiring diagram](docs/wiring.png)

Full resolution: [`docs/wiring.svg`](docs/wiring.svg) — vector, readable at any zoom.

{wiring.split("Full resolution: [`docs/wiring.svg`](docs/wiring.svg) (vector — zoom in to readable text at any size).", 1)[1].strip()}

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

{vs}

## Satellite dishes (optional add-on)

{sat.split("## Satellite dishes (optional add-on)", 1)[1].lstrip()}

## Status

```
{status_block}
```

Known limitations:

{limits_txt}

## Legally

Some tools in this firmware are legal to own and illegal to use on someone else's property. Using a
jammer, deauthenticating a stranger's Wi-Fi, or replaying a signal that is not yours is a criminal
offence in most countries, including India under the IT Act.

**That is not a reason to remove the offensive side of this device.** A security tool with only the
defensive half cannot find anything, and an authorised tester who cannot reproduce an attack cannot
prove a system is defended against it.

{line_tbl}

**The device finds it. The owner fixes it. That is the whole workflow.**

{wont}

The difference matters: a DESFire transit card is protected by cryptography, so the threat does not
exist. A MIFARE Classic building card is protected by nobody, and the only thing standing between
the owner and a clone is that they do not know.

The full engagement model is in [`docs/ENGAGEMENT.md`](docs/ENGAGEMENT.md); the threat model is in
[`docs/THREAT_MODEL.md`](docs/THREAT_MODEL.md).

## Documentation

| Page | What is in it |
|---|---|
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

{licence.split(chr(10), 1)[1].strip()}

<div align="center">

---

**VAJRA OS 1.0** · ESP32-S3 N16R8 · forge your own signal

</div>
"""

p.write_text(readme)
print("README lines:", readme.count("\n"))
