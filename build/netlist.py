"""
VAJRA — FINAL NETLIST v3  (validator-clean, header-verified)

Board: EdgeHax S3-PRO, ESP32-S3-WROOM-1 N16R8 — Robu SKU R263505 (invoice verified)

HARD RULES (validator inhe enforce karta hai):
  * GPIO45 KABHI NAHI  -> strap VDD_SPI 1.8V, board boot hi nahi hoga
  * GPIO35/36/37 KABHI NAHI -> octal PSRAM (N16R8)
  * GPIO19/20 chhode -> native USB
  * GPIO0 chhoda -> onboard BOOT button already hai
  * Analog SIRF ADC1 (GPIO1-10) par -> Wi-Fi ON hone par bhi chalta hai
  * Har 5V signal par divider -> ESP32 pin 3.3V max

PIN COUNT: 27 safe GPIO available, 27 used -> ZERO spare.
Trade-off table end mein hai.
"""

# ---------------------------------------------------------------- HEADER MAP
J1 = ["3V3","3V3","RST","4","5","6","7","15","16","17","18","8","3","46",
      "9","10","11","12","13","14","5V","GND"]
J3 = ["GND","43","44","1","2","42","41","40","39","38","37","36","35","0",
      "45","48","47","21","20","19","GND","GND"]

def header_pos(gpio):
    """Return 'J1.5' style physical header position for a GPIO number."""
    for side, lst in (("J1", J1), ("J3", J3)):
        if str(gpio) in lst:
            return f"{side}.{lst.index(str(gpio)) + 1}"
    return None

STRAPPING  = {0, 3, 45, 46}
MEMORY     = {35, 36, 37}
NATIVE_USB = {19, 20}
ONBOARD    = {0}
ADC1       = set(range(1, 11))
ADC2       = set(range(11, 21))
NO_ADC     = set(range(21, 49)) - MEMORY
FORBIDDEN  = MEMORY | NATIVE_USB | {45, 0}

# ================================================================ PINS
# (GPIO, net, module, module_pin, how, optional?)
PINS = [
 # ---------------- I2C: 2 wires, 3 devices ----------------
 (8,  "I2C_SDA",    "PN532",   "SDA",  "4.7k pull-up to 3V3", False),
 (8,  "I2C_SDA",    "SI5351",  "SDA",  "", False),
 (18, "I2C_SCL",    "PN532",   "SCL",  "4.7k pull-up to 3V3", False),
 (18, "I2C_SCL",    "SI5351",  "SCL",  "", False),

 # ---------------- SPI: 3 wires, 4 devices + TFT ----------------
 (12, "SPI_SCK",    "TFT",     "SCK",  "", False),
 (12, "SPI_SCK",    "CC1101",  "SCK",  "", False),
 (12, "SPI_SCK",    "NRF24",   "SCK",  "", False),
 (12, "SPI_SCK",    "LORA",    "SCK",  "", False),
 (13, "SPI_MISO",   "TFT",     "SDO",  "", False),
 (13, "SPI_MISO",   "CC1101",  "MISO", "", False),
 (13, "SPI_MISO",   "NRF24",   "MISO", "", False),
 (13, "SPI_MISO",   "LORA",    "MISO", "", False),
 (11, "SPI_MOSI",   "TFT",     "SDI",  "", False),
 (11, "SPI_MOSI",   "CC1101",  "MOSI", "", False),
 (11, "SPI_MOSI",   "NRF24",   "MOSI", "", False),
 (11, "SPI_MOSI",   "LORA",    "MOSI", "", False),

 # ---------------- chip selects (ek waqt par ek hi LOW) ----------------
 (15, "CS_TFT",     "TFT",     "CS",   "40 MHz", False),
 (10, "CS_CC1101",  "CC1101",  "CSN",  "", False),
 (47, "CS_NRF24",   "NRF24",   "CSN",  "", False),
 (14, "CS_LORA",    "LORA",    "NSS",  "", False),

 # ---------------- radio control ----------------
 (21, "CC1101_GDO0","CC1101",  "GDO0", "packet IRQ", False),
 (48, "NRF24_CE",   "NRF24",   "CE",   "", False),
 (6,  "LORA_DIO0",  "LORA",    "DIO0", "IRQ - code ke bina LoRa start nahi hota", False),

 # ---------------- display ----------------
 (16, "TFT_DC",     "TFT",     "DC",   "", False),

 # ---------------- 5V UART + divider ----------------
 (44, "RDM_RX",     "RDM6300", "TX",   "10k/20k divider MUST", False),

 # ---------------- 1-Wire ----------------
 (2,  "ONEWIRE",    "DS18B20", "DQ",   "4.7k pull-up to 3V3", False),

 # ---------------- IR ----------------
 (40, "IR_RX",      "IRRX",    "OUT",  "38 kHz demod", False),
 (1,  "IR_TX",      "IRTX",    "ANODE","100R series", False),

 # ---------------- buzzer through transistor ----------------
 (42, "BUZZER",     "BUZZER",  "BASE", "1k -> 2N2222 base, 10k pulldown", False),

 # ---------------- 315 MHz RX (optional) ----------------
 (43, "RF315_OUT",  "RF315",   "DATA", "10k/20k divider", True),
]

