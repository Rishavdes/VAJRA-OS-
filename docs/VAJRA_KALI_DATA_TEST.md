# VAJRA — Kali Linux se board ka data connection test

Aap Kali use karte ho, aur cable original data cable hai. **Device Manager ki
zarurat nahi** — Linux terminal se seedha pata chal jata hai, aur **Windows se
behtar** pata chalta hai.

**Ye file sirf ek kaam karti hai:** proof karna ki board **data** bhej-raha hai,
sirf power nahi.

---

## 0. Pehle: LED se kya pata chala, aur kya nahi

| LED jalna | COM/tty dikhna |
|---|---|
| **POWER** aa raha hai ✅ | **DATA** aa raha hai ✅ |

Aapki LED jal rahi hai → power confirm. **Ab data check karna hai.**

---

## 1. Test A — port dikhta hai ya nahi (30 second)

### Step 1 — cable lagane se PEHLE ye chalao

```bash
ls /dev/ttyUSB* /dev/ttyACM* 2>/dev/null
```

Jo dikhe note kar lo (kuch bhi na dikhe to khaali).

### Step 2 — ek terminal mein ye chalao (ye chalta rahega)

```bash
sudo dmesg -w
```

### Step 3 — **ab USB cable lagao** aur dmesg wale terminal mein dekho

Achhi khabar aisi dikhti hai (kahin bhi `ttyUSB` ya `ttyACM`):

```
usb 1-2: new full-speed USB device number 5 using xhci_hcd
usb 1-2: New USB device found, idVendor=1a86, idProduct=7523
ch341-uart converter now attached to ttyUSB0        <-- ✅ YE
```

ya native USB ke liye:

```
usb 1-2: new full-speed USB device number 6
cdc_acm 1-2:1.0: ttyACM0: USB ACM device            <-- ✅ YE
```

### Step 4 — ab port check karo

```bash
ls -l /dev/ttyUSB* /dev/ttyACM*
lsusb
```

**`lsusb` mein ye ID dikhe to chip pehchano:**

| `idVendor:idProduct` | Chip | Port |
|---|---|---|
| `1a86:7523` | CH340 | `/dev/ttyUSB0` |
| `1a86:55d4` | CH9102 / CH343 | `/dev/ttyUSB0` |
| `10c4:ea60` | CP210x | `/dev/ttyUSB0` |
| `303a:1001` | **Espressif native USB JTAG** | `/dev/ttyACM0` |
| `303a:4001` | Espressif USB CDC | `/dev/ttyACM0` |

**Koi bhi ID mile jisme `303a` ho = board ka apna USB = best case.**

---

## 2. Test B — **asli proof** (esptool) — yahi sabse pakka hai

Port dikhna = "device attach hua". **Port se baat ho rahi hai** = asli proof.

```bash
pip install --user esptool
```

Naya terminal (asli, `Ctrl+C` se dmesg band karo):

```bash
esptool.py --chip esp32s3 -p /dev/ttyACM0 chip_id
```

`/dev/ttyUSB0` ho to wahi daalo:

```bash
esptool.py --chip esp32s3 -p /dev/ttyUSB0 chip_id
```

### ✅ Pass — aisa output aayega

```
esptool.py v4.x
Serial port /dev/ttyACM0
Connecting....
Detecting chip type... ESP32-S3
Chip is ESP32-S3 (QFN56) (revision v0.2)
Features: WiFi, BLE, Embedded PSRAM 8MB (AP_3v3)
Crystal is 40MHz
MAC: xx:xx:xx:xx:xx:xx
Uploading stub...
Stub running...
Chip type:          ESP32-S3 (QFN56)
Chip revision:      v0.2
Flash size:         16MB
```

**`Flash size: 16MB` dikha = board 100% sahi hai, data 100% chal raha hai.** 🎉
**Wall #1 CLOSED.**

### ❌ Fail — 3 galtiyan aati hain, har ek ka ilaaj

| Error | Matlab | Ilaaj |
|---|---|---|
| `Permission denied: '/dev/ttyACM0'` | aap `dialout` group mein nahi | neeche §3 |
| `Failed to connect ... Wrong boot mode detected` | chip bootloader par nahi | `BOOT` dabao → `RESET` dabao → `BOOT` chhodo → dobara |
| `could not open port` / port gayab | koi doosra process pakad raha hai | neeche §4 (`brltty`!) |

