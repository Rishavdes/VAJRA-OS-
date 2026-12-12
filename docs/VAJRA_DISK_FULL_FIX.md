# VAJRA — "No space left on device" (PlatformIO install)

Aapka output:

```
Tool Manager: Warning! Package Mirror: [Errno 28] No space left on device
Unpacking  [##############################-----]   88%
```

**Matlab saaf hai: disk bhar gayi.** Network ke SSL errors side-effect hain —
ek mirror se download **100% ho bhi gaya**, par **unpack** ke waqt jagah khatam.

---

## Kitni jagah chahiye?

| Cheez | Size (unpacked) |
|---|---|
| `toolchain-xtensa-esp32s3` | ~600 MB |
| `toolchain-riscv32-esp` | ~500 MB |
| `framework-arduinoespressif32` | ~350 MB |
| `esptool` + tools | ~200 MB |
| Build cache | ~300 MB |
| **Total** | **~2 GB (safe ke liye 3 GB)** |

> **`riscv32` kyun aaya?** PlatformIO ka `espressif32` platform **saare chips**
> ke toolchain install karta hai (S3 ke saath C3/C6 ka bhi). Hamare paas S3 hai,
> par platform poora install karta hai. Isse bachne ka seedha tareeka nahi hai.

---

## Step 0 — suspended job band karo

Aapne `Ctrl+Z` dabaya tha (`zsh: suspended`). Wo job abhi bhi memory mein hai:

```bash
jobs
kill %1
```

`jobs` khaali aa jaye to ho gaya.

---

## Step 1 — pehle **dekho** kitni jagah hai (guess mat karo)

```bash
df -h /
df -h ~
```

`Use%` dekho. **90% se zyada = yahi problem hai.**

Aur ye (bada space khaane wale):

```bash
# aapne swapfile banaya tha — wo disk par hi padta hai
ls -lh /swapfile 2>/dev/null ; swapon --show

# adhoora PlatformIO
du -sh ~/.platformio 2>/dev/null

# repo
du -sh ~/VAJRA-OS- 2>/dev/null
```

---

## Step 2 — jagah khaali karo (bade se chhote order mein)

### (a) 🥇 Swapfile — aapne shuru mein banaya tha

Agar `swapon --show` mein `/swapfile` dikhe aur wo 2–8 GB ka hai:

```bash
sudo swapoff /swapfile
sudo rm /swapfile
```

**Kyun safe hai:** swap se OS ko extra "RAM jaisi" jagah milti hai, par aapka
kaam (PlatformIO compile) RAM-heavy bhi hai aur disk-heavy bhi. **Disk full hone
par swap ka faayda zero** — ulta disk khaata hai. Baad mein zarurat pade to
wapas bana lena.

### (b) 🥈 Purane kernel + packages — aapke paas bada list hai

Aapke output mein `linux-image-6.18.5+kali-amd64` bhi "no longer required" list
mein hai. Ye alone **300–500 MB** ho sakta hai.

```bash
sudo apt clean
sudo apt autoremove --purge -y
```

### (c) apt cache

```bash
sudo apt clean          # upar wale mein already hai
du -sh /var/cache/apt   # check
```

### (d) journal logs

```bash
sudo journalctl --vacuum-size=100M
```

### (e) adhoora PlatformIO delete (fresh start ke liye)

```bash
rm -rf ~/.platformio/packages
rm -rf ~/.platformio/.cache
```

### (f) repo ki badi files (58 MB ka clone — par andar bade .bin hain)

```bash
du -sh ~/VAJRA-OS-/releases ~/VAJRA-OS-/Bruce-vajra-s3.bin 2>/dev/null
```

Zarurat na ho to delete kar sakte ho (git se wapas aa jayengi):
```bash
rm -rf ~/VAJRA-OS-/releases
```

### (g) browser cache / Downloads

```bash
du -sh ~/.cache ~/Downloads 2>/dev/null
```

---

## Step 3 — phir check karo

```bash
df -h /
```

**`Avail` kam se kam 3 GB dikhna chahiye.**

---

## Step 4 — dobara try karo

```bash
cd ~/VAJRA-OS-/test/led_scan
pio run -t upload
```

**Ab download + unpack dono poore honge.** 5–10 min.

---

## Agar phir bhi jagah kam pade — 2 alternative

### Option A — PlatformIO ka folder doosri disk par rakho

Agar aapke paas doosri drive/partition hai (VirtualBox mein extra disk, ya
pendrive):

```bash
# pehle check karo kahan jagah hai
df -h

# maan lo /media/hacker/DATA par 10 GB hai
mkdir -p /media/hacker/DATA/platformio
export PLATFORMIO_CORE_DIR=/media/hacker/DATA/platformio
echo 'export PLATFORMIO_CORE_DIR=/media/hacker/DATA/platformio' >> ~/.zshrc
```

Phir `pio run -t upload` — sab kuch wahan jayega.

### Option B — VM ki disk badhao (VirtualBox)

Agar Kali VM hai:
1. VM band karo
2. `Settings → Storage → Controller: SATA → disk → "Choose a disk file"` ya
   `VBoxManage modifyhd Kali.vdi --resize 40960` (40 GB)
3. VM chalu karo, phir `sudo growpart /dev/sda 1` + `sudo resize2fs /dev/sda1`

> Ye thoda technical hai. **Pehle Step 2 (swapfile + autoremove) se try karo** —
> 90% cases mein wahi kaafi hota hai.

---

## Mirror ke SSL errors — ignore kar sakte ho

```
SSLCertVerificationError: Hostname mismatch ... sin1.contabostorage.com
```

PlatformIO ke paas 4 mirror hain. **Ek fail hua, doosre ne download kar diya**
(aapke output mein `Downloading [100%]` dikha). **Ye problem nahi hai.**
Asli problem sirf disk thi.

Agar baar-baar ho to ek mirror pin kar do:

```bash
export PLATFORMIO_SETTING_ENABLE_TELEMETRY=no
pio settings set check_platformio_interval 30
```

(Zyada tar cases mein sirf retry karna kaafi hai.)

---

## Short version — 4 command

```bash
kill %1
sudo swapoff /swapfile && sudo rm -f /swapfile
sudo apt clean && sudo apt autoremove --purge -y
df -h /          # 3 GB+ dikhna chahiye
```

Phir:

```bash
rm -rf ~/.platformio/packages
cd ~/VAJRA-OS-/test/led_scan && pio run -t upload
```
