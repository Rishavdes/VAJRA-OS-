# Combo mode — how each tool runs

Each combo tool drives two or more radios at once. That is where the findings are, and
also where a number can look like a measurement and not be one.

What each tool does in practice, with real numbers, and where it can mislead you.

## 1. Site Survey — "what is transmitting in this room?"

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

## 2. Poor man's VNA — "what is this antenna actually doing?"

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

## 3. Self-verify TX — "did the frame actually leave?"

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

## 4. LoRa logger — "what is it like 2 km away?"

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

## 5. NFC → Sub-GHz — "does this gate check anything?"

Tap a badge, the CC1101 fires a fixed frame.

An attacker's view is the useful one here: the gate controller is a **trusted relay**. It never
sees the badge. It sees a frame on 433 MHz and it opens. So the honest question is not "can I
copy the badge" — it is **"does anything downstream of the reader verify that the badge was
real?"** Usually nothing does.

That is why the demo fires a **fixed frame, not a copy of your credential**. It proves the
relay trusts anything. It does not claim a copy was made, because none was.

## 6. Badge + PIN seam — "are the badge and the keypad actually coupled?"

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

## Where these tools lie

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
