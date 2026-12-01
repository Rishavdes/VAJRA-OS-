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

<p align="center"><sub>The build, assembled. Hardware is a photograph; the screen is rendered from
<a href="src/modules/vajra/vajra_ui.h">the same palette constants</a> and warped onto the panel —
image generators cannot spell, and a wrong menu is a wrong screenshot.</sub></p>

<p align="center">
  <img src="docs/screenshots/boot.png" width="150" alt="Boot screen">
  <img src="docs/screenshots/main.png" width="150" alt="Main menu">
  <img src="docs/screenshots/combo_menu.png" width="150" alt="Combo menu">
  <img src="docs/screenshots/vna.png" width="150" alt="Poor man's VNA">
  <img src="docs/screenshots/rolling.png" width="150" alt="Rolling-code verdict">
</p>

<p align="center"><sub>Boot · Main menu · Combo · VNA sweep · Rolling code — <a href="#combo-mode">Combo mode explained</a></sub></p>

---

---

## Dish antenna → VAJRA, in pictures

![Dish to VAJRA](docs/dish-to-vajra.png)

A DD Free Dish dish will not connect to VAJRA as it is, and the reason is one small gap:
the box on the dish's arm (the LNB) re-broadcasts everything at 950–2150 MHz, while the
CC1101 stops at 928 MHz. **Take that box off** and the dish becomes a passive reflector that
works on VAJRA's own frequencies.

| | |
|---|---|
| **Wire length for 433 MHz** | **17.3 cm** — gate remotes, the Freedish remote, water tank alarms |
| **Wire length for 2.4 GHz** | **3.1 cm** — Wi-Fi, NRF24 |
| **Gain, 90 cm dish at 433 MHz** | ~9.6 dBi, wide beam, no aiming needed |
| **Gain, 90 cm dish at 2.4 GHz** | ~24.7 dBi, 9.5° beam — must be aimed precisely |

**But the dish needs a clear view of the sky.** For learning, skip it: one piece of wire cut
to 17.3 cm and plugged into the CC1101 gives about 5× the stock antenna's range, indoors,
for ₹0.

Full explainer, five picture panels: [`docs/dish-to-vajra.svg`](docs/dish-to-vajra.svg)

---

## Dish → VAJRA, part 2: direction, transmit, and the LNB

![Dish to VAJRA part 2](docs/dish-to-vajra-part2.png)

Part 1 answered *will it work*. This one answers the three questions that came next.

**1. Which way must it point?** A dish hears in one direction only — the direction its mouth
faces. Not because it is weak, but because it is pointed. A 90 cm dish at 433 MHz has a 54°
cone, so a rough aim is enough. At 2.4 GHz the cone is 9.5°, so it must be aimed precisely.

**2. Can it transmit?** Yes. It usually does not, for a boring reason: VAJRA transmits about
+10 dBm, and a roof-to-shack coax run throws away several dB before the signal ever reaches the
dish. The dish is a good ear and a bad mouth.

**3. Then how do you make it talk?**

| | Method | Range | Catch |
|---|---|---|---|
| **A** | Put the CC1101 itself at the focus — no cable at all | a few hundred metres | needs power and USB on the roof |
| **B** | 2.4 GHz plus a small amplifier (~+33 dB) | 1 km+ | must be aimed exactly; 433 MHz above 10 mW needs a WPC licence |
| **C** | Listen on the dish, talk from a 17 cm wire indoors | hear far, talk near | nothing to buy, nothing illegal |

**The LNB.** A grey plastic tube the size of a torch battery, on the arm in front of the dish:
white cap facing the dish, threaded F-stub at the back for the coax. One clamp, two screws.
Ten seconds to remove, and it goes back on if you ever want the TV again.
Real photographs of a DD Free Dish are in `docs/img/`.

---

## Range card — how far, and what fits in a bag

![VAJRA range card](docs/range-card.png)

Every number below is a link-budget estimate, not a measurement — the hardware is not built yet.

### 433 MHz, no dish, on the 17 cm wire

| Where | Range |
|---|---|
| Inside a room, walls in between | **20 – 30 m** |
| Village lane, houses both sides | **40 – 60 m** |
| Open field, nothing in the way | **150 – 250 m** |

### 2.4 GHz, no dish, NRF24 with the amplifier

| Where | Range |
|---|---|
| Inside a room | **20 – 40 m** |
| Village lane | **100 – 200 m** |
| Open field, clear line of sight | **500 – 800 m** |

