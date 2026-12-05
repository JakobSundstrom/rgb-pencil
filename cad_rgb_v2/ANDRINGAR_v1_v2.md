# Ändringar v1 → v2 (mot Rättarens granskning_v1.md)

## Måste fixas
| # | Punkt | v2 |
|---|---|---|
| M1 | Snäppet A/B utan grepp | Limfog: hon-hex 17,2, han 17,0 (0,1/sida), tapp 24,7 i 25 mm hål, vulst och spår borttagna. Epoxi i README. |
| M2 | KY-040 får knappt plats | Ficka 20,0×27,0 med hörnfas 1,5×45°, mynningsfas 0,2. Kosmetiska spår bara ovanför fickan (z 467,2 / 469,1). Klacken på B 19,6×26,6 med samma fas. Uppmätt minsta gods 1,54 mm (var 0,56). README: fila kortets hörn 1,5×45°. |
| M3 | Axelläge/längd, bussning, låsklack | `ENC_OFFSET_X/Y` (fickan och klacken följer), `SHAFT_L`, `BUSH_L` med kontroll ≥ vägg+bricka+mutter+0,5 (≥ 5 mm), valfritt låsklackshål 1,5×2,5 (`LUG_HOLE`, `LUG_R`). |
| M4 | Stiftlisten går inte att räta ner | README steg 0: löd loss listan, löd 30 AWG direkt i hålen. Referensmodellen har inga stift. |
| M5 | Kropp A står på 39 mm² | Liggande på platt hexsida, 3 293 mm² mot plattan, stöd bara under limtappen. Stående alternativ med brim 8–10 + stöd. Kropp B: brim 4–5 mm. |
| M6 | ESP-annonsen var fel kort och slut | Inköpslistan: uttryckligt ESP32-C3 SuperMini (Heemol B0FZV9N2RS, 22,5×18 i annonsen, 2 × 3-pack), alternativ Rivermidfish B0DR53F2JN. Mät innan spåret skrivs ut. |
| M7 | Backfeed USB-C + extern 5 V | 1N5819/SS14 (katod mot ESP) i ESP:ns 5V, ringen direkt från skenan. Schema v2 + plats i komponentfacket. |
| M8 | 3,3 V data till WS2812 | 74AHCT125 (DIP-14) GPIO10 → 1A, 1Y → 330 Ω → DIN, 5 V matning. Alternativ b: 1N4001 i ringens +5 V. Ficka 7,4×12 i facket. |
| M9 | Ringtrådarna kan inte trädas efter lödning | Monteringsordningen ändrad: trä först (steg 4), löd sedan (steg 6). Kanalen breddad till 6 × 2,4 mm. |
| M10 | Kabelgrepp/dragavlastning | `TIP_INNER = CABLE_D + TIP_CLEAR` (4,0 + 0,25, mät!), spetshålsmall 3,5–5,5. Buntbandsficka Ø12×4 vid Ø9-mynningen (z 420–424), epoxi i utvidgningen. |
| M11 | Adaptervarianter | Inköpslistan: välj LEYF "5V 2A / 5,5x2,1" och InLine "1M" aktivt. Mät polaritet (README + schema). |

## Bör fixas
| # | Punkt | v2 |
|---|---|---|
| S1 | ESP-spåret för smalt, USB-C mot väggen | Spår 6,5 × 18,8, x −7,5…−1,0 (flyttat +1 mm i x). |
| S2 | Kondensatorfack för 1000 µF | Ficka Ø6,6 (från fackgolvet z 424) för 2 staplade 100 µF Ø6,3×11 (det han har). Schemat: 2×100 µF + 100 nF i facket, 100 nF vid ringen och vid 74AHCT. |
| S3 | Suddet stannar mot axeltoppen | D-hålet 2 mm djupare (slut z 488,2), schims 0,5–3,0 mm (test/), 2,0 = konstruktionsläge med 1,0 mm luft. |
| S4 | Pressen för hård | Sudd Ø6,0/plan 1,5. Provnav Ø5,9/1,45 · 6,0/1,50 · 6,1/1,55 (1/2/3 skåror). |
| S5 | Värme | README/schema: FastLED.setMaxPowerInVoltsAndMilliamps(5, 200), sudd och hylsa i PETG. |
| S6 | Firmware utan PCNT | README/schema: avbrott/polling (AiEsp32RotaryEncoder), INPUT_PULLUP GPIO7, NVS. |
| S7 | Insatsgods 2,0 mm, slack, gänglåsning | Modifierare `kropp_b_modifierare_inserts.stl` (5 väggar), svalt ivärmning, ≥3 cm slack, nagellack på M7-muttern. |
| S8 | Ljusläckage/prickar | Svart läpp 2 mm på hylsan och vit krage på suddet (labyrint, 0,2 mm radiellt), tjock krage (r 14,4–16,2), vit reflektorbricka med LED-hål, 100 % fyllnad i suddet. |
| S9 | Skikt tvärs skarvtappen | Kropp A liggande (se M5). |
| S10 | Inköpslistan saknade delar | Inköpslistan uppdaterad: skruvar M2.5×20 (om han saknar längden), dioder, 74AHCT125, epoxi, varmlim, 330 Ω (har), filamentreserv (2 gula rullar). |

## Övrigt
- Total volym ungefär som v1 (310 cm³ mot 312 cm³), alltså fortfarande ca 156 g/penna och ca 940 g för 6.
- Tänkt kollision kvar i kontrollen: insats/kropp B (insatsen smälts in). Inga andra kollisioner mellan delar och referensdelar.
