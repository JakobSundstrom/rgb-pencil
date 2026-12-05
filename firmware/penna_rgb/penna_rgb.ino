/*
  penna_rgb.ino — firmware för den lysande pennan v4.1 (ESP32-C3 SuperMini + EC11 + WS2812-ring 8 LED)

  Pinnar (samma som kopplingsschema_v4_1.png):
    GPIO10 -> 330 ohm -> ringens DIN      (hålls LÅG från första raden i setup)
    GPIO5  <- EC11 A  ("CLK")             INPUT_PULLUP, encoderns C-ben till GND
    GPIO6  <- EC11 B  ("DT")              INPUT_PULLUP
    GPIO7  <- EC11 tryckknapp ("SW")      INPUT_PULLUP, andra knappbenet till GND

  Funktion:
    vrid            = färghjul (eller ljusstyrka i ljusstyrkeläge)
    kort tryck      = på/av (mjuk tonning)
    långt tryck     = växla läge färg <-> ljusstyrka (ringen blinkar 1 gång = färg, 2 gånger = ljusstyrka)
    automatisk avstängning efter AUTO_OFF_MS utan vridning/tryck (säkerhet S-B5, standard 3 h).
      OBS: efter auto-av sparas "av" -> pennan startar släckt nästa gång (avsiktligt, F3). Tryck för att tända.
    v4.1 (Rättaren v4): loop-watchdog (F1), termisk gräns med chipets temperatursensor (F7),
      TESTLAGE-define för värmeprovet (F2), ISR utan IRAM_ATTR (F4), ingen WiFi-lib + CPU 80 MHz (F6).

  Ström/säkerhet (granskning v3, S-M6):
    - FastLED.setMaxPowerInVoltsAndMilliamps(5, 200) sätts INNAN första show() -> ringen <= ca 200 mA.
      Det är en komfortgräns, INTE ett skydd. Skyddet är PTC:n RXEF050 + TVS:en 1N5908 i hårdvaran.
    - BRIGHT_MAX begränsar dessutom ljusstyrkan (dubbel gräns).
    - Radion startas aldrig (ingen WiFi-lib) och btStop() körs i setup().
    - Senaste läget (på/av, färg, ljusstyrka, läge) sparas i NVS först när inget har ändrats på 5 s,
      och bara om något faktiskt skiljer sig från det som redan är sparat (sliter inte på flashminnet).
*/
#include <Arduino.h>
#include <Preferences.h>
#include <FastLED.h>
#include "esp_bt.h"

// ---------------- inställningar ----------------
#define PIN_LED      10
#define PIN_ENC_A     5
#define PIN_ENC_B     6
#define PIN_ENC_SW    7
#define NUM_LEDS      8

// TESTLAGE 1 = värmeprov C9.1c: fullt vitt, ingen strömgräns, ingen termisk gräns. 3 röda blink vid start.
// MÅSTE vara 0 i en penna som lämnas ut.
#ifndef TESTLAGE
#define TESTLAGE 0
#endif
#if TESTLAGE
static const uint16_t MAX_MA          = 2000;
static const uint8_t  BRIGHT_MAX      = 255;
#else
static const uint16_t MAX_MA          = 200;      // ringens strömbudget (FastLED-modell vid 5 V)
static const uint8_t  BRIGHT_MAX      = 160;      // hård tak för setBrightness (0–255)
#endif
static const float    TEMP_DIM_C      = 70.0f;    // F7: chiptemp över detta -> ljusstyrka max TEMP_DIM_LEVEL
static const float    TEMP_OFF_C      = 80.0f;    // F7: över detta -> släck (sparas som av)
static const float    TEMP_HYST_C     = 5.0f;     // dämpningen släpper först under TEMP_DIM_C - 5
static const uint8_t  TEMP_DIM_LEVEL  = 48;
static const uint8_t  BRIGHT_MIN      = 8;
static const uint8_t  BRIGHT_DEFAULT  = 96;
static const uint8_t  HUE_DEFAULT     = 28;       // varm bärnsten
static const uint8_t  SAT             = 230;      // lite avmättat = mjukare färger
static const uint8_t  HUE_STEP        = 6;        // per klick (EC11 20 klick/varv -> ca 2 varv per färghjul)
static const uint8_t  BRIGHT_STEP     = 8;
static const int8_t   STEPS_PER_DETENT = 4;
                                                   // ^ EC11: 4 kvadraturflanker per klick (sätt 2 om din hoppar 2 steg)