### The dish correction that matters

Gain scales with dish size **measured in wavelengths**. 433 MHz has a 69 cm wave, 2.4 GHz has
12 cm — so the same small dish is a completely different antenna on the two bands.

| Dish | 433 MHz | 2.4 GHz |
|---|---|---|
| 37 cm (bag) | **1.9 dBi** | **17.0 dBi** |
| 45 cm | 3.6 dBi | 18.7 dBi |
| 60 cm | 6.1 dBi | 21.2 dBi |
| 90 cm (roof) | 9.6 dBi | 24.7 dBi |
| 150 cm | 14.1 dBi | 29.1 dBi |

A 37 cm dish is **worse than the free 17 cm wire** on 433 MHz. Bag setups use a
**5-element Yagi (9 dBi)** for 433 and a **37 cm dish (17 dBi)** for 2.4 GHz, both on the same
SMA socket, one at a time. Whole bag: ~40 × 28 × 12 cm, under 1.5 kg.

### Putting the radio up the pole

The four SPI wires (SI, SO, SCK, CSN) cannot be long — lengthen them and the radio stops
answering. So: whole VAJRA in a waterproof box at the focus with 5 m of USB up the pole
(0.6 dB loss), or 5 m of RG-58 at 433 MHz only (2 dB loss, 6 dB at 2.4 GHz), or a second ESP32
at the focus linked by Wi-Fi.

---

## Village dish mesh — can every roof become a node?

![Village dish mesh](docs/dish-mesh.png)

Yes, with limits. Remove the LNB (unchanged), put a VAJRA node at the focus, and each house
becomes one listening point. Nodes hand the map back to each other over **Wi-Fi (ESP-NOW)**, not
over the dish — the dish listens, Wi-Fi carries the result. Do not mix the two jobs.

**Per node: about ₹1,250.** ESP32-S3 N16R8 ₹849 + CC1101 ₹250 + weatherproof box and cable
₹150. The dish and the LNB removal cost nothing, because the dish is already on the roof.

| Scale | Nodes | Coverage |
|---|---|---|
| College project | 3 | ~1 km |
| One village | 6 – 10 | 2 – 4 km |
| A small town | 20+ | needs mains power and internet at every node |

**Only three things travel between nodes:** frequency, signal strength, and a count with a
timestamp. Never the payload — receiving is legal, rebroadcasting what people say is not
(Indian Telegraph Act, s.24). Get consent from the houses a node sits on.

**The three things that break it:**

1. **Coordinates.** A node that does not know where it is turns the map into noise. GPS (₹400)
   or place the nodes by hand on a drawing.
2. **Dish direction.** A dish hears in one direction. If node 1 faces north and node 4 faces
   west, the map has a hole in the middle. Face them all the same way, or map one direction at
   a time.
3. **Law.** Receive, count, map. Do not record or share the contents.

---

## CC1101: antenna, burning, and both radios at once

![CC1101 truth](docs/cc1101-truth.png)

**The module does not ship with an antenna.** The board carries a gold SMA socket, a level
shifter, a 3.3 V regulator and an SMD matching network — no wire, no coil, no stick. Bare, it
reaches about **30–50 cm**. A 17 cm wire on the socket is what turns it into a radio.

**The wire cannot burn it.** The chip delivers +10 dBm into any impedance, including a badly
matched wire; a wrong length only costs range. What does kill these boards, in order:

| Cause | Effect |
|---|---|
| **5 V on VCC** | destroyed in under a second. Most boards shift the *data* pins, none shift VCC |
| Transmitting with no antenna at all | runs hot, loses power over months — not instant death |
| A wire of the wrong length | nothing. Slightly less range |

**Both radios at once: yes, and nothing extra to buy.** The ESP32-S3 has two independent SPI
buses. CC1101 keeps CSN 10 / SI 11 / SO 13 / SCK 12 / GDO0 9. NRF24 moves to SPI3 with CSN 5 /
CE 4 plus two free GPIOs (35, 36 or 37). Fifteen wires, one 3.3 V rail.

**What a dish + VAJRA captures**, by band: 433 MHz gate and shutter remotes, car locking,
water-tank alarms, TPMS · 315 MHz older car remotes · 868/915 MHz sensors · 2.4 GHz over NRF24
only · **950–2150 MHz and Ku band: no, that is what the LNB was for.**

