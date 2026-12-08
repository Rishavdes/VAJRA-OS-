/*
 * =====================================================================================
 *  VAJRA  -  board interface for ESP32-S3 N16R8 (EdgeHax S3-PRO)
 * =====================================================================================
 *  Copy this folder into <bruce-repo>/boards/vajra-s3/ and build with:
 *      pio run -e vajra-s3 -t upload
 *
 *  Written against the real Bruce API as of the porting guide in boards/README.md:
 *    - _setup_gpio()   runs first, fills bruceConfigPins.*, inits input HAL
 *    - InputHandler()  runs every ~10 ms in its own task; MUST NOT BLOCK
 *  Only InputHandler() has no weak default, so both are present here.
 *
 *  PIN MAP  (this file is the single source of truth - do not duplicate it anywhere)
 *  ------------------------------------------------------------------------------
 *   I2C    SDA 8    SCL 18    PN532 0x24  Si5351 0x60
 *   SPI-A  (= the only free SPI bus)  SCK 12  MISO 13  MOSI 11
 *   CC1101 CS 10    GDO0 9        <- GDO2 is NOT wired (see NOTE 1)
 *   NRF24  CSN 5    CE 4
 *   LoRa   CS 3    IRQ/DIO0 26   RST 27   (SX1278, shares SPI bus)
 *   TFT    CS 1     DC 2          (RST and BL tied to 3V3 -> no GPIO)
 *   PN532  IRQ 17   RSTO 21
 *   IR     RX 15    TX 16
 *   Buttons 38 39 40 41 42   (Prev Next Up Down Sel)
 *   Buzzer 47       Vibration 46*     1-Wire 7      (*needs 10k pull-down)
 *   RDM6300 RX 6 (via divider)  TX not used (RDM6300 is read-only)
 *   315RX 43       315TX 45       (RX moved 14 -> 43: 14 is SD DAT2.
 *                                   TX moved 48 -> 45: 48 is the battery ADC.
 *                                   Not redundant: our CC1101 is the 433 MHz
 *                                   variant, matched for 387-464 MHz only.)
 *   Battery ADC 48
 *
 *   NEVER USE: 14 (SD DAT2), 33-37 (octal PSRAM), 19/20 (native USB),
 *              43/44 (UART0 - 43 allowed but avoid), 0 (boot strap).
 *   STILL FREE after everything above: 28, 29, 30, 31, 32 (+44 if UART0 is
 *              sacrificed). Use those for the 5D rocker's direction pins, or
 *              drop the 315 MHz pair to free 43/45 as well.
 *   microSD: ONBOARD SLOT, fixed wiring, USE_SD_MMC 1-bit on
 *            CLK 12 / CMD 11 / D0 13 / D3 10 / D1 9 / D2 14  (see NOTE 2)
 * =====================================================================================
 */

#include "core/bus_HAL.h"
#include "core/configPins.h"
#include "core/powerSave.h"
#include "core/utils.h"
#include "hal/device.h"
#include "hal/inputs/buttons.h"
#include <Arduino.h>
#include <interface.h>

// The EdgeHax "S3-PRO" carrier. It selects the display and touch defaults for
// this board family; the pins themselves are all set explicitly below.
#define VAJRA_MODEL "EdgeHax S3-PRO"

