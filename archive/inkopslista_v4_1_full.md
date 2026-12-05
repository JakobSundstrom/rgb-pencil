# Inköpslista – lysande penna v4.1 (5 V, RGB, vridbart sudd)

## GÄLLER NU (v4.1): 3 pennor
**Ingenting är lagt i någon varukorg.** Priser kontrollerade 2026-11-25 (UTC+1).

| Del | Antal | Var | kr |
|---|---|---|---|
| ESP32-C3 SuperMini, 3-pack, variant "3×ESP32-C3" | 1 | https://www.amazon.se/dp/B0FZV9N2RS | 218,56 |
| KY-040/EC11 6-pack (EC11 löds loss, plan B) | 1 | https://www.amazon.se/dp/B0DH2HB9HD | 130,00 |
| CUQI WS2812 8-LED-ring, 3-pack | 1 | https://www.amazon.se/dp/B0G58PKVBJ | 132,58 |
| LEYF 5 V 2 A, 5,5×2,1 | 3 | https://www.amazon.se/dp/B0BLT1R1HH | 363,12 |
| InLine DC-förlängning 5,5×2,1 (2 m) | 3 | https://www.amazon.se/dp/B08WWSFYR2 | 208,59 |
| Diodsats 1N4001 + 1N5819 | 1 | https://www.amazon.se/dp/B0G4NPKQHD | 187,23 |
| PTC Littelfuse RXEF050 (72 V, Ø7,9 × 13,7, 5,8 mm delning) | 4 | Electrokit 4101 2196 – https://www.electrokit.com/ptc-sakring-72v-0.5a-aterstallningsbar | 30,00 |
| TVS 1N5908 (DO-201, Ø5,3 × 9,5) | 5 | Electrokit 4031 5908 – https://www.electrokit.com/en/1n5908-do-201-5v-5w-zener/transientskydd | 42,50 |
| Epoxi CASCO Strong 24 ml | 1 | https://www.amazon.se/dp/B08X7YY8CC | 109,00 |
| **Kaptontejp, äkta polyimid** (25 µm, silikonlim, 250 °C kontinuerligt / 300 °C kort), 10 mm, 2 rullar, ACOGEDO | 1 | https://www.amazon.se/dp/B0HKLMZTFH | **179,49** |
| **Summa varor** | | | **1 601,07** |
| Frakt: diodsats | | Amazon | 33,19 |
| Frakt: Electrokit | | inte kontrollerad | ? |
| **Totalt** | | | **ca 1 634 kr + Electrokits frakt (ca 545 kr/penna)** |

**Om kaptontejpen:**
- Den behövs runt RXEF050, 1N5908, ESP:ns baksida och encoderhuset.
- Köp inte "polyimid"-tejp som egentligen är PET (t.ex. URAQT B0GTVCH1SG: max 120 °C kontinuerligt).
- Alternativ på amazon.se: SCHIK 20 mm × 30 m – https://www.amazon.se/dp/B0C2MWP88G – 255,65 kr.
- Billigare utanför Amazon: MIXled, 1 rulle 10 mm × 33 m, 62 kr. Electrokit har troligen också kapton i samma order (inte kontrollerat).

**Har hemma (används):**
- M2.5-sats med ISO 7380-kullerskalle. **Använd 20 mm** (V1). Mät skallen: SCREW_HEAD_D är 5,3 och tar skallar upp till ca Ø5,0.
- Electrokits flamsäkra krympslangsset (170 st). Det används bara på skarvar och ben, eftersom kroppen på RXEF och TVS:en lindas i kapton.
- Insatser M2.5×5×3,5, 330 Ω, 100 µF/100 nF, 30 AWG silikontråd, buntband, nagellack, svart PLA.

**Rekommenderat (Rättaren v4, billigt, priser inte kontrollerade):**
- 10 kΩ × 9 (pull-ups A/B/SW) och 100 kΩ × 3 (DIN → GND), ca 1 kr/st på Electrokit.
- VW-1-krymp CB-HFT 1,6 och 2,4 mm på DC-skarvarna (Electrokit, 4 kr/m).

**Provutrustning för protokollet (om du saknar):**
- Effektmotstånd 2,2 Ω ≥ 10 W (C9.3).
- Labbaggregat 5 V med strömgräns, eller en omvänd kabel (C9.4).
- 12 V-adapter på ca 1 A och en på ≥ 2 A (C9.5).
- IR-termometer eller termoelement.
- Ögonskydd och en keramisk platta.

**Filament:** 1 gul PETG, 1 svart PETG, 1 vit transparent PETG (svart PLA har du).

---
**Referens: listan nedan gäller 6 pennor (v4) och är inte uppdaterad till v4.1.** SECCARO-skruvarna och ISOLATECH-krympen i den behövs inte.

**Ingenting är lagt i någon varukorg.**
- Amazon-priser kontrollerade 2026-11-25 (förmiddag, UTC+1).
- Electrokit-priser kontrollerade 2026-11-25.
- Föregående lista: `inkopslista_v3.md`. Ändringar v3 → v4 står sist.

## Valt av Jakob (oförändrat)
- **KY-040/EC11, 6-pack** – https://www.amazon.se/dp/B0DH2HB9HD – 130,00 kr.
  - I v4 löds EC11 loss från kortet (plan B).
- **6 st LEYF 5 V 2 A**, variant "5V 2A / 5,5x2,1 mm" – https://www.amazon.se/dp/B0BLT1R1HH – 121,04 kr/st.
  - Kontrollera märkningen vid leverans (README punkt 9).
