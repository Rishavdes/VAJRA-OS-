// VAJRA — onboard LED identification, v2.
//
// v1 printed which GPIO it was driving, which only helps if you are reading the
// serial monitor at the same moment. v2 makes the board say it itself: the number
// of blinks IS the identity. Nobody has to watch a screen.
//
//   GPIO 40  ->  1 slow blink
//   GPIO 41  ->  2 slow blinks
//   GPIO 42  ->  3 slow blinks
//   RGB 48   ->  1 red flash
//   RGB 38   ->  2 red flashes
//   RGB 47   ->  3 red flashes
//
// Then it holds everything off for 8 seconds and repeats, so you can look up,
// take a breath, and watch again without touching anything.
//
// Serial stays on UART0 so it appears on the CH340 port (/dev/ttyUSB0).

#include <Arduino.h>
#include <Adafruit_NeoPixel.h>

const int SINGLE_LEDS[] = {40, 41, 42};
const int N_SINGLE = 3;

const int RGB_CANDIDATES[] = {48, 38, 47};
const int N_RGB = 3;

// One blink unit. Long enough to be unmistakable across a desk.
const int ON_MS  = 600;
const int OFF_MS = 900;
const int GAP_MS = 3500;   // between candidates, so blinks do not run together

void allOff() {
  for (int i = 0; i < N_SINGLE; i++) {
    pinMode(SINGLE_LEDS[i], OUTPUT);
    digitalWrite(SINGLE_LEDS[i], LOW);
  }
}

void blinkCount(int gpio, int times) {
  Serial.printf("\n>>> GPIO %d  --  %d blink(s)  WATCH THE BOARD\n", gpio, times);
  pinMode(gpio, OUTPUT);
  for (int i = 0; i < times; i++) {
    digitalWrite(gpio, HIGH);
    delay(ON_MS);
    digitalWrite(gpio, LOW);
    delay(OFF_MS);
  }
  digitalWrite(gpio, LOW);
  delay(GAP_MS);
}

void flashCount(int gpio, int times) {
  Serial.printf("\n>>> RGB on GPIO %d  --  %d RED flash(es)  WATCH THE BOARD\n", gpio, times);

  Adafruit_NeoPixel px(1, gpio, NEO_GRB + NEO_KHZ800);
  px.begin();
  px.setBrightness(80);
  px.clear();
  px.show();
  delay(200);

  for (int i = 0; i < times; i++) {
    px.setPixelColor(0, px.Color(255, 0, 0));
    px.show();
    delay(ON_MS);
    px.clear();
    px.show();
    delay(OFF_MS);
  }
  px.clear();
  px.show();
  delay(GAP_MS);
}

void setup() {
  Serial.begin(115200);
  delay(1500);

  Serial.println();
  Serial.println("########################################################");
  Serial.println("#  VAJRA LED scan v2                                   #");
  Serial.println("#  BLINKS = IDENTITY.  1 blink = 40, 2 = 41, 3 = 42    #");
  Serial.println("#  Then: 1 red = 48, 2 red = 38, 3 red = 47            #");
  Serial.println("########################################################");
  Serial.printf("Chip  : %s rev %d\n", ESP.getChipModel(), (int)ESP.getChipRevision());
  Serial.printf("Flash : %u MB   PSRAM : %u MB\n",
                (unsigned)(ESP.getFlashChipSize() / (1024 * 1024)),
                (unsigned)(ESP.getPsramSize() / (1024 * 1024)));
  Serial.println("--------------------------------------------------------");

  allOff();
  delay(1000);
}

void loop() {
  Serial.println("\n===== SINGLE-COLOUR LEDs =====");
  for (int i = 0; i < N_SINGLE; i++) blinkCount(SINGLE_LEDS[i], i + 1);
  allOff();

  Serial.println("\n===== RGB LED =====");
  for (int i = 0; i < N_RGB; i++) flashCount(RGB_CANDIDATES[i], i + 1);

  Serial.println("\n===== REST 8 s, then repeat =====");
  delay(8000);
}
