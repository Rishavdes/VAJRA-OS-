# VAJRA — complete workings: every radio, every module, defensive and offensive

This is the whole device, described honestly. For each capability:

- **what the hardware physically does**
- **defensive use** — protecting yourself, your own property, your own network
- **offensive use** — the same capability pointed at a target
- **legal position in India**
- **which menu item on the device does it**

---

## 0. The device at a glance

| | |
|---|---|
| **Brain** | ESP32-S3 dual-core, 240 MHz, 16 MB flash, 8 MB octal PSRAM |
| **Radios** | CC1101 (300–928 MHz) · NRF24 (2.4 GHz) · PN532 (13.56 MHz) · RDM6300 (125 kHz) · 315 MHz RX · IR 38 kHz · **Wi-Fi 2.4 GHz** · **BLE** · Si5351A signal source |
| **Wired** | USB-CDC HID (keyboard/mouse) · 1-Wire · SPI · I²C · UART |
| **Storage** | microSD on GPIO 3 + 16 MB internal flash |
| **Feedback** | 2.8" 240×320 display, buzzer, vibration motor, battery gauge |
| **Pins used** | 27 of 27 usable — the board is full |

Threat model in one line: **everything in this device can be used by you against your own property,
and most of it can be used by someone else against you.** Knowing both sides is the point.

---

## 1. Sub-GHz — CC1101 (300–928 MHz)

**Hardware:** a half-duplex SPI transceiver with an SMA antenna. It can both *listen* to and
*transmit* RF in the same bands as almost every consumer remote in India.

### Defensive

| What you do | Why it protects you |
|---|---|
| **Record** your own gate/fob signal, then **Replay** it later | Prove to yourself the signal is static — if a recording works twice, so would a stranger's |
| **Spectrum** view | See if the 433 band is busy — a constant carrier near your gate is a jammer |
| **Frequency Scan** | Find which band a mystery device in your house uses |
| **Detect replay attacks** | If your gate opens from a *recorded* signal, your gate is vulnerable. The fix is a rolling-code receiver, not a better remote |
| Keep a **saved-signal library** | If you lose a remote, you clone your own backup instead of buying a new receiver |

### Offensive

| What it does | Real target |
|---|---|
| **Replay** a captured signal | Opens any gate/door that uses a **fixed code** — which is most cheap Indian gates |
| **Brute Force** | Sweeps every code in a protocol family until one works |
| **Jammer** | Transmits noise on one frequency so the real remote cannot get through |
| **Capture + replay combo** | Record while the owner walks in, replay any time after |

### Legal, India

Receiving is generally fine. **Transmitting** outside the exempted low-power limits, replaying a
signal you do not own, and jamming are offences under the **Indian Wireless Telegraphy Act 1933** and
the **IT Act 2000 (s.66)**. Jamming is treated seriously — it can disrupt emergency services.

**The line:** your gate, your fob, the remote in your own house. Nothing else.

### On the device

`Sub-GHz → Record / Replay / Saved Signals / Frequency Scan / Spectrum / Brute Force / Jammer`

---

## 2. 2.4 GHz — NRF24L01+

**Hardware:** a 2.4 GHz GFSK transceiver with a power amplifier and external antenna, on the same SPI
bus as everything else.

### Defensive

| What you do | Why |
|---|---|
| **Scan Networks** | Enumerate 2.4 GHz devices around you — see what is broadcasting in your home |
| **Sniffer** | Capture raw 2.4 GHz packets — check whether your wireless keyboard/mouse traffic is encrypted |
| **Mousejack test** | Confirm your own wireless keyboard is *not* vulnerable to keystroke injection |
| Channel occupancy check | Diagnose why your Wi-Fi or Zigbee drops out |

### Offensive

| What it does | Effect |
|---|---|
| **Mousejack** | Injects keystrokes into an unencrypted wireless keyboard/mouse dongle |
| **Payload Bruteforce** | Walks the address space of a device |
| **Sniffer** | Passive capture of your neighbours' proprietary 2.4 GHz devices |
| **Replay** | Some cheap wireless switches use fixed 2.4 GHz codes |

