#!/usr/bin/env python3
"""
VAJRA NETLIST VALIDATOR
Har galti pakadta hai. Build se pehle 100% clean hona chahiye.
  python3 build/validate_netlist.py
"""
import sys
from collections import defaultdict
from netlist import (PINS, ADC, BUTTONS, J1, J3, header_pos,
                     STRAPPING, MEMORY, NATIVE_USB, ADC1, ADC2, NO_ADC,
                     TIED, POWER_TREE, DIVIDERS)

ERR, WARN, OK = [], [], []

# ---- 1. every GPIO must physically exist on the header ---------------
def check_on_header():
    for gpio, net, mod, mpin, why, opt in PINS:
        if header_pos(gpio) is None:
            ERR.append(f"GPIO {gpio} ({net}) Header par MAUJOOD NAHI hai!")
    for net, gpio, src, note in ADC:
        if header_pos(gpio) is None:
            ERR.append(f"ADC {net}: GPIO {gpio} header par nahi hai!")
    for gpio, net in BUTTONS:
        if header_pos(gpio) is None:
            ERR.append(f"Button {net}: GPIO {gpio} header par nahi hai!")

# ---- 2. PSRAM / USB pins must never be used --------------------------
def check_reserved():
    for gpio, net, *_ in PINS:
        if gpio in MEMORY:
            ERR.append(f"GPIO {gpio} ({net}) N16R8 ka PSRAM pin hai - board CRASH karega!")
        if gpio in NATIVE_USB:
            ERR.append(f"GPIO {gpio} ({net}) native USB pin hai - use mat karo!")

# ---- 3. one GPIO = one function (except shared buses) -----------------
SHARED_OK = {"I2C_SDA", "I2C_SCL", "SPI_SCK", "SPI_MISO", "SPI_MOSI"}
def check_duplicates():
    by_gpio = defaultdict(list)
    for gpio, net, mod, mpin, why, opt in PINS:
        by_gpio[gpio].append(net)
    for net, gpio, src, note in ADC:
        by_gpio[gpio].append(net)
    for gpio, net in BUTTONS:
        by_gpio[gpio].append(net)
    for gpio, nets in sorted(by_gpio.items(), key=lambda kv: str(kv[0])):
        uniq = set(nets)
        if len(uniq) > 1:
            ERR.append(f"GPIO {gpio} par {len(uniq)} alag net: {sorted(uniq)}")
    return by_gpio

# ---- 4. ADC caps: analog only on ADC1 for Wi-Fi safety ----------------
def check_adc():
    for net, gpio, src, note in ADC:
        if gpio in NO_ADC:
            ERR.append(f"ADC {net}: GPIO {gpio} par ADC channel hi nahi hai!")
        elif gpio in ADC2:
            WARN.append(f"ADC {net}: GPIO {gpio} ADC2 hai - Wi-Fi ON hote hi band")

# ---- 5. strapping pins must be warned --------------------------------
def check_strapping(by_gpio):
    for gpio in sorted(set(by_gpio) & STRAPPING):
        WARN.append(f"GPIO {gpio} strapping pin hai ({sorted(set(by_gpio[gpio]))}) "
                    f"- boot par level theek hona chahiye")

# ---- 6. total pin budget ---------------------------------------------
def check_budget(by_gpio):
    used = len(by_gpio)
    free = [g for g in sorted(int(n) for side in (J1, J3) for n in side
                              if n not in ("3V3","5V","GND","RST"))
            if g not in MEMORY and g not in NATIVE_USB and g not in by_gpio]
    OK.append(f"GPIO used = {used}")
    OK.append(f"GPIO free = {len(free)} -> {free}")
    if used > 27:
        ERR.append(f"{used} GPIO use ho rahe hain par safe limit 27 hai")

# ---- 7. 5V safety ----------------------------------------------------
def check_5v():
    # sirf 5V modules ke OUTPUT pins khatarnak hain (ESP32 ko ja rahe hain)
    DANGEROUS_OUT = {("RDM6300", "TX"), ("RF315", "DATA")}
    for gpio, net, mod, mpin, why, opt in PINS:
        if (mod, mpin) in DANGEROUS_OUT and "divider" not in why.lower():
            ERR.append(f"{mod}.{mpin} 5V output seedha GPIO {gpio} par - "
                       f"DIVIDER ke bina ESP32 jal jayega!")
    for gpio, net, mod, mpin, why, opt in PINS:
        if mod == "PN532" and net not in SHARED_OK:
            pass
    OK.append("5V -> 3.3V divider rule check hua (2 dividers required)")

# ---- 8. required nets present ----------------------------------------
REQUIRED = ["I2C_SDA","I2C_SCL","SPI_SCK","SPI_MISO","SPI_MOSI",
            "CS_TFT","CS_CC1101","CS_NRF24","CS_LORA",
            "CC1101_GDO0","NRF24_CE","LORA_DIO0",
            "TFT_DC","RDM_RX","ONEWIRE","IR_RX","IR_TX","BUZZER"]
def check_required():
    have = {net for _, net, *_ in PINS}
    for r in REQUIRED:
        if r not in have:
            ERR.append(f"ZAROORI net missing: {r}")

# ---- 9. every module gets power --------------------------------------
def check_power():
    modules = {mod for _, _, mod, *_ in PINS}
    powered = set()
    for rail, items, amps in __import__("netlist").RAILS:
        for it in items:
            powered.add(it.split(".")[0])
    for m in sorted(modules):
        if m in ("BTN5", "IRTX"):   # passive parts
            continue
        if m not in powered:
            ERR.append(f"{m} ko koi power rail nahi mili!")

def main():
    check_on_header()
    check_reserved()
    by = check_duplicates()
    check_adc()
    check_strapping(by)
    check_budget(by)
    check_5v()
    check_required()
    check_power()

    print("=" * 74)
    print("VAJRA NETLIST VALIDATION")
    print("=" * 74)
    for e in ERR:  print(f"  [ERROR] {e}")
    for w in WARN: print(f"  [WARN ] {w}")
    for o in OK:   print(f"  [OK   ] {o}")
    print("-" * 74)
    print(f"  {len(ERR)} error, {len(WARN)} warning")
    print("=" * 74)
    return 1 if ERR else 0

if __name__ == "__main__":
    sys.exit(main())
