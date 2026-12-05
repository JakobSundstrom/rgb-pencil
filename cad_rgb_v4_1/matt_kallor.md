# Måttkällor för pennan (sökt 2026-11-25; delarna har inte mätts)

**Säkerhetsgrad:**
- **H** = datablad/ritning från tillverkaren
- **M** = två oberoende källor eller en skalenlig CAD-del
- **L** = uppmätt i pixlar på en annonsbild, eller ett branschvanligt värde

Designvärdet är valt konservativt. Allt nedan är parametrar i `cad_rgb_v4/build_penna_rgb_v4.py`. **v3 (`cad_rgb_v3/`) är orörd.**
Bilder som jag har mätt på finns i `kallor/img/`.

## KY-040 (B0DH2HB9HD) och EC11-encodern på kortet
| Mått | Hittat värde | Källa | Säkerhet | Designvärde v4 |
|---|---|---|---|---|
| Kortets storlek | 19 × 26 mm; 26,5 × 19 mm; 26,1 × 18,6 mm | Fritzing-parts KY-040 (skalenlig SVG, github.com/fritzing/fritzing-parts); Amazon GERUI-ritning; Handsontec "Rotary Encoder"-datablad (handsontec.com) | M | Ficka 20 × 27 (glid 0,2 + marginal) behålls |
| Fästhål | Ø2,8 vid x = 2,0 från hörnet, delning 17,0 | Fritzing-SVG | M | Används inte (plan B) |
| **Axelns läge på kortet** | **ca 1,7 mm (kortsidan) och 3,4 mm (långsidan) från mitten**, bort från stiftlisten (Fritzing). GERUI: ca 1,25 / 2,5 mm | Fritzing-SVG; Amazon-bild (GERUI-toppvy) | M | **Kortet får inte plats centrerat i Ø35 → PLAN B** |
| Encoderhus | 11,7 × 12 mm, höjd ca 6,5 | Alps EC11-katalog (EC11.PDF, tech.alpsalpine.com) | H | Encoderhylsa 13,3 × 13,3 × 3 |
| Axellängd från monteringsytan | 20 mm (varianten 20F) | Alps EC11; annonsbilder 20 mm | H/M | SHAFT_L 20 (oförändrat). Schimsen tar ±0,75 |
| D-plan | 10 mm långt, 4,5 över planet (Ø6) | Alps EC11 | H | FLAT_LEN 7 behålls (kortare = säkert); D-hål Ø6,0/plan 1,5 |
| Bussning | M7 × 0,75, 7 mm lång | Alps EC11 | H | BUSH_L 7 (bekräftat) |
| M7-mutter | Nyckelvidd 10, tjocklek 2 | Hestore, synth-parts, potentiometermuttrar (flera butiker) | M | NUT_AF 10 (var 9,5–11) |
| Låsklack (lug) | ca 1 × 1,2 mm vid r ≈ 5,5 | Alps EC11 | M | Klackhålet behålls (ofarligt, kan brytas av) |

**Slutsats om plan B:** behövs. Axeln sitter 1,25–1,7 mm från mitten åt ena hållet och 2,5–3,4 mm åt det andra. Två källor visar samma sak. För att axeln ska hamna i mitten måste kortet förskjutas, och då går kortets hörn utanför R17,5 (hylsans OD).
Därför löds EC11 loss och sitter direkt i en vridsäker fyrkant. Alla tre KY-040-motstånden (10 k) ersätts av ESP:ns interna pull-ups.

## ESP32-C3 SuperMini
| Mått | Värde | Källa | Säkerhet | Design |
|---|---|---|---|---|
| Kortets storlek | 22,52 × 18,0 mm | espboards.dev, ESP32-C3 Super Mini-datablad | M | Spår 23,0 × 18,4 (oförändrat) |
| Tjocklek | Inte publicerad. Kort ≤ 1,6 + USB-C ca 3,2–3,5 → ≤ 5,1 | [ANTAGANDE] standardtjocklek kort + USB-C-uttag | L | Spår 6,5 (oförändrat, ≥ 1,4 marginal) |

## Kondensatorer 100 µF 35 V
| Mått | Värde | Källa | Säkerhet | Design |
|---|---|---|---|---|
| Storlek | Ø6,3 × 11 (Nichicon UVR), vanligt även Ø6,3 × 12; Jakobs "6 × 12" tolkas som Ø6,3 × 12 | Nichicon UVR-datablad; butikslistor | M | Ficka Ø7,0, CAP_L 12 (2 på höjden = 24,5 mm). Är de Ø8: CAP_POCKET_D 8,4 |

## CUQI WS2812 8-LED-ring (B0G58PKVBJ)
| Mått | Värde | Källa | Säkerhet | Design |
|---|---|---|---|---|
| OD / ID | 30 / 15,05 mm | Annonsen (OD 30) + pixelmätning på bild 711mb27XcpL | M/L | Urtag Ø30,4 |
| LED-radie | 12,2 mm (12,12–12,35) | Pixelmätning | L | **LED_R 12,2** (var (30+15)/4 = 11,25). Reflektor och kragmarginal följer |
| LED-typ | 5050 | Bild | M | LED-höjd 1,6 i krockkontrollen |
| Kortets tjocklek | Inte angiven, typiskt 1,0–1,6 | [ANTAGANDE] | L | 1,6 i ref; urtaget 3,3 djupt ger 0,6 mm till kragen även med suddet intryckt |
| Pads | 4 st på baksidan (DI 5V GND DO) i rad nära kanten. 2 små hål. Kommer "lödad med 3/4-stiftskablar" | Bild + annonstext | M | Pads mot +Y-kanalen. Klipp sladdarna kort |

## InLine-förlängning (26801B)
| Mått | Värde | Källa | Säkerhet | Design |
|---|---|---|---|---|
| Kabelns ytterdiameter | Ø3,5 PVC, 2 × Ø1,3 ledare, 24 AWG | InLine 26801B-datablad (PDF hos intos.de) | H | **CABLE_D 3,6 → spetshål Ø3,85** (var 4,0 + 0,25) med R1,2-rundning |

## M2.5-skruvar
| Mått | Värde | Källa | Säkerhet | Design |
|---|---|---|---|---|
| Vanliga längder i sats | 4, 5, 6, 8, 10, 12, 14, 16, 20 (18 finns sällan i satser) | Typiska M2.5-sortiment på Amazon | M | **M2.5 × 18 låg skalle (SECCARO ISO 14580, B0DLBW24GN)**. 20 går också (0,9 mm kvar till botten), 16 är för kort |
| Låg skalle | ISO 14580 / DIN 7984: Ø4,5 × 1,6–2,5; ISO 7380: Ø4,7 × 1,4 | ISO 14580 / ISO 7380 / DIN 7984-tabeller | H | Försänkning Ø5,0 × 2,3 → skallen 0,7 mm under ringkortet |

## Ändrade antaganden (v3 → v4)
1. **Plan B är standard** (encodern utan KY-040-kort).
2. **NUT_AF 10.** Muttern får nu plats på ovansidan. Mellanväggen är oförändrad.
3. **Kabel Ø3,5 → spetshål 3,85.** Det ger bättre tätning för epoxin och mindre glapp.
4. **LED-radie 12,2.**
   - Ringurtaget blev djupare: 1,8 → 3,3 mm. Annars hade LED-toppen tagit i kragen.
   - Reflektorhålen flyttades och är nu öppna ut mot kanten.
5. **Kondensator 12 mm lång.** Facket blev 2 mm djupare (BAY_DEPTH 27,5).
6. **Bekräftat:** axel 20, bussning 7 och ESP-mått. Ingen ändring behövdes.
