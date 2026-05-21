#include "config.h"

volatile int pulseCount = 0;
float currentRPM = 0;

void setup() {
  Serial.begin(115200);
  pinMode(2, INPUT_PULLUP); // Sensor Hall o óptico
  attachInterrupt(digitalPinToInterrupt(2), countPulse, RISING);
}

void loop() {
  static unsigned long lastMillis = 0;
  if (millis() - lastMillis >= 1000) {
    detachInterrupt(digitalPinToInterrupt(2));
    currentRPM = (pulseCount * 60.0);
    pulseCount = 0;
    
    // Aquí enviaremos por MQTT vía ESP32 o Serial Bridge
    Serial.print("RPM:");
    Serial.println(currentRPM);
    
    attachInterrupt(digitalPinToInterrupt(2), countPulse, RISING);
    lastMillis = millis();
  }
}

void countPulse() {
  pulseCount++;
}