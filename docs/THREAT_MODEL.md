# VAJRA — threat model

**What a device like this can do if it lands in the wrong hands, and what actually stops it.**

Written from the attacker's side so the defence is specific. Everything below is at the level of
*what is possible and why* — enough to design against, not a walkthrough.

> The uncomfortable headline: **most of the systems people treat as security are not security.**
> A ₹5,000 handheld defeats them in under a minute. The rest of this document explains which ones,
> and what genuinely does hold.

---

## 1. Attack surface at a glance

| Target class | Realistic in the wild? | Effort | What stops it |
|---|---|---|---|
| Fixed-code gate / shutter remote | **Yes — trivial** | seconds | nothing, if it is fixed-code |
| Doorbell, fan, pump remotes | Yes — nuisance | seconds | nothing |
| 125 kHz access fob (EM4100) | **Yes — trivial** | minutes | nothing, if it is EM4100 |
| MIFARE Classic card with default keys | **Yes — trivial** | minutes | nothing |
| MIFARE DESFire / iCLASS SE | No | — | AES crypto holds |
| Wireless door/motion sensors feeding an alarm | **Yes — dangerous** | minutes | wired sensors, jam supervision |
| Wireless keyboard/mouse dongles (non-Bluetooth) | **Yes — dangerous** | minutes | Bluetooth LE with bonding, or wired |
| Unattended unlocked laptop | **Yes — highest value** | seconds | screen lock, USB port control |
| Wi-Fi with a weak WPA2 password | **Yes** | hours offline | WPA3, 20+ char passphrase |
| Wi-Fi with WPA2 + 20 char password | No | centuries | itself |
| Wi-Fi with WPA3-SAE | No | — | SAE holds |
| Public/college Wi-Fi login page | **Yes — most damaging** | one evening | never trust a captive portal |
| BLE smart lock with weak pairing | Sometimes | depends on lock | secure element, bonding |
| Car with rolling-code remote | Mostly no | hard | KeeLoq/rolling code |
| Car with aftermarket fixed-code remote | **Yes** | seconds | nothing |
| Bank card contactless read | Yes — data only | seconds | nothing; PAN is readable by design |
| Government / transit / NCMC card | **No** | — | crypto + online authorisation |
| Smart meter (865–867 MHz mesh) | No | — | encrypted, authenticated |

---

## 2. The nine things an attacker actually does

### 2.1 Walk through a gate they do not own

**The most common real attack, and the cheapest.**

Most Indian apartment gates, shop shutters, factory doors and farm gates use a remote built on a
fixed-code encoder (PT2262, EV1527, HT6P20 and clones). The remote sends the *same* code every
single press, forever. There is no counter, no nonce, nothing to expire.

An attacker standing outside the gate with a handheld that covers 300–928 MHz records one press,
stores it on an SD card, and replays it. The gate opens. The recording can be replayed tomorrow,
next month, or by someone the attacker sends the file to.

**What it looks like:** a person walking past the gate, phone-sized device in hand, no visible
action. Two seconds.

**What would stop it:** a rolling-code receiver (KeeLoq family) or an encrypted 433 MHz system, or
simply a mechanical lock that is not controlled by the remote.

---

### 2.2 Clone an access fob

A 125 kHz reader in the device pulls the ID out of an EM4100 fob in under a second — apartment
gates, gym lockers, college labs, parking barriers, canteen cards. The ID is not secret; it is
literally what the reader checks.

Even a read-only reader is enough: the attacker reads the ID and writes it to a blank T5577 key
with a ₹300 writer. The device does not need to be able to write for this attack to work.

**13.56 MHz is worse in one specific way.** MIFARE Classic was broken in 2008 and the tools are
mature. If the card uses a default or weak key — extremely common — the whole card can be dumped
and cloned onto a magic card in a few minutes.

**What would stop it:** MIFARE DESFire EV2/EV3, HID iCLASS SE, or anything with real mutual
authentication. Also: ask your building what card they use. If the answer is "MIFARE Classic", you
now know.

---

### 2.3 Blind the alarm before entering

This is the one people underestimate, and it is more dangerous than cloning a fob.

Cheap wireless alarm systems — the ones sold for homes and small shops — have door contacts, PIR
motion sensors and window sensors that report to a panel over 433 MHz. Most of those sensors are
fixed-code or weakly-protected, and most panels only raise an alarm when a sensor *tells them*
something happened.

Two ways to defeat it:

1. **Jam the sensor band.** A handheld transmitter held near the house blocks the sensor from
   reaching the panel. The panel sees "no news", not "trouble". The attacker then enters.
