Lysande blyertspenna RGB v4.1 — 3D-filer (efter Rättarens granskning v4, 2026-11-25) — 3 pennor först
================================================================================================
Bambu Lab P2S (256 mm), 0,4 mm munstycke. FreeCAD 1.0: penna_rgb_v4_1.FCStd (kalkylblad "Parametrar").
v1–v4 (../cad_rgb/ … ../cad_rgb_v4/) ligger kvar orörda. Ändringslista: ANDRINGAR_v4_v4_1.md (och ANDRINGAR_v3_v4.md).
Måttkällor: matt_kallor.md. Firmware: ../firmware/penna_rgb/ (i zip-filen: firmware/penna_rgb/), se dess README.md.
Alla mått är parametrar i build_penna_rgb_v4_1.py. Bygget STOPPAR (assert) om något gods blir < 1,2 mm
(build_report.txt). Krock- och spelkontroll: interference_v4_1.txt (PTC ≥ 1,0 mm från hylsan, TVS ≥ 0,5 mm).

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
    knappens 2 ben → GPIO7 och GND. INPUT_PULLUP i firmware räcker; REKOMMENDERAT 10 kΩ till 3V3 på A, B
    och SW vid ESP:n (15 cm intill LED-dataledningen). Krympslang Ø1 på varje ben.
  Encoderhuset sitter i en fyrkant 13,3 × 13,3 × 3 mm under mellanväggen (vridskydd), hänger i M7-muttern.
  Den gamla fickan 20 × 27 finns kvar under den som tråd-utrymme och för klacken på kropp B.
  Låsklacken: hålet sitter nu vid r 5,5 (1,8 × 2,0, Alps EC11; Rättaren lug55, 1,0 mm till bussningshålet).
    Mät klacken. Passar den inte: bryt av den med en tång (muttern + nagellack låser ändå).
  Kapton runt encoderhusets underdel och de avlödda flikarna (skavskydd för trådarna).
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
  Per penna ca 164 g (PLA-vikt; PETG ca 2,5 % tyngre) → 3 st ca 0,5 kg, varav ca 390 g gul PETG (1 rulle).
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
  2 × M2.5×20 ISO 7380 kullerskalle ur Jakobs sats (V1). 16 mm är FÖR KORT (bara 1,4 mm gänga i insatsen).
     20 mm: spetsen vid z 444,4 → hela 5 mm i insatsen, 0,9 mm kvar till hålets botten (443,5).
     Provskruva i B-stumpen (montering steg 1): går skruven i botten, kapa 0,5–1 mm eller använd 18 mm.
     Försänkning Ø5,3 × 2,3 (v4: Ø5,0). ISO 7380 täcker formellt bara M3+, M2.5-skallar är Ø4,7 nominellt men
     varierar mellan tillverkare; 5,3 tar skallar upp till ca Ø5,0 med spel. Försänkning → OD 1,85 mm (min 1,2).
     Skallens topp hamnar 0,8–1,0 mm under ringkortet (skalle 1,3–1,5 hög). Mät skallen: > Ø5,1 passar inte.
  1 × M7-mutter (nyckelvidd 10) + bricka, en droppe nagellack.

Elektronik (kopplingsschema_v4_1.png)
  DC+ → PTC Littelfuse RXEF050 (0,5 A / 72 V, radiell) → skena.  TVS 1N5908 skena → GND (bandet/katoden mot +5 V).
  V2: TVS:ens katodben lött DIREKT på PTC:ns utgångsben (≤ 5 mm), så att TVS-värme löser ut PTC:n.
  Skena → 1N5819 (katod mot ESP) → ESP 5V.
  Skena → 1N4001 (katodranden mot ringen) → ringens +5 V (ca 3,8–4,1 V; mät ≥ 3,7 V i C9.1).
  2 × 100 µF + 100 nF på 1N4001:s KATOD (ringsidan, S-M1) + 100 nF vid ringen. Ingen elko före en diod.
  GPIO10 → 330 Ω → DIN (rek. 100 kΩ DIN → GND, F5). EC11: A → GPIO5, B → GPIO6, SW → GPIO7, C och andra knappbenet → GND.
  Placering i kropp B: ESP-spår x −7,5…−1,0; kondensatorer Ø7,0 vid (4,4; −5,6) z 422,8–447,3;
  1N4001 i egen ficka Ø4,4 vid (4,6; 6,8) z 432–450;
  TOPPFACKET (z 444–452): 1N5819 längs x (y −6, z 449). Buntband på kabeln mot Ø9-ansatsen (z ca 419–422).
  PTC + TVS (V2, ref_ptc/ref_tvs, krockkontrollerade):
    RXEF050 LIGGANDE i hylsans ficka, x −7,25…1,25, y −12,15…2,15, z 452,5–456,1 (14,3 × 8,5 × 3,6 inkl. kapton),
      benen mot +Y. 1,35 mm till hylsans vägg, under encoderhuset (z 458,2). OBS (Rättaren v4.1 M1): EC11-benen sticker ca 3,5 mm under huset (spetsar z ≈ 454,7) och krockar med PTC/TVS. Klipp benen till 1,0–1,5 mm och löd trådarna i sidled, eller sänk PTC:n så toppen hamnar under z 453,7. Kräv ≥1 mm luft eller kapton vid provmonteringen. Lås PTC/TVS-paketet med kapton eller en droppe silikon (B1).
    1N5908 STÅENDE vid (x −1,5; y 8,0), z 444,5–454,5 (Ø6,3 inkl. kapton), 2,7 mm från PTC:ns benände.
    Båda lindas i 2 varv kapton (ingen tjock krymp på kropparna). Krymp bara på ben och skarvar.
    INGET i spetsen (PLA) eller i Ø9-kanalen.
  Orientera ringens pads mot +Y (trådkanalen), inte mot skruvarna (±X).