// =====================================================================================
//  TWO HARD CONSTRAINTS ON THIS BOARD - read before changing any pin
// =====================================================================================
//
//  NOTE 1 - CC1101 GDO2 must stay UNWIRED.
//    Bruce's `SPIPins` is {sck, miso, mosi, cs, io0, io2}. io2 is the CC1101's
//    GDO2 pin, used ONLY by rf_listen.cpp / rf_signal_spectrum() to count pulses
//    in hardware. Nothing else in the firmware touches it. It is deliberately
//    left as GPIO_NUM_NC here, because GPIO 14 - the pin we used to give it -
//    is now the SD card's DAT2 line. Sub-GHz record, replay, brute-force and
//    every protocol decoder keep working; only the spectrum screen loses its
//    hardware pulse counter.
//
//  NOTE 2 - the onboard microSD slot is HARD-WIRED on the EdgeHax S3-PRO.
//    Confirmed on Edgehax's own pinout sheet and in the S3-PRO silkscreen:
//        SD   GPIO        SD   GPIO
//        D2    9          CMD  11
//        D3   10          CLK  12
//        D0   13          D1   14
//    It cannot be re-routed, so those six GPIOs belong to the card whether you
//    use it or not. Consequences:
//      * The shared SPI bus (SCK 12 / MOSI 11 / MISO 13) is permanently loaded.
//      * CMD (11), D3 (10) and D2 (9) pull the CC1101's MOSI / CS / GDO0 lines.
//        The card is only driven while a transfer is running, so this is safe -
//        but it means the SD bus and the radio bus cannot run at the same time.
//      * D1 (14) used to be the 315 MHz receiver input. That is why the receiver
//        moved to GPIO 43 - it cannot live on a card line without fighting the
//        filesystem. GPIO 14 is now purely SD.
//    Everything else on the board was moved OFF these six pins to make room.
//    If you ever swap the slot for an SPI breakout, set USE_SD_MMC off and put
//    a free pin in SDCARD_bus.cs instead.
// =====================================================================================

// -------------------------------------------------------------------------------------
//  BUTTON PINS
//  Bruce's 5-button layout is positional (src/hal/inputs/buttons.h):
//      btn1 = Prev, btn2 = Next, btn3 = Up, btn4 = Down, btn5 = Sel
//      Prev + Next pressed together = Esc
//  That matches VAJRA's physical row: Left, Right, Up, Down, OK
// -------------------------------------------------------------------------------------
#define BTN_PREV 38
#define BTN_NEXT 39
#define BTN_UP   40
#define BTN_DOWN 41
#define BTN_SEL  42

static DeviceButtons buttonsCfg() {
    DeviceButtons cfg;
    cfg.btn1 = BTN_PREV;
    cfg.btn2 = BTN_NEXT;
    cfg.btn3 = BTN_UP;
    cfg.btn4 = BTN_DOWN;
    cfg.btn5 = BTN_SEL;
    cfg.btn6 = -1;
    cfg.pullup = true;      // buttons wired to GND, internal pull-ups on
    cfg.activeHigh = false; // pressed = LOW
    return cfg;
}

