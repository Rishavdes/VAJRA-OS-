# What to do with a dead Zebronics IP camera

A Zebronics IP camera that stopped working is not rubbish. It is **a free set of parts, and a
free lesson in why cameras are the softest thing on any network.**

Two completely different uses below. Read both before you open anything.

---

## Part 1 — the lesson (do this first, before you take it apart)

**A dead camera still answers.** This surprises people, and it is the most useful thing in this
document.

A Zebronics-style camera is three things in one plastic shell:

```
  lens + CMOS sensor  ──►  video chip (Hi3518 / GK7102 / XM510)
                                    │
                            SoC + Linux  ◄── this part rarely dies
                                    │
                              ethernet + Wi-Fi
```

When someone says "the camera stopped working", nine times out of ten it is the **sensor or the
IR board** — the cheap part. The **SoC, the ethernet PHY and the Wi-Fi chip are usually fine**,
and they are still running Linux, still holding an IP address, and still listening on ports.

### Check it with VAJRA, not with a laptop

1. Power the camera (12 V barrel jack, or PoE if the model supports it).
2. Put VAJRA on the same router.
3. **Combo → LAN recon.**

What you will see:

| Result | What it means |
|---|---|
| `192.168.1.x` with **rtsp** | the camera is alive and streaming. Nothing is wrong with it. |
| `192.168.1.x` with **telnet** but no rtsp | **the interesting one.** SoC alive, video chip or sensor dead. Its Linux is still running, unpatched, with default credentials. |
| `192.168.1.x` with **http** only | the web UI is up. Try logging in — the default is usually `admin` / `admin` or `admin` / `12345`. |
| nothing at all | the SoC is dead too. Go to Part 2. |

**Why this matters beyond your camera:** the second row is what every cheap IP camera in
India looks like when it dies, and those cameras are on shop, clinic and school networks right
now, still answering telnet with `root` / `vizxv`. That is a finding for any physical engagement,
and you can demonstrate it with a device the size of a phone.

> Do not leave a telnet-open camera on a network. Unplug it or update it. This is not a
> hypothetical — default-credential cameras are how most home botnets get built.

---

## Part 2 — the parts

Open the shell. A typical Zebronics/Zilog-style camera gives you **seven harvestable things**:

| Part | Looks like | Worth |
|---|---|---|
| **12 V 1 A adapter** | barrel jack | **₹150**. This is the single most useful piece — it powers your whole breadboard. |
| **Lens + CMOS sensor** | small square on a ribbon | free spare. Check the ribbon before binning it — the ribbon is what usually fails, not the sensor. |
| **IR LED board + LDR** | ring of LEDs around the lens | **exactly what VAJRA's IR mode needs.** 850 nm emitters and a light sensor. |
| **microSD slot** | | free slot; sometimes the card too |
| **Speaker + mic** | | audio out for a buzzer project, or a mic for the ESP32 ADC |
| **Reset button + tact switches** | | 5 spare buttons — VAJRA's five buttons could be these |
| **PoE magnetics / ethernet jack** | 8-pin RJ45 | free RJ45 sockets and a transformer, useful for any wiring project |

### What to do with the IR board

This is the one worth doing. The IR ring from a dead camera is **3.3 V or 5 V, current-limited
with its own resistors**, and it is already built to illuminate a room at night.

Wire it to VAJRA as an **IR blaster upgrade**:

```
VAJRA IR TX (GPIO 16) ──► 1 kΩ ──► 2N2222 base
                                     │
IR ring (+) ──► 5 V ────────────────►├──── IR ring (−) ──► GND
```

Then point it at a TV and use the existing **Infrared** menu. Range goes from "two metres,
straight line" to **"across the room, at an angle"** — which is what you actually need when you
are demonstrating a replay attack on a TV.

The **LDR** on the same board can go to an ADC pin, so VAJRA can tell whether the room is dark
before it fires — that is a two-line change and a much better demo.

### What NOT to bother with

| Part | Why not |
|---|---|
| the SoC board itself | flashing it needs a UART header and vendor firmware you will not find |
| the Wi-Fi module (if separate) | usually a soldered module, not reusable |
| the plastic shell | unless you want a case for the VAJRA build — actually, see below |

**Exception:** the shell. VAJRA at 240×320 with a 2.8" screen fits inside a camera shell almost
exactly, and a camera-shaped device on a desk raises no questions at all. Free case, and a
better one than a 3D print.

---

## The honest summary

**Will a dead Zebronics camera make VAJRA better?** Not much. It is not a radio, and it has no
parts VAJRA is missing.

**Should you still take it apart?** Yes, twice:

1. **Before** — put it on the network and watch VAJRA find it in LAN recon. That single result
   teaches more about why cameras are the weakest device in any building than any article.
2. **After** — the 12 V adapter and the IR ring are genuinely useful, and the shell is a free
   case.

The lesson is worth more than the parts, and the parts are worth ₹150.
