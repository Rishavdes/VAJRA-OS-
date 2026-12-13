# ✅ Pehla flash — SUCCESS (2026-12-12)

```
Uploading stub flasher...  Running stub flasher...  Stub flasher running.
Connected to ESP32-S3 on /dev/ttyUSB0
Chip type:          ESP32-S3 (QFN56) (revision v0.2)
Features:           Wi-Fi, BT 5 (LE), Dual Core + LP Core, 240MHz,
                    Embedded PSRAM 8MB (AP_3v3)
Writing bootloader.bin   at 0x00000000   Hash of data verified.
Writing partitions.bin   at 0x00008000   Hash of data verified.
Writing boot_app0.bin    at 0x0000e000   Hash of data verified.
Writing firmware.bin     at 0x00010000   Hash of data verified.
Hard resetting via RTS pin...
====================== [SUCCESS] Took 1582.33 seconds ======================
```

**Pehli baar board par apna firmware chala.** VAJRA ka pehla asli milestone.

---

## Jo cheezein iske saath confirm ho gayi

| # | Cheez | Proof |
|---|---|---|
| 1 | USB flash hota hai | CH340 `/dev/ttyUSB0` par stub upload hua |
| 2 | **Kali ka `/usr/bin/esptool` bug kaam ka nahi tha** | PlatformIO apna `tool-esptool 5.4.0` laaya, **stub chala** |
| 3 | 16 MB flash part par likha jaa sakta hai | 4 images, sab `Hash of data verified` |
| 4 | Board hard reset ke baad zinda rehta hai | `Hard resetting via RTS pin` |
| 5 | HDD par build ho sakta hai (NTFS) | `.pio/build` HDD par bana, koi permission error nahi |
| 6 | Toolchain poora install hua | 10 packages, sab `Unpacking 100%` |

**Sabse important:** Point 2. Puraane session mein `/usr/bin/esptool` ki
`stub_flasher_32s3.json` file gayab thi. **PlatformIO ne apna khud ka poora esptool
use kiya** — yaani wo problem **flash ke raaste mein kabhi aati hi nahi.**

---

## 🐛 Ek bug jo isi build mein pakda — meri ini mein

Build output ne bataya:

```
PLATFORM: Espressif 32 (9.0.0) > ESP32-S3-DevKitC-1-N8 (8 MB QD, No PSRAM)
HARDWARE: ESP32S3 240MHz, 320KB RAM, 8MB Flash
```

**Board N8 (8 MB, no PSRAM) maan liya gaya** — asli board **N16R8** hai.

**Wajah:** maine ini mein `board_build.flash_size = 16MB` likha tha. **Sahi option
`board_upload.flash_size` hai** — `board_build.flash_size` **chup-chaap ignore**
ho jata hai.

**Fix ho gaya** (`test/led_scan/platformio.ini`):

```ini
board_upload.flash_size = 16MB      ; <-- sahi naam
board_build.flash_mode  = qio
board_build.arduino.memory_type = qio_opi
```

**Asar:** monitor mein `Flash : 8 MB` / `PSRAM : 0 MB` print ho sakta hai. **Ye
board kharab nahi hai** — sirf compile setting. **VAJRA OS ka apna env pehle se
sahi hai** (`board = esp32s3`, `board_upload.flash_size = 16MB`, `custom_16Mb.csv`,
`qio_opi`), toh **VAJRA build par ye bug nahi hai.**

---

## ⚠️ udev rules (ek baar, warning thi)

```
Warning! Please install `99-platformio-udev.rules`.
```

```bash
curl -fsSL https://raw.githubusercontent.com/platformio/platformio-core/develop/platformio/assets/system/99-platformio-udev.rules \
  | sudo tee /etc/udev/rules.d/99-platformio-udev.rules
sudo udevadm control --reload-rules && sudo udevadm trigger
```

Bina iske bhi flash hua (kuch boards par permission error deta hai), par install
kar lena behtar — board disconnect/reconnect par port naam badal sakta hai.

---

## Ab kya — monitor kholo, LED dekho

```bash
pio device monitor
```

Band karne ke liye **`Ctrl + ]`**

### Screen par kya aayega

```
========================================================
 VAJRA  --  onboard LED identification
 Watch the board. Nothing else matters right now.
========================================================
Chip     : ESP32-S3  rev 2
Cores    : 2   CPU 240 MHz
Flash    : 8 MB          <-- ini bug ka asar (board par 16 MB hai)
PSRAM    : 0 MB          <-- ini bug ka asar
SDK      : v4.4.x
--------------------------------------------------------

### PART A -- single-colour LEDs

>>> GPIO 40 : HIGH now, watch the board (2 s)
>>> GPIO 41 : HIGH now, watch the board (2 s)
>>> GPIO 42 : HIGH now, watch the board (2 s)

### PART B -- addressable RGB LED

>>> RGB candidate GPIO 48 : red, green, blue (2 s each)
```