// -------------------------------------------------------------------------------------
//  _setup_gpio()  -  runs BEFORE display and filesystem
// -------------------------------------------------------------------------------------
void _setup_gpio() {
    // ---- I2C: one bus, three devices ------------------------------------------------
    // OLED 0x3C, PN532 0x24, Si5351 0x60 - three different addresses, no conflict.
    bruceConfigPins.i2c_bus = {(gpio_num_t)8, (gpio_num_t)18};     // sda, scl
    bruceConfigPins.sys_i2c = {(gpio_num_t)8, (gpio_num_t)18};

    // ---- UART: RDM6300 125 kHz reader ---------------------------------------------
    // RDM6300 TX -> ESP32 GPIO 6  (through a 1k/2k divider, it is 5 V logic)
    // The RDM6300 has no RX pin in read-only mode, and GPIO 33-37 are reserved for
    // the N16R8's in-package octal PSRAM. TX is therefore set to -1 (unused).
    // NOTE: GPIO 43/44 are UART0 on this board - deliberately NOT used.
    bruceConfigPins.uart_bus = {(gpio_num_t)6, (gpio_num_t)-1};    // rx, tx(unused)
    // rfid125.cpp reads bruceConfigPins.uart_bus, so this one line is what makes
    // Bruce's "RFID 125 kHz" reader work on VAJRA.

    // ---- SPI: CC1101 + NRF24 share SCK/MISO/MOSI, separate CS ---------------------
    //  GDO2 / io2 is GPIO_NUM_NC - see NOTE 1 at the top of this file.
    bruceConfigPins.CC1101_bus = {
        (gpio_num_t)12, (gpio_num_t)13, (gpio_num_t)11, (gpio_num_t)10, (gpio_num_t)9,
        (gpio_num_t)GPIO_NUM_NC
    }; // sck, miso, mosi, cs, gdo0, gdo2(unused)
    bruceConfigPins.NRF24_bus = {
        (gpio_num_t)12, (gpio_num_t)13, (gpio_num_t)11, (gpio_num_t)5, (gpio_num_t)4
    };
 // sck, miso, mosi, csn, ce
    bruceConfigPins.outer_bus = {(gpio_num_t)12, (gpio_num_t)13, (gpio_num_t)11, GPIO_NUM_NC};

    // ---- LoRa SX1278 (433 MHz) ------------------------------------------------
    // Shares SCK/MISO/MOSI with CC1101 + NRF24 + TFT; CS 3 keeps it apart.
    //   io0 = RST, io2 = DIO0/IRQ  - LoRaRF.cpp REFUSES to start without an IRQ
    //   pin ("LoRa IRQ pin not configured!"), so it cannot be left NC.
    // BUSY is SX1262-only, so it costs no pin here.
    // GPIO 26/27 are ordinary digital pins on the S3 (also ADC2, unused here).
    bruceConfigPins.LoRa_bus = {
        (gpio_num_t)12, (gpio_num_t)13, (gpio_num_t)11,
        (gpio_num_t)3,             // cs
        (gpio_num_t)27,            // io0 = reset
        (gpio_num_t)26             // io2 = dio0 / irq
    };

    // ---- PN532 NFC ----------------------------------------------------------------
    bruceConfigPins.PN532_bus = {
        (gpio_num_t)8, (gpio_num_t)18, (gpio_num_t)21, (gpio_num_t)17
    }; // sda, scl, rst, irq

    // ---- module selection ---------------------------------------------------------
    bruceConfigPins.rfModule = CC1101_SPI_MODULE;
    bruceConfigPins.rfidModule = PN532_I2C_MODULE;

    // ---- IR -----------------------------------------------------------------------
    bruceConfigPins.irTx = 16;
    bruceConfigPins.irRx = 15;

    // ---- 315 MHz one-pin pair -----------------------------------------------------
    //  TX 48 -> 45 : GPIO 48 is the battery ADC (ADC1, survives Wi-Fi).
    //  RX 14 -> 43 : GPIO 14 is the SD card's DAT1 line (NOTE 2), so the receiver
    //                could not work there. 43 is UART0's RX pad but UART0 is not
    //                used for anything here (console is native USB-CDC), so it is
    //                free. It is a strapping-free, plain input pin.
    //  This pair is NOT redundant: the CC1101 board is the 433 MHz variant, tuned
    //  for 387-464 MHz. 315 MHz is a different board (300-348 MHz matching), so
    //  the 315 receiver stays.
    bruceConfigPins.rfTx = 45;
    bruceConfigPins.rfRx = 43;

    // ---- 1-Wire / iButton (DS18B20 + RW1990 share it, 4.7k pull-up) ---------------
    bruceConfigPins.iButton = 7;

    // ---- Buzzer + vibration motor -------------------------------------------------
    bruceConfigPins.buzzer = 47;   // through 1k to 2N2222 base
    // Vibration motor has no bruceConfigPins field in Bruce; it is driven by
    // vajra_hw.cpp (module VAJRA) on GPIO 46. GPIO46 is a strapping pin: it MUST be
    // pulled LOW at reset (10k to GND). Driving it high after boot is fine.

    // ---- SD card ------------------------------------------------------------------
    //  The onboard slot is SDMMC 1-bit, hard-wired by EdgeHax:
    //      CLK 12 / CMD 11 / D0 13      (the three lines SDMMC actually uses)
    //      D3 10 / D1 9  / D2 14       (also wired, must be parked as inputs)
    //  See NOTE 2 at the top of this file.
    //
    //  SPIPins field order is  { sck, miso, mosi, cs }. Here they carry
    //  CLK, D0, CMD, D3 respectively - the same four signals an SPI-mode card
    //  needs - so the struct stays valid even though the driver is SDMMC.
    //  The explicit gpio_num_t casts are required: a bare int list is ambiguous.
    bruceConfigPins.SDCARD_bus = {
        (gpio_num_t)12, (gpio_num_t)13, (gpio_num_t)11, (gpio_num_t)10
    };   // CLK, D0, CMD, D3

    //  Park the two lines SDMMC does not drive. Leaving them floating lets the
    //  card latch into SPI mode on init, which presents as a dead socket.
    pinMode(9, INPUT_PULLUP);
    pinMode(14, INPUT_PULLUP);

    //  Park it HIGH immediately so the card deselects while the radios boot.
    pinMode(bruceConfigPins.SDCARD_bus.cs, OUTPUT);
    digitalWrite(bruceConfigPins.SDCARD_bus.cs, HIGH);

    // ---- park every CS line HIGH before anything talks SPI ------------------------
    pinMode(bruceConfigPins.CC1101_bus.cs, OUTPUT);
    digitalWrite(bruceConfigPins.CC1101_bus.cs, HIGH);
    pinMode(bruceConfigPins.NRF24_bus.cs, OUTPUT);
    digitalWrite(bruceConfigPins.NRF24_bus.cs, HIGH);
    pinMode(bruceConfigPins.LoRa_bus.cs, OUTPUT);
    digitalWrite(bruceConfigPins.LoRa_bus.cs, HIGH);
    // SX1278 RESET is active LOW: hold it in reset so the radio cannot drive
    // MISO while the SD card or another radio owns the bus.
    pinMode(bruceConfigPins.LoRa_bus.io0, OUTPUT);
    digitalWrite(bruceConfigPins.LoRa_bus.io0, LOW);

    // ---- battery voltage sense ---------------------------------------------------
    //  Bruce reads the divider through -DANALOG_BAT_PIN, set in vajra-s3.ini:
    //      -DANALOG_BAT_PIN=5 -DANALOG_BAT_MULTIPLIER=2.0f
    //  A 100k/100k divider on the 18650 cell halves the voltage, so 4.20 V full
    //  charge arrives as 2.10 V - comfortably inside the ESP32-S3 ADC range.
    //  GPIO 48 is ADC1, which keeps working while Wi-Fi is on (ADC2 does not).
    //
    //  This pin used to drive the separate 315 MHz transmitter. That moved to
    //  GPIO 45 because a real battery reading is worth more than a second
    //  315 MHz transmitter - and the 315 pair is not redundant either way: our
    //  CC1101 is the 433 MHz variant (387-464 MHz matching), it cannot reach
    //  315 MHz. Both 315 lines moved: TX 48 -> 45, RX 14 -> 43.
    analogReadResolution(12);
    pinMode(48, INPUT);

    // ---- extra outputs VAJRA owns ------------------------------------------------
    pinMode(46, OUTPUT);          // vibration motor gate (10k pull-down mandatory)
    digitalWrite(46, LOW);

    // ---- input HAL ---------------------------------------------------------------
    // count MUST match the hal_buttons_poll_N() called in InputHandler()
    hal_buttons_init(buttonsCfg(), 5);

    bruceConfigPins.rotation = 0;
}

void _post_setup_gpio() {
    // Nothing needed: the display is handled by vajra_ui.cpp (I2C SSD1306),
    // which is started from the VAJRA menu module, not from here.
}

// -------------------------------------------------------------------------------------
//  InputHandler()  -  read the hardware, set the globals, never block
// -------------------------------------------------------------------------------------
void InputHandler(void) {
    hal_buttons_poll_5(buttonsCfg());
}

void powerOff() {}
void checkReboot() {}
