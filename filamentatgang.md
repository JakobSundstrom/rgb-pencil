# Filamentåtgång — RGB-pennan (6 st)

Slicat med **Bambu Studio 02.09.01.70** (CLI, headless) för **Bambu Lab P2S**, texturerad PEI, **0,4 mm** munstycke.

Det här är slicade värden, inte volymuppskattningar.

## Profil (bas)

| Inställning | Värde |
|---|---|
| Lagerhöjd | 0,2 mm |
| Väggar | 3 (linjebredd 0,42 mm) |
| Fyllning | 15 % gyroid |
| Topp / botten | 5 / 3 lager |
| Material | PLA, densitet **1,24 g/cm³**, Ø 1,75 mm |
| Support | bara kropp A, tree (auto), endast från byggplattan (under vågen) |
| Brim | bara spetsen, ytterbrim 5 mm |
| Orientering | STL i `cad_rgb/stl/` (redan rätt vända) |

Bambu PLA Basic anges officiellt till 1,26 g/cm³. Om du kör den är åtgången cirka **1,6 % högre** än siffrorna här. PETG på 1,27 g/cm³ blir cirka **2,4 % tyngre** vid samma verktygsbanor (tiden blir längre, den är inte omslicad).

## Per del (1 penna)

Vikten är slicerns `total filament weight`. Modelltid är själva utskriften; totaltid inkluderar ca 7 min uppvärmning per platta.

| Del | Färg | Vikt | Längd | Modelltid | Totaltid | Support / brim | Höjd / lager |
|---|---|---:|---:|---:|---:|---|---|
| Spets | svart | 18,25 g | 6,12 m | 48 min 15 s | 55 min 17 s | brim 0,06 g | 89,4 mm, 447 lager |
| Hylsa | svart | 8,25 g | 2,77 m | 22 min 6 s | 29 min 8 s | — | 20,0 mm, 100 lager |
| Kropp A | gul | 61,01 g | 20,46 m | 2 h 11 min 54 s | 2 h 18 min 56 s | support 0,50 g | 209,6 mm, 1048 lager |
| Kropp B | gul | 60,21 g | 20,19 m | 2 h 5 min 15 s | 2 h 12 min 17 s | — | 197,0 mm, 985 lager |
| Sudd (bas) | vit transparent | 8,80 g | 2,95 m | 16 min 23 s | 23 min 25 s | — | 29,0 mm, 145 lager |
| **Summa 1 penna** |  | **156,52 g** | **52,48 m** | **5 h 43 min 53 s** | **6 h 19 min 3 s** (5 separata plattor) | support 0,50 g | |

Supporten under kropp A:s våg är liten: **0,50 g** (0,47 g trädsupport + 0,03 g interface) av 61,01 g. Brimmen på spetsen är försumbar (0,06 g).

Kropp A behöver support, skrivs ut med vågen ner. Spetsen med konan ner och brim. Övriga utan support.

## Per färg

### 1 penna (bas: sudd 15 % gyroid, 3 väggar)

| Färg | Delar | Vikt | varav support | Längd (Ø 1,75 mm) |
|---|---|---:|---:|---:|
| Svart | spets + hylsa | 26,50 g | 0 | 8,88 m |
| Gul | kropp A + kropp B | 121,22 g | 0,50 g | 40,64 m |
| Vit transparent | sudd | 8,80 g | 0 | 2,95 m |
| **Totalt** |  | **156,52 g** | **0,50 g** | **52,48 m** |

### 6 pennor

| Färg | Vikt | Längd | Andel av 1 kg-rulle | Kvar på 1 kg-rulle |
|---|---:|---:|---:|---:|
| Svart | 159,00 g | 53,30 m | 15,9 % | ca 841 g |
| Gul | 727,32 g | 243,86 m | 72,7 % | ca 273 g |
| Vit transparent | 52,80 g | 17,71 m | 5,3 % | ca 947 g |
| **Totalt** | **939,12 g** | **314,87 m** |  |  |

En **1 kg gul** rulle räcker till 6 pennor, men det blir bara cirka 270 g över (räkna även med misslyckade starter och testutskriften nedan). Svart och vit klarar sig långt på en rulle vardera.

## Alternativ för suddet (jämnare ljusspridning)

Suddets vägg är bara 1,6 mm, så basprofilen (3 väggar + 15 % gyroid) är redan ganska tät. Skillnaden är liten.

| Variant | Vikt / penna | 6 pennor | Längd / 6 | Andel av 1 kg | Modelltid / penna |
|---|---:|---:|---:|---:|---:|
| Bas: 3 väggar, 15 % gyroid | 8,80 g | 52,80 g | 17,71 m | 5,3 % | 16 min 23 s |
| 5 väggar, 15 % gyroid | 9,10 g | 54,60 g | 18,31 m | 5,5 % | 16 min 50 s |
| 100 % fyllning (zig-zag, 3 väggar) | 9,78 g | 58,68 g | 19,67 m | 5,9 % | 17 min 0 s |

CAD-README:n föreslår färre väggar + 15 % gyroid för jämnt ljus. **100 % fyllning** ger mest material i suddet och ofta jämnare sken, till priset av +0,98 g per penna (+5,88 g för 6). Fem väggar ligger däremellan (+0,30 g). Gyroid går inte att köra på 100 % i Bambu Studio, därför zig-zag på den varianten.

Med 100 % sudd blir 6 pennor **945,00 g** totalt. Med 5 väggar **940,92 g**.

## Utskriftstid för 6 pennor

Per del ovan är för **en** detalj. Sex identiska detaljer ryms på P2S-plattan (fotavtryck ca 35×30 mm, bädd 256 mm).

Ungefärlig tid om du kör **en platta per deltyp med 6 kopior** (6 × modelltid + en uppvärmning):

| Platta | Tid |
|---|---:|
| 6 × spets (svart, med brim) | ca 4 h 57 min |
| 6 × hylsa (svart) | ca 2 h 20 min |
| 6 × kropp A (gul, med support) | ca 13 h 18 min |
| 6 × kropp B (gul) | ca 12 h 39 min |
| 6 × sudd (vit, bas) | ca 1 h 45 min |
| **Summa 6 pennor** | **ca 35 h** |

Det är en uppskattning: mer restid mellan objekten tillkommer, och AMS eller färgbyten är inte med. Om varje detalj körs på egen platta blir det cirka 6 × 6 h 19 min ≈ **38 h** på grund av fler uppvärmningar.

Kropp A är den långa jobbet (ca 13 h för alla sex).

## Första testutskrift (snäppe och sudd)

Innan du skriver ut alla sex: testa att snäppet A/B klickar och att suddet går på encoderaxeln.

- Två korta stubbar av kroppen (cirka 25–30 mm av A och av B, så att 15 mm-snäppet är med) går på ungefär **15–20 g gult**.
- Ett helt sudd: **8,8 g vitt** (eller 9,8 g om du kör 100 % fyllning).
- Valfritt en hylsa: **8,3 g svart**, om du vill prova 35 mm-stapeln mot kroppen.

Räkna med cirka **25–40 g extra** utöver de 939 g, beroende på hur mycket du testar. Gör det före de långa kroppsjobben. Om snäppet sitter för hårt: skala bara tappen i Bambu Studio, inte hela pennan.

## Filer

- STL: `cad_rgb/stl/`
- Profiler och gcode: `filament_slice/`