---

## 3. Permission — Kali par ye zaroori hai

```bash
sudo usermod -aG dialout $USER
```

**Ye command ke baad log out karke wapas login karo** (ya reboot).
Bina logout ke group nahi lagta.

Jaldi test karna ho to (temporary):

```bash
sudo chmod 666 /dev/ttyACM0
```

---

## 4. ⚠️ Kali ka ek khaas bug — `brltty`

**Debian/Kali par ek blind-support package `brltty` USB-serial chips (CH340,
CP210x) ko "braille display" samajh ke pakad leta hai.**
Result: **port 2 second dikhta hai, phir gayab ho jata hai.**

**Check:**
```bash
dmesg | grep -i brltty
```

Agar `brltty` dikhe aur `ch341` disconnect ho raha ho → **yahi problem hai**:

```bash
sudo apt remove brltty
sudo udevadm control --reload-rules
sudo udevadm trigger
```

Phir cable nikaal ke dobara lagao.

---

## 5. Ek aur cheez jo port pakad sakti hai

```bash
sudo lsof /dev/ttyACM0
```

Kuch dikhe (jaise `ModemManager`, ya aapka purana serial monitor) → band karo:

```bash
sudo systemctl stop ModemManager     # agar ModemManager dikhe
```

---

## 6. PlatformIO ke liye udev rules (Kali par must)

Arduino IDE ke bajaye **PlatformIO** behtar hai (VAJRA ka firmware PlatformIO se
banta hai). Uske liye ye ek baar chalao:

```bash
curl -fsSL https://raw.githubusercontent.com/platformio/platformio-core/develop/platformio/assets/system/99-platformio-udev.rules \
  | sudo tee /etc/udev/rules.d/99-platformio-udev.rules

sudo udevadm control --reload-rules
sudo udevadm trigger

sudo usermod -aG dialout $USER
sudo usermod -aG plugdev $USER
```

**Log out → login.** Phir:

```bash
pip install --user platformio
~/.local/bin/pio --version
```

---

## 7. Board par 6 LED hain — ye note kar liya

Aapne bataya board par **6 LED** hain (main pehle 3 likh raha tha —
Edgehax ki pinout sheet par sirf 3 likhi hain: `40` orange, `41` white,
`42` green).

**6 LED ki sabse sambhavit list** (hypothesis, confirm karna baaki):

| # | LED | Kaam | GPIO |
|---|---|---|---|
| 1 | **PWR** | power aayi = hamesha ON | — (fixed) |
| 2 | **CHRG/STAT** | charging status | — (charger IC se) |
| 3 | **Orange** | user LED | 40 |
| 4 | **White** | user LED | 41 |
| 5 | **Green** | user LED | 42 |
| 6 | **RGB (WS2812)** | rang badalne wala — "rainbow" | **48** (aksar) |

**Aapka "rainbow" wala LED = #6 (WS2812)** — yahi theory sabse fit baithti hai.

**Confirm kaise karenge:** `esptool` chal jaye, phir hum ek chhota code daalenge
jo **40, 41, 42, 48** ko ek-ek karke toggle karega. Jo LED badle, uska number
pata chal jayega. **Guess nahi — test.**

**Stage 2 par asar:** agar RGB = GPIO 48, to `NRF24_CE` ko doosra pin dena
padega. Wo trade-off Stage 2 se pehle solve karenge. Stage 1 ko farq nahi.

---

## 8. Aaj ka target — 3 command

```bash
# 1. cable lagane se pehle
ls /dev/ttyUSB* /dev/ttyACM* 2>/dev/null

# 2. dmesg watch (alag terminal)
sudo dmesg -w

# 3. cable lagao, phir:
ls -l /dev/ttyACM* /dev/ttyUSB* ; lsusb
```

Uske baad:

```bash
esptool.py --chip esp32s3 -p /dev/ttyACM0 chip_id
```

**Jo bhi output aaye, wo bhej do.** Us ek output se pata chal jayega:
- board data bhej raha hai ya nahi
- kaunsa port use karna hai
- flash sach mein 16MB hai ya nahi
- chip revision kya hai

**Uske baad Wall #1 CLOSED, aur hum software (Wall #2) par jaate hain.**
