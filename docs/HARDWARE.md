# Hardware notes

The single most important wiring fact about this board — and the easiest to get wrong — is the
onboard microSD slot. The EdgeHax S3-PRO's card slot is soldered directly to six GPIOs and cannot
be re-routed. Confirmed on Edgehax's own pinout sheet and on the silkscreen next to the slot:

| SD signal | GPIO | What else wanted that pin |
|---|---|---|
| D1 | 9 | CC1101 GDO0 |
| D3 | 10 | CC1101 CS |
| CMD | 11 | SPI MOSI |
| CLK | 12 | SPI SCK |
| D0 | 13 | SPI MISO |
| D2 | 14 | 315 MHz receiver |

All six are shared, and **none of them can be moved**. How VAJRA handles it:

- The card runs on **native SDMMC, 1-bit**, which needs only CLK, CMD and D0. The card is
  silent unless a transfer is in flight, so the CC1101, NRF24 and display keep their bus.
- **CC1101 GDO2 is left unwired.** It is used by exactly one thing — the hardware pulse
  counter behind the spectrum screen. Record, replay, brute-force and every protocol
  decoder are unaffected.
- **The 315 MHz receiver is disabled at runtime.** The CC1101 already covers 300–348 MHz,
  so it was redundant anyway. It moved from GPIO 48 so the battery ADC could take 48.
- Everything else on the board was moved off these six pins to make room. GPIO 3 is now
  free — it used to hold an SD chip-select for an external card reader that this board
  does not need.

Firmware side: `-D USE_SD_MMC=1 -D BOARD_HAS_SDMMC=1 -D SDMMC_CLK=12 -D SDMMC_CMD=11
-D SDMMC_D0=13 -D SDMMC_D3=10 -D SDMMC_D1=9 -D SDMMC_D2=14`, set in
[`boards/vajra-s3/vajra-s3.ini`](boards/vajra-s3/vajra-s3.ini).

---