Firmware v4.1 (../firmware/penna_rgb/, Arduino + FastLED, kompilerad med arduino-cli/esp32 4.0.0, 0 varningar)
  GPIO10 låg från start · radio av (ingen WiFi-lib), CPU 80 MHz · setMaxPowerInVoltsAndMilliamps(5, 200) före
  första show() · BRIGHT_MAX 160 · loop-watchdog · temperaturgräns (chip > 70 °C → ljus 48, > 80 °C → av) ·
  timer släcker efter 3 h (startar då släckt nästa gång) · NVS efter 5 s vila · TESTLAGE-define för C9.1c.

SÄKERHET (brand och el) — rättad efter granskning v3
  1. Strömbudget: ring ≤ 200 mA (firmware) + ESP 30–60 mA → normalt ≤ 0,26 A. Fullt vitt utan gräns
     ca 0,40–0,46 A. Firmwaregränsen är KOMFORT, INTE SKYDD (S-B6).
  2. PTC Littelfuse RXEF050 (datablad SCD25219: Ih 0,50 A, It 1,00 A vid 20 °C, 72 V, Imax 40 A, ≤ 4,0 s vid
     2,5 A, R 0,50–0,77 Ω, R1max 1,17 Ω, V-0-epoxi). Den löser ut säkert först över ca 1 A (kortslutning 2,2–3 A
     från LEYF → ≤ ca 6 s). Mellan 0,5 och 1 A löser den INTE ut säkert vid rumstemperatur. Den ligger i hylsans
     ficka ovanför facket: blir toppen 60–70 °C sjunker Ih till 0,32–0,27 A → termisk reserv (S-B2).
     Spänningsfall 0,13–0,20 V (0,30 V efter en utlösning). Kontrollera pennan efter varje utlösning.
  3. 12 V-förväxling (S-M3): TVS 1N5908 (VBR ≥ 6,0 V, VC ≤ 7,6 V vid 30 A, 1,5 kW, ST: "fails short-circuit").
     12 V ≥ 2 A: TVS:en klämmer 6,3–7 V, 2,2–4,5 A → PTC:n löser ut på 1–4 s.
     12 V ca 1 A: strömmen ligger nära It → TVS:en får 7–10 W. Därför sitter katodbenet lött på PTC:ns ben (V2):
     TVS-värmen leds in i PTC:n så att den löser ut på sekunder–tiotals sekunder [ANTAGANDE — verifieras i C9.5,
     underkänt om ingen utlösning på 10 s med en 1 A-adapter].
     Går TVS:en sönder blir den en kortslutning → PTC:n håller sig utlöst (säkert, pennan död tills den byts).
     ESP (ca 5,6–6,6 V) och ring (5,2–6,2 V) KAN förstöras. Brandsäkert med V2: ja enligt räkning. Överlevnad: nej.
  4. Polaritet (S-M1): dioderna spärrar, elkondensatorerna sitter efter 1N4001. TVS:en leder framåt (ca 1 V),
     LEYF ger 2,2–3 A → PTC:n löser ut på ≤ 6 s (TVS ca 3 W i några sekunder, ofarligt).
  5. Värme: kropp B, hylsa och sudd i PETG (mjuknar ca 75–80 °C). 1N4001 i egen ficka Ø4,4, krympslang över
     HELA dioden (S-B3), får inte pressas mot väggen. PTC och TVS: kapton på kropparna (RXEF är V-0),
     Electrokits flamsäkra krymp på ben/skarvar; rek. CB-HFT 1,6/2,4 (VW-1) på DC-skarvarna. Utlöst PTC är
     100–125 °C: den ska ligga ≥ 1 mm från hylsans PETG-vägg (modellen: 1,35 mm).
  6. Tråd (S-B8): 30 AWG SILIKON (Jakobs ELFJMZP, 200 °C) är rätt — läs etiketten. PVC (80 °C) får inte användas.
  7. Kortslutning: kapton på ESP:ns baksida, krympslang på allt, multimeter +5 V–GND (> 1 kΩ med urladdade
     kondensatorer) före första inkoppling. Skruvskallarna ligger 0,8–1,0 mm under ringkortet (S-B4).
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
       (eller dra ur adaptern). Efter en automatisk avstängning startar pennan släckt — tryck en gång.
     - Inte i solig fönsterbänk, inte täckt (textil, filt, papper) och inte inlindad när den lyser.
     - Dra aldrig i kabeln för att lyfta pennan. Inte en leksak för små barn.
  11. Prov före användning (S-M5): fyll i protokoll_penna1.md (C9.0–C9.7 på penna 1, kort protokoll
     på penna 2 och 3). Ingen penna används obevakad innan alla tre är godkända. Skicka protokollen till Rättaren.