# ================================================================ ANALOG (ADC1 only)
ADC = [
 ("ADC_BATT", 4, "18650 divider 100k/100k", "ADC1_CH3, x2.0 multiplier"),
 ("ROCKER_Y", 5, "5D rocker VRy",           "ADC1_CH4"),
 ("ROCKER_X", 9, "5D rocker VRx",           "ADC1_CH8"),
]

# ================================================================ BUTTONS
# tactile: ek side GND, doosri side GPIO. Internal pull-up, active LOW.
BUTTONS = [
 (17, "BTN_PREV"),   # PN532 RST iska pin le raha hai
 (7,  "BTN_NEXT"),   # LoRa RST iska pin le raha hai
 (38, "BTN_UP"),
 (39, "BTN_DOWN"),
 (41, "BTN_SEL"),
]

# ================================================================ TIED (GPIO kharch nahi)
TIED = [
 ("TFT",   "RST",  "UNRESOLVED",      "GPIO 14 chahiye par 14 = LoRa NSS. Dekho TFT_CONFLICTS"),
 ("TFT",   "BL",   "5V",              "backlight 30-100mA — 3V3 rail par nahi daalna"),
 ("PN532", "RSTO", "NOT CONNECTED",   "I2C polling mode - reset ki zarurat nahi"),
 ("LORA",  "RST",  "3V3",             "RadioLib reset skip karega (rst=-1)"),
 ("CC1101","GDO2", "NOT CONNECTED",   "jaan bujh kar - spectrum ka hardware counter band"),
 ("NRF24", "IRQ",  "NOT CONNECTED",   "polling"),
 ("LORA",  "DIO1..3","NOT CONNECTED", "sirf DIO0 chahiye"),
]

# ================================================================ POWER
RAILS = [
 ("3V3", ["ESP32.3V3","TFT.VCC","CC1101.VCC","NRF24.VCC","LORA.3V3",
          "PN532.3V3","SI5351.VIN","DS18B20.VDD","IRRX.VCC"], 1.15),
 ("5V",  ["ESP32.5V","RDM6300.5V","RF315.VCC","BUZZER.VCC"], 0.35),
]

POWER_TREE = [
 ("18650 +",       "TP4056 B+",   "20AWG", "battery holder se"),
 ("TP4056 OUT+",   "SWITCH IN",   "20AWG", "slide switch"),
 ("SWITCH OUT",    "MT3608 VIN+", "20AWG", ""),
 ("MT3608 VOUT+",  "5V RAIL",     "20AWG", "**5.0V set karo — 3.3V NAHI**"),
 ("5V RAIL",       "AMS1117 IN",  "22AWG", "LDO input"),
 ("AMS1117 OUT",   "3V3 RAIL",    "22AWG", "22uF output cap"),
 ("5V RAIL",       "ESP32 5V",    "22AWG", "MT3608 se — USB se NAHI"),
 ("TP4056 OUT-",   "MT3608 VIN-", "20AWG", "ground chain start"),
 ("MT3608 VOUT-",  "GND RAIL",    "20AWG", ""),
 ("AMS1117 GND",   "GND RAIL",    "22AWG", ""),
]

DIVIDERS = [
 ("RDM6300 TX -> GPIO 44", "R1 = 10k", "R2 = 10k + 10k series = 20k", "5 x 20/30 = 3.33 V"),
 ("315 RX DATA -> GPIO 43","R1 = 10k", "R2 = 10k + 10k series = 20k", "5 x 20/30 = 3.33 V"),
]

# ================================================================ TRADE-OFFS
TRADEOFFS = [
 ("Vibration motor",   "NAHI laga sakte", "ek bhi GPIO spare nahi bacha"),
 ("PN532 RSTO",        "tied / not connected", "GPIO 17 button ko diya"),
 ("LoRa RST",          "3V3 par tied", "GPIO 7 button ko diya; RadioLib rst=-1"),
 ("Rocker",            "analog mode, 2 pins (4,5) + press GND", "digital mode ke liye 5 pin nahi hain"),
 ("Full 5 buttons",    "mil gaye", "firmware ko 5 chahiye"),
 ("315 MHz RX",        "laga sakte hain (GPIO 43)", "optional, 1 pin"),
]

