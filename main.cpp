#include <Arduino.h>

const int TRIG_PIN = 2;
const int ECHO_PIN = 3;

// Фиксированное расстояние до препятствия в сантиметрах
const float TARGET_DISTANCE_CM = 8.35;
// Количество замеров для усреднения (повышает точность)
const int SAMPLES = 20;

void setup() {
  Serial.begin(115200);
  pinMode(TRIG_PIN, OUTPUT);
  pinMode(ECHO_PIN, INPUT);
}

void loop() {
  unsigned long totalDuration = 0;
  int validSamples = 0;

  for (int i = 0; i < SAMPLES; i++) {
    digitalWrite(TRIG_PIN, LOW);
    delayMicroseconds(2);
    digitalWrite(TRIG_PIN, HIGH);
    delayMicroseconds(10);
    digitalWrite(TRIG_PIN, LOW);

    // Таймаут 10 мс (достаточно для дистанции до ~1.7 м)
    unsigned long duration = pulseIn(ECHO_PIN, HIGH, 10000);

    if (duration > 0) {
      totalDuration += duration;
      validSamples++;
    }
    
    delay(30); // Пауза между замерами для затухания эха
  }

  if (validSamples > 0) {
    // Среднее время прохождения звука туда и обратно (в микросекундах)
    float avgDuration = (float)totalDuration / validSamples;

    // Расчет скорости в м/с:
    // Путь туда-обратно = (8.35 * 2) см = 0.167 метра
    // Время в секундах = avgDuration / 1 000 000
    float speedOfSound = ((TARGET_DISTANCE_CM * 2.0) / 100.0) / (avgDuration / 1000000.0);

    Serial.print("Время (среднее): ");
    Serial.print(avgDuration, 1);
    Serial.print(" мкс | Скорость звука: ");
    Serial.print(speedOfSound, 1);
    Serial.println(" м/с");
  } else {
    Serial.println("Ошибка: препятствие не обнаружено");
  }

  delay(500);
}