Monteringsordning
  0. Mät (se ovan). Löd loss EC11 från KY-040 (plan B).
  1. Provtryck: hylsa (encoderhylsan + klackhål r 5,5), provnav, schims, spetsmall, 30 mm-stump av A + koppling
     + B (insats i B-stumpen; PROVSKRUVA M2.5×20 — får inte gå i botten). Provmontera PTC + TVS (med ben och
     kapton) i hylsan på B-stumpen.
  2. Pressa in 2 insatser i kropp B (PETG ca 220–230 °C).
  3. Klipp DC-förlängningen (honkontakten utanför spetsen), mät polaritet, trä kabeln genom spets, A, koppling, B.
     Buntband ovanför Ø9-mynningen. Limma kopplingen (epoxi, torka stående). Limma spetsen + epoxi runt kabeln.
  4. Löd ihop PTC + TVS UTANFÖR pennan: TVS-katoden (bandet) på PTC:ns utgångsben ≤ 5 mm från PTC-kroppen,
     TVS-anoden → GND. Kapton runt båda kropparna, krymp på skarvarna. DC+ → PTC:ns ingångsben.
     Läggs i hylsans ficka (PTC liggande, TVS stående), se Elektronik.
  5. Trä ringens trådar genom hylsans kanal (+Y) INNAN lödning.
  6. Kapton runt encoderhuset och flikarna. Encodern underifrån i encoderhylsan, bricka + M7-mutter (nyckel 10), nagellack. 4 trådar ner.
  7. Löd: skena → 1N5819 → ESP 5V; skena → 1N4001 → ringens +5 V; 2 × 100 µF + 100 nF på 1N4001:s katod;
     GPIO10 → 330 Ω → DIN; EC11 enligt schemat. Krympslang på allt (hela 1N4001). Multimeterkontroll.
  8. Ladda firmware via USB-C. Testa med adapter (USB-C samtidigt OK).
  9. ESP i spåret (USB-C upp, kapton), kondensatorer i fickan, 1N4001 i sin ficka, 1N5819 i toppfacket,
     PTC + TVS i hylsans ficka (≥ 1 mm från väggen).
  10. Hylsan på kropp B, 2 × M2.5×20 ISO 7380. Ringen i urtaget (pads mot +Y), reflektorn ovanpå.
  11. Schims 2,00 eller 2,25 i suddets D-hål, tryck på suddet. Luft ≥ 0,9 mm, knappen klickar.
  12. Fyll i protokoll_penna1.md.

Filer
  stl/ · assembly/ · referens/ (EC11, mutter, ring, ESP, kondensatorer, 1N4001, 1N5819, RXEF050, 1N5908,
  DC-kabel, schims, skruvar) · test/ · *.step · penna_rgb_v4_1.FCStd · penna_rgb_v4_1_assembly(_med_elektronik).step ·
  preview/ · build_report.txt · interference_v4_1.txt · filament_slice_v4.txt (vikterna oförändrade) ·
  build_penna_rgb_v4_1.py · validate_and_preview_rgb_v4_1.py · interference_v4_1.py · slice_v4_1.py ·
  make_kopplingsschema_v4_1.py · ANDRINGAR_v4_v4_1.md · ANDRINGAR_v3_v4.md · protokoll_penna1.md ·
  kopplingsschema_v4_1.png · inkopslista.md · matt_kallor.md

== Slutbesiktning (Rättaren v4.1, 2026-11-25): GODKÄND FÖR PROVBYGGE efter M1 ==
- M1: klipp EC11-benen till 1,0–1,5 mm och löd i sidled (se ovan). Minst 1 mm luft till PTC/TVS.
- B1: lås PTC/TVS-paketet med kapton eller silikon.
- B4: TESTLAGE med fullt vitt drar ca 0,5 A, så RXEF050 kan lösa ut i C9.1c. Det är inget fel; kör alternativt provet med labbaggregat.
- Penna 1: fullt protokoll C9.0–C9.7. Penna 2–3: kort protokoll (>1 kΩ, kapton, M1-luft, TESTLAGE 0, 15 min drift ≤45 °C).
- Ingen 12 V-adapter i samma låda. Ingen obevakad nattdrift förrän penna 1 har gått ≥8 h övervakat utan anmärkning.
