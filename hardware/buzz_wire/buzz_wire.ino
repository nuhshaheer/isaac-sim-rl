/**
 * Buzz wire touch counter, for an Arduino Mega 2560 (D-014).
 *
 * What it does: sounds a buzzer while the metal ring touches the metal track, counts the touches, and sends the count and
 * the length of each touch to the computer.
 *
 * How it works: the ring and the track are the two halves of a switch. While they are apart, no current flows and the
 * ring's pin reads HIGH. When they touch, the ring is connected to GND (ground) and the pin reads LOW.
 *
 * Wiring:
 *   pin 2 -> ring
 *   GND   -> track
 *   pin 8 -> buzzer (Murata PKM22EPP-40) -> GND
 *
 * To use it: open the Serial Monitor at 115200 baud. Send r to set the score back to zero.
 */

const int RING_PIN = 2;              // the ring
const int BUZZER_PIN = 8;            // the buzzer
const unsigned int BUZZ_HZ = 1000;   // pitch of the buzz, in vibrations per second

// A scraping ring makes and breaks contact many times in a moment. A touch only counts as finished once the ring has been
// clear for this many milliseconds, so one scrape is not counted as dozens of touches.
const unsigned long CLEAR_MS = 50;


bool touching = false;               // is a touch going on right now?
unsigned long touches = 0;           // how many touches so far
unsigned long totalMs = 0;           // contact time of all finished touches
unsigned long startMs = 0;           // when this touch began
unsigned long lastContactMs = 0;     // last time the ring was seen touching

/** Runs once, when the Arduino is switched on or reset. */
void setup() {
  pinMode(RING_PIN, INPUT_PULLUP);   // reads HIGH until the ring connects it to GND
  Serial.begin(115200);
  Serial.println("ready");
}

/** Runs over and over, thousands of times a second: look at the ring, then update the buzzer and the score. */
void loop() {
  unsigned long now = millis();

  if (digitalRead(RING_PIN) == LOW) {          // the ring is touching the track
    lastContactMs = now;
    if (!touching) {                           // it was not touching before, so this is a new touch
      touching = true;
      startMs = now;
      touches++;
      tone(BUZZER_PIN, BUZZ_HZ);
      Serial.print("touch ");
      Serial.println(touches);
    }
  // The ring is clear. If it has been clear for long enough, the touch is over.
  } else if (touching && now - lastContactMs >= CLEAR_MS) {
    touching = false;
    noTone(BUZZER_PIN);
    unsigned long lasted = lastContactMs - startMs;
    totalMs += lasted;
    Serial.print("  lasted ");
    Serial.print(lasted);
    Serial.print(" ms, total ");
    Serial.print(totalMs);
    Serial.println(" ms");
  }

  if (Serial.read() == 'r') {                  // the computer asked for a new game
    touching = false;
    touches = 0;
    totalMs = 0;
    noTone(BUZZER_PIN);
    Serial.println("reset");
  }
}
