# Ändringar v2 → v3 (mot Rättarens granskning_v2.md + Jakobs beslut)

## Måste fixas
| # | Punkt | v3 |
|---|---|---|
| M1 | Stöd på kropp A liggande (vågänden, Ø16,4-hålet) | A:s hextapp är borttagen, A har nu ett hexhål 17,2 × 25 som B. **Lös koppling** hex 17,0 × 49,4 med Ø9-kanal (droppform, ≥3,3 mm gods), skrivs ut liggande på en plan sida. A skrivs ut **stående på B-änden** (461 mm², brim 4–5), vågen och Ø16,4-hålet uppåt. Båda hexhålen har 45°-tak (ingen brygga). Egen slice med stöd påslaget: **0 g stöd** på A, kopplingen och B. |
| M2 | ENC_OFFSET utan spärr | `wall_checks()` räknar gods per z-band (ficka/mynningsfas mot OD 17,5, skruvhål, försänkning, ringkanal, B:s fack mot hexsidan m.m.) och har `assert` ≥ 1,2 mm (läpp och mynningsfas ≥ 1,0). Resultatet står i build_report.txt. Tillåten förskjutning nu X ±0,20 / Y ±0,31. **Nytt fynd:** i v2 gick skruvarnas försänkning Ø5 (z 465,5–466,2) ner i fickans höjd med bara ca 0,5 mm gods. Fixat: skruvarna flyttade till x ±13,8, försänkning Ø4,8 (DIN 912 Ø4,5) → 1,40 mm. Dekorspåren på hylsan borttagna (de tog 0,25 av godset 1,3 utanför försänkningen). Plan B (bar EC11, ficka 13,3) i README. |
| M3 | Labyrinten 0,2 radiellt | `COLLAR_OR = 15,9` (0,5 mm radiellt, kragens vägg 1,5), `BUSH_HOLE_D = 7,2`. |
| M4 | 74AHCT OE-pinnar | Bortfallen: ingen 74AHCT125 i v3 (se M5). |
| M5 | DIP-14 ryms inte, dioden saknas | Jakobs beslut: **1N4001 i serie i ringens +5 V** (katod mot ringen, ca 4,3 V → VIH ca 3,0 V). DIP-fickan och 74AHCT är borttagna. 1N4001 står i egen ficka Ø4,4 vid (4,6; 6,8), z 432–450. 1N5819 ligger i det öppna toppfacket (z ca 447–450, inom 444–452). Båda är inritade som referenser, inga kollisioner. Schema v3. |
| M6 | ESP-variant | Inköpslistan: variant **"3×ESP32-C3"** uttryckligen, varning för de andra varianterna. |

## Bör fixas
| # | Punkt | v3 |
|---|---|---|
| S1 | Schims 0,5-steg | 1,25 / 1,50 / … / 2,75 (0,25-steg, 7 st). Luft = schims − 1,0; sikta på 2,00–2,25. |
| S2 | DC-kabeln inte modellerad | ref_dc_kabel: Ø4,0 (antagen) från spetsen till z 426 + ledare + buntband på Ø9-ansatsen. ref_ptc ovanför. Inga kollisioner (build_report). |
| S3 | Kondensatorficka Ø6,6 | Ø7,0. Asserten kontrollerar om den ökas till Ø8,4. |
| S4 | Reflektorn är en kuggring | OD 30,0 med sluten ytterkant 0,5 mm (r 13,6–15,0, z 469,8–470,3), full tjocklek 1,0 innanför r 13,6, hål 5,4. Kragen (r ≥14,4) går fri: 0,8 radiellt mot den tjocka delen och 0,7 mm axiellt mot kanten. |
| S5 | Modifieraren | README: 5 väggar på hela kropp B (enklast). Modifieraren finns kvar. |
| S6 | Inköpslistan | Heemol ca 28 nov. LEYF: **114,88 kr gäller fel kontakt (5,5×2,5)** – rätt variant 5,5×2,1 är B0BLT1R1HH, 121,04 kr. InLine: tidigare länk var 2 m-varianten; 1 m är B08R6DP71Z. 74AHCT borttagen. Diodsats B0G4NPKQHD 187,23 kr verifierad. |
| S7 | Filament | Egen slice v3: 163 g/penna, ca 980 g/6, ca 760 g gult → 2 gula rullar. |
| S8 | A liggande ser annorlunda ut | Bortfallen (A står). |

## Jakobs tillägg: säkerhet
- PTC 0,5 A (1206, återställbar) i DC+ direkt efter kabeln – inritad, i schemat och på inköpslistan (B0B9GZPDZG, 93,99 kr + 83 kr frakt).
- 1N4001-fickan Ø4,4 (ca 0,85 mm luft runt kroppen). Strömbudget, trådarea, värme, isolering, polaritet och dragavlastning: README → SÄKERHET.
- Firmware: ström­gräns 200 mA före första show(), WiFi/BT av.

## Oförändrat
Spets, A/B-limfogens mått (0,1/sida), encoderficka, ESP-spår, buntbandsficka, schimslogik, nav/D-hål, skruv/insats-typer.
