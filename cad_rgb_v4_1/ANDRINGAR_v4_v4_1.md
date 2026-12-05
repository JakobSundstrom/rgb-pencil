# Ändringar v4 → v4.1 (2026-11-25)
Underlag: Rättarens granskning v4 (intern) och Jakobs delbyten.
Jakob har bytt till RXEF050, 1N5908, egna M2.5-skruvar med ISO 7380-kullerskalle och Electrokits krympslang, och bygger 3 pennor först.
v4 ligger kvar orörd i `../cad_rgb_v4/`.

## Villkor
- **V1 – Skruvar.**
  - SCREW_LEN 20, ISO 7380, ger 5 mm i insatsen och 0,9 mm kvar till hålets botten.
  - SCREW_HEAD_D 5,0 → **5,3**. ISO 7380 M2.5 är Ø4,7 nominellt men varierar mellan tillverkare. Jag valde det konservativa värdet, eftersom skallen inte är uppmätt.
  - Försänkning → OD 1,85 mm (assert ≥ 1,2). Encoderhylsa → försänkning 3,70 mm.
  - Provskruvning i B-stumpen tillagd i monteringen.
- **V2 – PTC och TVS ihop.**
  - Referensvolymerna `ref_ptc` och `ref_tvs` är ersatta:
    - RXEF050 ligger i hylsans ficka: x −7,25…1,25, y −12,15…2,15, z 452,5–456,1.
    - 1N5908 står vid (−1,5; 8,0), z 444,5–454,5, Ø6,3.
  - TVS-katoden löds på PTC:ns utgångsben (≤ 5 mm) och båda lindas i kapton. Ingenting ligger i PLA-spetsen eller i Ø9-kanalen.
  - Ny spelkontroll med assert i `interference_v4_1.py`:
    - PTC → hylsa **1,35 mm** (min 1,0)
    - TVS → kropp B **0,95 mm** (min 0,5)
    - TVS → ESP 0,66 mm och PTC → TVS 2,70 mm (min 0,3)
  - Fickorna fanns redan i hylsans 20 × 27-ficka, så ingen ny geometri behövdes. Alla väggkontroller går igenom.
- **V3 – Protokollet** gäller nu RXEF050 och 1N5908:
  - **C9.0:** röd sond på DC+.
  - **C9.1:** nya mätpunkter, TVS-temperatur, VDD ≥ 3,7 V och chiptemperatur.
  - **C9.2:** utlösning ≤ 6 s och R ≤ 1,17 Ω.
  - **C9.3:** 2,2 Ω, utlösning ≤ 60 s.
  - **C9.4:** labbaggregat, bryt 10 s efter utlösningen.
  - **C9.5:** 6,0–7,6 V, både en 1 A- och en ≥ 2 A-adapter. Underkänt om PTC:n inte löst ut inom 10 s.
  - **C9.7:** alla 4 RXEF050 mäts, 0,50–0,77 Ω.
  - Nytt kort protokoll för penna 2 och 3.
- **V4 – Dokumenten** visar nu de delar som monteras:
  - README (elektronik, SÄKERHET 2–5, montering, skruv) och kopplingsschema_v4_1.png.
  - Inköpslistan: en avdelning för 3 pennor med provutrustning och kapton, och 6-pennorslistan märkt som referens.

## Bör-punkter
- **Låsklack (lug55):** LUG_R 5,5 och LUG 1,8 × 2,0. Det blir 1,0 mm till bussningshålet (Rättaren uppmätt). Alternativet att bryta av klacken står i README.
- **Kapton** runt encoderhuset och flikarna. Krympslang Ø1 på encoderbenen.
- **Rekommenderade motstånd:** 10 kΩ pull-ups på A, B och SW, och 100 kΩ från DIN till GND (F5). De står i schemat, README och inköpslistan.
- **Firmware** (`../firmware/penna_rgb/`, v4 sparad i `penna_rgb_v4_arkiv/`):
  - **F1:** `enableLoopWDT()`.
  - **F2:** `#define TESTLAGE` med 3 röda blink vid start och temperaturlogg.
  - **F3:** "startar släckt efter auto-av" dokumenterat.
  - **F4:** ISR utan IRAM_ATTR.
  - **F6:** kommentaren flyttad, WiFi-biblioteket borttaget och CPU 80 MHz. Flash 1,07 MB → 0,39 MB.
  - **F7:** termisk gräns via `temperatureRead()`:
    - över 70 °C: ljusstyrkan begränsas till 48 (släpper under 65 °C och sparas inte, så användarens inställning ändras inte)
    - över 80 °C: av
    - timern nollställs inte
  - Kompilerat med 0 varningar från skissen för både TESTLAGE 0 och 1.
- **VW-1-krymp:** CB-HFT rekommenderas på DC-skarvarna. Kropparna lindas i kapton.
- **ANDRINGAR v3 → v4:** "var 1,29" ska vara "var 1,40" (Rättaren B1). Rättelsen står här, och v4-filen är orörd.

## Inte ändrat
- **Kontakten 5,5 × 2,1 är kvar.** 3,5 × 1,35 eller USB-A är bara en kvarstående risk.
- **Filamentvikterna från v4 gäller fortfarande.** Geometrin ändrades bara i klackhålet och försänkningen, mindre än 0,1 g.
