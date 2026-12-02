# Build and flash

```sh
# one-time
pip install platformio

git clone https://github.com/Rishavdes/VAJRA-OS-.git
cd vajra-os

# compile
pio run -e vajra-s3
```

The first build pulls the ESP32-S3 toolchain and about thirty libraries — give it 10–15 minutes. After
that it is incremental.

Output: `.pio/build/vajra-s3/firmware.bin`

> **CI:** `.github/workflows/build.yml` builds `vajra-s3` on every push and uploads the merged
> `.bin` as a downloadable artifact.

> **Submodules:** Bruce keeps seven libraries as git submodules and they arrive **empty** in a plain
> clone — the most common build failure. Here they are committed as ordinary folders, so a plain
> `git clone` gives a complete, buildable tree with no `--recursive`.

### Flash — identical to Bruce

```sh
pio run -e vajra-s3 -t upload
```

or straight with esptool, the same command Bruce uses:

```sh
esptool.py --chip esp32s3 --port /dev/ttyACM0 --baud 921600 \
  write_flash -z 0x0 releases/VAJRA_OS_v1.0_vajra-s3.bin
```

Same chip, same `0x0` offset, same `custom_16Mb.csv`, same `qio_opi`. To enter download mode hold
**BOOT**, tap **RST**, release both.

### If it does not boot

| Symptom | Cause |
|---|---|
| Boot-loops immediately | N16R8 needs **octal** PSRAM: `board_build.arduino.memory_type = qio_opi`. `qio_qspi` crashes before USB comes up. |
| "partition table" error | Must be `board_build.partitions = custom_16Mb.csv` |
| Blank screen, board alive | TFT CS must be GPIO 1 and DC GPIO 2 |
| Nothing over USB | `esptool.py --chip esp32s3 erase_flash`, then reflash |

---
