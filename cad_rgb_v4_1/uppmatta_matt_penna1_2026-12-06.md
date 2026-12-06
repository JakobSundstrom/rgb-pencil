# Uppmätta mått – penna 1 (v4.1), 2026-12-06

Komponenterna kontrollmätta med skjutmått mot parametrarna i `build_penna_rgb_v4_1.py`.
**Slutsats: allt passar, inga CAD-ändringar behövs innan provmonteringen.** Trånga punkter noterade nedan.

| Komponent | Mått | Uppmätt | Ritning / ficka | Status |
|---|---|---|---|---|
| EC11-encoder | Axellängd från monteringsytan | 20 mm | SHAFT_L 20 | OK |
| | Gängans längd (M7) | 7 mm | BUSH_L 7 | OK |
| | Axel Ø / över planet (D-form) | 6,0 / 4,5 mm (plan 1,5) | D-hål Ø6,0, plan 1,5 | OK |
| | Metallhus | 12 × 12 mm | ≤ 12,5 (fyrkant 13,3) | OK, 0,65 mm/sida |
| | Låsklack | ingen hittad | hål r 5,5 | OK (finns den: bryt av) |
| | Mutter | NV 10 × 2 mm | NUT_AF 10 × 2 | OK |
| DC-förlängning (InLine) | Kabel Ø | 3,5 mm | spetshål Ø3,85 | OK |
| WS2812 8-LED-ring | Ytterdiameter | 30,0 mm | urtag Ø30,4 | OK – **två brytflikar måste klippas/filas jäms med kanten** |
| | Total tjocklek (kort + LED) | 3,0 mm | urtag 3,3 djup | OK, ca 0,8 mm luft till suddet |
| | LED-mitt till LED-mitt (motstående) | 24,4 mm | LED_R 12,2 | OK |
| ESP32-C3 SuperMini | Kort | 23 × 18 mm | 22,52 × 18, spår 18,8 brett | OK |
| | Längd inkl. USB-C | 24,2 mm | (räknat 23,0) | OK, ca 0,6 mm till 1N5819 – kapton över USB-C |
| | Höjd kort + USB-C | 4 mm | ≤ 5,1 (spår 6,5) | OK |
| 1N5819 | Ø × L | 2,8 × 5 mm | ligger tvärs i toppfacket z 449 | OK |
| 1N5908 (TVS) | Ø × L | 5,4 × 9,12 mm | 6,3 × 10 inkl. kapton | OK |
| 100 µF elko (×2 staplade) | Ø × H | 6,15 × 12,5 mm | ficka Ø7,0, räknat 12 | OK men **trångt**: stapeln 25 mm når ca 2 mm under hylsan; 0,4 mm radiellt för nedre elkons tråd (30 AWG) |
| 1N4001 | Ø × L | 2,7 × 5,2 mm | ficka Ø4,4 | OK |
| RXEF050 (PTC, Electrokit) | B × H × T | 6,7 × 7,4 × 2,3 mm | ritat 7,9 × 13,7 × 3 | OK, mer luft mot EC11-benen |
| Adapter LEYF | Märkning | 5 V, 2 A ut | 5 V, mitten + | OK (kontrollera symbolen mitten +) |
| M2.5×20 kullerskalle | Skallens Ø | **ej mätt** | ≤ 5,1 (försänkning 5,3) | Provas vid montering |

## Anteckningar inför provmonteringen
- **DC-kabeln:** klipp av HANänden (stiftet) vid monteringen, så nära kontakten som möjligt. Honänden sitter kvar utanför spetsen. Mät polaritet efter klipp (tråden till honans mittstift = +). Koppla aldrig in adaptern med lösa trådändar.
- **Lödpunkter** läggs i det öppna toppfacket i kropp B (6 mm djupt), benen böjs i sidled. Kärvar något → säg till, facket/fickan förstoras.
- Ersätt **inte** 1N4001 med 1N5819 eller 1N5908 (1N4001 sänker ringens matning till ca 4 V så att den läser ESP:ns 3,3 V-data). 1N4001–1N4007 fungerar alla.
- Kvar att prova med utskrivna delar: provnav 1–3 på encoderaxeln, schims (luft sudd → läpp 1,0–1,25 mm, aldrig < 0,9), kopplingen i kropp A och B, spetshålsmallen, skruvskallen.

## Utskriftsproblem penna 1 (2026-12-06)
- **Hylsa:** taket i fickan (z 11,7 och 14,7 i utskriftsläge, ca 18 × 27 mm brygga) blev spagetti utan stöd. Skriv om med **tree (auto)-stöd bara på hylsan**, tröskel 30°, overhang-fläkt 90 % för svart PETG. Fickan syns inte monterad, stödmärken gör inget.
- **Spets:** klumpar och trådar på den breda (dolda) änden. Skrapas plan. Trådarna tyder på fuktig PETG – torka i AMS 2 Pro 65 °C, 6–8 h.
- README:s "inget stöd på någon del" gäller alltså inte hylsan.
