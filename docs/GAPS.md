# What VAJRA deliberately does not implement — and why

An honest list, kept so nobody discovers a limit by planning around a feature that is not
there. Every line is either **"outside what this project will build"** or **"not written
yet, and here is exactly what it would take"**. Nothing here is obscured.

---

## 1. Refused: not a capability gap, a scope decision

| Not implemented | Reality check | Why |
|---|---|---|
| Cloning a payment card (EMV) | Cannot be done on this hardware — AES with issuer keys and online authorisation | Reading a stranger's card is not a service |
| Cloning a transit / NCMC / government pass | Cannot be done — cryptographic, centrally authorised, no static value on the card | Same |
| Producing a working clone of a card the assessor was not given permission to reproduce | — | See [`ENGAGEMENT.md`](ENGAGEMENT.md) |

These are listed first because **none of them are "hard"**. They are impossible on a
handheld, and no amount of code changes that. A tool that claimed otherwise is lying.

---

## 2. Not written yet: real gaps, with the work required

### 2.1 Crypto1 key recovery (MFKey32v2 / hardnested)

**What it would add:** reading a MIFARE Classic sector whose key the client has lost, so a
forgotten-key card can still be audited instead of written off.

**Why it is missing:** the solver needs a correct 48-bit bisection over the Crypto1 state
space. `src/modules/rfid/crypto1.h` (from Bruce) provides the primitives, but the solver
itself is a few hundred lines of subtle bit-twiddling with a real risk of returning a wrong
key that silently corrupts a client card. **A wrong solver is worse than no solver.**

**What it would take:** port MFKey32v2 from Proxmark3, validate against known key/nonce
vectors, and run the nonce *collection* path through the PN532's `InAutoPoll`. Note the
PN532 cannot do hardnested — the second-order nonce collection needs an MFRC522-class reader
sending raw frames, which this board does not have.

**Status:** not implemented. `writeDump` skips sectors whose key is unknown, and the report
says so explicitly.

---

### 2.2 DESFire file-level operations

`vajra_nfc_crypto.cpp` can identify a DESFire card, enumerate its applications, and audit
whether a default key works. It cannot read *file contents* — those sit behind an
authenticated session with EV2 session-key derivation (AES-CMAC over the crypto, an updated
IV, MAC on every frame).

**What it would take:** the full EV2 authenticated session: session key derivation, command
MACing, response MAC verification, and an encrypted framing layer. Roughly 600 lines with
mbedtls doing the AES. It must only run **after** a successful authentication, which means
the client has supplied the key.

**Status:** not implemented. This is the biggest honest gap in the card tooling.

---

### 2.3 ISO 15693 write

Inventory and block read are implemented. Writing to a vicinity card (iCLASS, ICODE) is not.

**Why:** writing to an iCLASS SE credential is not meaningful — the application layer
authenticates. Writing to a legacy iCLASS or ICODE tag is possible, but the demand for it is
close to zero next to the risk of bricking a client's badge.

**Status:** deliberately not implemented.

---

### 2.4 Rolling-code car remotes

**Why it is missing:** there is nothing to build. Capturing is trivial; **using** a captured
code requires the receiver to have not advanced, which is the entire point of a rolling-code
design. KeeLoq-family recovery exists academically, needs many observed pairs from the same
remote, and is a research project, not a menu entry.

**Status:** not a gap. This is a correctly-secured system. Say so in the report.

---

### 2.5 Long-range Sub-GHz

**Why:** physics. At 433 MHz with +20 dBm and a real antenna, useful range is tens to low
hundreds of metres. Any claim of "kilometres" on a Sub-GHz replay is a claim about listening,
not about controlling a receiver.

**Status:** not a gap. Report it honestly so a client is not sold a false threat.

---

## 3. Things that ARE implemented

So the list above is not mistaken for the whole picture:

- Sub-GHz 300–928 MHz record / replay / brute force / spectrum
- NFC: UID read, MIFARE Classic read-write-emulate, DESFire identify + default-key audit
- 125 kHz EM4100 read
- IR learn / replay / brute force
- Wi-Fi: scan, deauth, handshake capture, evil portal, karma, sniffer, netcut
- BLE scan / spam / HID
- BadUSB
- iButton read / write / emulate
- MIFARE Classic sector dump and restore onto a UID-changeable blank, with consent guards

---

## 4. How to read this list

If a capability is in section 1, asking for it again will not produce it — it is not a matter
of effort.

If it is in section 2, it is real work that has not been done yet, and the entry says what
the work is. That is a different thing from a refusal, and it should not be described as one.