### Board par kya dekhna hai

| Screen par | Board par kya hua | Likho |
|---|---|---|
| `GPIO 40 : HIGH` | kaunsi LED jali? | `40 = ______` |
| `GPIO 41 : HIGH` | kaunsi? | `41 = ______` |
| `GPIO 42 : HIGH` | kaunsi? | `42 = ______` |
| `RGB candidate 48` | red→green→blue dikha? | `48 = haan / nahi` |

**Jo LED na jale — usko `none` likho.** Ye bhi utna hi important hai.

---

## Iske baad decision

| Jo mila | Matlab | Aage |
|---|---|---|
| `48 = haan` | RGB = GPIO 48 | **NRF24 CE (GPIO 48) ko move karna padega** — 2 option dunga |
| `48 = nahi` | RGB kahin aur / hardware | NRF24 plan **jaisa hai waisa chalega** |
| `40/41/42` mein se koi na jale | sheet galat hai | LED map dobara banayega (38, 47 try) |

**Stage 1 (TFT) ko isse farq nahi** — wo 15/16/11/12/13 par hai, in sab se alag.

---

## Aaj ka scorecard

| # | Cheez | Status |
|---|---|---|
| 1 | Board ON | ✅ |
| 2 | USB data | ✅ |
| 3 | Chip + flash identify | ✅ |
| 4 | Toolchain (Kali + HDD) | ✅ |
| 5 | **Pehla firmware flash** | ✅ |
| 6 | LED map | ⏳ monitor se |
| 7 | TFT | ⏭ next |
| 8 | VAJRA OS | ⏭ next |


---

## Flash ke baad ek aur proof — factory rainbow GAYAB hona chahiye

Humne board par apna firmware likh diya, **jo pehle se tha wo mit gaya.**

| Kya dekho | Matlab |
|---|---|
| Pehle wala **rainbow ab nahi dikh raha** | ✅ Flash **asli mein hua** — R/O region bhi overwrite ho gaya |
| Rainbow **ab bhi wahi chal raha hai** | ⚠️ board reset nahi hua, ya doosra chip — batao |

**Ye sabse simple proof hai ki flash kaam kiya.**

---

## Log mein 2 chhoti galtiyan (aur unka fix)

### 1. `Could not exclusively lock port /dev/ttyUSB0`

```
UserSideException: [Errno 11] Could not exclusively lock port /dev/ttyUSB0
```

Port kisi aur process ne pakad rakha hai. Dekho aur band karo:

```bash
sudo lsof /dev/ttyUSB0
sudo kill <PID>              # jo dikhe
sudo systemctl stop ModemManager    # agar ModemManager ho
```

Ya seedha port specify karke:

```bash
pio device monitor --port /dev/ttyUSB0 --baud 115200
```

### 2. `zsh: bad pattern: [200~curl`

```
zsh: bad pattern: [200~curl
```

Ye **bracketed paste** ka escape code hai (`\e[200~`) jo paste ke saath chala gaya.
**Command galat nahi thi — paste ka tareeka.** 

Fix: command **haath se type karo**, ya terminal mein **`Ctrl+Shift+V`** se paste karo
(plain `Ctrl+V` nahi).

---

## v2 sketch — blink count se pehchan

v1 serial par likhta tha, par **us waqt screen dekhna padta tha.** v2 mein
**board khud bata deta hai** — blink ki ginti = GPIO ka naam.

| Pattern | Matlab |
|---|---|
| **1 slow blink** | **GPIO 40** |
| **2 slow blinks** | **GPIO 41** |
| **3 slow blinks** | **GPIO 42** |
| **1 RED flash** | **RGB GPIO 48** |
| **2 RED flashes** | **RGB GPIO 38** |
| **3 RED flashes** | **RGB GPIO 47** |

Phir **8 second rest**, aur dobara. **Screen ki zarurat hi nahi.**

```bash
cd "/run/media/hacker/New Volume/vajra/VAJRA-OS-"
git pull
cd test/led_scan
pio run -t upload
```

Ab build **1–2 min** (sab compile ho chuka hai).

**Aur monitor ki bhi zarurat nahi** — bas board dekho, blinks gino.