**The mesh node is not a second VAJRA.** A roof node is a headless ESP32-S3 + CC1101 in a
waterproof box at **₹1,250**, with no screen and no buttons. One VAJRA in your hand is the
screen you read the map on. Putting a full VAJRA on every roof wastes money and power for
nothing.

---

## Vajra network — one dish of mine, everyone else's left alone

![Vajra network](docs/vajra-network.png)

**Correction first: the CC1101 on the cart ships with its antenna.** FlyRobo SKU 1993, ₹577 —
CC1101 *SMA Antenna* Wireless Transceiver Module. Board **and** antenna. Nothing extra to buy;
the 17 cm wire only exists if you want more range.

**What a working neighbour dish does with your signal.** Its LNB is a 950–2150 MHz receiver. Your
433 MHz is not radio to it, it is noise, and it gets filtered. If you transmit *inside* 950–2150
MHz the LNB does receive you — and forwards you to the set-top box, not back to you. For that
dish to send anything back, its LNB has to come off or its coax has to be cut, and either one
kills the neighbour's TV. **He will not allow that, and that is the whole blocker.**

**Two planes, not one.**

| Plane | Band | Status |
|---|---|---|
| Up: dish → satellite | 11 GHz Ku → LNB → 950–2150 MHz | already works, nothing to build |
| Down: dish → dish | 433 MHz | **this is the missing link** |

**Higher frequency does go further — but it stops at 2.4 GHz on an ESP32.**

| Band | Antenna | Open-field range |
|---|---|---|
| 433 MHz | 17 cm wire, 2 dBi | 150 – 250 m |
| 2.4 GHz | NRF24 PA+LNA, 20 dBi | 500 – 800 m |
| 5.8 GHz | 37 cm dish, 26 dBi | 600 – 900 m (needs a 5.8 GHz radio the S3 does not have) |

So for a 20 m house-to-house hop, 433 MHz is already 40× more than needed, and it sees walls
better than anything higher.

**The chain that actually works:** your dish is the first node. Every second house gets a
₹1,250 box — ESP32-S3 + CC1101 with its own antenna + a waterproof case. Nobody's TV is
touched. The network is built from cheap nodes on roofs, not from other people's dishes.

---

## LNB — could it ever send a signal back?

![LNB return path](docs/lnb-return.png)

Yes, 11 GHz Ku is what the dish collects and yes, the set-top box has a receiver for the
result. But that receiver is the end of a one-way street. Inside the LNB the chain runs
**dish feed → LNA → mixer (with a 9.75/10.6 GHz local oscillator) → IF amplifier → coax out**.
Every arrow points outward. There is no path that turns a 950–2150 MHz signal arriving on the
coax back into Ku band and out through the dish. That hardware does not exist in a TV LNB.

The only thing that travels *up* the coax is DC power and a 22 kHz tone — from the set-top box
to the LNB, to select polarity and band. Not data, and not in a direction you can read.

**Three things that genuinely do exist, and what each one actually gives you:**

| Method | Gets you | Costs |
|---|---|---|
| **Tap** — F-splitter or clamp coupler on the coax | receive only; the splitter also eats 3–4 dB and can break their TV | touching their cable needs their permission |
| **Bounce** — their dish acting as a passive reflector for 433 MHz | a passive return path, no electronics | one bounce, no data, no idea where it came from |
| **VSAT** — a real two-way Ku link | actual bidirectional satellite | BUC ₹40k–90k, 2 m dish ₹15k–30k, transponder lease in lakhs, WPC/SACFA clearance |

Dish TV is one-way by design. The machine that would send anything back is not installed.

---

## Wiring — every wire, every pin

![VAJRA wiring diagram](docs/wiring.png)

Full resolution: [`docs/wiring.svg`](docs/wiring.svg) (vector — zoom in to readable text at any size).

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

## What it looks like

![VAJRA assembled](docs/vajra_assembled.png)

Ten parts, one breadboard, no enclosure — because the enclosure is the last thing you build and
the first thing you regret rebuilding.

| On the board | What it is |
|---|---|
| **black board, left** | ESP32-S3 N16R8, dual USB-C, microSD slot |
| **2.8" panel, centre** | the real VAJRA menu — `Sub-GHz` selected, amber on black |
| **blue square, back-left** | PN532 NFC reader, copper coil visible |
| **green board, right** | CC1101 with a **straight 17 cm whip** on SMA |
| **blue board, back** | NRF24L01, second antenna |
| **small black board** | Si5351A clock generator, silver crystal can |
| **six buttons** | the 38–42 cluster plus select |
| **green cell, right** | 18650 in a holder, wired to the rails |

