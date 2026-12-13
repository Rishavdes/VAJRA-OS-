// VAJRA -- TFT wiring test.
//
// Prints a self-describing screen and walks the panel through six solid colours
// with the colour name printed in the middle of each. Both matter: a solid
// colour proves the panel is being driven at all, and a legible name proves the
// data lines are in the right order rather than shifted or swapped.
//
// If the backlight comes on but nothing is drawn, the panel is alive and the
// driver chip is wrong -- switch to the ST7789 environment.
// If nothing at all happens, suspect power and the backlight pin before any
// signal wire.

#include <Arduino.h>
#include <TFT_eSPI.h>

TFT_eSPI tft = TFT_eSPI();

struct Swatch {
  uint16_t colour;
  const char *name;
};

void setup() {
  Serial.begin(115200);
  delay(1200);

  Serial.println();
  Serial.println("########################################################");
  Serial.println("#  VAJRA TFT TEST                                      #");
  Serial.println("########################################################");
  Serial.printf("Driver compiled in : %s\n",
#ifdef ILI9341_2_DRIVER
                "ILI9341"
#else
                "ST7789"
#endif
  );
  Serial.printf("MOSI %d  SCLK %d  MISO %d  CS %d  DC %d\n",
                TFT_MOSI, TFT_SCLK, TFT_MISO, TFT_CS, TFT_DC);

  tft.init();
  tft.setRotation(0);
  tft.fillScreen(TFT_BLACK);

  Serial.printf("Panel reports %d x %d\n", tft.width(), tft.height());
  if (tft.width() != 240 || tft.height() != 320) {
    Serial.println("!! Unexpected size -- the driver chip is probably wrong.");
  }

  tft.setTextColor(TFT_WHITE, TFT_BLACK);
  tft.setTextDatum(MC_DATUM);
  tft.drawString("VAJRA", 120, 60, 4);
  tft.drawString("TFT OK", 120, 100, 4);

  const char *drv =
#ifdef ILI9341_2_DRIVER
      "ILI9341";
#else
      "ST7789";
#endif
  tft.drawString(drv, 120, 150, 2);
  tft.drawString("240x320", 120, 180, 2);
  tft.drawString("GPIO 11/12/13", 120, 210, 2);
  tft.drawString("CS 15  DC 16", 120, 235, 2);
  tft.setTextColor(TFT_YELLOW, TFT_BLACK);
  tft.drawString("if you can read this", 120, 275, 2);
  tft.drawString("the wiring is correct", 120, 295, 2);

  Serial.println("Colour walk starting -- watch the panel, then it repeats.");
  Serial.println("Every colour is held for 1.5 s and named on screen.");
}

void loop() {
  static const Swatch swatches[] = {
      {TFT_RED, "RED"},     {TFT_GREEN, "GREEN"}, {TFT_BLUE, "BLUE"},
      {TFT_WHITE, "WHITE"}, {TFT_YELLOW, "YELLOW"}, {TFT_CYAN, "CYAN"},
  };
  const int n = sizeof(swatches) / sizeof(swatches[0]);

  for (int i = 0; i < n; i++) {
    tft.fillScreen(swatches[i].colour);
    // Black text on light colours, white on dark ones, so the name is always
    // readable rather than disappearing into the background.
    uint16_t ink = (i == 3 || i == 4 || i == 5) ? TFT_BLACK : TFT_WHITE;
    tft.setTextColor(ink, swatches[i].colour);
    tft.setTextDatum(MC_DATUM);
    tft.drawString(swatches[i].name, 120, 160, 4);
    tft.drawString("VAJRA", 120, 220, 2);

    Serial.printf("  %-7s shown\n", swatches[i].name);

    // A fresh burst of pixels every 1.5 s proves the link is live, not a
    // single lucky frame captured at power-on.
    delay(1500);
  }

  Serial.println("  -- repeat --");
}
