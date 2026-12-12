# VAJRA — agla step: PlatformIO + LED scan

Wall #1 CLOSED. Board confirmed:

| Cheez | Value |
|---|---|
| Chip | ESP32-S3 QFN56 **rev v0.2** |
| Flash | **16 MB** (manuf 46, device 4018) |
| PSRAM | **8 MB** = N16R8 |
| Crystal | 40 MHz |
| Port | `/dev/ttyUSB0` (CH340 `1a86:7523`) |
| MAC | `b8:1f:3f:db:34:3c` |

---

## Step 1 — PlatformIO (Kali)

```bash
sudo apt install -y pipx
pipx install platformio
pipx ensurepath
```

**Naya terminal kholo** (zaroori), phir:

```bash
which pio
pio --version
```

`~/.local/bin/pio` dikhna chahiye.

> **`esptool` ko fix karne ki zarurat NAHI.** PlatformIO apna khud ka poora
> esptool laata hai, stub files ke saath. `/usr/bin/esptool` ki
> `FileNotFoundError` flash mein rukawat nahi banegi.

---

## Step 2 — LED scan project

Repo mein ready hai: `test/led_scan/`

```bash
cd ~
git clone https://github.com/Rishavdes/VAJRA-OS-.git
cd VAJRA-OS-/test/led_scan
pio run -t upload
```

**Pehli baar 5–10 min** (toolchain download ~500 MB). Ek baar hi.

### Agar `pio run` mein permission error aaye

```bash
sudo chmod 666 /dev/ttyUSB0
```

Ya (permanent):

```bash
sudo usermod -aG dialout $USER   # phir logout/login
```

### Agar upload fail ho (`Connecting...` par atke)

**`BOOT` dabao → `RESET` dabao → `BOOT` chhodo** → `pio run -t upload` dobara.

---

## Step 3 — Serial monitor

```bash
pio device monitor
```

Band karne ke liye: **`Ctrl + ]`**

---

## Kya dekho

### Part A — single-colour LED
Screen par aayega `>>> GPIO 40 : HIGH now, watch the board (2 s)`
**Board par dekho kaunsi LED jali.**

### Part B — RGB LED
`>>> RGB candidate GPIO 48 : red, green, blue`
**Board par dekho rang badla.**

| Screen | Board par kya hua | Matlab |
|---|---|---|
| `GPIO 40 : HIGH` | ek LED jali | **GPIO 40 = wahi LED** |
| `GPIO 41 : HIGH` | ek LED jali | **GPIO 41 = wahi LED** |
| `GPIO 42 : HIGH` | ek LED jali | **GPIO 42 = wahi LED** |
| `RGB candidate 48` | **red → green → blue** | **RGB = GPIO 48 CONFIRMED** |
| `RGB candidate 48` | kuch nahi | 38 try karega, phir 47 |

---

## Isse 3 sawaalon ka jawab milega

1. **6 LED ka sach** — 3 controllable + PWR + CHRG + RGB = 6 ✅ (theory test hogi)
2. **"Rainbow" LED = GPIO 48 hai ya nahi** → `NRF24_CE` conflict solve
3. **Board ka PSRAM sach mein use ho raha hai ya nahi** (print hoga)

---

## Expected serial output (shuru ka)

```
========================================================
 VAJRA  --  onboard LED identification
 Watch the board. Nothing else matters right now.
========================================================
Chip     : ESP32-S3  rev 2
Cores    : 2   CPU 240 MHz
Flash    : 16 MB
PSRAM    : 8 MB
SDK      : v4.4.x
--------------------------------------------------------

### PART A -- single-colour LEDs

>>> GPIO 40 : HIGH now, watch the board (2 s)
```

**Agar `Flash : 16 MB` aur `PSRAM : 8 MB` print hua = board ki poori spec confirm.** ✅

**Agar `PSRAM : 0 MB` aaya** → `memory_type` setting galat hai, mujhe batao (fix ek line ka hai).

---

## Uske baad — TFT

LED scan pass hone ke baad TFT:
- `VCC` → board ka **`3V3`** (⚠️ **5V nahi**)
- `GND` → `GND`
- Baaki pins main us waqt dunga, jab LED scan ka result aa jaye

**Ek cheez ek baar.** Yahi 0-error ka tareeka hai.
