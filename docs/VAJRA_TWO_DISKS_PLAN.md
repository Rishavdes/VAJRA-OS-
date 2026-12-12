# VAJRA — do disks, dono bhare: kya karna hai

Aapke system ka sach (Disks app se):

| Disk | Model | Size | Free |
|---|---|---|---|
| **SSD** (root `/dev/sda2`) | Consistent 2.5 SSD 256G | 233 GB | **2.2 GB** (100%) |
| **HDD** (`/dev/sdb1`, NTFS) | WDC WD3200BUDT | 320 GB | **11 GB** (96.6%) |
| HDD ka doosra partition | `/dev/sdb2` Ext4 | 17 MB | — |

**Dono bhare hue hain.** Root par 2.2 GB, HDD par 11 GB.

**HDD = 5400 rpm laptop drive** — slow hai, par kaam kar jayega.

---

## 3 raaste — sab valid, par alag kaam ke

| # | Raasta | Kya milega | Kitna time |
|---|---|---|---|
| **A** | **Root disk saaf karo** | 20–100 GB (asli fix) | 10 min + `du` |
| **B** | **PlatformIO HDD par** | 11 GB mein 2 GB toolchain | 5 min |
| **C** | Dono | best | 15 min |

**Aaj ke liye B kaafi hai** (LED test ho jayega). **A lambi baat hai** par zaroori.

---

# 🥇 Aaj karo — PATH B: PlatformIO HDD par

## Step B1 — mount options check karo (NTFS ka issue)

NTFS par Linux **execute permission nahi hoti** — toolchain ke binaries
`Permission denied` de sakte hain. Isliye pehle dekho:

```bash
mount | grep sdb1
```

Output mein dekho `fmask`, `dmask`, `umask` — kya hai?

| Jo dikha | Matlab |
|---|---|
| `fmask=0177,dmask=077` ya kuch bhi jisme `7` ho | ❌ **execute band** — Step B2 karo |
| `umask=000` ya `fmask=000,dmask=000` | ✅ theek hai — Step B3 par jao |

## Step B2 — remount (execute allow karke)

```bash
sudo umount "/run/media/hacker/New Volume"
sudo mkdir -p /mnt/vajra
sudo mount -t ntfs3 -o rw,uid=1000,gid=1000,umask=000 /dev/sdb1 /mnt/vajra
```

Check:

```bash
mount | grep vajra
ls -l /mnt/vajra | head
```

`drwxrwxrwx` dikhna chahiye.

> **Permanent chahiye?** `/etc/fstab` mein ye line:
> ```
> /dev/sdb1  /mnt/vajra  ntfs3  rw,uid=1000,gid=1000,umask=000  0  0
> ```

## Step B3 — PlatformIO ka folder wahan set karo

```bash
mkdir -p /mnt/vajra/platformio
echo 'export PLATFORMIO_CORE_DIR=/mnt/vajra/platformio' >> ~/.zshrc
source ~/.zshrc
echo $PLATFORMIO_CORE_DIR        # /mnt/vajra/platformio dikhna chahiye
```

## Step B4 — dobara try

```bash
cd ~/VAJRA-OS-/test/led_scan
pio run -t upload
```

**11 GB free hai, toolchain 2 GB ka hai — poora unpack hoga.** 5–10 min.

> ⚠️ **Agar `Permission denied` ya `Exec format error` aaye** → NTFS ne dhoka diya.
> Us case mein **Step B5** (ext4 image) karo — wo **100% kaam karta hai**.

## Step B5 — pakka tareeka: ext4 image file (NTFS ke andar)

Ye File-inside-file hai — NTFS par ek 6 GB ki file banegi, uske andar **asli
Linux filesystem** hoga. **Permissions ka koi issue nahi.**

```bash
# 6 GB ki image file banao
dd if=/dev/zero of=/mnt/vajra/pio-ext4.img bs=1M count=6000 status=progress

# usko ext4 banao
mkfs.ext4 /mnt/vajra/pio-ext4.img

# mount karo
sudo mkdir -p /mnt/pio
sudo mount -o loop /mnt/vajra/pio-ext4.img /mnt/pio
sudo chown -R $USER:$USER /mnt/pio

# PlatformIO ka folder wahan
mkdir -p /mnt/pio/platformio
echo 'export PLATFORMIO_CORE_DIR=/mnt/pio/platformio' >> ~/.zshrc
source ~/.zshrc

df -h /mnt/pio      # 6 GB free dikhna chahiye
cd ~/VAJRA-OS-/test/led_scan && pio run -t upload
```

> **Reboot ke baad** mount dobara karna padega:
> ```bash
> sudo mount -o loop /mnt/vajra/pio-ext4.img /mnt/pio
> ```

---

# 🥈 A lambi baat — root disk saaf karo (asli fix)

**219 GB kahan hai?** Ye pata karna zaroori hai. 2 command:

```bash
sudo du -xh --max-depth=1 / 2>/dev/null | sort -h | tail -12
du -xh --max-depth=1 ~ 2>/dev/null | sort -h | tail -12
```

**Aapke Home folder mein ye folders dikh rahe hain screenshot mein:**

| Folder | Kya ho sakta hai |
|---|---|
| `VANTABLACK-live-r7YlFqQB` | **LLM model weights** — 20–40 GB |
| `VANTABLACK-unified.e2erYkvs` | **LLM model weights** — 20–40 GB |
| `pack.nvb7Cf9` | koi packed archive |
| `Sql_Edited_Version` | database backup |
| `diagnos...` | ? |

**`VANTABLACK` = uncensored LLM models.** Agar unki zarurat nahi → **delete
karne se 40–80 GB free ho jayega.** Agar chahiye → external drive mein rakho.

**Trash bhi check karo** (bahut log bhool jaate hain):

```bash
du -sh ~/.local/share/Trash 2>/dev/null
```

---

## Short version — aaj ka kaam

```bash
# 1 — mount options dekho
mount | grep sdb1

# 2 — PlatformIO HDD par (execute allow karke)
sudo umount "/run/media/hacker/New Volume"
sudo mount -t ntfs3 -o rw,uid=1000,gid=1000,umask=000 /dev/sdb1 /mnt/vajra
mkdir -p /mnt/vajra/platformio
export PLATFORMIO_CORE_DIR=/mnt/vajra/platformio
echo 'export PLATFORMIO_CORE_DIR=/mnt/vajra/platformio' >> ~/.zshrc

# 3 — dobara try
cd ~/VAJRA-OS-/test/led_scan && pio run -t upload
```

**Kaam kare → LED scan chal jayega.**
**`Permission denied` aaye → Step B5 (ext4 image)** — wo pkka hai.
