# VAJRA — 219 GB kahan gaya? (aur 8 GB kaise khaali karein)

Aapka `df -h /`:

```
Filesystem      Size  Used Avail Use% Mounted on
/dev/sda2       233G  219G  2.2G 100% /
```

## Iska saaf matlab

| Baat | Sach |
|---|---|
| Disk | 233 GB |
| **Bhar gaya** | 219 GB (**94%**) |
| Bacha | **2.2 GB** |
| PlatformIO ko chahiye | **~2 GB, par extract ke waqt ~4 GB** |

**2.2 GB kaafi nahi hai.** Toolchain extract karte waqt download + unpack
**dono saath** disk par hote hain — isliye **4–5 GB free chahiye**, warna wahi
`No space left on device` dobara aayega.

---

## Step 1 — dhoondho 219 GB kahan hai (2 command)

```bash
sudo du -xh --max-depth=1 / 2>/dev/null | sort -h | tail -15
```

```bash
du -xh --max-depth=1 ~ 2>/dev/null | sort -h | tail -15
```

**`-x` ka matlab:** doosre filesystem (jaise USB, network mount) skip karo —
warna scan ghanton chalega.

**Jo sabse bade dikhein, unhe neeche wali table se match karo:**

| Path | Kya hota hai | Safe delete? |
|---|---|---|
| `/swapfile` | aapne banaya tha (swap) | ✅ **haan** (neeche dekho) |
| `~/.platformio` | adhoora install | ✅ haan |
| `/var/lib/docker` | docker images/containers | ⚠️ `docker system prune -a` se |
| `/var/lib/libvirt` | **VM disk images** | ⚠️ sirf purani VM |
| `~/Downloads` | downloads | ✅ haan (dekh ke) |
| `~/.cache` | browser/cache | ✅ haan |
| `/var/log` | logs | ✅ vacuum |
| `/var/cache/apt` | apt cache | ✅ `apt clean` |
| `~/VAJRA-OS-/releases` | prebuilt firmware | ✅ haan (git se wapas) |

---

## Step 2 — swapfile check (aapne shuru mein banaya tha)

```bash
swapon --show
ls -lh /swapfile 2>/dev/null
```

Agar `/swapfile` dikhe:

```bash
sudo swapoff /swapfile
sudo rm /swapfile
```

**Kyun safe hai:** swap disk par ek file hai jo RAM jaisa kaam karta hai.
Aapka kaam **compile** hai — usme RAM bhi chahiye aur **disk bhi**. Disk full
hone par swap ka faayda **zero**, ulta **2–8 GB khaata hai**. Baad mein
`fallocate -l 2G /swapfile` se wapas bana sakte ho.

**Ye aapka sabse bada single win ho sakta hai.**

---

## Step 3 — sabse pehle ye 5 command (safe, turant)

```bash
# 1. swapfile
sudo swapoff /swapfile 2>/dev/null; sudo rm -f /swapfile

# 2. apt cache + purane kernel
sudo apt clean
sudo apt autoremove --purge -y

# 3. logs
sudo journalctl --vacuum-size=100M

# 4. adhoora PlatformIO
rm -rf ~/.platformio/packages ~/.platformio/.cache

# 5. repo ki badi files
rm -rf ~/VAJRA-OS-/releases
```

Phir check:

```bash
df -h /
```

**Target: `Avail` ≥ 5 GB**

---

## Step 4 — agar phir bhi 5 GB na mile

### (a) Docker — Kali par common

```bash
docker system df          # kitna hai
docker system prune -a    # saaf (images bhi jayengi)
```

### (b) VM images (agar aap VM ke andar VM chala rahe ho)

```bash
sudo du -sh /var/lib/libvirt/images/* 2>/dev/null
```

Purani VM ki `.qcow2` file **20–50 GB** ki hoti hai. `virt-manager` se delete karo.

### (c) PlatformIO ka folder doosri jagah rakho

```bash
df -h                                     # kahan jagah hai dekho
mkdir -p /media/hacker/DATA/platformio
echo 'export PLATFORMIO_CORE_DIR=/media/hacker/DATA/platformio' >> ~/.zshrc
source ~/.zshrc
```

Ab `pio` sab kuch wahan rakhega, root disk par kuch nahi.

### (d) VM ki disk badhao (VirtualBox host par)

```
VBoxManage modifyhd Kali.vdi --resize 307200    # 300 GB
```
VM ke andar: `sudo growpart /dev/sda 2` → `sudo resize2fs /dev/sda2`

> ⚠️ `/dev/sda2` — aapke case mein partition **2** hai (`/dev/sda2`), 1 nahi.

---

## Step 5 — jab 5 GB+ ho jaye

```bash
cd ~/VAJRA-OS-/test/led_scan
pio run -t upload
```

Is baar poora unpack hoga (5–10 min), phir flash.

---

## 🚑 Plan B — bina 2 GB toolchain ke bhi kaam chalta hai

Agar disk saaf karna mushkil ho, **PlatformIO ki zarurat ke bina** bhi board
flash ho sakta hai:

Repo mein pehle se ek **prebuilt firmware** hai: `Bruce-vajra-s3.bin`

```bash
cd ~/VAJRA-OS-
ls -lh Bruce-vajra-s3.bin
```

**Apt ka esptool `--no-stub` ke saath write bhi kar sakta hai** (slow, par kaam
karta hai) — usme sirf **2 MB disk** chahiye, 2 GB nahi:

```bash
esptool --chip esp32s3 -p /dev/ttyUSB0 --no-stub \
  --before default_reset --after hard_reset \
  write_flash -z 0x0 Bruce-vajra-s3.bin
```

> ⚠️ **Isse pehle:** ye file kis address par flash honi chahiye, wo confirm karna
> padega (kuch builds `0x0`, kuch `0x10000`). **Galat address = board boot nahi
> karega** (par brick nahi hoga — dobara flash ho jayega).
>
> **Isliye main isko aaj recommend nahi kar raha.** Pehle disk saaf karo.
> LED scan test ke liye PlatformIO hi sahi raasta hai.

---

## Short version

```bash
# dhoondho
sudo du -xh --max-depth=1 / 2>/dev/null | sort -h | tail -15

# saaf karo (safe 5)
sudo swapoff /swapfile 2>/dev/null; sudo rm -f /swapfile
sudo apt clean && sudo apt autoremove --purge -y
sudo journalctl --vacuum-size=100M
rm -rf ~/.platformio/packages ~/.platformio/.cache
rm -rf ~/VAJRA-OS-/releases

# check
df -h /     # 5 GB+ chahiye
```

Phir:

```bash
cd ~/VAJRA-OS-/test/led_scan && pio run -t upload
```