### Legal, India

Same statutes as Sub-GHz for transmit. **Passive sniffing of networks you do not own is covered by
the IT Act** — "unauthorised access" does not require breaking in, only unauthorised observation.

**The line:** your keyboard, your mouse, your Zigbee bulbs.

### On the device

`2.4 GHz → Scan Networks / Sniffer / Mousejack / Payload Bruteforce`

---

## 3. NFC / RFID 13.56 MHz — PN532

**Hardware:** the same class of chip as a phone's NFC. Reads, writes and **emulates** cards at
13.56 MHz.

### Defensive

| What you do | Why it protects you |
|---|---|
| **Read Tag** on your own bank card | See exactly what your contactless card exposes to any reader that walks past |
| **Read Tag** on your access fob | Confirm whether the fob stores anything sensitive, or just a UID |
| **Key recovery** on your own MIFARE | If default keys open your building's fob, your building's security is a fiction. Now you know. |
| **Dump + save** | Back up a working tag before it is lost or demagnetised |
| Emulate your own tag | Use the phone-free copy |

### Offensive

| What it does | Effect |
|---|---|
| **Emulate** | The device *becomes* a card — open a door with no card in your hand |
| **Write** | Clone a card's contents onto a blank NTAG/MIFARE |
| **MIFARE key recovery** | Crack the sector keys of a card |
| **EMV reader** | Read public card data (PAN, expiry) from a contactless bank card |

### Legal, India

Cloning an **access card you own** is a grey area — the physical token is yours, the access right is
not always. Cloning **anyone else's** card is straightforwardly illegal (IT Act s.66C, identity
theft).

**Hard rule in this project: VAJRA will not help clone a government, transit or identity card.**
That includes UPSRTC/MST bus passes, metro cards and Aadhaar-linked tokens. Reading your own card to
see what it exposes is fine and useful. Copying it to ride free is theft.

### On the device

`NFC 13.56 MHz → Read Tag / Saved Dumps / Write / Emulate / MIFARE / EMV`

---

## 4. RFID 125 kHz — RDM6300

**Hardware:** a low-frequency reader. Reads EM4100-family tags — the flat blue keyfobs still used on
a huge number of Indian society gates and office doors.

### Defensive

| What you do | Why |
|---|---|
| **Read Tag** | Get the ID of your own fob — useful when you need a replacement |
| **Saved Tags** | Keep an ID record so a lost fob can be reissued |
| Know it is **read-only on this hardware** | The RDM6300 cannot write. Writing a T5577 needs different silicon |

### Offensive

| What it does | Effect |
|---|---|
| **Read** a fob at close range | Any 125 kHz fob waved near the coil is read |
| Combined with a writer module | Clone onto a T5577 blank |

### Legal, India

Same as NFC. **125 kHz fobs almost always carry only a UID and no authentication** — which means
anyone with a ₹300 reader can clone one. This is exactly why an increasing number of societies have
moved to MIFARE. If yours is still 125 kHz EM4100, treat it as a name badge, not a lock.

### On the device

`RFID 125 kHz → Read Tag / Saved Tags / Write T5577 / Emulate`

---

## 5. Infrared — 38 kHz

**Hardware:** an IR receiver module and a 940 nm emitter through a transistor.

### Defensive

| What you do | Why |
|---|---|
| **Record Remote** | Learn every button of your own AC/TV/fan before the remote dies |
| **Saved Remotes** | Replace five remotes with one device |
| **Universal Remote** | Check whether your AC has an IR service mode |

### Offensive

| What it does | Effect |
|---|---|
| **Bruteforce** | Blast every code in a protocol family at a TV — a classic prank, and a demonstration of how weak fixed IR codes are |
| Replay | Any recorded IR command, e.g. a hotel TV's power-off |

### Legal, India

Low risk. IR is line-of-sight, short range and physically contained. Still: pointing it at someone
else's property is a public-nuisance matter, not a radio offence.

### On the device

`Infrared → Universal Remote / Saved Remotes / Record Remote / Bruteforce`

---

