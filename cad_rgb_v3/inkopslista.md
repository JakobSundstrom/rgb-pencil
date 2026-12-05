# Inköpslista – lysande penna v3 (5 V, RGB, vridbart sudd) – 6 pennor

Ingenting är lagt i någon varukorg. Priser, varianter och lager kontrollerade på amazon.se 2026-11-25 (förmiddag, UTC+1).
Föregående lista: inkopslista_v2.md.

## Valt av Jakob
- KY-040/EC11-encodermodul, 6-pack – https://www.amazon.se/dp/B0DH2HB9HD – 130,00 kr. I lager, ca 29 nov.
- 6 st LEYF 5 V 2 A nätadapter, **variant "5V 2A / 5,5x2,1 mm"** – https://www.amazon.se/dp/B0BLT1R1HH – **121,04 kr/st**. I lager, skickas av Amazon, ca 1 dec.
  - OBS: 114,88 kr gäller varianten 5,5x2,5 mm (B09NGVWBSY) – den passar INTE InLine-kabeln (5,5x2,1).
- 6 st InLine DC-förlängning 5,5x2,1 mm, svart, **variant "1M"** – https://www.amazon.se/dp/B08R6DP71Z
  - Köprutan visar 23,55 kr/st men säljs av DgmElettronica med 285,17 kr frakt, 10–14 dec. Sidan har också ett erbjudande som skickas av Amazon (ca 29 nov), men det priset syns inte i sidtexten – kontrollera i "Andra säljare".
  - Tidigare länk B08WWSFYR2 är **2 m-varianten** (69,53 kr/st, i lager, ca 29 nov). Fungerar också om 1 m blir dyrt.
  - I summan nedan räknas 69,53 kr/st (övre gräns).
- 6 st CUQI WS2812 LED-ring 8 LED (Ø30/Ø15 mm enligt beskrivningen) = 2 st 3-pack, variant "8-Bit-3pcs" – https://www.amazon.se/dp/B0G58PKVBJ – 132,58 kr/3-pack. I lager, ca 30 nov.

## Förslag v3 (behöver Jakobs ok)
- **ESP32-C3 SuperMini**, 2 st 3-pack = 6 kort (Heemol) – https://www.amazon.se/dp/B0FZV9N2RS – 218,56 kr/3-pack.
  - **Välj variant "3×ESP32-C3"** (inte "Upgrade (ESP32 C3 Mini)", "2pcs with Expansion Board", C6 eller S3).
  - I lager, säljs av MiMiU, skickas av Amazon, leverans **ca 28 nov** (snabbast 27 nov). Annonsen anger 22,5 × 18 mm.
  - En svensk recension: dåligt lödd antenn på 2 av 3 (spelar ingen roll utan WiFi). Kontrollera silkscreen/pinout och mät innan spåret skrivs ut.
  - Alternativ: Rivermidfish SuperMini 5-pack – https://www.amazon.se/dp/B0DR53F2JN – 141,88 kr/5-pack (kontrollerat 24 nov, ej i dag).
- **Diodsats 200 st, 1N4001–1N4007 + 1N5817–1N5819 (20 st/typ)** – https://www.amazon.se/dp/B0G4NPKQHD – **187,23 kr** + 33,19 kr frakt. I lager, säljare Zhatendmo, leverans 15–19 dec.
  - Ger 1N4001 (ringens +5 V, 6 st) och 1N5819 (ESP:ns 5V, 6 st) – resten reserv. Säljaren skriver att dioderna sorteras för hand: mät/läs märkningen.
- **Säkerhet: återställbar säkring (PTC) 1206, 0,5 A hållström, 20 st** (cizihuu) – https://www.amazon.se/dp/B0B9GZPDZG – **93,99 kr** + 83 kr frakt. Säljare eooiooy, skickas inom 5–6 dagar, leverans ca 22 dec. Sidan: 0,5 A, 6–60 V DC, −40…85 °C. En per penna i DC+ direkt efter kabeln (lödas med trådar, krympslang över).
- **Epoxi** CASCO Strong Epoxy Professional 24 ml – https://www.amazon.se/dp/B08X7YY8CC – 109,00 kr. I lager, ca 29 nov.
- **Skruv M2.5×20 DIN 912** (insex) – https://www.amazon.se/dp/B09KQJ4NGP – 192,99 kr (sats M1,4–M4, välj M2,5 × 20). Skickas inom 4–5 dagar, 14–18 dec. **Köp bara om du saknar M2.5 i 18–20 mm** (12 st behövs).
- **Filament**: 2 rullar gul (1 kg vardera), se filamentåtgång nedan. Pris ej kontrollerat – samma märke/färg som du har.
- Varmlim (om du inte har).
- ~~SN74AHCT125N (HENGBIRD) B0H8R6WPHH~~ – **borttagen i v3** (1N4001 i ringens +5 V i stället).

## Summa (priser 2026-11-25)
- Valt av Jakob: 1 538,58 kr (KY-040 130,00 + LEYF 6 × 121,04 + InLine 6 × 69,53 + CUQI 2 × 132,58)
- Förslag v3 utan skruv och filament: 827,34 kr (ESP 437,12 + diodsats 187,23 + PTC 93,99 + epoxi 109,00)
- **Totalt: 2 365,92 kr (ca 394 kr/penna)** + frakt 116,19 kr (diodsats 33,19 + PTC 83,00).
- Med skruvarna: 2 558,91 kr (ca 426 kr/penna) + samma frakt.
- Väljs InLine 1 m från Amazon blir det sannolikt billigare. Filament och varmlim ingår inte.

## Filamentåtgång v3 (egen slice, Bambu Studio CLI, P2S 0,4, 0,2 mm, gyroid, PLA 1,24 g/cm³)
| Del | g/penna | Färg |
|---|---|---|
| Kropp A (stående, brim) | 58,8 | gul |
| Koppling A/B | 7,1 | gul |
| Kropp B (brim) | 60,8 | gul |
| Spets (brim) | 18,2 | svart |
| Hylsa | 8,3 | svart |
| Sudd (100 %) | 9,8 | vit transp. |
| Reflektor | 0,4 | vit |
| **Summa** | **163,3** | |

För 6 pennor: ca **760 g gult**, 160 g svart, 61 g vitt (ca 980 g totalt). PETG till hylsa/sudd väger ca 2 % mer.
Plus provtryck, 5 väggar på kropp B (ca +3 g/st) och marginal: **2 gula rullar**. 1 svart och 1 vit transparent rulle räcker.
Inget stöd behövs på någon del (kontrollerat med stöd påslaget: 0 g stöd).

## Har hemma
- Insatser M2.5×5×3,5 – 12 st behövs (2/penna). M2-insatserna används inte.
- Skruv M2.5 – **kontrollera längden**: 18–20 mm behövs, 12 st.
- Motstånd 330 Ω (6 st)
- 30 AWG silikontråd, 5 färger × 10 m (ELFJMZP)
- Krympslang
- Kondensatorer 100 µF 35 V (15 st, 12 behövs – **mät Ø × L**, fickan är Ø7,0) och 100 nF keramiska (150 st, 12 behövs)
- Buntband (6 små, kabelstopp)
- Nagellack (gänglåsning M7-muttern)
