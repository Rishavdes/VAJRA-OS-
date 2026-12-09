/*
 * VAJRA — SD PIN FINDER
 * Board: EdgeHax S3-PRO (ESP32-S3-WROOM-1 N16R8) with onboard microSD
 *
 * PURPOSE
 *   The board has a microSD slot, but the pins it is soldered to are not
 *   documented in the public pinout. This sketch finds them safely.
 *
 * HOW IT WORKS
 *   For every candidate pin triple/quad it tries to mount the card with
 *   SDMMC 1-bit and then SPI mode. It never drives 5 V anywhere and it skips
 *   the pins that would crash the board (PSRAM / USB / strap).
 *
 * HOW TO RUN
 *   1. Insert a FAT32-formatted microSD card.
 *   2. Flash this sketch:  pio run -e vajra-s3 -t upload  (or arduino-cli)
 *   3. Open the serial monitor at 115200.
 *   4. Copy the ">>> FOUND" lines back to the assistant.
 *
 * SAFETY
 *   GPIO 35/36/37 (octal PSRAM), 19/20 (USB) are never touched.
 *   GPIO 45/46/0 (strapping / boot) are never touched as outputs.
 */

#include <SD.h>
#include <SD_MMC.h>
#include <SPI.h>

// Candidate pins for the SD data lines (CLK / CMD / D0 / D3)
static const int CAND[] = {1, 2, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14,
                           15, 16, 17, 18, 21, 38, 39, 40, 41, 42, 43, 44,
                           47, 48};
static const int NCAND = sizeof(CAND) / sizeof(CAND[0]);

// Never touch these - the board dies
bool forbidden(int p) {
  return p == 35 || p == 36 || p == 37 ||           // octal PSRAM
         p == 19 || p == 20 ||                      // native USB
         p == 45 || p == 46 || p == 0;              // strapping / boot
}

// ---------------------------------------------------------------- SDMMC 1-bit
bool trySDMMC(int clk, int cmd, int d0) {
  if (forbidden(clk) || forbidden(cmd) || forbidden(d0)) return false;
  if (clk == cmd || clk == d0 || cmd == d0) return false;

  SD_MMC.end();
  if (!SD_MMC.setPins(clk, cmd, d0)) return false;

  // 1-bit mode: d1..d3 unused
  if (!SD_MMC.begin("/sdcard", true, false, 4000, 5)) return false;

  uint8_t t = SD_MMC.cardType();
  bool ok = (t != CARD_NONE);
  if (ok) {
    Serial.printf(">>> FOUND SDMMC  CLK=%d  CMD=%d  D0=%d  type=%u  sizeMB=%llu\n",
                  clk, cmd, d0, t, SD_MMC.cardSize() / (1024ULL * 1024ULL));
  }
  SD_MMC.end();
  return ok;
}

// ---------------------------------------------------------------- SPI mode
bool trySPI(int sck, int miso, int mosi, int cs) {
  if (forbidden(sck) || forbidden(miso) || forbidden(mosi) || forbidden(cs))
    return false;

  SPI.end();
  SPI.begin(sck, miso, mosi, cs);
  bool ok = SD.begin(cs, SPI, 4000000);
  if (ok) {
    Serial.printf(">>> FOUND SPI  SCK=%d  MISO=%d  MOSI=%d  CS=%d  sizeMB=%llu\n",
                  sck, miso, mosi, cs, SD.cardSize() / (1024ULL * 1024ULL));
  }
  SD.end();
  return ok;
}

void setup() {
  Serial.begin(115200);
  delay(1500);
  Serial.println("\n\n=== VAJRA SD PIN FINDER ===");
  Serial.printf("candidates: %d pins\n", NCAND);

  int hits = 0;

  // ---- Phase 1: the classic EdgeHax / FSPI mapping -----------------------
  Serial.println("\n-- phase 1: known-good guesses --");
  hits += trySDMMC(12, 11, 13);        // CLK, CMD, D0
  hits += trySDMMC(39, 38, 40);        // keyestudio MB0184 style
  hits += trySPI(12, 13, 11, 10);
  hits += trySPI(12, 13, 11, 14);

  // ---- Phase 2: brute force SDMMC triples ------------------------------
  if (!hits) {
    Serial.println("\n-- phase 2: brute force (slow, ~2 min) --");
    for (int i = 0; i < NCAND; i++)
      for (int j = 0; j < NCAND; j++)
        for (int k = 0; k < NCAND; k++) {
          if (hits > 2) break;
          if (trySDMMC(CAND[i], CAND[j], CAND[k])) hits++;
          yield();
        }
  }

  // ---- Phase 3: brute force SPI quads on the shared bus -----------------
  if (!hits) {
    Serial.println("\n-- phase 3: SPI brute force --");
    for (int i = 0; i < NCAND; i++)
      for (int j = 0; j < NCAND; j++)
        for (int k = 0; k < NCAND; k++)
          for (int m = 0; m < NCAND; m++) {
            if (hits > 2) break;
            if (trySPI(CAND[i], CAND[j], CAND[k], CAND[m])) hits++;
            yield();
          }
  }

  Serial.println("\n=== RESULT ===");
  if (hits == 0) {
    Serial.println("No mount succeeded.");
    Serial.println("Check: card is FAT32, inserted fully, board has the slot populated.");
  } else {
    Serial.println("Copy every >>> FOUND line back to the assistant.");
  }
  Serial.println("=== DONE ===");
}

void loop() { delay(10000); }
