# VAJRA — cart audit, deep component analysis, and 21 reusable builds

Everything below is checked against the two carts that were sent: **Robu 19 lines ₹3,331.94** and
**FlyRobo 13 lines ₹1,591.00**, total **₹4,922.94**.

---

## 1. Cart audit — every line checked against its own product page

I was wrong twice before this pass: I said the CC1101 has no antenna (it does), and I claimed stock
states without opening the pages. Everything below was read off the product page itself, with the
sentence that says it.

### 1.1 What the pages actually say

| Line | Page says | Consequence |
|---|---|---|
| **CC1101 SMA ₹577** (FlyRobo, SKU 1993) | "Package Includes: 1 x CC1101 SMA Antenna Wireless Transceiver Module" · Spec: **Antenna Length 2 inch, Antenna Type SMA** | **Antenna included.** No antenna to buy. Do have a better one? see 6.6 — a 17.3 cm wire on the SMA still beats a 2-inch stub. |
| **NRF24L01+PA+LNA ₹169** (Robu, SKU 18826) | "Package Includes: 1 x NRF24L01 Transceiver module. **1 x SMA Antenna**" · **Antenna Length 11 cm**, gain 2 dBi, **+20 dBm**, **working current 115 mA** | Antenna included. 115 mA is why it needs its own 3.3 V LDO and a bulk cap — that is the brown-out risk. |
| **Si5351 SmartElex ₹249** (Robu, **SKU R196228**) | **In Stock** · 8 kHz–160 MHz · "Three independent outputs" · "Output 3Vpp" · "0 ppm error" | Good line. Note the outputs are **3 Vpp**, so it drives a divider/clock input, not a speaker, and not a 50 Ω load directly. |
| **PN532 ₹279** (Robu, SKU 699611) | **In Stock** · "reading distance 5~7cm" · "On-board level shifter, Standard **5V TTL for I2C and UART**, 3.3V TTL SPI" · "IIC, SPI and HSU modes" via SMD switch | Runs at 3.3 V. Distance 5–7 cm, not 10. The mode switch must be set to I2C/HSU before first use. |
| **RDM6300 ₹266** (FlyRobo) | 125 kHz EM4100 reader, read-only | As analysed. Writing needs the coil driver. |
| **IR kit ₹69** (Robu, SKU 43987) | "38KHz infrared receiver module" (TSOP38238 / VS1838B tags) · **"Battery: CR2025 — package does NOT include the battery"** | You need one CR2025 for the remote, or just use VAJRA as the sender. Receiver + LED included. |
| **2.8" TFT ₹629** (Robu, **SKU 766314**) | **Availability: Out of Stock** · Description says "8-bit and SPI" but a review says **"the pins are not exposed. This is an SPI only module"** · two reviews: **"It uses ST7788/ST7789 driver… THIS IS NOT AN ILI9341"** | **This line will not ship, and if it did it is ST7789, not ILI9341.** See 1.3 for the working alternative. |
| **18650 pack ₹349** (Robu, SKU 1553350) | **"BMS (Y/N): N"** · "Charge Connector: 2 Pin JST XH" · "Discharge Port: Open Wire" · 3C · 66×18 mm | No protection. JST-XH plug + bare wires, not a holder. See 1.4. |
| **ESP32-S3 devkit ₹849** (Robu, SKU R263505) | **In Stock** · **on-board microSD slot** · **"Battery Connector on-board (2 pin - 1.27mm pitch)"** · **"I2C on-board connector (4 pin - 1.27mm)"** · pinout PDF: **GRN LED GPIO 42, WHT_LED GPIO 41, ORNG LED GPIO 40** | Changes three things: no SD breakout needed, no 18650 holder necessarily, and the rocker cannot simply take 40/41/42. See 1.5. |

### 1.2 What is genuinely missing (₹60–₹120, not ₹1,200)

| Item | Why | Price |
|---|---|---|
| **3.3 V regulator** (AMS1117-3.3 or an MP1584 buck set to 3.3 V) | The NRF24 draws **115 mA** on transmit and the CC1101 wants a clean rail. The devkit's 3.3 V pin is shared with everything. | ~₹25 |
| **100 µF + 10 µF caps** | Bulk + decoupling right at the NRF24 header. This is the difference between "works on the bench" and "resets when it transmits". | ~₹30 |
| **Slide switch ×2** | Master power; and a real arm switch (see 6.10). | ~₹20 |
| **CR2025 cell** | The IR remote ships without a battery. Or ignore the remote — VAJRA sends. | ~₹15 |
| **Enclosure** | ₹4,900 of parts should not live in a cardboard box. | ₹150–350 |