2. **Replay the "closed" message.** Capture the sensor's "door closed" frame, replay it after the
   door opens. The panel believes the door is still shut.

**What would stop it:** wired sensor loops, or a panel with **jam detection and supervision**
(most decent panels poll sensors and alarm when a sensor stops answering — cheap panels do not),
or a system that treats "sensor silent" as an alarm condition.

---

### 2.4 Type into a laptop that is not yours

BadUSB is the highest-value attack in this entire list, because it does not need the target to be
in range — it needs the target to be *unattended for four seconds*.

The device presents itself as a USB keyboard. Operating systems trust keyboards completely: a
keyboard is allowed to open a terminal, download a file, change a setting. No antivirus blocks a
keyboard.

A typical real-world sequence: plug into a laptop left on a desk in a co-working space or a college
lab while the owner is at lunch. A pre-written script runs. By the time the owner comes back, the
laptop has a new scheduled task, a set of saved browser passwords has been copied to a file, and the
device is gone from the port. The ESP32-S3 also has Wi-Fi — so the payload can exfiltrate to an
attacker laptop across the room instead of to a USB stick.

**What would stop it:** locking the screen when you leave, even for a minute. Disabling USB mass
storage and HID for unknown devices via endpoint policy. Physically locking the laptop. Never
leaving a machine logged in.

---

### 2.5 Become the Wi-Fi network

The most damaging Wi-Fi attack is not breaking encryption — it is not needing to.

An attacker sets the device up as a Wi-Fi access point with a name people already trust: the
college Wi-Fi name, the cafe name, "Free WiFi", the hotel name. A captive portal appears: *"Sign in
to continue."* People type their college ID, their email password, their phone number. The
credentials go to the attacker.

This works because the portal is exactly where people expect to type a password. There is no
technical exploit involved — it is a phishing page that looks like the real one, on a network they
chose to join.

**Related:** deauthenticating every client off a real AP and watching them reconnect to the fake
one. Or capturing a WPA2 handshake from a network with a weak password and cracking it offline —
a 8-character dictionary password falls in minutes, a 20-character passphrase never falls.

**What would stop it:** WPA3 (resists offline cracking and deauth with PMF), a long passphrase,
and — for the portal problem — *never typing a password into a login page that appeared by itself.*
Ask staff. Use a VPN. Prefer mobile data for anything sensitive.

---

### 2.6 Take over a keyboard and mouse without touching them

Wireless keyboards and mice that use a small USB dongle (not Bluetooth) usually talk an
unencrypted, unauthenticated 2.4 GHz protocol. The dongle accepts keystrokes from *anything* that
speaks the same protocol, not just its own keyboard.

A 2.4 GHz radio with a power amplifier can, in principle, inject keystrokes into such a machine from
across a room or through a wall, with the user sitting right there watching their own cursor move.

**What would stop it:** Bluetooth LE peripherals with proper bonding, or wired peripherals. In an
office that handles money, wired is not old-fashioned, it is correct.

**Note on this build:** the NRF24 PA+LNA module in the parts list is the same class of hardware.
Firmware support for injection is not part of VAJRA OS — but the hardware is capable, which is why
it belongs in a threat model rather than being waved away.

---

### 2.7 Track and harass

- **BLE scan** — every phone that advertises its presence is visible. Repeated passes build a
  pattern of who is where.
- **Probe sniffing** — phones broadcast the names of networks they remember. That list is a fairly
  good description of where the owner has been.
- **BLE spam** — a flood of pairing popups on every iPhone and Android in range. Annoying on its
  own; useful to an attacker as a distraction or to force a "connect" tap.
- **IR** — turning off a projector mid-presentation. Silly, until it is an exam hall or a shop
  display.

Individually these are nuisances. Together they are reconnaissance.

---

### 2.8 Sit outside a house and read the news

A passive listener at 300–928 MHz learns a great deal without transmitting anything:

- when the gate opens and closes (someone is home, or leaving)
- when the car arrives (car remotes)
- when the shop shutter goes up
- which sensors are alive and how often they report
- whether a key fob is present

None of that requires breaking anything. It is just listening to a band that is wide open.

---

### 2.9 Combine it

The device matters because it is **one object**. Cloning a fob, jamming a sensor, capturing a
gate code and typing into a laptop are four separate skills and four separate tools — until someone
puts them in one ₹5,000 pocket-sized case with a silent haptic motor and an SD card holding the
whole history.

A realistic night, start to finish:

