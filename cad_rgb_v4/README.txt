Lysande blyertspenna RGB v4 — 3D-filer (efter Rättarens granskning v3 + måttkällor, 2026-11-25)
================================================================================================
Bambu Lab P2S (256 mm), 0,4 mm munstycke. FreeCAD 1.0: penna_rgb_v4.FCStd (kalkylblad "Parametrar").
v1–v3 (../cad_rgb/, ../cad_rgb_v2/, ../cad_rgb_v3/) ligger kvar orörda. Ändringslista: ANDRINGAR_v3_v4.md.
Måttkällor: ../matt_kallor.md. Firmware: ../firmware/penna_rgb/ (kompilerad, se dess README.md).
Alla mått är parametrar i build_penna_rgb_v4.py. Bygget STOPPAR (assert) om något gods blir < 1,2 mm
(se "Minsta gods" i build_report.txt). Krockkontroll: interference_v4.txt (bara avsiktliga överlapp).

  ┌──────────────────────────────────────────────────────────────────────────────────────────────┐
  │  ENDAST 5 V.  Använd bara den medföljande 5 V-adaptern (5,5 × 2,1, mitten +).                 │
  │  Sätt en dekal "ENDAST 5 V – penna" på adaptern och en lapp på DC-honkontakten.                │
  │  En 12 V LED-adapter har exakt samma kontakt — se SÄKERHET punkt 3.                           │
  └──────────────────────────────────────────────────────────────────────────────────────────────┘

PLAN B ÄR STANDARD I v4 (encodern)
  Två oberoende ritningar (Fritzing-delen för KY-040 19 × 26 mm och GERUI-annonsens toppvy) visar att
  axeln sitter ca 1,5 mm (kortsidan) och 2,5–3,5 mm (långsidan) från kortets mitt. Det ryms inte i Ø35-hylsan.
  → Löd loss EC11-encodern från KY-040-kortet (avlödningsfläta/pump, värm de 2 fästflikarna sist).
    30 AWG direkt på benen: A → GPIO5, B → GPIO6, C (mittbenet på 3-sidan) → GND,
    knappens 2 ben → GPIO7 och GND. Inga motstånd behövs (INPUT_PULLUP i firmware).
  Encoderhuset sitter i en fyrkant 13,3 × 13,3 × 3 mm under mellanväggen (vridskydd), hänger i M7-muttern.
  Den gamla fickan 20 × 27 finns kvar under den som tråd-utrymme och för klacken på kropp B.
  Skulle ditt kort ha axeln i mitten (±0,2 / ±0,3 mm): PLAN_B = False och kör om.

MÄT ÄNDÅ NÄR DELARNA KOMMER (parametrar, kör om om något avviker)
  SHAFT_L    20 från monteringsytan [Alps-ritning]. Schimsen tar −0,75…+0,75 mm.
  BUSH_L     7 (M7×0,75) [Alps]. ENC_SOCK 13,3 passar hus ≤ 12,5. NUT_AF 10 (mutter 10 × 2).
  CABLE_D    3,6 (InLine-databladet: Ø3,5) → spetshål Ø3,85 med R1,2-rundning. Mall: test/spetshalsmall.
  CAP_L      12 (100 µF 35 V Ø6,3 × 12, två på höjden). Ficka Ø7,0. Är de Ø8: CAP_POCKET_D = 8,4.
  LED_R      12,2 (uppmätt på CUQI-bilden; var 11,25). Reflektorhålen följer. Ringen ligger 3,3 mm ner.
  ESP32-C3   22,52 × 18; kort + USB-C ≤ 5,1 (spår 6,5).

Mått (monterad, z = 0 vid spetsen)
  500 mm · hex 30 · kanal Ø9 · spetshål Ø3,85 (R1,2 vid mynningen)
  Spets 0–89,4 · Kropp A 60–255 · Koppling 230,3–279,7 (inne) · Kropp B 255–452 · Hylsa 450–472 · Sudd 473–500
  Ring z 466,7–468,3 · mellanvägg 464,7–466,7 · axeltopp 484,7 · encoderhylsa 461,7–464,7

