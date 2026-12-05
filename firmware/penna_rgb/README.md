# penna_rgb – firmware för den lysande pennan v4.1

ESP32-C3 SuperMini, EC11-encoder (plan B, direkt på pinnarna) och en WS2812-ring med 8 LED (CUQI).
Skriven för Arduino med ESP32-kärnan och FastLED.

## Kompilerad och kontrollerad
- **arduino-cli 1.6.0**, kärna **esp32:esp32 4.0.0**, **FastLED 3.10.10**.
- Kort: `esp32:esp32:esp32c3:CDCOnBoot=cdc` ("ESP32C3 Dev Module", USB CDC On Boot = Enabled).
- Resultat v4.1, 2026-11-25:
  - OK, 0 varningar från skissen med `--warnings all`, både med `TESTLAGE 0` och `TESTLAGE 1`. Loggen finns i `compile_log.txt`.
  - 392 698 byte flash (29 %) och 17 972 byte RAM (5 %). Utan WiFi-biblioteket försvinner ca 680 kB.
- v4-versionen ligger kvar i `../penna_rgb_v4_arkiv/`.
- Inte provkörd på riktig hårdvara (delarna har inte kommit).

## Ladda upp
```
arduino-cli core install esp32:esp32
arduino-cli lib install FastLED
arduino-cli compile --fqbn esp32:esp32:esp32c3:CDCOnBoot=cdc penna_rgb
arduino-cli upload  --fqbn esp32:esp32:esp32c3:CDCOnBoot=cdc -p /dev/ttyACM0 penna_rgb
```
- I Arduino IDE väljer du "ESP32C3 Dev Module" och sätter USB CDC On Boot = Enabled.
- Får du inte kontakt: håll BOOT intryckt, tryck RESET och släpp BOOT.
- USB-C och 5 V-adaptern får sitta i samtidigt tack vare 1N5819.

## Pinnar (samma som kopplingsschema_v4_1.png)
| Funktion | ESP32-C3 | Anslutning |
|---|---|---|
| LED-data | GPIO10 | 330 Ω → ringens DIN. Hålls LÅG från första raden i setup() |
| Encoder A | GPIO5 | EC11 A, INPUT_PULLUP. EC11:s mittben C går till GND |
| Encoder B | GPIO6 | EC11 B, INPUT_PULLUP |
| Knapp | GPIO7 | Ena knappbenet. Det andra går till GND. INPUT_PULLUP |

- Strapping-pinnarna GPIO2, 8 och 9 används inte.
- I plan B finns inga pull-up-motstånd från KY-040-kortet. De interna (ca 45 kΩ) fungerar.
- Rekommenderat (Rättaren v4): 10 kΩ från A, B och SW till 3V3 vid ESP:n, eftersom 15 cm 30 AWG ligger intill LED-dataledningen. Alternativ: 10 nF mot GND.
- Rekommenderat (F5): 100 kΩ från DIN (efter 330 Ω) till GND, så att ringen inte får brus innan setup() har kört.

## Funktion
- **Vrid:** färghjul, 6 steg per klick, ett varv (20 klick) ≈ 170° av hjulet, ca 2 varv för hela hjulet. I ljusstyrkeläge ändras ljusstyrkan i stället.
- **Kort tryck:** på/av med mjuk tonning.
- **Långt tryck (0,7 s):** växlar mellan färg och ljusstyrka. Ringen blinkar 1 gång för färg och 2 gånger för ljusstyrka.
- **Standard vid första start:** på, varm bärnsten (hue 28, mättnad 230), ljusstyrka 96 av 255.
- **Automatisk avstängning:** efter 3 h utan vridning eller tryck (`AUTO_OFF_MS`, Rättaren S-B5: 2–4 h). Ett tryck tänder igen.
  - "Av" sparas. **Efter en auto-av startar pennan därför släckt** nästa gång den kopplas in (avsiktligt, F3). Tryck en gång för att tända.
- **Watchdog (F1):** `enableLoopWDT()`. Om loop() hänger i mer än 5 s startar ESP:n om och tonar upp på nytt. Då fungerar 3 h-timern även efter ett programfel.
- **Termisk gräns (F7):** chipets temperatursensor (`temperatureRead()`) läses varannan sekund.
  - Över 70 °C begränsas ljusstyrkan till 48. Begränsningen släpper under 65 °C och sparas inte.
  - Över 80 °C släcks ringen, och "av" sparas.
  - ESP:n ligger i facket intill 1N4001 och kondensatorerna. Kalibrera gränserna mot C9.1, där chiptemperaturen loggas i testläget.
  - Detta är komfort och reservskydd, och det fungerar bara så länge ESP:n lever.
- **NVS:**
  - Senaste läget (på/av, färg, ljusstyrka) skrivs när inget har ändrats på 5 s.
  - Det skrivs bara om något skiljer sig från det sparade, och bara de nycklar som ändrats.
  - Med 20 ändringar om dagen blir det några tusen skrivningar om året. NVS fördelar slitaget över sidor, så det håller i decennier.
- **Fel håll:** går färgen åt fel håll när du vrider, sätt `ENC_REVERSE 1`.
- **Två färgsteg per klick:** sätt `STEPS_PER_DETENT 2`. Vissa EC11 ger 2 flanker per klick i stället för 4.

## Ström och säkerhet (Rättaren S-M6 / S-B6)
- **I setup(), i ordning:**
  1. GPIO10 LOW.
  2. `btStop()` och `setCpuFrequencyMhz(80)`. WiFi startas aldrig, eftersom biblioteket inte är med.
  3. `FastLED.addLeds`, sedan `FastLED.setMaxPowerInVoltsAndMilliamps(5, 200)`.
  4. Först därefter den första `show()`, med svart och ljusstyrka 0.
- **Dubbel gräns:**
  - `BRIGHT_MAX = 160` av 255.
  - FastLED:s effektmodell skalar ner till ≤ 200 mA för ringen.
  - Modellen räknar med 5 V. Ringen får bara ca 4,2 V efter 1N4001, så den verkliga strömmen blir något lägre.
- **Detta är komfort, inte skydd.** Ett firmwarefel eller en trasig LED kan dra mer. Skyddet sitter i hårdvaran:
  - PTC Littelfuse RXEF050 (0,5 A / 72 V).
  - TVS 1N5908, lödd på PTC:ns utgångsben.
  - Inga elektrolytkondensatorer före dioderna.
- **Ingen radio:** WiFi och BT är av hela tiden. Det sparar 20–80 mA och minskar värmen.

## Testläge för värmeprovet (protokoll C9.1c)
- Ändra `#define TESTLAGE 0` till `1`, kompilera och ladda upp.
- Effekt: fullt vitt, `MAX_MA` 2000, `BRIGHT_MAX` 255, ingen termisk gräns. Ringen blinkar **3 gånger rött vid start** så att man ser att testfirmwaren är laddad.
- Seriemonitorn (115200 baud) skriver chiptemperaturen varannan sekund. Anteckna den i protokollet.
- **Sätt tillbaka `TESTLAGE 0` och ladda upp igen innan pennan används.** Kontrollera att den inte blinkar rött vid start.