# ================================================================ SD CARD — board par HAI
# EdgeHax S3-PRO pinout PDF: "microSD Card Slot on-board, upto 64GB (Class 10)"
# Par kaunse GPIO par soldered hai, public pinout mein nahi likha.
#
# Do hi mapping possible hai:
#   (A) edgehax-style  : CLK 12 / CMD 11 / D0 13 / D3 10 / D1 9 / D2 14
#   (B) keyestudio style: CLK 39 / CMD 38 / D0 40
#
# ESP32-S3 par SDMMC sirf GPIO 33-48 par IOMUX karta hai. Wo range ya to
# PSRAM (35-37) hai, UART0 (43/44) hai, strap (45/46) hai, ya hamare devices
# ne le li hai. Isliye dono mapping radio bus se takrati hai.

SD_CARD = {
 "present": True,
 "source": "EdgeHax ESP32-S3-WROOM-N16R8-Pinout.pdf — STORAGE: microSD Card Slot on-board",
 "unknown": "actual GPIO mapping public pinout mein nahi hai",
 "candidate_maps": {
   "A_edgehax": {"CLK": 12, "CMD": 11, "D0": 13, "D3": 10, "D1": 9, "D2": 14},
   "B_keyestudio": {"CLK": 39, "CMD": 38, "D0": 40},
 },
}

SD_DECISION = {
 "choice": "USE_SD = OFF (SD slot khaali rahega)",
 "cost": "mehnga — poori device",
 "if_on_lose": ["TFT display", "CC1101 433 MHz", "NRF24 2.4 GHz",
                "LoRa 433 MHz", "315 MHz RX", "DS18B20 1-Wire",
                "Si5351", "IR receiver", "2 buttons"],
 "why": ("SD ka CLK/CMD/D0 = GPIO 12/11/13 = hamara shared SPI bus. "
         "Aur D3 10 = CC1101 CS, D1 9/14 = rocker X / LoRa CS. "
         "SD on karne ka matlab poora radio + display section unplug karna."),
 "what_you_get_instead": [
   "USB-CDC se PC ko live data (Bruce ka serial commands)",
   "8 MB PSRAM mein logging buffer",
   "Baad mein SPI microSD breakout (CS ke liye ek GPIO chahiye)",
 ],
}

SD_ALTERNATIVES = [
 ("USB-CDC streaming", 0, "0", "PSRAM 8MB buffer", "REcommended — abhi kaam karta hai"),
 ("SPI microSD breakout", 40, "1 GPIO (CS)", "SD card", "GPIO 43 (315 RX hatao) se"),
 ("SD ko priority, radio drop", 0, "0 naye", "SD + TFT", "device ka 70% kaam khatam"),
 ("PCF8574 + SPI breakout", 80, "2 I2C (shared)", "SD + 8 extra pin", "sabse flexible"),
]

SD_REINSTATE_INI = """
; Agar SD zaroori hai (mapping A maan kar), vajra-s3.ini mein wapas:
-D USE_SD_MMC=1
-D BOARD_HAS_SDMMC=1
-D SDMMC_CLK=12
-D SDMMC_CMD=11
-D SDMMC_D0=13
-D SDMMC_D3=10
; Phir TFT/CC1101/NRF24/LoRa ko SPI se hatana padega.
"""


# ================================================================ TFT — VERIFIED FACTS
# TFT = Robu SKU R260027 "2.8 inch SPI Touch Screen Module TFT Interface 240*320 V1.2"
# Robu ke 3 alag TFT SKU hain, teeno ka description SAME copy-paste hai:
#   62026  Rs1049  ST7789   (ye humne NAHI kharida)
#   R260027 Rs779  "V1.2"   <-- HAMARA
#   ETE0645         ILI9341 (roboman, out of stock)
# Isliye Robu description se controller ka pata nahi chalta. V1.2 ki red PCB
# classic ILI9341 board hai. Firmware detect karega: 0x9341 vs 0x7789.
TFT_TRUTH = {
 "sku": "R260027",
 "name": "2.8 inch SPI Touch Screen Module TFT Interface 240*320 V1.2",
 "price": 779,
 "driver_guess": "ILI9341 (V1.2 red board) — ST7789 ho sakta hai, firmware detect karega",
 "supply": "VCC = 5V (jumper J1 OPEN). J1 CLOSED + 5V = display jal jayega",
 "logic": "3.3V ONLY — MISO par level shifter NAHI hai (Adafruit #1770 same design)",
 "has_onboard": ["3.3V LDO regulator", "microSD slot (alag SD_* pins)",
                 "resistive touch (XPT2046, alag T_* pins)"],
 "connector": "14 pin: VCC GND CS RESET DC SDI(MOSI) SCK LED SDO(MISO) + T_CLK T_CS T_DIN T_DO T_IRQ",
 "confirmed_by": "Robu page + circuit diagram; done.land 2.8in ILI9341 teardown",
}

