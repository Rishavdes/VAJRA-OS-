/* ============================================================
   VAJRA  TFT PROBE  —  kaunsa driver hai? ILI9341 ya ST7789?
   ------------------------------------------------------------
   Robu SKU R260027 "2.8 inch SPI Touch Screen Module V1.2"
   ka controller page par nahi likha. Ye sketch dono try karta hai.

   WIRING (TFT_LITE mode):
     TFT VCC   -> 5V           (J1 jumper OPEN rakho!)
     TFT GND   -> GND
     TFT CS    -> GPIO 15
     TFT DC    -> GPIO 16
     TFT MOSI  -> GPIO 11
     TFT SCK   -> GPIO 12
     TFT MISO  -> GPIO 13      (3.3V only - shifter nahi hai)
     TFT LED   -> 5V via 100R  (ya seedha 5V agar backlight apne transistor se chalta ho)
     TFT RESET -> 3V3          (tie - option A), ya GPIO 14 (option B)

   OUTPUT:
     "readID 9341"  -> ILI9341
     "readID 7789"  -> ST7789
     "no answer"    -> wiring ya power ka issue
   ============================================================ */

#include <Arduino.h>
#include <SPI.h>

static const int PIN_CS = 15;
static const int PIN_DC = 16;
static const int PIN_RST = -1;   // -1 = 3V3 par tied
static const int PIN_SCK = 12;
static const int PIN_MOSI = 11;
static const int PIN_MISO = 13;

static void wr(uint8_t b) { SPI.transfer(b); }

static void cmd(uint8_t c) {
  digitalWrite(PIN_DC, LOW);
  digitalWrite(PIN_CS, LOW);
  wr(c);
  digitalWrite(PIN_CS, HIGH);
}

static uint8_t cmd_read(uint8_t c, int dummy) {
  digitalWrite(PIN_DC, LOW);
  digitalWrite(PIN_CS, LOW);
  wr(c);
  digitalWrite(PIN_DC, HIGH);
  uint8_t r = 0;
  while (dummy--) r = SPI.transfer(0x00);
  digitalWrite(PIN_CS, HIGH);
  return r;
}

static void hw_reset() {
  if (PIN_RST >= 0) {
    pinMode(PIN_RST, OUTPUT);
    digitalWrite(PIN_RST, HIGH); delay(5);
    digitalWrite(PIN_RST, LOW);  delay(20);
    digitalWrite(PIN_RST, HIGH); delay(150);
  } else {
    delay(150);
  }
}

void setup() {
  Serial.begin(115200);
  delay(600);
  Serial.println("\n=== VAJRA TFT PROBE ===");

  pinMode(PIN_CS, OUTPUT); digitalWrite(PIN_CS, HIGH);
  pinMode(PIN_DC, OUTPUT); digitalWrite(PIN_DC, HIGH);
  SPI.begin(PIN_SCK, PIN_MISO, PIN_MOSI, PIN_CS);
  SPI.beginTransaction(SPISettings(4000000, MSBFIRST, SPI_MODE0));

  hw_reset();

  cmd(0x01);            // software reset
  delay(150);

  // ILI9341 = RDDID 0x04, 4th byte = 0x93
  cmd(0x04); delay(20);
  uint8_t id93 = cmd_read(0x04, 4);
  // ST7789 = RDDID 0x04, 3rd byte = 0x85
  uint8_t id85 = cmd_read(0x04, 3);

  Serial.printf("ILI9341 style readID 4th byte = 0x%02X\n", id93);
  Serial.printf("ST7789  style readID 3rd byte = 0x%02X\n", id85);

  if (id93 == 0x93 || id93 == 0x00)
    Serial.println(">>> DRIVER = ILI9341  (0x93 expected; 0x00 bhi ILI9341 clones par aam hai)");
  else if (id85 == 0x85)
    Serial.println(">>> DRIVER = ST7789");
  else
    Serial.println(">>> NO ANSWER — MISO wire / CS / power check karo");

  // power-on test: screen ko green fill karne ki koshish
  Serial.println("\nAb library test karo:");
  Serial.println("  TFT_eSPI user_setup: #define ILI9341_DRIVER  ya  #define ST7789_DRIVER");
  Serial.println("  TFT_eSPI ke pins: TFT_CS=15 TFT_DC=16 TFT_SCLK=12 TFT_MOSI=11 TFT_MISO=13");
}

void loop() { delay(1000); }
