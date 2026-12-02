# Satellite dish and set-top box

What a dish can and cannot add to VAJRA. Written after working through the question with two
dishes on one roof, both pointed at DD Free Dish (GSAT-15, 93.5° E).

## The one fact everything follows from

A Ku-band LNB is a one-way converter. Inside it: **dish feed → LNA → mixer (9.75 / 10.6 GHz local
oscillator) → IF amplifier → coax out**. Every arrow points outward. There is no path from the
coax back up to Ku band, so **an LNB cannot transmit**, whatever is connected to its output. The
only thing that travels up the coax is DC power and a 22 kHz tone from the set-top box, used for
polarity and band selection — never data.

VAJRA cannot help here either: the CC1101 tops out at **928 MHz** and the NRF24 at **2.5 GHz**,
while the LNB's IF output sits at **950–2150 MHz**. No firmware change moves a radio's ceiling.

## Two dishes, both worth using

| Dish | Chain | What it gives you |
|---|---|---|
| **A — VAJRA side** | LNB → bias-T (12 V / 18 V, 22 kHz) → RTL-SDR → laptop | A receive-only satellite lab |
| **B — TV side** | LNB → set-top box → TV | untouched; work on the box, not the dish |

An LNB needs power that a USB dongle cannot supply, so the bias-T is mandatory: 12 V for vertical
polarisation, 18 V for horizontal, plus a 22 kHz tone for the high band. Cheap ones cost
₹300–600, or build one from a 12 V 1 A adapter, a 470 nF DC-block capacitor and an RF choke.

With dish A powered you can:

- map every GSAT-15 transponder — frequency, symbol rate, polarisation
- test the LNB itself by switching 13 V/18 V and the 22 kHz tone
- align the dish precisely with the sun-noise method, and measure cable loss
- use the dish as a **passive 433 MHz reflector** for a 1–3 km VAJRA hop, for ₹0

The RTL-SDR tunes to 1.766 GHz, so it sees the lower part of the IF band and not the top
(1767–2150 MHz). It also cannot decode DVB-S2: a transponder is 29.5 Msps wide and the dongle
gives you 2.4 MHz. Decoding satellite TV on a laptop needs a USB DVB-S2 tuner such as the
TBS 5930 (₹14,029).

## The set-top box is the interesting part

The box on the end of the coax is a small computer — around 800 DMIPS, 64–128 MB of RAM, 8 MB of
flash — and it is far softer than the dish:

| Weakness | How it is reached |
|---|---|
| Unsigned firmware, UART bootloader | open the box; shell on the RX/TX/GND pads |
| OTA update path without signature checks | needs a licensed satellite uplink |
| Linux boxes with no firewall, default admin password | needs the network, i.e. the owner's password |
| **IR remote, 38 kHz** | line of sight, 5–8 m — the only door on your side of the wall |

That last row is the whole story for wireless: VAJRA's only channel to a set-top box is infrared.
Your dish points at their dish; your IR LED does not. DD Free Dish also encrypts its MPEG-4
channels with iCAS, which only approved boxes decrypt — for legitimate viewers that is free, but
it is not something a handheld can or should go around.

## Getting your own video onto your own TV

No satellite involved:

1. **Pen drive in the box's USB port** — ₹0, plays through the box's media player.
2. **HDMI capture card into a laptop** — ₹600–900, records whatever is on screen.
3. **VAJRA as a Wi-Fi AP** — serve the file over DLNA/HTTP to a smart TV or phone, ₹0.

Transmitting *from* a dish upward is a different category: it needs a BUC, a larger dish and a
licensed uplink slot, which is not household equipment and is not legal without a licence.

## Honest capability table

| Question | Answer | Why |
|---|---|---|
| Can VAJRA hear 950–2150 MHz? | no | CC1101 stops at 928 MHz |
| Can an RTL-SDR decode DVB-S2? | no | 2.4 MHz against 29.5 Msps |
| Can a laptop decode it? | yes | with a USB DVB-S2 tuner |
| Can the LNB's IF be fed into VAJRA? | no | above both radios |
| Can a dish transmit upward? | no | uplink licence, BUC, cost |
| Can a dish work as a 433 reflector? | yes | passive, ₹0, 1–3 km |
| Can an owned set-top box be rooted? | yes | unsigned firmware, UART pads |
| Can a neighbour's box be controlled over the air? | no | only line-of-sight IR |

Everything in this document assumes the hardware is yours or you have written permission to test
it. Reading a signal that a paid subscriber is paying for is theft, not research.

Related cards: [`two-dish.svg`](two-dish.svg) · [`setupbox-truth.svg`](setupbox-truth.svg) ·
[`lnb-return.svg`](lnb-return.svg) · [`range-card.svg`](range-card.svg)
