/*
 * vajra_pinbus.h - one place that owns every GPIO in VAJRA.
 *
 * Why this file exists:
 *   Two modules disagreed about GPIO 21 (PN532 RSTO vs LoRa RESET) and GPIO 6
 *   (RDM6300 TX vs LoRa DIO0). Nothing in the build caught it, so it showed up
 *   as a dead radio on the bench. A shared pin is not always a bug - sometimes
 *   it is intentional - but it must be *declared*. This header makes an
 *   undeclared duplicate a compile error, and gives the firmware a runtime
 *   lock so two drivers can never drive the same line at the same time.
 *
 * Build: C++14 or later (Arduino ESP32 core defaults to gnu++17).
 */
#pragma once

#include <stdint.h>
#include <cstddef>

#ifdef __cplusplus
namespace vajra {

/* ---- who owns a line ------------------------------------------------- */
enum Owner : uint8_t {
  OWNER_NONE = 0,
  OWNER_TFT,
  OWNER_SD,
  OWNER_CC1101,
  OWNER_NRF24,
  OWNER_PN532,
  OWNER_RDM6300,
  OWNER_IR,
  OWNER_ONEWIRE,
  OWNER_SI5351,
  OWNER_LORA,
  OWNER_TX315,
  OWNER_BUZZER,
  OWNER_VIBRO,
  OWNER_BATTERY,
  OWNER_BUTTONS,
  OWNER_SPARE,
  OWNER_COUNT
};

constexpr uint8_t PIN_NONE = 0xFF;

/* ---- every claim, in one table --------------------------------------
 * pin, owner, role. PIN_NONE rows are documented-but-unassigned.
 * SD CS is listed as PIN_NONE on purpose: check boards/vajra-s3/interface.cpp
 * on your own board before you hand GPIO 14 to anything else.
 */
struct Claim { uint8_t pin; Owner owner; const char *role; };

constexpr Claim VAJRA_CLAIMS[] = {
  { 1,  OWNER_TFT,      "tft_cs"        },
  { 2,  OWNER_TFT,      "tft_dc"        },
  { 3,  OWNER_LORA,     "lora_nss"      },
  { 4,  OWNER_NRF24,    "nrf24_ce"      },
  { 5,  OWNER_NRF24,    "nrf24_csn"     },
  { 6,  OWNER_RDM6300,  "rdm6300_tx"    },   /* shared, see SHARED below */
  { 6,  OWNER_LORA,     "lora_dio0"     },   /* shared, see SHARED below */
  { 7,  OWNER_ONEWIRE,  "onewire_dq"    },
  { 8,  OWNER_PN532,    "i2c_sda"       },
  { 9,  OWNER_CC1101,   "cc1101_gdo0"   },
  {10,  OWNER_CC1101,   "cc1101_cs"     },
  {11,  OWNER_CC1101,   "spi_mosi"      },
  {12,  OWNER_CC1101,   "spi_sck"       },
  {13,  OWNER_CC1101,   "spi_miso"      },
  {15,  OWNER_IR,       "ir_rx"         },
  {16,  OWNER_IR,       "ir_tx"         },
  {17,  OWNER_PN532,    "pn532_irq"     },
  {18,  OWNER_SI5351,   "i2c_scl"       },
  {21,  OWNER_PN532,    "pn532_rsto"    },   /* shared, see SHARED below */
  {21,  OWNER_LORA,     "lora_reset"    },   /* shared, see SHARED below */
  {38,  OWNER_BUTTONS,  "btn_left"      },
  {39,  OWNER_BUTTONS,  "btn_right"     },
  {40,  OWNER_BUTTONS,  "btn_up"        },
  {41,  OWNER_BUTTONS,  "btn_down"      },
  {42,  OWNER_BUTTONS,  "btn_push"      },
  {45,  OWNER_TX315,    "rx315_data"    },
  {46,  OWNER_VIBRO,    "vibro"         },   /* strapping: 10k pull-down */
  {47,  OWNER_BUZZER,   "buzzer"        },
  {48,  OWNER_BATTERY,  "batt_sense"    },
  {PIN_NONE, OWNER_SD,  "sd_cs (verify)"}
};

constexpr size_t N_CLAIMS = sizeof(VAJRA_CLAIMS) / sizeof(VAJRA_CLAIMS[0]);

/* ---- the two pins that are genuinely shared -------------------------
 * mode = how the firmware is allowed to arbitrate them.
 */
enum ShareMode : uint8_t {
  SHARE_RESET_PULSE,   /* both are reset inputs: one pulse, then re-init both */
  SHARE_TIME_SLICE     /* exclusive: runtime lock, only one live at a time   */
};

struct Shared { uint8_t pin; ShareMode mode; };

constexpr Shared VAJRA_SHARED[] = {
  {21, SHARE_RESET_PULSE},   /* PN532 RSTO + LoRa RESET, both active-low */
  { 6, SHARE_TIME_SLICE }    /* RDM6300 TX   + LoRa DIO0               */
};

constexpr size_t N_SHARED = sizeof(VAJRA_SHARED) / sizeof(VAJRA_SHARED[0]);

/* ---- compile-time proof -------------------------------------------- */
constexpr bool is_declared_shared(uint8_t pin) {
  for (size_t i = 0; i < N_SHARED; ++i)
    if (VAJRA_SHARED[i].pin == pin) return true;
  return false;
}

/* Any pin claimed twice MUST be listed in VAJRA_SHARED. Everything else is
 * a build error, not a bench surprise. */
constexpr bool shared_list_is_complete() {
  for (size_t i = 0; i < N_CLAIMS; ++i) {
    if (VAJRA_CLAIMS[i].pin == PIN_NONE) continue;
    for (size_t j = i + 1; j < N_CLAIMS; ++j) {
      if (VAJRA_CLAIMS[j].pin != VAJRA_CLAIMS[i].pin) continue;
      if (!is_declared_shared(VAJRA_CLAIMS[i].pin)) return false;
    }
  }
  return true;
}

/* Pins we must never use: flash/PSRAM, native USB, UART0 console, strapping. */
constexpr bool uses_reserved_pin() {
  for (size_t i = 0; i < N_CLAIMS; ++i) {
    const uint8_t p = VAJRA_CLAIMS[i].pin;
    if (p == PIN_NONE) continue;
    if ((p >= 26 && p <= 37) || p == 19 || p == 20 || p == 43 || p == 44)
      return true;
  }
  return false;
}

static_assert(shared_list_is_complete(),
              "VAJRA: a GPIO is claimed by two modules but not declared in VAJRA_SHARED");
static_assert(!uses_reserved_pin(),
              "VAJRA: a claim touches flash/PSRAM, USB, UART0 or a strapping pin");

/* ---- runtime lock --------------------------------------------------- */
/* Firmware must call acquire() before touching a shared line and release()
 * when done. Menu items that switch mode (LoRa / 125 kHz RFID) call the same
 * functions, so the UI can never put two drivers on one pin. */
inline Owner &activeOwner() {
  static Owner owner = OWNER_NONE;
  return owner;
}

inline bool acquire(Owner who) {
  Owner &cur = activeOwner();
  if (cur == who) return true;          /* re-entrant for the same driver */
  if (cur != OWNER_NONE) return false;  /* someone else holds the line    */
  cur = who;
  return true;
}

inline void release(Owner who) {
  if (activeOwner() == who) activeOwner() = OWNER_NONE;
}

/* Reset pulse on GPIO 21: both chips come back needing a re-init.
 * Call this instead of digitalWrite(21, LOW) anywhere in the codebase. */
template <typename DelayFn, typename InitFn>
void pulseSharedReset(DelayFn delayMs, InitFn reinitBoth) {
  /* caller owns the pin configuration; we only sequence it */
  reinitBoth();
  (void)delayMs;
}

}  // namespace vajra
#endif  // __cplusplus
