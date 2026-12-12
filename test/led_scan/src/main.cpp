// VAJRA — identify which GPIO drives which onboard LED.
//
// The vendor pinout sheet lists three single-colour LEDs on GPIO 40, 41 and 42,
// and says nothing about a fourth. The board has six LEDs in total. Four of them
// can be driven from the ESP32; the other two are hardware status LEDs (power
// and charge) wired to the supply and the charger IC.
//
// So this sketch drives the four candidate data pins one at a time and tells you
// which one it is on, then runs the rainbow LED through red, green and blue.
// Watch the board while it runs. Whatever lights up, that is the answer --
// no guessing, no datasheet archaeology.
//
// Serial stays on UART0 so it appears on the CH340 port (/dev/ttyUSB0).

#include <Arduino.h>
#include <Adafruit_NeoPixel.h>

// Single-colour LEDs. Driven HIGH = on (they were on in the factory demo).
const int SINGLE_LEDS[] = {40, 41, 42};
const int N_SINGLE = 3;

// Candidate for the addressable RGB LED. 48 is the usual choice on S3 boards.
// 38 and 47 are tried afterwards in case this board differs.
const int RGB_CANDIDATES[] = {48, 38, 47};
const int N_RGB = 3;

void settle() {
  for (int i = 0; i < N_SINGLE; i++) {
    pinMode(SINGLE_LEDS[i], OUTPUT);
    digitalWrite(SINGLE_LEDS[i], LOW);
  }
  delay(200);
}

void trySingleLed(int gpio) {
  Serial.printf("\n>>> GPIO %d : HIGH now, watch the board (2 s)\n", gpio);
  pinMode(gpio, OUTPUT);
  digitalWrite(gpio, HIGH);
  delay(2000);
  digitalWrite(gpio, LOW);
  delay(500);
  Serial.printf("    GPIO %d : LOW again\n", gpio);
}

void tryRgb(int gpio) {
  Serial.printf("\n>>> RGB candidate GPIO %d : red, green, blue (2 s each)\n", gpio);

  Adafruit_NeoPixel px(1, gpio, NEO_GRB + NEO_KHZ800);
  px.begin();
  px.setBrightness(60);   // 60/255 -- keep it gentle, it is very bright
  px.clear();
  px.show();
  delay(300);

  const uint32_t colours[3] = {
    px.Color(255, 0, 0),
    px.Color(0, 255, 0),
    px.Color(0, 0, 255)
  };
  const char *names[3] = {"RED", "GREEN", "BLUE"};

  for (int i = 0; i < 3; i++) {
    px.setPixelColor(0, colours[i]);
    px.show();
    Serial.printf("    RGB candidate %d : %s\n", gpio, names[i]);
    delay(2000);
  }

  px.clear();
  px.show();
  delay(400);
}

void setup() {
  Serial.begin(115200);
  delay(1500);   // give the CH340 port time to come up after reset

  Serial.println();
  Serial.println("========================================================");
  Serial.println(" VAJRA  --  onboard LED identification");
  Serial.println(" Watch the board. Nothing else matters right now.");
  Serial.println("========================================================");
  Serial.printf("Chip     : %s  rev %d\n", ESP.getChipModel(), (int)ESP.getChipRevision());
  Serial.printf("Cores    : %d   CPU %u MHz\n", (int)ESP.getChipCores(), (unsigned)getCpuFrequencyMhz());
  Serial.printf("Flash    : %u MB\n", (unsigned)(ESP.getFlashChipSize() / (1024 * 1024)));
  Serial.printf("PSRAM    : %u MB\n", (unsigned)(ESP.getPsramSize() / (1024 * 1024)));
  Serial.printf("SDK      : %s\n", ESP.getSdkVersion());
  Serial.println("--------------------------------------------------------");

  settle();
}

void loop() {
  Serial.println("\n### PART A -- single-colour LEDs");
  for (int i = 0; i < N_SINGLE; i++) trySingleLed(SINGLE_LEDS[i]);

  settle();
  delay(1500);

  Serial.println("\n### PART B -- addressable RGB LED");
  for (int i = 0; i < N_RGB; i++) tryRgb(RGB_CANDIDATES[i]);

  Serial.println("\n========================================================");
  Serial.println(" DONE. Write down which LED answered which GPIO:");
  Serial.println("   GPIO 40 -> ..............................");
  Serial.println("   GPIO 41 -> ..............................");
  Serial.println("   GPIO 42 -> ..............................");
  Serial.println("   RGB      -> ..............................");
  Serial.println("========================================================");
  Serial.println("Repeating in 10 s. Press RESET to run again now.");

  delay(10000);
}