Utskrift (stl/ är orienterade, inget stöd på någon del — Bambu Studio: 0 rader stöd)
  Del         storlek          orientering                                         g (PLA-slice)  material
  Spets       34,6×30,0×89,4   konan ner, brim 5 mm                                   18,2          PLA svart
  Kropp A     34,6×30,0×195,0  STÅENDE på B-änden, brim 4–5 mm                        58,8          PETG gul *
  Koppling    19,6×49,4×17,0   LIGGANDE, droppkanalen upp                              7,1          PETG gul *
  Kropp B     34,6×30,0×197,0  stående, facket upp, brim, 5 väggar                    60,9          PETG gul (S-B1)
  Hylsa       35×35×22         fickan ner                                              8,5          PETG svart
  Sudd        35×35×29         toppen ner, 100 %                                      10,0          PETG vit transp.
  Reflektor   30×30×1,0        vit (hålen går ut genom kanten i v4)                    0,4          PETG/PLA vit
  * Kropp B ska vara PETG (värme). A och kopplingen i samma gula PETG så färgen matchar.
  Per penna ca 164 g (PLA-vikt; PETG ca 2,5 % tyngre) → 6 st ca 1 kg, varav ca 780 g gul PETG.
  PETG: 0,2 mm, 240 °C/80 °C bädd, långsam första lager, brim. Insatser i PETG: ca 220–230 °C.
  test/  provnav_1..3, schims_1.25-2.75mm (7 st), spetshalsmall_3.5-5.5

Passningar
  Lim 0,1/sida: koppling hex 17,0 i 17,2 (A och B, 25 mm vardera).
  Glid 0,2/sida: ficka 20×27 / klack 19,6×26,6; encoderhylsa 13,3; ringurtag Ø30,4 × 3,3 djup; skruvhål Ø2,9.
  Ljuslabyrint: krage r 14,4–15,9 i läppen r 16,4 → 0,5 radiellt.
  LED-topp → krage 0,6 mm även med suddet nedtryckt 0,5 mm (assert ≥ 0,3).
  D-hål sudd Ø6,0/plan 1,5. Luft sudd → läpp = schims − 1,0.
  LUFT: sikta på 1,0–1,25 mm (schims 2,00 eller 2,25). ALDRIG under 0,9 mm — kontrollera med bladmått
        att knappen klickar och att kragen inte ligger an (Rättaren B4).
  Insatshål Ø3,3 × 6,5 (M2.5×5×3,5), x = ±13,0 → 2,09 mm gods mot hexsidan.

Skruv och insatser per penna (B1/B2)
  2 × insats M2.5×5×3,5 i kropp B (x = ±13,0).
  2 × M2.5×18 med LÅG skalle: ISO 14580 / DIN 7984 (Ø4,5 × 1,6) eller ISO 7380 (Ø4,7 × 1,4).
     Försänkning Ø5,0 × 2,3: skallens topp hamnar 0,7 mm under ringkortet (S-B4).
     18 mm: 3,4 mm i insatsen, 2,9 mm kvar till hålets botten. 20 mm går också (0,9 mm kvar). 16 mm är för kort.
     Torx/insex enligt skruven (SECCARO i inköpslistan = TX8).
  1 × M7-mutter (nyckelvidd 10) + bricka, en droppe nagellack.

Elektronik (kopplingsschema_v4.png)
  DC+ → PTC 0,5 A/15 V (Littelfuse 1206L050/15) → skena.  TVS SMAJ5.0A skena → GND (bandet mot +5 V).
  Skena → 1N5819 (katod mot ESP) → ESP 5V.
  Skena → 1N4001 (katodranden mot ringen) → ringens +5 V (ca 4,0–4,3 V).
  2 × 100 µF + 100 nF på 1N4001:s KATOD (ringsidan, S-M1) + 100 nF vid ringen. Ingen elko före en diod.
  GPIO10 → 330 Ω → DIN. EC11: A → GPIO5, B → GPIO6, SW → GPIO7, C och andra knappbenet → GND.
  Placering i kropp B: ESP-spår x −7,5…−1,0; kondensatorer Ø7,0 vid (4,4; −5,6) z 422,8–447,3;
  1N4001 i egen ficka Ø4,4 vid (4,6; 6,8) z 432–450;
  TOPPFACKET (z 444–452): 1N5819 längs x (y −6, z 449), PTC i kapton vid (0,5…7,5; 9,3…11,3) intill
  1N4001-fickan (S-B2), TVS vid (0…7; −11,9…−9,3). Buntband på kabeln mot Ø9-ansatsen (z ca 419–422).
  Orientera ringens pads mot +Y (trådkanalen), inte mot skruvarna (±X).