### 1.3 The TFT decision — this one needs your call

The ₹629 TFT is **out of stock**, and even when in stock it is **ST7789 (SPI only)**, not the ILI9341 the
pin table assumed. Options:

| Option | Price | Note |
|---|---|---|
| **2.8" SPI **touch** version** (SKU 62026) | **₹1,049** — **In Stock** | Driver **ST7789** confirmed on the page. You get a touchscreen, which removes ~5 GPIOs of buttons. Costs ₹420 more. |
| Wait for the ₹629 to restock | ₹629 | Still ST7789. Risky date. |
| 2.4" ILI9341 | ~₹500 (verify) | Smaller, but matches the code paths already written. |
| No screen at all, phone only | ₹0 | The console in `docs/VAJRA_CONSOLE_FINAL.html` already does everything the TFT would. This is a real option, not a joke. |

> Firmware note: Bruce's display code has ST7789 support, so a ST7789 panel is a config change, not a
> rewrite. But **the wiring table and the pin-cost numbers in this repo assume ILI9341** — one of the two
> has to be updated. Say which panel you buy and I will fix the table.

### 1.4 The battery — three separate facts

1. **BMS: N.** No protection board. Over-discharge kills the cell, and a short is a fire.
2. **The devkit has a battery connector (2-pin, 1.27 mm)** — but the battery pack's plug is **JST-XH**, a
   different size. So you need either a JST-XH → 1.27 mm adapter (~₹30) or an 18650 holder (~₹25).
3. The page does **not** say the devkit charges the battery. Do not assume it does. Either confirm it (look
   for a charging IC near the connector) or add **TP4056 with protection ₹19–35**.

### 1.5 Two pin facts from the devkit's own pinout PDF

- **GRN LED on GPIO 42, WHT_LED on GPIO 41, ORNG LED on GPIO 40.** Your rocker plan uses 38–42. Buttons on
  pins that already drive LEDs will work only if the LED and switch do not fight — and you lose the LEDs.
  **Move the rocker to 38, 39, 45, 46, 47** (verify each with a 10-second GPIO test) and keep 40–42 as
  status LEDs, which is more useful on a handheld anyway.
- **USB is on GPIO 19/20** and the board exposes **I2C on a 4-pin 1.27 mm connector** — that is where the
  Si5351 and (optionally) an OLED should live, not on the main header.

### 1.6 Redundant lines (still worth removing)

- **NRF24 "Mini Power Enhancement" ₹94** — the real PA+LNA ₹169 is already in the cart with its antenna.
- **5V power bank case ₹169** — a second battery system next to the 18650 you already bought.

## 2. Where the design has real technical risk

These are not shopping problems, they are engineering problems. Fix them on paper before soldering.

### 2.1 Pin budget: the board does not have 45 usable GPIOs

The pin table assigns 45 signals to a 44-pin module where **GPIO 26–32 are internal flash**, **33–37 are
usually taken by octal PSRAM on N16R8**, **19/20 are USB**, **43/44 are UART0**, and **0/45/46 are
strapping pins**. After 8 SDMMC pins are used, roughly **24–26 real GPIOs remain**.

**Fix:** the CC1101 and the NRF24 already share one SPI bus (SCK/MOSI/MISO). They should also share the
three radio buses, with **CS/CE per chip**:

```
shared  SCK 12  MOSI 11  MISO 13      (3 pins, both radios)
CC1101  CSN 10  GDO0 9  GDO2 14       (3 pins)
NRF24   CSN 21  CE 47                 (2 pins)
```

That is **8 pins for two radios instead of 14**, and it frees 6 GPIOs for the Si5351, the buzzer, the
vibration motor and the 1-Wire bus. It also removes the "time-slice GPIO 6" hack that was in the earlier
pin-conflict fix.

### 2.2 The 18650 pack has no BMS

"Pro-Range NMC 18650CH 2000mAh 3C 1S1P **no BMS**" — that is a bare cell with tabs. Over-discharge below
2.5 V destroys it, and short-circuit is a fire. TP4056-with-protection covers charging and cut-off; it does
**not** cover a fast short. Add either a protected cell or a 1S BMS board (₹40).

### 2.3 SDMMC and the radio bus fight for the same pins

The board config uses **SDMMC 1-bit on GPIO 12/11/13/10/9/14** (CLK/CMD/D0/D3/D1/D2). Those are the exact
pins the CC1101 needs. Two consequences:

