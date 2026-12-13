// VAJRA — onboard LED identification, v3.
//
// What v2 established: GPIO 40 = RED, 41 = WHITE, 42 = GREEN, and the power LED
// is BLUE and not controllable. The manufacturer's own sample sketch agrees --
// it defines LED1 40, LED2 41, LED3 42 and nothing else.
//
// What v2 did NOT find: an addressable RGB LED. Driving 48, 38 and 47 as WS2812
// produced no colour change. So this version stops guessing and sweeps every
// remaining safe pin with a plain digitalWrite, then retries the WS2812 with all
// four colours at full brightness on the two most likely pins.
//
// Pins deliberately never touched:
//   26-32  not broken out to the headers at all
//   35-37  wired to the octal PSRAM; driving them crashes the board
//   19-20  native USB D-/D+
//   43-44  UART0 TX/RX -- our serial console lives here, so driving them would
//          silence the very output we are reading. Swept last, at the end only.

#include <Arduino.h>
#include <Adafruit_NeoPixel.h>

const int KNOWN_LEDS[] = {40, 41, 42};

// Safe to drive, not spoken for. 43/44 omitted on purpose (see header).
const int SWEEP[] = {33, 34, 38, 39, 45, 46, 47, 48};
const int N_SWEEP = 8;

const int RGB_RETRY[] = {48, 38};

const int ON_MS = 1200;
const int GAP_MS = 1400;

void setup() {
  Serial.begin(115200);
  delay(1500);

  Serial.println();
  Serial.println("########################################################");
  Serial.println("#  VAJRA LED scan v3 -- sweep every remaining pin       #");
  Serial.println("#  Watch for the DIM RED led next to the green one.    #");
  Serial.println("########################################################");
  Serial.printf("Chip : %s rev %d\n", ESP.getChipModel(), (int)ESP.getChipRevision());
  Serial.println("--------------------------------------------------------");

  for (int i = 0; i < 3; i++) {
    pinMode(KNOWN_LEDS[i], OUTPUT);
    digitalWrite(KNOWN_LEDS[i], LOW);
  }
  delay(800);
}

void loop() {
  // ---- PART 1: plain HIGH on each candidate, one at a time -------------
  Serial.println("\n===== PART 1 : plain digitalWrite sweep =====");
  for (int i = 0; i < N_SWEEP; i++) {
    int g = SWEEP[i];
    Serial.printf(">>> GPIO %d HIGH for %d ms  --  did ANY led change?\n", g, ON_MS);
    pinMode(g, OUTPUT);
    digitalWrite(g, HIGH);
    delay(ON_MS);
    digitalWrite(g, LOW);
    delay(GAP_MS);
  }

  // ---- PART 2: WS2812 with all four colours at full brightness ---------
  Serial.println("\n===== PART 2 : WS2812 retry, RGBW at full brightness =====");
  for (int i = 0; i < 2; i++) {
    int g = RGB_RETRY[i];
    Serial.printf(">>> WS2812 on GPIO %d : RED, GREEN, BLUE, WHITE\n", g);

    Adafruit_NeoPixel px(1, g, NEO_GRB + NEO_KHZ800);
    px.begin();
    px.setBrightness(255);      // full -- if the LED exists, we want it obvious
    px.clear();
    px.show();
    delay(300);

    const uint32_t cols[4] = {
      px.Color(255, 0, 0),
      px.Color(0, 255, 0),
      px.Color(0, 0, 255),
      px.Color(255, 255, 255)
    };
    const char *nm[4] = {"RED", "GREEN", "BLUE", "WHITE"};

    for (int c = 0; c < 4; c++) {
      px.setPixelColor(0, cols[c]);
      px.show();
      Serial.printf("    %s\n", nm[c]);
      delay(ON_MS);
    }
    px.clear();
    px.show();
    delay(GAP_MS);
  }

  // ---- PART 3: the two UART pins, LAST, because this kills the console ----
  Serial.println("\n===== PART 3 : UART pins 43 / 44 (console will go quiet here) =====");
  Serial.flush();
  delay(200);

  pinMode(43, OUTPUT);
  digitalWrite(43, HIGH);
  delay(ON_MS);
  digitalWrite(43, LOW);
  delay(GAP_MS);

  pinMode(44, OUTPUT);
  digitalWrite(44, HIGH);
  delay(ON_MS);
  digitalWrite(44, LOW);
  delay(GAP_MS);

  // Serial may be broken now; that is expected. The board keeps running.
  delay(6000);
}
