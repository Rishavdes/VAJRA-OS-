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
 *   I2C    SDA 8    SCL 18    OLED 0x3C  PN532 0x24  Si5351 0x60
 *   SPI    SCK 12   MISO 13   MOSI 11
 *   CC1101 CS 10    GDO0 9
 *   NRF24  CSN 5    CE 4
 *   PN532  IRQ 17   RSTO 21
 *   IR     RX 15    TX 16
 *   Buttons 38 39 40 41 42   (Prev Next Up Down Sel)
 *   Buzzer 47       Vibration 46*     1-Wire 7      (*needs 10k pull-down)
 *   RDM6300 RX 6 (via divider)  TX not used (RDM6300 is read-only)
 *   315RX 14       315TX 48
 *   SD card: on-board slot, SDMMC 1-bit on 39/40/41 - CONFLICT, see note below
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
    bruceConfigPins.CC1101_bus = {
        (gpio_num_t)12, (gpio_num_t)13, (gpio_num_t)11, (gpio_num_t)10, (gpio_num_t)9
    }; // sck, miso, mosi, cs, gdo0
    bruceConfigPins.NRF24_bus = {
        (gpio_num_t)12, (gpio_num_t)13, (gpio_num_t)11, (gpio_num_t)5, (gpio_num_t)4
    };
 // sck, miso, mosi, csn, ce
    bruceConfigPins.outer_bus = {(gpio_num_t)12, (gpio_num_t)13, (gpio_num_t)11, GPIO_NUM_NC};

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
    bruceConfigPins.rfTx = 48;
    bruceConfigPins.rfRx = 14;

    // ---- 1-Wire / iButton (DS18B20 + RW1990 share it, 4.7k pull-up) ---------------
    bruceConfigPins.iButton = 7;

    // ---- Buzzer + vibration motor -------------------------------------------------
    bruceConfigPins.buzzer = 47;   // through 1k to 2N2222 base
    // Vibration motor has no bruceConfigPins field in Bruce; it is driven by
    // vajra_hw.cpp (module VAJRA) on GPIO 46. GPIO46 is a strapping pin: it MUST be
    // pulled LOW at reset (10k to GND). Driving it high after boot is fine.

    // ---- SD card ------------------------------------------------------------------
    //  The microSD slot only needs a CS line: MOSI/MISO/SCK are the SAME shared SPI
    //  bus the CC1101 and NRF24 already use, and the SD card is idle whenever their
    //  CS lines are HIGH. That is how every multi-radio ESP32 board does it.
    //
    //  CS = GPIO 3. It is the one pin left free on this build.
    //
    //  GPIO 3 is a strapping pin (JTAG source select). It has an internal pull-up and
    //  we only ever drive it HIGH or idle, so boot is unaffected. Do NOT add an
    //  external pull-down to it.
    //  SPIPins field order is  { sck, miso, mosi, cs }  - not the order you would guess.
    //  The explicit gpio_num_t casts are required: a bare int list is ambiguous here.
    bruceConfigPins.SDCARD_bus = {
        (gpio_num_t)12, (gpio_num_t)13, (gpio_num_t)11, (gpio_num_t)3
    };   // sck, miso, mosi, cs

    //  Park it HIGH immediately so the card deselects while the radios boot.
    pinMode(bruceConfigPins.SDCARD_bus.cs, OUTPUT);
    digitalWrite(bruceConfigPins.SDCARD_bus.cs, HIGH);

    // ---- park every CS line HIGH before anything talks SPI ------------------------
    pinMode(bruceConfigPins.CC1101_bus.cs, OUTPUT);
    digitalWrite(bruceConfigPins.CC1101_bus.cs, HIGH);
    pinMode(bruceConfigPins.NRF24_bus.cs, OUTPUT);
    digitalWrite(bruceConfigPins.NRF24_bus.cs, HIGH);

    // ---- battery voltage sense ---------------------------------------------------
    //  Bruce reads the divider through -DANALOG_BAT_PIN, set in vajra-s3.ini:
    //      -DANALOG_BAT_PIN=5 -DANALOG_BAT_MULTIPLIER=2.0f
    //  A 100k/100k divider on the 18650 cell halves the voltage, so 4.20 V full
    //  charge arrives as 2.10 V - comfortably inside the ESP32-S3 ADC range.
    //  GPIO 48 is ADC1, which keeps working while Wi-Fi is on (ADC2 does not).
    //
    //  This pin used to drive the separate 315 MHz transmitter. That is gone
    //  deliberately: the CC1101 already transmits across 300-348 MHz, so the
    //  315 MHz TX was a duplicate radio path. The 315 MHz RECEIVER (GPIO 14)
    //  is kept, because its wideband front end hears some remotes the CC1101
    //  misses. Trading a redundant transmitter for a real battery reading is
    //  the better deal.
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