Firmware (../firmware/penna_rgb/, Arduino + FastLED, kompilerad med arduino-cli/esp32 4.0.0)
  GPIO10 låg från start · WiFi/BT av · setMaxPowerInVoltsAndMilliamps(5, 200) före första show() ·
  BRIGHT_MAX 160 · vrid = färg, kort tryck = på/av, långt tryck = färg/ljusstyrka · timer släcker efter 3 h ·
  NVS skrivs först efter 5 s utan ändring och bara om något ändrats.

SÄKERHET (brand och el) — rättad efter granskning v3
  1. Strömbudget: ring ≤ 200 mA (firmware) + ESP 30–60 mA → normalt ≤ 0,26 A. Fullt vitt utan gräns
     ca 0,40–0,46 A. Firmwaregränsen är KOMFORT, INTE SKYDD (S-B6).
  2. PTC 0,5 A/15 V (Littelfuse 1206L050/15, datablad: Ihold 0,5 A, Itrip 1,0 A, Vmax 15 V, ≤ 0,1 s vid 8 A,
     R 0,15–0,75 Ω). Rätt beskrivning (S-B6): den löser ut säkert först över ca 1 A (snabbt vid kortslutning,
     2–4 A begränsat av adaptern). Mellan 0,5 och 1 A löser den INTE ut säkert vid rumstemperatur. Den ligger
     därför i toppfacket intill 1N4001 (S-B2): blir facket 70–85 °C sjunker hållströmmen till 0,31–0,25 A och
     den löser ut även vid normal ström → termiskt reservskydd för den varmaste zonen.
     Spänningsfall ≤ 0,2 V. cizihuu-satsen (B0B9GZPDZG) används inte (inget datablad, 6 V-klass).
  3. 12 V-förväxling (S-M3): TVS SMAJ5.0A (VBR 6,4–7 V, VC 9,2 V) direkt efter PTC:n.
     Med 12 V leder TVS:en, strömmen begränsas av adapterns överströmsskydd/kabel/PTC till ca 1,2–3 A,
     alltså över PTC:ns Itrip 1 A → PTC:n LÖSER UT (sekunder vid 2–3 A, upp till ca 1 min nära 1,2 A).
     PTC:n tål 12 V i utlöst läge (Vmax 15 V). TVS:en får 8–20 W under tiden och kan gå sönder — den går då
     i kortslutning, vilket håller PTC:n utlöst (säkert, pennan död tills TVS:en byts).
     ESP och ring ser 6,4–9 V under utlösningen och KAN förstöras. Brandsäkert: ja. Överlevnad: inte garanterad.
     → ENDAST 5 V-dekal på adaptern. Gör prov C9.5 på bänken med bara PTC + TVS (inte med ESP/ring).
  4. Polaritet (S-M1): båda dioderna spärrar och elkondensatorerna sitter efter 1N4001 → ingen ström vid
     fel polaritet. TVS:en leder framåt (−0,7 V) vid fel polaritet och PTC:n löser ut → också säkert.
  5. Värme: kropp B, hylsa och sudd i PETG (mjuknar ca 75–80 °C). 1N4001 i egen ficka Ø4,4, krympslang över
     HELA dioden (S-B3), får inte pressas mot väggen. PTC och TVS i kapton + flamskyddad krympslang
     (UL224 VW-1) på DC-skarvarna och PTC:n (S-B3).
  6. Tråd (S-B8): 30 AWG SILIKON (Jakobs ELFJMZP, 200 °C) är rätt — läs etiketten. PVC (80 °C) får inte användas.
  7. Kortslutning: kapton på ESP:ns baksida, krympslang på allt, multimeter +5 V–GND (> 1 kΩ med urladdade
     kondensatorer) före första inkoppling. Skruvskallarna ligger 0,7 mm under ringkortet (S-B4).
  8. Dragavlastning (S-B7): buntband mot Ø9-ansatsen + epoxi i spetsens utvidgning + R1,2-rundning vid hålet.
     Lägg gärna 10 mm krympslang som böjskydd på kabeln vid utgången. Dragprov C9.6.
  9. Adaptern vid leverans (S-M4) — kontrollera märkningen på adaptern INNAN den används:
     [ ] CE-märke   [ ] tillverkarens namn och adress   [ ] symbolen ⧈ (dubbelisolerad, klass II)
     [ ] märkdata in (100–240 V~ 50/60 Hz) och ut (5 V ⎓ 2 A, 10 W)   [ ] polaritetssymbol mitten +
     [ ] gärna effektivitetsmärkning VI.  Saknas något: skicka tillbaka och köp en adapter av känt märke
     (t.ex. Mean Well GST/GS 5 V, 5,5 × 2,1, mitten +).
  10. BRUKSREGLER (S-B5, till den som får pennan):
     - Bara den medföljande 5 V-adaptern. Aldrig en annan adapter, även om kontakten passar.
     - Firmware släcker efter 3 h utan att någon rör den; stäng ändå av på natten och vid längre frånvaro
       (eller dra ur adaptern).
     - Inte i solig fönsterbänk, inte täckt (textil, filt, papper) och inte inlindad när den lyser.
     - Dra aldrig i kabeln för att lyfta pennan. Inte en leksak för små barn.
  11. Prov före användning (S-M5): fyll i protokoll_penna1.md (C9.1–C9.7) på penna nr 1 innan någon penna används
     obevakad, och skicka det till Rättaren.