## 6. Wi-Fi — the ESP32's own radio

**Hardware:** the ESP32-S3's built-in 2.4 GHz Wi-Fi. This is the one capability a Flipper Zero has
no hardware for at all.

### Defensive

| What you do | Why it protects you |
|---|---|
| **Scan APs** | Inventory every network visible from your own room — if there is one you do not recognise, it is worth understanding |
| **Deauther against your own AP** | Prove your own network is vulnerable to a 2-second client kick; the fix is 802.11w (PMF) |
| **Evil Portal for awareness training** | Show family/staff how convincing a fake login page looks, on your own equipment |
| **Packet Sniffer** | Capture and diagnose your own traffic — retries, channel congestion, rogue devices |
| **Wifite** | Audit your own WPA password by attempting a real capture. If it falls in minutes, change it |
| **Karma** | See which network names your own phone keeps shouting into the air |

### Offensive

| What it does | Effect |
|---|---|
| **Deauther** | Disconnects every client from a chosen AP — denial of service |
| **Evil Portal** | Runs a captive portal that harvests credentials typed by victims |
| **Karma** | Answers probe requests so devices auto-connect to you |
| **Packet Sniffer** | Captures unencrypted traffic on networks you can reach |
| **Wifite** | Automates handshake capture for offline password cracking |
| **Netcut / ARP flood** | Man-in-the-middle on a shared network |

### Legal, India

This is the **most legally exposed** part of the device.

- Deauthenticating a network you do not administer = **IT Act s.66** (computer-related offence)
- Running a portal to capture credentials = **IT Act s.66C/66D** (identity theft, cheating by
  personation)
- Sniffing traffic on a network you were not authorised to access = **s.66 unauthorised access**

**The line:** your router, your lab, your written authorisation. Anything else is a criminal act
with a paper trail — every packet has a MAC address on it.

### On the device

`Wi-Fi → Scan APs / Deauther / Evil Portal / Karma Attack / Packet Sniffer / Wifite / Netcut`

---

## 7. Bluetooth — BLE + classic

### Defensive

| What you do | Why |
|---|---|
| **BLE Scan** | Find every BLE device in range — including the tracker someone slipped into your bag |
| **AirTag Scan** | Specifically hunt for unknown trackers following you |
| **Check your own BLE devices** | See what your earbuds, band or lock is advertising |

### Offensive

| What it does | Effect |
|---|---|
| **Bad BLE** | Floods pairing pop-ups on nearby phones (Apple/Samsung/Windows spam) |
| **BLE HID** | Presents as a Bluetooth keyboard — keystroke injection with no cable |
| **AirTag Scan** | Can also locate someone else's tracker |

### Legal, India

BLE spam is nuisance-level; **BLE HID injection into a device you do not own is unauthorised access**
under the IT Act.

### On the device

`Bluetooth → BLE Scan / Bad BLE / BLE HID / AirTag Scan`

---

## 8. BadUSB — the wired attack surface

**Hardware:** the ESP32-S3's native USB. It presents itself as a keyboard or mouse — no driver, no
permission prompt, on any OS.

### Defensive

| What you do | Why |
|---|---|
| Understand that **any** USB port is a trust boundary | A ₹200 board can type faster than you can react |
| Test your own machines with a harmless script | See how fast an unattended laptop is compromised |
| Convince your organisation to lock USB ports | This is the cheapest real security win available |

### Offensive

| What it does | Effect |
|---|---|
| **Run Script** | Executes a Ducky-script — opens a terminal, downloads and runs a payload, in seconds |
| **Keyboard / Mouse HID** | Full control of the host while it is plugged in |

### Legal, India

Plugging this into a computer you do not own or administer is **unauthorised access, IT Act s.66**,
and if data is taken, s.66C. It is also trivially traceable to the device in your hand.

### On the device

`BadUSB → Run Script / Keyboard / Mouse / Edit Scripts`

---

## 9. iButton / 1-Wire

**Hardware:** the 1-Wire bus on GPIO 7 with a 4.7 kΩ pull-up. Reads DS1990A-style keys and RW1990
rewritable keys.