```
22:40  Passive scan from the road. Gate remote captured (fixed code).
22:47  Wireless door sensor identified on 433 MHz. Its "closed" frame recorded.
23:05  Phone on the sofa; laptop logged in on the table, screen unlocked.
23:06  BadUSB payload runs. Browser credential store copied. Device removed.
23:12  Sensor band jammed while the gate replay is sent.
23:14  Door sensor replayed as "closed" the moment it opens.
23:15  Alarm panel is quiet. Entry takes forty seconds.
```

Every step above uses a capability that exists on this hardware today, at a range of tens of metres,
with no custom exploit code.

---

## 3. What it genuinely cannot do

This matters as much as the attack list, because overstating the threat is how people end up
ignoring real ones.

- **Break encrypted cards.** MIFARE DESFire, iCLASS SE, and government / transit / NCMC cards use
  AES with mutual authentication and, for anything that moves money, an online transaction the
  terminal verifies. Copying the card's memory does not produce a working credential.

  Two separate reasons, and they should not be mixed together:

  1. **The card's contents cannot be copied straight out of it.** DESFire and iCLASS protect their
     file data behind an authenticated session, and the authentication is a real AES or 3DES
     challenge-response — not a password on the wire. Recovering the key without having it requires
     power or EM side-channel work with a lab oscilloscope, which is a different class of equipment
     from a handheld.

     What *does* work on this hardware, and is implemented in `src/modules/vajra/vajra_nfc_crypto.cpp`:
     identifying the card (GetVersion), enumerating its applications, and testing whether it still
     accepts a **shipped default key**. Default keys are the actual weakness in most deployments, and
     that is what an owner needs told.

  2. **Cloning into a working credential is out of scope.** Reading a card, enumerating it, and
     auditing whether its keys are still the factory defaults is *in* scope and implemented —
     see `src/modules/vajra/vajra_nfc_crypto.cpp`. Producing a usable clone of a transit or
     government pass is not, regardless of how the maths goes.

  Be honest about the split. The audit exists precisely because a card that still accepts a shipped
  default key is cloneable by anyone, and the only way an owner discovers that is if someone they
  authorised checked it first.
- **Defeat rolling-code car remotes** in any practical way. Capturing the code is easy; using it is
  not, because the receiver moves on after one use.
- **Crack a good WPA2 password.** With a 20-character passphrase, offline cracking is not a
  realistic threat. The attack works on weak passwords, and weak passwords are common — that is the
  real lesson.
- **Bypass WPA3** or deauth a network with 802.11w (PMF) enabled.
- **Clone a modern immobiliser**, a smart meter, or an e-passport.
- **Work at range without being present.** Sub-GHz realistic range with a good antenna is tens to a
  hundred metres; Wi-Fi similar. The attacker is physically nearby, which means cameras, guards and
  neighbours are relevant.
- **Stay invisible.** Deauth frames are logged by every AP. BLE spam is a recognisable burst.
  A USB device plugged into a laptop is a physical event with a timestamp.

---

## 4. The defender's checklist

Fifteen things that cost little and remove most of the list above.

**Access control**
1. Ask what card your building uses. "MIFARE Classic" or "EM4100" = cloneable today.
2. Push for DESFire or iCLASS SE for anything that matters.
3. Treat a gate remote as a convenience, not a lock. Keep a mechanical lock.
4. Ask whether the gate receiver is rolling-code. If nobody knows, assume it is not.

**Alarm**
5. Prefer wired sensors.
6. If wireless, demand **jam detection and sensor supervision**. Ask the installer directly.
7. Test it: unplug a sensor's battery and see whether the panel complains. If it stays silent, you
   have no supervision.
8. Camera coverage on the gate and the door, recording, not just live view.

**Devices**
9. Lock the screen every time, even for a minute. This alone defeats BadUSB.
10. Disable USB HID/mass-storage for unknown devices, or physically lock the ports.
11. Wired keyboard and mouse wherever money moves.
12. Bluetooth peripherals with bonding, not generic 2.4 GHz dongles.

**Network**
13. WPA3 if supported; otherwise WPA2 with a 20+ character passphrase, WPS off.
14. Never type a password into a captive portal that appeared by itself. Confirm the network name
    with staff first.
15. Guest network for IoT, separate from anything with data on it.

**Habit**
16. If someone is loitering near your gate with a phone-sized device and no obvious reason, that is
    worth a second look — and a camera frame.

---

## 5. Why document this at all

A tool that can do these things exists whether or not anyone writes it down. The Flipper Zero has
sold hundreds of thousands of units; the same radios cost ₹1,500 on any Indian electronics site.

What changes the outcome is whether the people defending a gate, an office or a college network know
which of their systems are actually holding and which are decoration. That is the entire purpose of
this document.

**Read your own cards. Test your own network. Clone your own remotes. Nothing else.**