#define ENC_REVERSE 0                              // sätt 1 om färgen går åt fel håll
static const uint32_t DEBOUNCE_MS     = 30;
static const uint32_t LONG_PRESS_MS   = 700;
static const uint32_t SAVE_IDLE_MS    = 5000;     // NVS: skriv först efter 5 s utan ändring
static const uint32_t AUTO_OFF_MS     = 3UL * 60UL * 60UL * 1000UL;   // 3 h (S-B5: 2–4 h)
static const uint8_t  FADE_STEP       = 6;        // tonning per 10 ms

// ---------------- tillstånd ----------------
CRGB leds[NUM_LEDS];
Preferences prefs;

struct State { uint8_t on, hue, bright, mode; };   // mode 0 = färg, 1 = ljusstyrka
State st    = {1, HUE_DEFAULT, BRIGHT_DEFAULT, 0};
State saved = st;

volatile int16_t encSteps = 0;                      // kvadraturflanker från ISR
volatile uint8_t encPrev  = 0;

uint32_t lastChangeMs = 0, lastUserMs = 0;
bool dirty = false;
uint8_t curLevel = 0;                               // aktuell (tonad) ljusstyrka
uint8_t thermCap = 255;                             // F7: termiskt tak (255 = ingen dämpning)

// Kvadratur-tabell: index = (föregående<<2)|nuvarande, ogiltiga övergångar (studs) = 0
static const int8_t QDEC[16] = {0, -1, 1, 0, 1, 0, 0, -1, -1, 0, 0, 1, 0, 1, -1, 0};

void encIsr() {                                     // F4: ingen IRAM_ATTR eftersom digitalRead inte ligger i IRAM
  uint8_t cur = (digitalRead(PIN_ENC_A) << 1) | digitalRead(PIN_ENC_B);
  encSteps += QDEC[(encPrev << 2) | cur];
  encPrev = cur;
}

static void markChanged() {
  uint32_t now = millis();
  lastChangeMs = now;
  lastUserMs = now;
  dirty = true;
}

static void loadState() {
  prefs.begin("penna", true);
  st.on     = prefs.getUChar("on", 1);
  st.hue    = prefs.getUChar("hue", HUE_DEFAULT);
  st.bright = prefs.getUChar("br", BRIGHT_DEFAULT);
  st.mode   = 0;                                    // starta alltid i färgläge
  prefs.end();
  st.bright = constrain(st.bright, BRIGHT_MIN, BRIGHT_MAX);
  saved = st;
}

static void saveStateIfNeeded() {
  if (!dirty || millis() - lastChangeMs < SAVE_IDLE_MS) return;
  dirty = false;
  if (st.on == saved.on && st.hue == saved.hue && st.bright == saved.bright) return;  // inget nytt -> ingen skrivning
  prefs.begin("penna", false);
  if (st.on != saved.on)         prefs.putUChar("on", st.on);
  if (st.hue != saved.hue)       prefs.putUChar("hue", st.hue);
  if (st.bright != saved.bright) prefs.putUChar("br", st.bright);
  prefs.end();
  saved = st;
}

static void render() {
#if TESTLAGE
  fill_solid(leds, NUM_LEDS, CRGB::White);
#else
  fill_solid(leds, NUM_LEDS, CHSV(st.hue, SAT, 255));
#endif
  FastLED.setBrightness(min(curLevel, thermCap));                  // setMaxPower skalar ner ytterligare vid behov
  FastLED.show();
}

static void blink(uint8_t n) {                      // kvittens för lägesbyte
  for (uint8_t i = 0; i < n; i++) {
    FastLED.setBrightness(0); FastLED.show(); delay(120);
    FastLED.setBrightness(max<uint8_t>(curLevel, 40)); FastLED.show(); delay(120);
  }
}

static void handleEncoder() {
  noInterrupts();
  int16_t s = encSteps;
  int16_t det = s / STEPS_PER_DETENT;
  encSteps = s - det * STEPS_PER_DETENT;
  interrupts();
  if (ENC_REVERSE) det = -det;
  if (det == 0) return;
  if (!st.on) { lastUserMs = millis(); return; }    // vridning när av: ignorera (men räknas som aktivitet)
  if (st.mode == 0) {
    st.hue = (uint8_t)(st.hue + det * HUE_STEP);
  } else {
    int v = (int)st.bright + det * BRIGHT_STEP;
    st.bright = (uint8_t)constrain(v, (int)BRIGHT_MIN, (int)BRIGHT_MAX);
  }
  markChanged();
}