### Defensive

| What you do | Why |
|---|---|
| **Read** your own key | Get its ROM code — useful for reordering or re-registering |
| **Saved** | Keep a copy of the ROM code |
| **Write** to an RW1990 | Make a spare key for your own lock |

### Offensive

| What it does | Effect |
|---|---|
| **Read + Write** | Clones any RW1990 / DS1990 key in seconds |
| **Emulate** | Becomes the key — opens the lock with no physical key at all |

### Legal, India

Same reasoning as NFC. iButton locks (common on gates, server racks, utility cabinets) are extremely
weak — a clone takes under a minute. If you rely on one, the honest advice is to replace it.

### On the device

`iButton → Read / Saved / Write / Emulate`

---

## 10. Signal generator — Si5351A (VAJRA-only)

**Hardware:** a clock generator chip that outputs a genuine sine/square wave from **8 kHz to
160 MHz** on three outputs. Not a radio — a *reference source*.

### Defensive / engineering use

| What you do | Why |
|---|---|
| Feed a known signal into a radio you are repairing | Alignment and sensitivity checks without a ₹40,000 bench generator |
| Test whether a receiver actually works | If it hears a 145 MHz tone, the front end is alive |
| Clock source for other projects | Accurate 25 MHz reference, ±20–30 ppm |
| Calibrate a frequency counter | You know exactly what the output should be |

### Offensive

| What it does | Effect |
|---|---|
| Continuous carrier on a chosen frequency | **Interferes with any receiver tuned nearby** — effectively a narrow jammer |
| Sweep across a band | Blocks a wider slice of spectrum |

### Legal, India

This is a **transmitter**. Emitting a carrier on a licensed frequency (airband, emergency services,
mobile bands) is a serious offence under the Wireless Telegraphy Act, and interfering with aviation or
emergency communications is treated as endangering life.

**The line:** into a dummy load or into your own equipment, on a bench. Never into an antenna aimed
at anything.

### On the device

`Signal Gen → frequency / step / output` — plus, honestly, an RF source is the easiest way to cause
real-world harm with this device. Treat it with the most care.

---

## 11. Haptics and buzzer (VAJRA-only)

A vibration motor on GPIO 46 and a buzzer on GPIO 47. No security implication at all — this is purely
so the device feels like a tool rather than a breadboard. Flipper Zero has audio only; VAJRA has both.

---

## 12. Storage — microSD on GPIO 3

Every capture, dump and script lives on the card. **This is also the biggest privacy risk in the
device:** if VAJRA is lost or seized, the card is a complete log of everything you captured.

**Defensive habit:** keep the card encrypted, or wipe it after each session. A capture you did not
need is evidence you did not need.

---

## Capability summary

| Capability | Flipper Zero | VAJRA | Defensive value | Offensive value |
|---|---|---|---|---|
| Sub-GHz 300–928 | ✔ | ✔ | High | High |
| NFC 13.56 | ✔ | ✔ | High | High |
| RFID 125 kHz | ✔ | ✔ | Medium | High |
| Infrared | ✔ | ✔ | Medium | Low |
| iButton | ✔ | ✔ | Medium | High |
| BadUSB | ✔ | ✔ | High | High |
| **Wi-Fi** | ✖ | **✔** | **High** | **Very high** |
| **Bluetooth classic** | ✖ | **✔** | Medium | High |
| **Signal generator** | ✖ | **✔** | Medium | **High — most dangerous item on the board** |
| **Haptics** | ✖ | ✔ | — | — |
| microSD | ✔ | ✔ (GPIO 3) | — | — |
| Battery gauge | ✔ | ✔ (GPIO 48) | — | — |

---

## The one rule

Every capability above has a legal version and a criminal version. The difference is **whose property
it is.**

- Your gate, your fob, your card, your network, your laptop, your field → legal, useful, and the
  reason to build this.
- Anyone else's → a criminal offence in India, with a radio fingerprint and a MAC address attached.

VAJRA is a tool for understanding the wireless world you live in. It is not a licence to reach into
anyone else's.