- **6 st InLine DC-förlängning 5,5×2,1** – 1 m https://www.amazon.se/dp/B08R6DP71Z eller 2 m https://www.amazon.se/dp/B08WWSFYR2.
  - Räknat med 69,53 kr/st (2 m, skickas av Amazon). 1 m säljs av en tredjepartssäljare med hög frakt.
- **6 st CUQI WS2812 8-LED-ring** (2 × 3-pack "8-Bit-3pcs") – https://www.amazon.se/dp/B0G58PKVBJ – 132,58 kr/3-pack.

## Förslag (behöver Jakobs ok)
- **ESP32-C3 SuperMini**, 2 × 3-pack, variant "3×ESP32-C3" – https://www.amazon.se/dp/B0FZV9N2RS – 218,56 kr/3-pack.
- **Diodsats 1N4001–7 + 1N5817–9** – https://www.amazon.se/dp/B0G4NPKQHD – 187,23 kr + 33,19 kr frakt. Leverans 15–19 dec.
- **Epoxi** CASCO Strong Epoxy 24 ml – https://www.amazon.se/dp/B08X7YY8CC – 109,00 kr.

### Nytt i v4
- **PTC 0,5 A / 72 V, Littelfuse RXEF050 (radiell)** (S-M2), 7 st – Electrokit art.nr 4101 2196, 7,50 kr/st = 52,50 kr – https://www.electrokit.com/ptc-sakring-72v-0.5a-aterstallningsbar (7 st i lager 2026-11-25, leverans 1–3 vardagar). Ø7,9 × 13,7 mm, benavstånd 5,8 mm. Ersätter 1206L050/15YR från Mouser.
- **TVS 1N5908 (5 V, 1,5 kW, DO-201)** (S-M3), 10 st – Electrokit art.nr 4031 5908, 76,50 kr – https://www.electrokit.com/en/1n5908-do-201-5v-5w-zener/transientskydd (27 st i lager). Ersätter SMAJ5.0A; kräver plats för DO-201-kropp ca Ø5,3 × 9,5 mm.
- Allt beställs i en Electrokit-order, så Mouser/TME behövs inte. Electrokits frakt är inte kontrollerad.
- **Skruv M2.5 × 18, låg skalle** (ISO 14580 ≈ DIN 7984, torx TX8), SECCARO 20 st – https://www.amazon.se/dp/B0DLBW24GN – **120,41 kr**, fri leverans mån 30 nov.
  - 12 st behövs. Du behöver en **TX8-mejsel**.
  - M2.5 × 20 låg skalle går också.
- **Flamskyddad krympslang, UL224 VW-1**, 3:1 med lim, 142 st, svart (ISOLATECH) – https://www.amazon.se/dp/B088MGXQ53 – **99,99 kr**, fri leverans ons 2 dec.
  - Till DC-skarvarna, PTC:n och TVS:en.
- **Kaptontejp** – om du inte redan har (används på ESP-kortet, PTC:n och TVS:en).
- **Dekal/etikett "ENDAST 5 V"** – märkmaskin eller tejp + spritpenna (ingen kostnad räknad).
- **Filament (S-B1)** – priser ej kontrollerade, samma märke som du har:
  - **Gul PETG, 2 rullar** – kropp A, koppling, kropp B (ca 780 g för 6 pennor).
  - **Svart PETG, 1 rulle** (hylsa, ca 52 g), **svart PLA** (spets, ca 109 g; har du).
  - **Vit transparent PETG, 1 rulle** (sudd + reflektor, ca 64 g).

### Struket i v4
- ~~cizihuu PTC 1206 0,5 A, B0B9GZPDZG (93,99 kr + 83 kr frakt)~~ – inget datablad, 6 V-klass.
- ~~NIDUNO DIN 912-sats B09KQJ4NGP (192,99 kr)~~ – hög skalle. Ersatt av SECCARO låg skalle.

## Summa (2026-11-25)
| Post | kr |
|---|---|
| Valt av Jakob (KY-040 130,00 + LEYF 6 × 121,04 + InLine 6 × 69,53 + CUQI 2 × 132,58) | 1 538,58 |
| ESP 437,12 + diodsats 187,23 + epoxi 109,00 | 733,35 |
| Skruv SECCARO 120,41 + flamskyddad krympslang 99,99 | 220,40 |
| PTC RXEF050 7 st (Electrokit) | 52,50 |
| TVS 1N5908 10 st (Electrokit) | 76,50 |
| **Summa varor** | **ca 2 621 kr (ca 437 kr/penna)** |
| Frakt: diodsats 33,19 + Electrokit (ej kontrollerad) | 33,19 + Electrokit |
| **Totalt med frakt** | **ca 2 654 kr + Electrokits frakt** |

- Filament, kapton och varmlim ingår inte.

## Har hemma
- Insatser M2.5 × 5 × 3,5 (12 st)
- Motstånd 330 Ω (6 st)
- 30 AWG **silikon**tråd, ELFJMZP (S-B8: ok)
- Vanlig krympslang
- 100 µF 35 V (12 av 15; mät Ø × L) och 100 nF (12 st)
- Buntband
- Nagellack
- Svart PLA

## Ändringar v3 → v4
**Tillagt**
- PTC RXEF050 (Electrokit)
- TVS 1N5908 (Electrokit)
- SECCARO M2.5 × 18 låg skalle
- ISOLATECH flamskyddad krympslang
- Kapton
- "ENDAST 5 V"-dekal
- PETG specificerat per del

**Struket**
- cizihuu-PTC:n
- NIDUNO-satsen

**Ändrat**
- KY-040 används enligt plan B (EC11 lossad från kortet).
- Skruvar behövs 12 st i 18 mm (inte 18–20).