static void handleButton() {
  static bool stable = true, lastRead = true;       // HIGH = släppt (pull-up)
  static uint32_t tEdge = 0, tDown = 0;
  static bool longDone = false;
  bool r = digitalRead(PIN_ENC_SW);
  uint32_t now = millis();
  if (r != lastRead) { lastRead = r; tEdge = now; }
  if (now - tEdge >= DEBOUNCE_MS && r != stable) {
    stable = r;
    if (!stable) { tDown = now; longDone = false; }                 // nedtryckt
    else if (!longDone) { st.on = !st.on; markChanged(); }          // släppt efter kort tryck
  }
  if (!stable && !longDone && now - tDown >= LONG_PRESS_MS) {       // långt tryck
    longDone = true;
    if (st.on) { st.mode ^= 1; blink(st.mode + 1); lastUserMs = now; }
  }
}

void setup() {
  // 1) Datapinnen låg direkt, innan något annat (ingen skräpdata till ringen vid uppstart)
  pinMode(PIN_LED, OUTPUT);
  digitalWrite(PIN_LED, LOW);

  // 2) Radio av (WiFi startas aldrig), lägre klocka = mindre värme
  btStop();
  setCpuFrequencyMhz(80);

  // 3) Strömgräns INNAN första show()
  FastLED.addLeds<WS2812B, PIN_LED, GRB>(leds, NUM_LEDS);
  FastLED.setMaxPowerInVoltsAndMilliamps(5, MAX_MA);
  FastLED.setBrightness(0);
  fill_solid(leds, NUM_LEDS, CRGB::Black);
  FastLED.show();

  // 4) Encoder
  pinMode(PIN_ENC_A, INPUT_PULLUP);
  pinMode(PIN_ENC_B, INPUT_PULLUP);
  pinMode(PIN_ENC_SW, INPUT_PULLUP);
  encPrev = (digitalRead(PIN_ENC_A) << 1) | digitalRead(PIN_ENC_B);
  attachInterrupt(digitalPinToInterrupt(PIN_ENC_A), encIsr, CHANGE);
  attachInterrupt(digitalPinToInterrupt(PIN_ENC_B), encIsr, CHANGE);

  // 5) Senaste läge
  loadState();
  lastUserMs = millis();

#if TESTLAGE
  Serial.begin(115200);
  st.on = 1; st.bright = BRIGHT_MAX;
  for (uint8_t i = 0; i < 3; i++) {                  // tydlig signal: TESTLÄGE
    fill_solid(leds, NUM_LEDS, CRGB::Red); FastLED.setBrightness(40); FastLED.show(); delay(200);
    FastLED.setBrightness(0); FastLED.show(); delay(200);
  }
#endif

  // 6) Watchdog på loop() (F1): hänger loopen > 5 s startar ESP:n om och tonar upp på nytt
  enableLoopWDT();
}

static void handleTemperature() {                     // F7: termisk reserv, var 2:a sekund
  static uint32_t tTemp = 0;
  uint32_t now = millis();
  if (now - tTemp < 2000) return;
  tTemp = now;
  float t = temperatureRead();
#if TESTLAGE
  Serial.printf("t=%lus chip=%.1fC\n", (unsigned long)(now / 1000), t);
#else
  if (t > TEMP_OFF_C && st.on) { st.on = 0; dirty = true; lastChangeMs = now; }   // räknas inte som användaraktivitet
  if (t > TEMP_DIM_C) thermCap = TEMP_DIM_LEVEL;
  else if (t < TEMP_DIM_C - TEMP_HYST_C) thermCap = 255;
#endif
}

void loop() {
  static uint32_t tFrame = 0;
  handleEncoder();
  handleButton();
  handleTemperature();

  if (st.on && millis() - lastUserMs > AUTO_OFF_MS) {   // timer: släck efter lång inaktivitet
    st.on = 0;
    markChanged();
    lastUserMs = millis();
  }

  uint32_t now = millis();
  if (now - tFrame >= 10) {                              // 100 Hz uppdatering, mjuk tonning
    tFrame = now;
    uint8_t target = st.on ? st.bright : 0;
    if (curLevel < target)      curLevel = (uint8_t)min<int>(target, curLevel + FADE_STEP);
    else if (curLevel > target) curLevel = (uint8_t)max<int>(target, curLevel - FADE_STEP);
    render();
  }
  saveStateIfNeeded();
  delay(1);
}
