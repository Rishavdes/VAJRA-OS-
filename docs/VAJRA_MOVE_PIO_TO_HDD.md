# VAJRA — PlatformIO + project HDD par le jao (exact steps)

Aapka mount output:

```
/dev/sdb1 on /run/media/hacker/New Volume type fuseblk
(rw,nosuid,nodev,relatime,user_id=0,group_id=0,default_permissions,allow_other,blksize=4096,uhelper=udisks2)
```

## Iska matlab

| Word | Matlab |
|---|---|
| `fuseblk` | **ntfs-3g (FUSE)** — kernel ntfs3 nahi, userspace driver |
| `default_permissions` | permissions **actually check** hongi |
| **`fmask` / `dmask` / `umask` NAHI** | koi explicit mask nahi → usually **execute band** |
| `nosuid`, `nodev` | security flags (normal) |
| `user_id=0` | root ke naam par mounted, par aapke user ke liye likhne yogya |

**Toh execute ka bharosa nahi.** Test karke pata karo — 10 second:

```bash
cd "/run/media/hacker/New Volume"
printf '#!/bin/sh\necho EXEC_OK\n' > t.sh && chmod +x t.sh && ./t.sh; rm -f t.sh
```

| Output | Matlab |
|---|---|
| `EXEC_OK` | ✅ execute chal raha hai — seedha Step 2 par jao |
| `Permission denied` | ❌ NTFS ne roka — **Step 3 (loop ext4)** karo |

---

## ⚠️ Ek zaroori baat jo aksar chhoot jaati hai

**Sirf `PLATFORMIO_CORE_DIR` HDD par rakhna kaafi nahi hai.**

PlatformIO do jagah likhta hai:

| Kya | Kahan (default) | Size |
|---|---|---|
| **Toolchain + framework** | `~/.platformio` | **~2 GB** |
| **Build folder** (`.pio/build`) | **project ke andar** | **300 MB – 1 GB** |

Agar project root disk (`~`, jahan sirf **2.2 GB** hai) par rahega, to toolchain
HDD par hote hue bhi **build ke waqt root disk bhar jayega.**

**Isliye dono cheezein HDD par le jao:**
1. `PLATFORMIO_CORE_DIR` (toolchain)
2. **project folder khud** (build ke liye)

---

# Step 1 — HDD writable hai? check

```bash
touch "/run/media/hacker/New Volume/testfile" && echo "WRITE OK" \
  && rm "/run/media/hacker/New Volume/testfile"
```

`WRITE OK` na aaye → `sudo mount -o remount,rw "/run/media/hacker/New Volume"`

---

# Step 2 — dono HDD par (execute chalta ho to)

```bash
# project HDD par
mkdir -p "/run/media/hacker/New Volume/vajra"
cd "/run/media/hacker/New Volume/vajra"
git clone https://github.com/Rishavdes/VAJRA-OS-.git

# toolchain bhi HDD par
mkdir -p "/run/media/hacker/New Volume/vajra/pio-core"
echo 'export PLATFORMIO_CORE_DIR="/run/media/hacker/New Volume/vajra/pio-core"' >> ~/.zshrc
source ~/.zshrc
echo $PLATFORMIO_CORE_DIR

# build
cd "/run/media/hacker/New Volume/vajra/VAJRA-OS-/test/led_scan"
pio run -t upload
```

**Ye sabse aasaan raasta hai — agar execute chalta hai.**

---

# Step 3 — loop ext4 (garanteed, execute chalta na ho)

NTFS ke andar ek **6 GB ki ext4 image** — andar asli Linux filesystem,
permissions ka koi issue nahi.

### 3.1 — image banao (3–5 min, HDD slow hai)

```bash
cd "/run/media/hacker/New Volume"
dd if=/dev/zero of=vajra-ext4.img bs=1M count=6000 status=progress
```

7 GB free chahiye — aapke paas **11 GB** hai ✅

### 3.2 — format + mount

```bash
mkfs.ext4 -F "/run/media/hacker/New Volume/vajra-ext4.img"

sudo mkdir -p /mnt/vajra
sudo mount -o loop "/run/media/hacker/New Volume/vajra-ext4.img" /mnt/vajra
sudo chown -R $USER:$USER /mnt/vajra

df -h /mnt/vajra        # ~5.9 GB free
ls -ld /mnt/vajra       # drwxr-xr-x hacker hacker
```

### 3.3 — sab wahan

```bash
mkdir -p /mnt/vajra/pio-core
echo 'export PLATFORMIO_CORE_DIR=/mnt/vajra/pio-core' >> ~/.zshrc
export PLATFORMIO_CORE_DIR=/mnt/vajra/pio-core

cd /mnt/vajra
git clone https://github.com/Rishavdes/VAJRA-OS-.git
cd VAJRA-OS-/test/led_scan
pio run -t upload
```

### 3.4 — reboot ke baad (yaar har baar)

```bash
sudo mount -o loop "/run/media/hacker/New Volume/vajra-ext4.img" /mnt/vajra
```

**Permanent chahiye?** `/etc/fstab`:
```
"/run/media/hacker/New Volume/vajra-ext4.img"  /mnt/vajra  ext4  loop,user,noauto  0  0
```
(`noauto` rakho — HDD mount hone ke baad hi chalega.)

---

# Step 4 — check karo ki sab jagah sahi hai

```bash
echo "PIO core  : $PLATFORMIO_CORE_DIR"
df -h "$PLATFORMIO_CORE_DIR"
df -h /                 # root par bacha hua
pwd                     # project kahan hai
```

| Cheez | Kahan honi chahiye |
|---|---|
| `PIO core` | HDD (11 GB ya loop ext4) |
| project | **HDD** (build ke liye) |
| `/` root | **chhua mat** — 2.2 GB bachा hai |

---

# Step 5 — upload

```bash
pio run -t upload
```

**Pehli baar 5–15 min** (HDD slow hai, toolchain download + build).

Phir:

```bash
pio device monitor
```

Band karne ke liye **`Ctrl + ]`**

---

## Agar `Permission denied` / `Exec format error` aaye (Step 2 mein)

Matlab NTFS ne dhoka diya. **Step 3 (loop ext4) karo** — wo 100% chalta hai.

## Agar `No space left` phir aaye

```bash
df -h "$PLATFORMIO_CORE_DIR"
du -sh "/run/media/hacker/New Volume/vajra" 2>/dev/null
```

**HDD par 11 GB tha — toolchain 2 GB leta hai, project ~1 GB.** Theek hona chahiye.
Agar phir bhi na ho, to HDD par bhi jagah kam hai → **Step 0** (VANTABLACK
folders delete) karo.
