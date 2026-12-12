// VAJRA smoke test — the board's own three LEDs, no wires, no meter.
// Orange = GPIO 40, White = GPIO 41, Green = GPIO 42  (Edgehax S3-PRO pinout)
// Board settings: ESP32S3 Dev Module, Flash 16MB, PSRAM OPI, USB CDC On Boot enabled.
const int LEDS[3] = {40, 41, 42};

void setup() {
  for (int i = 0; i < 3; i++) pinMode(LEDS[i], OUTPUT);
  Serial.begin(115200);
  delay(500);
  Serial.println("VAJRA board alive");
}

void loop() {
  for (int i = 0; i < 3; i++) {
    digitalWrite(LEDS[i], HIGH);
    Serial.printf("LED on GPIO %d\n", LEDS[i]);
    delay(400);
    digitalWrite(LEDS[i], LOW);
  }
  delay(600);
}
