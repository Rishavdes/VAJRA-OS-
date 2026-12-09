/*
 * =====================================================================================
 *  VAJRA  -  board interface for ESP32-S3-DevKitC-1 N16R8 (Robu R263505)
 * =====================================================================================
 *  Copy this folder into <bruce-repo>/boards/vajra-s3/ and build with:
 *      pio run -e vajra-s3 -t upload
 *
 *  PIN MAP  (this file is the single source of truth - do not duplicate it)
 *  Generated from build/netlist.py, checked by build/validate_netlist.py
 *  ------------------------------------------------------------------------------
 *   BOARD   : ESP32-S3-DevKitC-1 v1.1 N16R8 - 27 usable GPIO on the headers
 *   I2C     : SDA 8    SCL 18      PN532 0x24   Si5351 0x60
 *   SPI     : SCK 12   MISO 13   MOSI 11   (4 devices, own CS each)
 *   TFT     : CS 15    DC 16       ST7789 240x320, RST+BL tied to 3V3
 *   CC1101  : CS 10    GDO0 21     GDO2 not wired
 *   NRF24   : CS 47    CE 48
 *   LoRa    : CS 14    DIO0 6      RST tied to 3V3 (RadioLib rst = -1)
 *   PN532   : RSTO tied to 3V3 (I2C polling)   IRQ not wired
 *   IR      : TX 1     RX 40       (VS1838B)
 *   1-Wire  : 2        (4.7k pull-up to 3V3)
 *   Buzzer  : 42       (1k -> 2N2222, 10k pull-down)
 *   Buttons : PREV 17  NEXT 7  UP 38  DOWN 39  SEL 41
 *   RDM6300 : RX 44    (5V TX -> 10k/20k divider)
 *   315 RX  : DATA 43  (5V -> 10k/20k divider)
 *   Analog  : BATTERY 4   ROCKER_X 9   ROCKER_Y 5     all ADC1
 *   Rocker  : analog mode - VRx 9, VRy 5, switch to GND (no GPIO)
 *
 *   NO microSD. The DevKitC-1 has no SD slot, so USE_SD_MMC is off and the
 *   six GPIOs the EdgeHax used to spend on it are available. No vibration
 *   motor either: with 27 GPIO and 27 signals there is nothing left.
 *
 *   NEVER USE
 *     33-37  octal PSRAM on N16R8 (35/36/37 reach the header but crash)
 *     19, 20 native USB
 *     45     VDD_SPI strap - HIGH at boot and the board never starts
 *     0      onboard BOOT button
 *     26-32  NOT BROKEN OUT on DevKitC-1 at all
 *
 *   ADC RULES (the ESP32-S3 has analog input only on GPIO 1-20)
 *     ADC1 = GPIO1-10   keeps working while Wi-Fi runs  <- everything here
 *     ADC2 = GPIO11-20  dies the moment Wi-Fi starts
 *     GPIO21-48         no ADC channel at all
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
//  NOTE 1 - CC1101 GDO2 is left unwired on purpose.
//    Bruce's SPIPins is {sck, miso, mosi, cs, io0, io2}; io2 is the CC1101's
//    GDO2, used only by the hardware pulse counter in the spectrum screen.
//    No GPIO is spare on this build, so it stays GPIO_NUM_NC. Every protocol
//    decoder, record, replay and brute-force path keeps working - only the
//    spectrum screen loses its hardware counter.
//
//  NOTE 2 - the microSD slot exists, but is left disabled.
//    EdgeHax's pinout PDF confirms a microSD slot on this board. It does NOT
//    say which GPIOs it uses, and both known mappings collide with the radios:
//    the edgehax-style one needs GPIO 12/11/13 (our shared SPI bus) plus 10, 9
//    and 14; the keyestudio-style one needs 39/38/40 (buttons + IR).
//    ESP32-S3's SDMMC peripheral only reaches GPIO 33-48 through IOMUX, and
//    that whole range is PSRAM, UART0, strapping pins or already spoken for.
//    So USE_SD_MMC stays off and this file never touches SDMMC.
//    To find the real mapping, run build/sd_scan/sd_scan.ino.
// =====================================================================================

// -------------------------------------------------------------------------------------
//  BUTTON PINS
//  Bruce's 5-button layout is positional (src/hal/inputs/buttons.h):
//      btn1 = Prev, btn2 = Next, btn3 = Up, btn4 = Down, btn5 = Sel
//      Prev + Next pressed together = Esc
//  That matches VAJRA's physical row: Left, Right, Up, Down, OK
// -------------------------------------------------------------------------------------
#define BTN_PREV 17
#define BTN_NEXT 7
#define BTN_UP   38
#define BTN_DOWN 39
#define BTN_SEL  41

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
    // =================================================================================
    //  All numbers below come from build/netlist.py. Change them there, not here.
    // =================================================================================

    // ---- I2C: one bus, three devices ------------------------------------------------
    // PN532 0x24, Si5351 0x60, OLED 0x3C - three different addresses, no conflict.
    // 4.7k pull-ups on SDA and SCL to 3V3 (one pair, on the bus).
    bruceConfigPins.i2c_bus = {(gpio_num_t)8, (gpio_num_t)18};     // sda, scl
    bruceConfigPins.sys_i2c = {(gpio_num_t)8, (gpio_num_t)18};

    // ---- UART: RDM6300 125 kHz reader ----------------------------------------------
    // RDM6300 TX (5 V) -> 10k/20k divider -> GPIO 44.
    // GPIO 43/44 are UART0's pads, but UART0 is not used here (the console is the
    // native USB-CDC port), so 44 is a free input. 43 carries the 315 MHz receiver.
    // TX is -1: the RDM6300 is read-only, it has no RX line.
    bruceConfigPins.uart_bus = {(gpio_num_t)44, (gpio_num_t)-1};   // rx, tx(unused)

    // ---- SPI: shared bus, four chip selects ----------------------------------------
    // SCK 12 / MISO 13 / MOSI 11 feed the TFT, CC1101, NRF24 and LoRa together.
    // Only one CS may be LOW at a time; every one of them is parked HIGH below.
    //   GDO2 / io2 is GPIO_NUM_NC - see NOTE 1.
    bruceConfigPins.CC1101_bus = {
        (gpio_num_t)12, (gpio_num_t)13, (gpio_num_t)11,
        (gpio_num_t)10,            // cs
        (gpio_num_t)21,            // io0 = GDO0 (packet interrupt)
        (gpio_num_t)GPIO_NUM_NC    // io2 = GDO2, not wired
    };
    bruceConfigPins.NRF24_bus = {
        (gpio_num_t)12, (gpio_num_t)13, (gpio_num_t)11,
        (gpio_num_t)47,            // csn
        (gpio_num_t)48             // ce
    };
    bruceConfigPins.outer_bus = {
        (gpio_num_t)12, (gpio_num_t)13, (gpio_num_t)11, (gpio_num_t)GPIO_NUM_NC
    };

    // ---- LoRa SX1278 433 MHz -------------------------------------------------------
    //   io0 = RST  -> tied to 3V3 on the module, so GPIO_NUM_NC here:
    //                 RadioLib treats -1 as "no reset pin" and skips the pulse.
    //   io2 = DIO0 -> GPIO 6. LoRaRF.cpp refuses to start without an IRQ pin
    //                 ("LoRa IRQ pin not configured!"), so this cannot be NC.
    // BUSY is SX1262-only, so it costs nothing.
    bruceConfigPins.LoRa_bus = {
        (gpio_num_t)12, (gpio_num_t)13, (gpio_num_t)11,
        (gpio_num_t)14,            // cs
        (gpio_num_t)GPIO_NUM_NC,   // io0 = reset (tied to 3V3)
        (gpio_num_t)6              // io2 = dio0 / irq
    };

    // ---- PN532 NFC -----------------------------------------------------------------
    // I2C mode (set the DIP switches on the module first). VCC must be 3.3 V.
    // RSTO is tied to 3V3 - I2C polling does not need a reset line, and the
    // board only has 27 free GPIO for 27 signals.
    bruceConfigPins.PN532_bus = {
        (gpio_num_t)8, (gpio_num_t)18,
        (gpio_num_t)GPIO_NUM_NC,   // rst
        (gpio_num_t)GPIO_NUM_NC    // irq
    };

    // ---- module selection ----------------------------------------------------------
    bruceConfigPins.rfModule = CC1101_SPI_MODULE;
    bruceConfigPins.rfidModule = PN532_I2C_MODULE;

    // ---- IR ------------------------------------------------------------------------
    // TX on 1 through a 100 ohm series resistor, RX on 40 (VS1838B, 3.3 V).
    bruceConfigPins.irTx = 1;
    bruceConfigPins.irRx = 40;

    // ---- 315 MHz receiver ----------------------------------------------------------
    // DATA (5 V) -> 10k/20k divider -> GPIO 43. The transmitter half of the kit is
    // not wired: CC1101 covers 433 MHz, and a second TX would only cost a divider.
    bruceConfigPins.rfRx = 43;

    // ---- 1-Wire / iButton ----------------------------------------------------------
    // DS18B20 and RW1990 share it. 4.7k pull-up to 3V3 is mandatory.
    bruceConfigPins.iButton = 2;

    // ---- Buzzer --------------------------------------------------------------------
    // GPIO 42 -> 1k -> 2N2222 base, emitter to GND, collector to the buzzer's -.
    // 10k base-to-GND pull-down keeps it silent during the boot glitch window.
    bruceConfigPins.buzzer = 42;

    // ---- park every chip select HIGH before anything talks SPI ---------------------
    pinMode(bruceConfigPins.CC1101_bus.cs, OUTPUT);
    digitalWrite(bruceConfigPins.CC1101_bus.cs, HIGH);
    pinMode(bruceConfigPins.NRF24_bus.cs, OUTPUT);
    digitalWrite(bruceConfigPins.NRF24_bus.cs, HIGH);
    pinMode(bruceConfigPins.LoRa_bus.cs, OUTPUT);
    digitalWrite(bruceConfigPins.LoRa_bus.cs, HIGH);

    // ---- battery voltage sense -----------------------------------------------------
    // 100k/100k divider on the 18650 CELL (not on the 5 V rail - that is regulated
    // and tells you nothing). GPIO 4 is ADC1_CH3: the bank that survives Wi-Fi.
    //      cell +  --[100k]--+--[100k]--  cell -
    //                        |
    //                     GPIO 4
    // 4.20 V full arrives as 2.10 V; ANALOG_BAT_MULTIPLIER=2.0f undoes it.
    analogReadResolution(12);
    pinMode(4, INPUT);

    // ---- input HAL -----------------------------------------------------------------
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
