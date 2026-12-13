# VAJRA OS apne ESP32 par — kaise install karenge

**Seedha jawab: haan.** Repo mein `vajra-s3` naami board env pehle se maujood hai,
aur root folder se **ek command** se poora firmware banta aur flash hota hai.

```
[env]
default_envs = vajra-s3        <-- root platformio.ini
```

```
boards/vajra-s3/vajra-s3.ini   <-- board config
boards/vajra-s3/interface.cpp  <-- pin map (single source of truth)
```

---

## Command (jab wiring ho jaye)

```bash
cd "/run/media/hacker/New Volume/vajra/VAJRA-OS-"
pio run -t upload
```

`pio run` **apne aap** `env:vajra-s3` chunta hai (`default_envs` mein set hai).
Alag `-e` dene ki zarurat nahi — par de sakte ho:

```bash
pio run -e vajra-s3 -t upload
```

**Pehli baar build 10–25 min** (HDD slow + 58 MB ka repo + poora Bruce fork).

---

## ⚠️ 5 cheezein jo flash se pehle jaanni chahiye

### 1. Display blank rahega jab tak TFT na lage
Firmware mein TFT pins fixed hain (`interface.cpp` / `vajra-s3.ini`):

| Signal | GPIO |
|---|---|
| MOSI | 11 |
| SCLK | 12 |
| MISO | 13 |
| **CS** | **15** |
| **DC** | **16** |
| RST | 3V3 (tied, `-1`) |
| BL | 3V3 (tied, `-1`) |

Agar TFT nahi laga to board **boot hoga par screen kaali** rahegi — **ye fail nahi hai.**

### 2. Serial **native USB port** par jayega (CH340 par nahi!)
`vajra-s3.ini` mein hai:

```
-D ARDUINO_USB_CDC_ON_BOOT=1
-D ARDUINO_USB_MODE=1
```

**Matlab:** VAJRA firmware ka serial output **doosre** USB-C port (native) se aayega.
CH340 wala `/dev/ttyUSB0` **chup** ho jayega.

| Kaam | Kaunsa port |
|---|---|
| **Flash** | CH340 (`/dev/ttyUSB0`) — jo abhi laga hai |
| **VAJRA ka serial / commands** | **Native USB** (doosra port) → `/dev/ttyACM0` |

> **Isliye VAJRA flash karne ke baad cable doosre port mein lagana padega** serial
> dekhne ke liye. Ye normal hai, galti nahi.

### 3. 16 MB partition table use hota hai
```
board_build.partitions = custom_16Mb.csv
board_upload.flash_size = 16MB
board_build.arduino.memory_type = qio_opi
```
Aapke board ne `Detected flash size: 16MB` bataya — **match perfect.** ✅

### 4. **NRF24 CE = GPIO 48** hai — aur yahi LED scan ka sawaal hai
`interface.cpp` ke mutabiq:

| Module | Pin |
|---|---|
| NRF24 | CS **47**, **CE 48** |
| CC1101 | CS **10**, GDO0 **21** |
| LoRa SX1278 | CS **3**, DIO0 **6** |
| PN532 | I2C (`SDA 8 / SCL 18`), addr `0x24` |
| Si5351 | I2C `0x60` |
| TFT | CS **15**, DC **16** |

**Agar aapke board ka rainbow LED GPIO 48 par hai, to NRF24 lagane par LED
random rang dikhayegi.** LED scan exactly yahi batayega. **Flash se koi asar nahi** —
bas NRF24 lagaane se pehle faisla karna hai.

### 5. Ye firmware **poora hai** — 58 MB repo, 2500+ files
Bruce fork + VAJRA additions. Isme WiFi, BLE, Sub-GHz, NFC, IR, BadUSB — sab
compile hota hai. **HDD par 1 GB build folder** banega.

---

## Flash ke baad kya hoga

| Cheez | Expect |
|---|---|
| Board boot | ✅ (LEDs jalti rahengi) |
| TFT | screen — agar TFT nahi laga to kaali |
| Serial | native USB port par `/dev/ttyACM0` |
| Buttons | **nahi chalenge** jab tak 5 buttons na lage (GPIO 38–42) |
| Radios | **nahi chalenge** jab tak modules na lage |

Yaani **firmware flash karna safe hai**, par **device sirf wiring ke baad kaam karega**.

---

## Recommended order (0-error ke liye)

| # | Step | Kyun |
|---|---|---|
| 1 | **LED scan** (abhi chal raha hai) | 6 LED ka sach + GPIO 48 confirm |
| 2 | **TFT wiring** (3.3V!) | display = pehla visible proof |
| 3 | **VAJRA flash** | logo screen par dikhega |
| 4 | Buttons (5) | navigation |
| 5 | Radios (CC1101, NRF24, PN532, Si5351) | features |

**Har step ke baad ek test.** Ek saath sab kuch nahi — warna pata nahi chalega
kya toota.

---

## Agar flash fail ho

| Error | Ilaaj |
|---|---|
| `Failed to connect` | `BOOT` dabao → `RESET` dabao → `BOOT` chhodo |
| `Permission denied /dev/ttyUSB0` | `sudo chmod 666 /dev/ttyUSB0` |
| `No space left` | `df -h "$PLATFORMIO_CORE_DIR"` — HDD 11 GB |
| `region 'iram0_0_seg' overflowed` | kuch flag zyada hai — mujhe output bhejo |

---

## Ek line mein

**Haan — VAJRA OS aapke board par install ho sakta hai, aur repo uske liye taiyaar
hai.** Bas display aur buttons ka wiring pehle karna behtar hai, warna flash hoga
par screen kaali rahegi aur lagega kuch fail hua.