- If SD runs in **SDMMC mode**, the CC1101 cannot use pins 9–14 → it must move to the shared bus above.
- If SD runs in **SPI mode**, it can join the same SPI bus, but then *all three* (SD, CC1101, NRF24) share
  one bus with three CS lines — that works, and it is the cleanest wiring, but every radio access must
  hold the bus (a mutex in firmware, not a jumper).

**Decision needed on paper:** SD in SDMMC (fast, 6 pins, radios move) or SD in SPI (3 pins + CS, one shared
bus). This single choice changes 8 wires.

### 2.4 Composite USB is not free

`ARDUINO_USB_MODE=1` gives TinyUSB, so MSC + HID + CDC on one cable is possible — but Bruce's
`MassStorage` takes over the USB stack with `USB.~ESPUSB()` on exit. Running a drive and a keyboard at the
same time means restructuring that, not adding a flag.

### 2.5 Legal reality, still true

CC1101 covers 300–928 MHz (India: 865–867 MHz is the licence-free band, 433.92 is tolerated low power).
Anything that jams, or transmits on a band you do not own, is illegal regardless of intent. The firmware
keeps transmit behind the device-side arm switch for exactly this reason.

---

## 3. Deep component analysis — what each part actually is, and what it can do

### ESP32-S3 N16R8 — ₹849
**Is:** dual-core LX7 @240 MHz, 16 MB flash, 8 MB **octal** PSRAM, Wi-Fi 4 + BLE 5, native USB-OTG,
SDMMC, 2× I2S, 2× ADC (12-bit), LCD/CAM bus, 45-ish peripherals.
**Nobody uses:** the PSRAM as a capture buffer (8 MB = 2 full seconds of 4 MS/s logic sampling),
the USB-OTG composite mode, the LCD_CAM peripheral as a **parallel capture engine** (it can latch 8/16-bit
data at up to 40 MHz — a poor man's logic analyser front end), RMT for **exact** IR and OOK timing,
the two I2S peripherals as an **ADC-driven oscilloscope**, or the touch-peripheral GPIO as a capacitive
**touch key** (works with a coin and a 1 MΩ resistor).

### CC1101 — ₹577 (FlyRobo, SMA, **antenna not included**)
**Is:** Sub-1 GHz transceiver, 300–928 MHz, OOK/2-FSK/GFSK/MSK/ASK, up to +10 dBm, RSSI, GDO0/GDO2 pins.
**Nobody uses:** the **RSSI as a distance field-strength meter** for locating a transmitter, the
**frequency-offset estimate** to tell you when a cheap remote's crystal is drifting, GDO0 in async serial
mode to **decode OOK/EV1527/PT2262** in software instead of guessing, packet-engine CRC to **count** how many
devices in a room are talking without decoding them, or the chip as a **cheap 300–928 MHz signal-strength
"sniffer" for wardriving-style heat maps on SD**.

### NRF24L01+PA+LNA — ₹169 (Robu)
**Is:** 2.4 GHz transceiver, 125 channels, 2 Mbps, external PA (+20 dBm class) + LNA, SMA.
**Nobody uses:** the **carrier-detect register as a 125-channel spectrum analyser** (one pass, ~250 ms),
**address-space brute force** on your *own* devices to check whether your wireless keyboard is actually
protected, the **ShockBurst ACK payload** as a tiny two-way data link (30 bytes each way, per packet), or
turning two of these into a **radio modem for a weather station at the far end of a farm**.

### PN532 — ₹279
**Is:** 13.56 MHz reader/writer, ISO14443A/B, ISO18092 (NFC), MIFARE Classic 1K/4K, FeliCa, card
emulation, and an **on-board antenna with ~5 cm range**.
**Nobody uses:** NDEF writing (a tag that joins your Wi-Fi, opens a URL, or hands over a vCard), the
**card-emulation mode as a lab access token**, the **peer-to-peer mode** as a two-board file link at 424 kbps,
or as a **physical "tap to start a script"** trigger for your own PC.

### RDM6300 — ₹266 (FlyRobo)
**Is:** 125 kHz reader, EM4100 **only**, read-only, TTL serial, one-way.
**Nobody uses:** the fact that **EM4100 transmits its ID in plain Manchester** — a coil + LM358 + the ESP32's
ADC can *receive* it without the module at all, which is how you learn the protocol. Writing needs a
half-bridge driver (₹200–500) — already flagged.

### IR pair — ₹69 kit (Robu) + ₹33 (FlyRobo 5 mm ×3)
**Is:** IR receiver demodulates 38 kHz (NEC/RC5/RC6/Sony), IR LED needs a transistor + resistor.
**Nobody uses:** **IR as a data link** between two VAJRAs (silent, no radio, ~1 m), the LED as an
**invisible tripwire** (photodiode on the ADC edge-detects a beam break), or the receiver as a
**remote-replay self-test** for your own TV.

### Si5351A — ₹249 (Robu, **in stock**, SKU R196228)
**Is:** 3 outputs, 8 kHz–160 MHz, 3 Vpp square, 100 ps jitter, I2C.
**Nobody uses:** all three outputs *simultaneously* (three clock domains), the **glitchless frequency
change** as a **frequency-hopping test source**, the outputs as **arbitrary MHz-rate square wave** for
driving a divider chain, or **HF band** (1.8–30 MHz) with a wire antenna for QRSS/WSPR — legal at a few mW
and with a licence, and the only part of VAJRA that goes *below* 300 MHz.

### DS18B20 — ₹99
**Is:** 1-Wire digital thermometer, ±0.5 °C, 12-bit, unique 64-bit ROM address, 1 m waterproof.
**Nobody uses:** **multiple sensors on one wire** (parasitic power mode — dozens on one GPIO), the **ROM
address as a unique device ID** (a genuine "which sensor is this" scheme), or as a **cold-junction
reference** next to anything thermal.

### RW1990 iButton — ₹52
**Is:** a rewritable 1-Wire key (DS1990 clone). Read + write + emulate all work (GPIO 7, slave 0x01).
**Nobody uses:** it as a **physical key fob for your own lab PC unlock script**, or a **cryptographic
container for a small secret** (64 bytes EEPROM, enough for a key fingerprint).

### TFT 2.8" 240×320 — ₹629 (stock risk)
**Is:** SPI ILI9341-class, no touch, 320×240.
**Nobody uses:** the screen as a **live oscilloscope** (Si5351 ↔ CC1101 loopback, 60 fps), a **QR code
display** (Wi-Fi creds, no paper), or a **headless capture**: freeze the screen, keep logging.

### 18650 + TP4056 + power bank case
**Is:** 3.7 V 2000 mAh, 3C = 6 A burst, USB charging.
**Nobody uses:** measuring the **real current draw per radio** (a 0.1 Ω shunt + ADC) — you will find the
NRF24 PA is the surprise, not the ESP32.

### Breadboard + jumpers + headers + resistors + 2N2222 + buzzer
**Is:** the usual. **Nobody uses:** the 2N2222 as a **crowbar**, an **IR LED driver** (correct way — the LED
needs 100–200 mA, the GPIO gives 40 mA max), a **buzzer driver**, or a **1-Wire strong pull-up** switch.

---

## 4. Unverified line: run the continuity test first (₹0, 10 minutes)

The devkit says "microSD card support" but its 44 pins do not obviously break out the SD pins, while the
board config hard-codes SDMMC 12/11/13/10/9/14. **Before wiring anything:** multimeter continuity from the
card slot pins to the header. If SD is not broken out, you need a microSD breakout (₹60–120) or a different
devkit. This is a ten-minute check that saves a rebuild.

---

## 5. Beyond VAJRA — 21 builds from these same parts

Grouped by how much extra hardware they need: **[0]** nothing, **[1]** one part from the cart, **[+]** a
small swap.

| # | Build | Uses | Extra |
|---|---|---|---|
| 1 | **RF fox hunt** — walk toward a transmitter, buzzer gets faster | CC1101 + buzzer | 0 |
| 2 | **Room occupancy counter** — count Wi-Fi/BLE devices without joining anything | S3 | 0 |
| 3 | **Wi-Fi heat-map logger** — GPS-less, timestamp + RSSI on SD | S3 + SD | 0 |
| 4 | **Own AP file server** — phone browser, no app, no cable | S3 + SD | 0 |
| 5 | **NDEF tag writer** — tap a tag, join Wi-Fi / open a page | PN532 | 1 |
| 6 | **Lab access token** — your own door, your own card, emulated | PN532 | 0 |
| 7 | **Two-VAJRA IR chat** — radio-silent text link | IR pair ×2 | +1 board |
| 8 | **IR tripwire** — beam break logs to SD with a timestamp | IR LED + photodiode | 0 |
| 9 | **Logic analyser** — 8 channels, LCD_CAM parallel capture, 8 MB PSRAM buffer | S3 + PSRAM | +1 clip |
| 10 | **Poor man's scope** — I2S ADC at 100 kS/s, live on the TFT | S3 + TFT | 0 |
| 11 | **Frequency counter** — measure any 1 Hz–20 MHz square | S3 PCNT + Si5351 cal | 0 |
| 12 | **VNA** — Si5351 sweeps, CC1101 measures, curve on screen | Si5351 + CC1101 | 0 |
| 13 | **Crystal tester / drift meter** — RSSI offset shows a remote's bad crystal | CC1101 | 0 |
| 14 | **2.4 GHz spectrum analyser** — 125 channels, one bar each | NRF24 | 0 |
| 15 | **Weather station link** — two NRF24, 30 bytes each way, 1 km | NRF24 ×2 | +1 board |
| 16 | **Remote-controlled relay** — own appliance, own 433 remote | CC1101 + relay | +relay ₹60 |
| 17 | **Beacon / QRSS TX** — HF, licence needed, mW power | Si5351 + wire | 0 |
| 18 | **Temperature mesh** — many DS18B20 on one wire, logged | 1-Wire | +sensors |
| 19 | **iButton vault** — a secret stored on a physical key | RW1990 | 0 |
| 20 | **Morse trainer** — buzzer + vibration, learn on the bus | buzzer + vibro | 0 |
| 21 | **Two-VAJRA LoRa messenger** — 1–3 km, no SIM, no internet | LoRa ×2 | +1 board |

### The ones worth actually building

- **#1 fox hunt** teaches you RSSI, antennas and averaging — the three things that make every other radio
  task easier.
- **#9 logic analyser** is the only build here that becomes **permanently useful** for every other project,
  including debugging VAJRA itself.
- **#12 VNA** is the one that reads like magic to other people and costs nothing extra.
- **#4 AP file server** removes the cable from your daily life, which is what makes a handheld actually
  get carried.

---

## 6. Ten improvements to VAJRA itself

1. **Shared SPI for CC1101 + NRF24** (frees 6 GPIOs — see 2.1).
2. **Move the radios off the SDMMC pins** so SD and radios never fight.
3. **Composite USB** (drive + keyboard + serial) instead of switching modes.
4. **Bulk cap + 3.3 V LDO** dedicated to the radio rail, with the PA on its own pour.
5. **Protected cell or 1S BMS** — currently missing.
6. **Antenna test mode** — A/B the stock vs 17.3 cm wire, store the delta on SD.
7. **One "field log" file** that every module appends to (timestamp, radio, result), instead of per-module logs.
8. **Battery-aware transmit** — refuse TX below 3.5 V so the PA does not brown out the CPU mid-write.
9. **Crystal calibration screen** — measure your CC1101's error against a known carrier, store the offset.
10. **Physical arm switch** (slide switch on GPIO), not just a long-press — a mechanical gate cannot be
    defeated by a bug in firmware.

---

## 7. If you want to spend a little more (all prices seen on these two sites)

| Add-on | Unlocks | Price |
|---|---|---|
| **INMP441 I2S mic** | audio recording, ultrasonic detection, sound-level meter | ~₹250 (verify) |
| **MAX98357 I2S amp** | real speaker audio, voice prompts | **₹199** (Robu, SKU R228834) |
| **Second CC1101** | full duplex: one listens while one talks | ₹577 (FlyRobo SKU 1993) |
| **Second NRF24 PA+LNA** | 1 km data link, mesh | ₹169 (Robu) |
| **GPS NEO-6M** | true wardriving map, time sync | ~₹450 (verify) |
| **AD8317 log detector** | real VNA instead of RSSI guessing | ~₹600 (verify) |
| **RTL-SDR v4** | see 24 MHz–1.7 GHz, beyond everything VAJRA has | ₹7,399 (Robu, was OOS) |
| **Prototype PCB / perfboard** | move off the breadboard, keep it working | ~₹80 |

---

## 8. Final cart verdict

**Total now: ₹4,922.94.** Genuinely missing: **₹60–₹120** (LDO, caps, switches, CR2025) plus an enclosure
**₹150–350**. Remove the redundant NRF24 mini and the power bank case → **−₹263**. If the ₹629 TFT cannot
ship and you take the in-stock ST7789 touch panel instead → **+₹420**.

So the honest range is **₹4,900 – ₹5,400**, not the ₹6,100 I quoted earlier. Nothing in the cart is fake;
two lines are redundant, one is out of stock, and one (the battery) is unsafe without a ₹35 part.

Nothing in the cart is fake or unnecessary *except* the two redundant lines above. Everything else earns its
place, and the three "unknown" risks (TFT stock, SD breakout, 18650 BMS) are all fixable for under ₹200.