Monteringsordning
  0. Mät (se ovan). Löd loss EC11 från KY-040 (plan B).
  1. Provtryck: hylsa (encoderhylsan!), provnav, schims, spetsmall, 30 mm-stump av A + koppling + B (insats i
     B-stumpen, titta på hexsidan i släpljus).
  2. Pressa in 2 insatser i kropp B (PETG ca 220–230 °C).
  3. Klipp DC-förlängningen (honkontakten utanför spetsen), mät polaritet, trä kabeln genom spets, A, koppling, B.
     Buntband ovanför Ø9-mynningen. Limma kopplingen (epoxi, torka stående). Limma spetsen + epoxi runt kabeln.
  4. Löd PTC:n i DC+ (kapton + flamskyddad krympslang) och TVS:en (bandet mot +5 V-skenan, kapton) — båda
     ligger i toppfacket intill 1N4001-fickan.
  5. Trä ringens trådar genom hylsans kanal (+Y) INNAN lödning.
  6. Encodern underifrån i encoderhylsan, bricka + M7-mutter (nyckel 10), nagellack. 4 trådar ner.
  7. Löd: skena → 1N5819 → ESP 5V; skena → 1N4001 → ringens +5 V; 2 × 100 µF + 100 nF på 1N4001:s katod;
     GPIO10 → 330 Ω → DIN; EC11 enligt schemat. Krympslang på allt (hela 1N4001). Multimeterkontroll.
  8. Ladda firmware via USB-C. Testa med adapter (USB-C samtidigt OK).
  9. ESP i spåret (USB-C upp, kapton), kondensatorer i fickan, 1N4001 i sin ficka, PTC/TVS/1N5819 i toppfacket.
  10. Hylsan på kropp B, 2 × M2.5×18 låg skalle. Ringen i urtaget (pads mot +Y), reflektorn ovanpå.
  11. Schims 2,00 eller 2,25 i suddets D-hål, tryck på suddet. Luft ≥ 0,9 mm, knappen klickar.
  12. Fyll i protokoll_penna1.md.

Filer
  stl/ · assembly/ · referens/ (EC11, mutter, ring, ESP, kondensatorer, 1N4001, 1N5819, PTC, TVS, DC-kabel,
  schims, skruvar) · test/ · *.step · penna_rgb_v4.FCStd · penna_rgb_v4_assembly(_med_elektronik).step ·
  preview/ · build_report.txt · interference_v4.txt · filament_slice_v4.txt · build_penna_rgb_v4.py ·
  validate_and_preview_rgb_v4.py · interference_v4.py · slice_v4.py · make_kopplingsschema_v4.py ·
  ANDRINGAR_v3_v4.md · protokoll_penna1.md · kopplingsschema_v4.png · inkopslista.md · firmware/