**About this image, honestly:** the hardware is a photograph. The **screen is not** — it is
rendered from the palette and row layout in
[`vajra_ui.cpp`](src/modules/vajra/vajra_ui.cpp) and warped onto the panel with a perspective
transform ([`tools/composite_screen.py`](tools/composite_screen.py)). Three attempts at getting a
generator to draw the menu produced "RADIO CONFIG / ANTENNA TUNE / BATTERY / EXIT", which is not
this firmware. A screenshot of a menu that does not exist is worse than no screenshot, so the
menu is drawn by the same code that draws it on the device.

---

## What this is

VAJRA OS is a fork of [Bruce](https://github.com/BruceDevices/firmware). Every Bruce tool is still
in here — all the Sub-GHz work, all the RFID, all the Wi-Fi screens. Nothing was taken away. On top
of that sit a board definition for this exact hardware, a new look, and a handful of VAJRA-only
modules.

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

The mascot is a living thunderbolt — same job as the Flipper's dolphin, our own identity. Sprite in
[`src/modules/vajra/vajra_mascot.h`](src/modules/vajra/vajra_mascot.h); source art in
[`docs/mascot.png`](docs/mascot.png); regenerate with `python3 tools/mascot_to_c.py`.

---

## Combo mode

Every other screen drives **one** part. These drive the **cart**.

One radio can only tell you what that radio hears. Two radios on the same clock can tell you what
**happened**. That gap is where the findings live, and no single-radio handheld can reach it.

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

### Why the VNA one matters

The Si5351 generates a tone; the CC1101 measures what arrives. Step the tone, record RSSI, and you
have the **swept response** of whatever is between them — a filter, an antenna, a matching network.
A commercial VNA costs more than this entire build. This one is wrong about absolute impedance and
right about shape and centre frequency, which is the part you usually needed.

### Why the seam test matters

Physical access control normally has two independent parts: a badge reader and a keypad. If they are
not coupled in time, each can be assessed on its own and neither knows about the other. VAJRA puts
them on one clock and measures the gap. That is the whole test, and it takes 20 seconds.

### Why the timeline matters

```
10:04:22  NFC    badge read, UID 04A2B1..
10:04:25  433    gate frame, FIXED code
10:04:26  433    same frame replayed from outside
```

Four separate logs say "something happened". One clock says **when**, and that is the difference
between a suspicion and a finding you can put in a report.

All six write CSV to the SD card. A measurement you cannot export is not evidence.

---

## Combo mode, worked through

The table above says what each tool is for. This says **how it actually runs, with real
numbers**, and where each one can lie to you if you are not careful. The last column is the
one that matters in a report.

### 1. Site Survey — "what is transmitting in this room?"

It steps the CC1101 through eight ISM frequencies. At each one it waits 25 ms for the PLL to
settle, then takes **four RSSI readings and averages them**. A single reading is far too noisy
to publish: the CC1101 jumps 3–4 dB between samples on a quiet channel.

| Frequency | What lives there |
|---|---|
| 300.000 | older garage doors, some gate systems |
| 315.000 | US car fobs, cheap Indian remotes |
| 390.000 | US estate gates |
| 418.000 | UK fobs |
| **433.920** | the band that matters here — most Indian gates, sensors, meters |
| 434.420 | weather stations, soil sensors |
| 868.350 | EU alarms |
| 915.000 | US ISM |

**Why the −85 dBm cut.** The CC1101's noise floor with a 256 kHz filter sits around −108 dBm.
Everything above that is technically "signal". But a switch-mode charger, an LED driver or a
cheap inverter pushes garbage at −92 to −96 dBm across a wide band, and a survey that counts
those as "transmitters" is worthless — a real shop in Etawah would report 8 hits and 6 of them
would be power supplies.

```
raw sweep                       after the −85 dBm cut
─────────────                   ─────────────────────
433.920   -61 dBm  ← gate remote   433.920  -61  ✓ counted
434.420   -68 dBm  ← temp sensor   434.420  -68  ✓ counted
315.000   -74 dBm  ← shop shutter  315.000  -74  ✓ counted
868.350   -89 dBm  ← LED driver              ✗ noise
300.000   -94 dBm  ← SMPS                    ✗ noise
418.000   -97 dBm  ← nothing                 ✗ noise
390.000   -99 dBm  ← nothing                 ✗ noise
915.000  -101 dBm  ← nothing                 ✗ noise
```

Result: **3 carriers, strongest 433.920 at −61 dBm.** That is a sentence you can put in a
report and defend. "8 hits" is not.

Wi-Fi runs the same pass at the same time: 12 APs, 2 open, 1 WEP. That combination —
**three 433 MHz transmitters and two open APs in the same building** — is the finding. Neither
half says anything on its own.

**Where it can lie to you.** BLE is reported as 0 unless the BLE menu was used, and the CSV
footer says so. A silent zero would read as "no BLE here", which is a completely different and
wrong conclusion.

### 2. Poor man's VNA — "what is this antenna actually doing?"

The Si5351 generates a tone. The CC1101 measures what arrives at its input. Step the tone
across a band and you have the **swept response** of whatever sits between them.

```
Si5351 ──[73 Ω probe / antenna under test]──► CC1101 (RSSI only)
 1 MHz ... 160 MHz, 48 steps
```

Three presets: **1–30 MHz** (HF, CB, 27 MHz), **30–160 MHz** (VHF, 2 m ham band, FM), and
**88–108 MHz** (FM broadcast filters).

Worked example — tuning a 145 MHz quarter-wave for a ham radio:

```
freq        rssi      reading
144.0 MHz   -71 dBm   ↓ signal passes = antenna resonant here
145.0 MHz   -52 dBm   ↑ peak
146.0 MHz   -69 dBm
```

The peak tells you the resonance. Move the element, sweep again, watch the peak move. That is
the entire loop, and it is the loop that usually needs a ₹40,000 instrument.

**Where it can lie to you — and this is important.** The Si5351 stops at **160 MHz**. This
VNA **cannot measure your 433 MHz antenna.** It measures HF and VHF. Saying otherwise would be
the kind of fake capability this project is supposed to avoid. The code refuses any sweep
outside 300 kHz – 160 MHz rather than returning floor noise dressed up as a curve.

It also reports **shape, not impedance**. You get "resonant at 145.1 MHz, −52 dBm"; you do not
get "43 − j12 Ω". For alignment work that is usually enough. For matching work it is not, and
the tool says so.

### 3. Self-verify TX — "did the frame actually leave?"

Transmit on the CC1101, listen on the one-pin 315 MHz receiver, compare.

Why this exists: a radio can fail completely and still *look* like it worked. Antenna
disconnected → almost all power reflects back → the CC1101's own status register is perfectly
happy → the screen says "sent". Nothing left the box. The 315 receiver is the only part in the
cart that can prove otherwise.

```
CC1101 TX ──► [air] ──► 315 MHz receiver ──► GPIO
                            │
                    heard / not heard
```

**The bug this tool had, and the fix.** The first version transmitted on *any* band and then
printed "Sent. The 315 receiver cannot hear this band, so this is unverified." That sentence
reads like a pass. It is the exact failure mode this whole module exists to catch, written by
me, inside the tool that catches it.

It now **refuses before transmitting**:

```
315.000 MHz + receiver wired   → sends, then listens, then reports heard / not heard
433.920 MHz                    → "Not run: the 315 receiver cannot hear this band. Nothing sent."
no receiver wired              → "Not run: no 315 receiver wired. Nothing sent."
```

A test that cannot observe its own output is not a test. It is a rumour.

### 4. LoRa logger — "what is it like 2 km away?"

DS18B20 on the shared 1-Wire bus (same pin as the iButton reader), SX1278 on 433 MHz, SD for
the log.

The **750 ms** is not padding. The DS18B20 needs up to 750 ms to complete a conversion. A read
issued sooner returns the *previous* result — so a logger that polls every 200 ms produces a
beautiful smooth curve that is simply the same number repeated. People publish that as data.

Every reading is CRC-checked. A bad CRC means the bit timing was wrong and the value is noise,
not a cold room — so it is dropped rather than logged.

**The bug this tool had, and the fix.** The first version wrote `0.00` for every sample and
returned `true`. That is fabricated data with a success code — worse than an error. It now
probes the sensor **before** opening the log file; if no DS18B20 answers, it writes nothing and
says `No DS18B20 answered / Refused - nothing written`. An empty file is honest. A file of
zeroes is a lie with a timestamp.

### 5. NFC → Sub-GHz — "does this gate check anything?"

Tap a badge, the CC1101 fires a fixed frame.

An attacker's view is the useful one here: the gate controller is a **trusted relay**. It never
sees the badge. It sees a frame on 433 MHz and it opens. So the honest question is not "can I
copy the badge" — it is **"does anything downstream of the reader verify that the badge was
real?"** Usually nothing does.

That is why the demo fires a **fixed frame, not a copy of your credential**. It proves the
relay trusts anything. It does not claim a copy was made, because none was.

### 6. Badge + PIN seam — "are the badge and the keypad actually coupled?"

Watches NFC and IR at once and measures the gap between a badge read and the next keypad
transmission.

Most Indian office access control is bought as one box and installed as two systems: the card
reader opens the door, the keypad arms the alarm, and **neither knows what the other is doing**.
An attacker's first move is to find that seam, because two independent controls can be defeated
one at a time.

```
gap under 10 s   → one person, two factors, one seam to test
gap over  10 s   → the two systems are independent
no keypad seen   → the card reader stands alone
```

**The last two are findings, not failures.** A device that only reports "coupled" would be
hiding the interesting half.

---

## BadUSB scripts

Fourteen DuckyScript files ship on the SD card under
[`sd_files/BadUSB and BlueDucky/vajra-scripts/`](sd_files/BadUSB%20and%20BlueDucky/vajra-scripts/).
Plain text, commented, readable by the person being tested — that is the point.

| Level | Scripts | What they prove |
|---|---|---|
| **Beginner** | notepad ping · whoami collect · uninstall prompt | the HID path works, the machine answers questions about itself |
| **Intermediate** | credential prompt · reverse shell · scheduled task | the attack has impact, and it is reversible |
| **Expert** | AMSI bypass · UAC bypass · LSASS dump · DNS exfil | a specific control failed, and here is what to buy instead |

Each file is written so the **client can read it and see exactly what happened**. `02` writes to
the Desktop in the open. `06` deletes the persistence task eleven lines after creating it. `09`
parses the memory dump on the tester's machine, never on theirs. `10` sends a fake string, not a
real file.

The three expert scripts are the ones worth paying for, because each defeats a specific control
and says what to replace it with:

| Script | Defeats | Replace it with |
|---|---|---|
| `07-amsi-bypass` | AMSI string scanning | behaviour monitoring — the strings were clean, the behaviour was not |
| `08-uac-bypass` | UAC prompt | a separate admin account; UAC is a prompt, not a boundary |
| `09-lsass-dump` | credential protection in RAM | Credential Guard, and LAPS so one hash is not a domain |
| `10-dns-exfil` | outbound firewall | DNS logging with rate limits — port 53 always gets out |
| `11-domain-takeover` | nothing on the host — the *network* | LAPS, SMB signing, and never reusing a local admin password |
| `12-broadcast-all-pcs` | nothing — a dialog box only | UAC remote restrictions, and why "same password" is not enough |
| `13-lab-full-takeover` | your own lab only | what a real intrusion leaves behind, and how to clean it |
| `14-user-to-domainadmin` | not knowing the admin password | one hash out of one machine opens every host — and the fix is LAPS |

### One laptop is not the target. The network is.

`11` is the answer to "I plug it into one wired PC — do I get everything?" The honest chain
takes **13 links**, and only two of them happen on the machine the cable touches:

```
LSASS hash  →  reuse it elsewhere  →  no LAPS means it works everywhere
            →  a domain admin logs on somewhere  →  their hash is now in RAM
            →  we answer a name lookup  →  they send us NetNTLMv2
            →  relay or crack it  →  SYSTEM  →  machine account
            →  read the AD database  →  domain admin
```

Links 2, 3 and the middle of 5 need **a human sitting at the machine and time**. Links 6–8 take
**ninety seconds**. That difference is the whole reason people confuse "one laptop" with "the
building" — the last three links are fast, they just are not the first three.

The script collects, sets up link 6, and **stops**. Cracking and relaying happen on the tester's
machine, because a tool that does both by itself is a weapon rather than a report.

Full notes and the before-you-run checklist:
[`vajra-scripts/README.md`](sd_files/BadUSB%20and%20BlueDucky/vajra-scripts/README.md)

---

## Free hardware: a dead IP camera

A Zebronics IP camera that stopped working is **a free set of parts and a free lesson**, and the
lesson comes first:

[`docs/DEAD_CAMERA_TEARDOWN.md`](docs/DEAD_CAMERA_TEARDOWN.md)

**The lesson:** a "dead" camera is usually a dead *sensor*, not a dead computer. The SoC, ethernet
PHY and Wi-Fi are still running Linux and still answering ports. Power it up, put VAJRA on the
same router, open **Combo → LAN recon**, and see which of the five ports answer. A camera showing
**telnet but no RTSP** has a working Linux with default credentials — which is what most dying
Indian IP cameras look like, and it is a finding you can demonstrate with a device the size of a
phone.

**The parts:** 12 V 1 A adapter (₹150, powers the whole breadboard), the **IR LED ring** — which
is a direct IR-blaster upgrade for VAJRA's GPIO 16 through a 2N2222 — the LDR, the microSD slot,
five tact switches, and the shell. **The shell is the best one:** VAJRA's 240×320 panel and 2.8"
screen fit inside a camera housing almost exactly, and a camera-shaped object on a desk raises no
questions.

---

## Where these tools lie, in one table

Every tool here has a way of producing a number that looks like a measurement and is not.
Writing them down is the difference between an instrument and a toy.

| Tool | The trap | What the code does about it |
|---|---|---|
| Site survey | counting power supplies as transmitters | −85 dBm cut, 4-sample average |
| Site survey | reporting BLE 0 as "no BLE" | CSV footer says the BLE menu was not run |
| VNA | sweeping bands the Si5351 cannot reach | refuses outside 300 kHz – 160 MHz |
| VNA | implying impedance | reports shape and peak, never Ω |
| Self-verify | "sent" when nothing left the antenna | refuses before transmitting if it cannot listen |
| LoRa logger | logging a stale conversion | 750 ms conversion, CRC checked |
| LoRa logger | writing zeros when the sensor is absent | refuses before opening the file |
| NFC→Sub-GHz | implying a credential was copied | fires a fixed frame, says so |
| Badge+PIN | reporting only "coupled" | reports independent systems as a finding |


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
| <img src="docs/screenshots/combo.png" width="150"><br>**VAJRA menu** — Combo and RF Audit on top | <img src="docs/screenshots/combo_menu.png" width="150"><br>**Combo** — six tools, each one multi-part |
| <img src="docs/screenshots/survey.png" width="150"><br>**Site survey** — every radio, one page | <img src="docs/screenshots/vna.png" width="150"><br>**VNA** — swept response, 48 points |
| <img src="docs/screenshots/rolling.png" width="150"><br>**Rolling code** — FIXED / WEAK / ROLLING | <img src="docs/screenshots/timeline.png" width="150"><br>**Timeline** — four radios, one clock |

Full set also in [`docs/VAJRA_OS_UI_Gallery.html`](docs/VAJRA_OS_UI_Gallery.html), one page.

### The simulator is a picture, not the firmware

It runs HTML/JavaScript; the device runs C++. Same 240×320 layout, same palette, same menu tree —
nothing physical. RSSI numbers are a sine wave, the NFC tag is canned, the spectrum bars are
generated. Judge the layout in the browser, the function on the board. A few entries (Bruteforce,
Jammer, Wifite) show a toast in the simulator purely because there was no screen worth mocking; on
hardware they open the real Bruce screens.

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

### The onboard microSD slot is hard-wired — and it overlaps the radio bus

This is the single most important wiring fact about this board, and the easiest to get
wrong. The EdgeHax S3-PRO's card slot is soldered directly to six GPIOs and cannot be
re-routed. Confirmed on Edgehax's own pinout sheet and on the silkscreen next to the slot:

| SD signal | GPIO | What else wanted that pin |
|---|---|---|
| D1 | 9 | CC1101 GDO0 |
| D3 | 10 | CC1101 CS |
| CMD | 11 | SPI MOSI |
| CLK | 12 | SPI SCK |
| D0 | 13 | SPI MISO |
| D2 | 14 | 315 MHz receiver |

All six are shared, and **none of them can be moved**. How VAJRA handles it:

- The card runs on **native SDMMC, 1-bit**, which needs only CLK, CMD and D0. The card is
  silent unless a transfer is in flight, so the CC1101, NRF24 and display keep their bus.
- **CC1101 GDO2 is left unwired.** It is used by exactly one thing — the hardware pulse
  counter behind the spectrum screen. Record, replay, brute-force and every protocol
  decoder are unaffected.
- **The 315 MHz receiver is disabled at runtime.** The CC1101 already covers 300–348 MHz,
  so it was redundant anyway. It moved from GPIO 48 so the battery ADC could take 48.
- Everything else on the board was moved off these six pins to make room. GPIO 3 is now
  free — it used to hold an SD chip-select for an external card reader that this board
  does not need.

Firmware side: `-D USE_SD_MMC=1 -D BOARD_HAS_SDMMC=1 -D SDMMC_CLK=12 -D SDMMC_CMD=11
-D SDMMC_D0=13 -D SDMMC_D3=10 -D SDMMC_D1=9 -D SDMMC_D2=14`, set in
[`boards/vajra-s3/vajra-s3.ini`](boards/vajra-s3/vajra-s3.ini).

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

> **CI:** `.github/workflows/build.yml` builds `vajra-s3` on every push and uploads the merged
> `.bin` as a downloadable artifact.

> **Submodules:** Bruce keeps seven libraries as git submodules and they arrive **empty** in a plain
> clone — the most common build failure. Here they are committed as ordinary folders, so a plain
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

## VAJRA vs Flipper Zero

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

Flipper parity is complete except 125 kHz **writing** — the RDM6300 is a reader. T5577 write/emulate
needs a separate writer, tracked in [`docs/VAJRA_COMPLETE_WORKINGS.md`](docs/VAJRA_COMPLETE_WORKINGS.md).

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
    THREAT_MODEL.md              what this device can do in the wrong hands, and what stops it
    ENGAGEMENT.md                how a card assessment runs: audit, proof, report
    GAPS.md                      what is refused vs what is simply not written yet
    LORA_ADDON.md                LoRa board choices, antenna traps, wiring, range
    SD_CARD_AND_BATTERY.md       onboard microSD slot wiring, battery divider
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
RAM            39.6%   (129,848 / 327,680 bytes)
Flash          25.1%   (4,217,426 / 16,777,216 bytes)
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
- **315 MHz receiver is disabled** and CC1101 GDO2 is unwired — both pins belong to the onboard SD
  slot. The CC1101 already covers 300–348 MHz, so the receiver was redundancy; GDO2 only drove the
  spectrum screen's hardware pulse counter.
- **125 kHz is read-only.** The RDM6300 cannot write a T5577.

## Legally — and why this stays offensive

Some tools in this firmware are legal to own and illegal to use on someone else's property. Using a
jammer, deauthenticating a stranger's Wi-Fi, or replaying a signal that is not yours is a criminal
offence in most countries, including India under the IT Act.

**That is not a reason to remove the offensive side of this device.** A security tool with only the
defensive half is a tool that cannot find anything — and the person attacking you is not waiting for
you to catch up. The capabilities stay, all of them, because an authorised tester who cannot reproduce
an attack cannot prove a system is defended against it.

What the line actually is:

| Fine | Not fine |
|---|---|
| Reading your own cards | Reading someone else's |
| Auditing your own Wi-Fi | Deauthenticating a stranger's |
| Cloning your own gate remote | Opening a gate that is not yours |
| Telling an owner what you found and handing over the report | Using what you found |
| Testing on hardware you own or have written permission to test | Testing anything else |

**The device finds it. The owner fixes it. That is the whole workflow.**

That rule is what the DESFire and iCLASS audit support in
[`src/modules/vajra/vajra_nfc_crypto.cpp`](src/modules/vajra/vajra_nfc_crypto.cpp) exists for: a card
that still accepts a shipped default key is a card anyone can clone, and the only way an owner finds
out is if someone they authorised checked it.

**The device finds it. The client verifies it. The owner fixes it. That is the workflow — and a
finding nobody can demonstrate is not a finding.**

So the offensive side goes one step further than an audit. With the owner present and two consent
flags set in code, VAJRA will dump a card the client owns and reproduce it on a blank, so the client
can walk to their own door with the copy and see it open. That is
[`src/modules/vajra/vajra_poc_clone.cpp`](src/modules/vajra/vajra_poc_clone.cpp), and the full
engagement model is in [`docs/ENGAGEMENT.md`](docs/ENGAGEMENT.md).

What it still will not do:

- extract a key the assessor was not given
- write to the original card (code guard 5 refuses if the UID matches)
- touch an ISO-DEP card — payment, transit, government. Those **cannot** be cloned by handheld
  equipment; the maths holds. Offering to "demonstrate" there would be selling a client reassurance
  about a door that is already locked.

The difference matters: a DESFire transit card is protected by cryptography, so the threat does not
exist. A MIFARE Classic building card is protected by nobody, and the only thing standing between
the owner and a clone is that they do not know. Taking that unknown away from them, with permission,
is the job.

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