# Ye 3 cheezein mere pichle map mein GALAT thi:
TFT_CONFLICTS = [
 ("RESET pin", "GPIO 14 chahiye", "GPIO 14 = LoRa NSS. LoRa CS hatane par LoRa band."),
 ("BL / LED pin", "3V3 par tied karna tha",
  "Backlight 30-100 mA leta hai. 3V3 rail (AMS1117, 1.15 A) par ye extra load "
  "ESP32 boot crash kar sakta hai. 5V rail better."),
 ("SD slot TFT par", "TFT par hi SD slot hai",
  "Alag SD_CS chahiye = aur ek GPIO. Budget 27/27 = ZERO spare."),
]

# Har conflict ka asli trade-off (user ko chunna hai):
TFT_OPTIONS = [
 ("RESET ko 3V3 par tied karo", "0 GPIO", "0",
  "Soft-reset nahi hoga. Power-on par kaam karega. Sabse sasta."),
 ("LoRa CS hatao -> GPIO 14 = TFT RST", "0 GPIO", "0",
  "LoRa band. 433 MHz CC1101 phir bhi hai, par LoRa (long range) nahi."),
 ("315 MHz RX hatao -> GPIO 43 = TFT RST", "0 naye", "0",
  "315 MHz receive band. LoRa + TFT dono chalte hain."),
 ("TFT LITE — SD + touch nahi", "0 naye", "0",
  "Sirf 8 pin: VCC GND CS RST DC MOSI SCK MISO. Recommended."),
]

# ================================================================ PN532 — VERIFIED
# Robu ka datasheet khud kehta hai "SI512 chip" (HW-147C), PN532 nahi.
# Par HW-147 boards PN532 commands ka jawab dete hain aur Adafruit_PN532
# library se chalte hain (Elechouse/NXP command set compatible).
# SILKSCREEN (Robu photo 699611-1 se padha gaya):
#   left column : RST  IRQ  GND  VCC  SS  MOSI  MISO  SCK
#   niche       : SDA  SCL  ADDR0..ADDR5  GND
#   DIP switch  : SW1 / SW2, "ON:1 OFF:0"
# NOTE: is board par SDA/SCL alag pins hain (Adafruit V3 par SDA = SS pin hota hai).
PN532_TRUTH = {
 "sku": "699611",
 "name": "PN532 NFC RFID Reader Writer Module V0.0.1 (HW-147C)",
 "chip_silkscreen": "SI512",
 "library": "Adafruit_PN532 (PN532 command set se compatible)",
 "i2c_mode": "SW1 = ON, SW2 = OFF  (module ko OFF karke switch badlo)",
 "i2c_addr": "0x24",
 "power": "VCC = 3V3 (5V bhi chalta hai, board par level shifter hai)",
 "irq": "IRQ -> nc (I2C polling; Adafruit lib ready-byte padhta hai)",
 "rst": "RST -> nc (reset ki zarurat nahi; library bhi -1 leta hai)",
 "pins_used": ["VCC", "GND", "SDA", "SCL"],
 "confirmed_by": "Robu datasheet PDF (8 pages) + product photo silkscreen",
}

# ================================================================ Si5351 — VERIFIED
SI5351_TRUTH = {
 "sku": "R196228",
 "name": "SmartElex Si5351A Clock Generator",
 "vin": "VIN = 3.3V se 5V tak (module par apna regulator hai)",
 "logic": "3.3V",
 "pins": ["VIN", "GND", "SDA", "SCL", "CLK0", "CLK1", "CLK2"],
 "confirmed_by": "Robu ka official SmartElex PDF — 'Pinout (Same for SmartElex & Adafruit)'",
}

# ================================================================ C1101 / LORA / NRF
RF_TRUTH = {
 "CC1101_1993": {
   "pins": ["VCC", "GND", "CSN", "SCK", "MOSI", "MISO", "GDO0", "GDO2", "ANT"],
   "antenna": "SMA — antenna box mein aata hai (FlyRobo photo)",
   "warning": "5V KABHI NAHI. 3.3V only.",
 },
 "LORA_847": {
   "pins": ["3.3V", "GND", "NSS", "SCK", "MOSI", "MISO", "RESET", "DIO0..DIO5", "ANT"],
   "antenna": "sirf ANT pad — spring antenna included, SMA nahi hai",
   "fix": "SMA bulkhead chahiye to 5cm SMA-Female pigtail (Robu 1675066, Rs77) "
          "ka stripped end ANT pad par solder karo. Ya sirf spring antenna.",
   "warning": "Antenna ke bina transmit KABHI nahi — PA jal jayega.",
 },
 "NRF24_18826": {
   "pins": ["GND", "VCC", "CE", "CSN", "SCK", "MOSI", "MISO", "IRQ"],
   "antenna": "SMA — antenna included",
   "warning": "100uF + 0.1uF VCC-GND par MUST warna random reset.",
 },
}
