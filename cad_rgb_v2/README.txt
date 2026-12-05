Lysande blyertspenna RGB v2 — 3D-filer (efter Rättarens granskning 2026-11-24)
==============================================================================
Bambu Lab P2S, 0,4 mm munstycke. FreeCAD 1.0: penna_rgb_v2.FCStd (kalkylblad "Parametrar").
v1 ligger kvar i ../cad_rgb/. Alla mått är parametrar högst upp i RGB-v2-sektionen i build_penna_rgb_v2.py.
Ändringslista mot v1: ANDRINGAR_v1_v2.md.

MÄT FÖRST (och ändra parametern innan du skriver ut de långa delarna)
  CABLE_D        DC-kabelns ytterdiameter (antagen 4,0). TIP_INNER = CABLE_D + 0,25 (0,2–0,3).
                 Skriv ut test/spetshalsmall_3.5-5.5.stl (hål 3,5–5,5 i steg om 0,25) och välj.
  ENC_OFFSET_X/Y Axelcentrum minus kortcentrum på KY-040 (antaget 0/0).
  SHAFT_L        Axellängd från encoderhusets ovansida (antagen 20). Schimsen tar ±1 mm.
  BUSH_L         Gängad bussning ovanför huset (antagen 7, måste vara ≥ 5 – skriptet stoppar annars).
  Låsklack       Hål 1,5 × 2,5 mm i mellanväggen (LUG_HOLE, LUG_R = 6,75 på –Y). Flytta eller stäng av.
  ESP32-C3       22,5 × 18 mm, tjocklek inkl. USB-C ≤ 6,0 mm (spår 6,5 × 18,8).
  100 µF         Ø6,3 × 11 (ficka Ø6,6, två staplade).

Mått (monterad, z = 0 vid spetsen)
  500 mm · hex 30 (hörn 34,64) · kanal Ø9 · spetshål Ø4,25 (parameter)
  Spets 0–89,4 · Kropp A 60–279,7 · Kropp B 255–452
  Hylsa svart Ø35: 450–472 (synlig till 470 + 2 mm läpp) · Sudd vitt Ø35: 473–500 (+ krage 471–473 inne i läppen)

Utskrift (STL i stl/ är orienterade)
  Spets        34,6×30,0×89,4   konan ner, brim 5 mm
  Kropp A      34,6×219,7×30,0  LIGGANDE på en platt hexsida (rekommenderad, 3 293 mm² mot plattan).
               Stöd (träd, "endast från plattan") bara under limtappen, 25 mm.
               Varför: stående står den på 39 mm² och är 220 mm hög, och skikten går tvärs limtappen.
               Liggande blir tappen och kroppen mycket starkare och utskriften säker.
               Alternativ: stl/kropp_a_staende.stl med brim 8–10 mm + stöd under vågens hörn.
  Kropp B      34,6×30,0×197,0  stående, facket upp, brim 4–5 mm (453 mm² mot plattan)
               Lägg till stl/kropp_b_modifierare_inserts.stl som modifierare (Bambu Studio:
               högerklick > Lägg till modifierare > Ladda) med 5 väggar runt insatserna.
  Hylsa        35,0×35,0×22,0   fickan ner, mellanväggen brygger 20 mm, ingen support
  Sudd         35,0×35,0×29,0   toppen ner, ingen support. Vit transparent PETG/PLA, 100 % fyllnad
               (jämnare ljus). PETG rekommenderas för sudd och hylsa (värme).
  Reflektor    28×28×1,2        vit PLA, valfri. Ligger på ringen runt lysdioderna.
  test/        provnav_1..3 (D-hål Ø5,9/1,45 · 6,0/1,50 · 6,1/1,55; 1/2/3 skåror),
               schims_0.5-3.0mm.stl (0,5 … 3,0 i ordning), spetshalsmall_3.5-5.5.stl

Passningar
  Lim (epoxi/CA) 0,1/sida: kropp A ↔ B hextapp 17,0 i hål 17,2, 24,7 mm tapp i 25 mm hål (ingen snäppvulst).
                 Spets ↔ A som v1 (vågskarv + riktningstapp).
  Glid 0,2/sida: encoderficka 20,0×27,0 (hörnfas 1,5×45°), klack 19,6×26,6 (samma fas),
                 ringurtag Ø30,4×1,8, M7-hål Ø7,4, skruvhål Ø2,9, ESP-spår, krage Ø32,4 i läpp Ø32,8.
  D-hål sudd:    Ø6,0, plan 1,5 från centrum (startvärde – välj efter provnaven), slutar 2 mm
                 ovanför axeltoppen. 2,0 mm schims = 1,0 mm luft mot hylsans läpp.
                 Tunnare schims sänker suddet lika mycket (minst 0,5 mm luft kvar = knappens slag).
  Insatshål:     Ø3,3 × 6,5 (insats M2.5×5×3,5)
  Minsta gods (mätt): hylsa 1,54 mm (skruvhål–ficka), fickhörn ≥1,55, insats–hexsida 2,09.

Skruv och insatser per penna (6 pennor = ×6)
  2 × insats M2.5×5×3,5 (OD 3,5)  i kropp B:s topp, x = ±13 mm. Värm försiktigt (svalt lödkolv, ca 200–220 °C för PLA).
  2 × skruv M2.5×20 DIN 912 (skalle Ø4,5 × 2,5)  genom hylsan in i insatserna (18 mm är minimum).
  1 × M7-mutter + bricka (följer med encodern). En droppe nagellack som gänglåsning.
  M2-insatserna används inte. Totalt för 6 pennor: 12 insatser, 12 skruvar M2.5×20 (+ några extra).
  Lim: epoxi (A↔B, spets↔A, kabeln i spetsens utvidgning), varmlim (ESP/komponenter i facket, ringen).
  Inget syns utvändigt.

Elektronik (se ../kopplingsschema_v2.png)
  Adapter +5 V → skena. Skenan → ringens +5 V direkt, → 1N5819/SS14 (katod mot ESP) → ESP 5V.
  GPIO10 → 74AHCT125 1A (stift 2), 1Y (3) → 330 Ω → ring DIN. VCC (14) 5 V, GND (7), 1OE (1) till GND,
  oanvända ingångar till GND. Alternativ: 1N4001 i serie i ringens +5 V och ingen 74AHCT.
  Encoder + → 3V3, CLK → GPIO5, DT → GPIO6, SW → GPIO7, GND → ESP GND.
  2 × 100 µF + 100 nF i facket, 100 nF vid ringtrådarna och vid 74AHCT.
  Facket i kropp B: ESP-spår (x −7,5…−1,0), ficka för 2 × 100 µF, ficka 7,4 × 12 för 74AHCT125 (DIP-14) +
  dioden, buntbandsficka Ø12 × 4 vid Ø9-kanalens mynning (z 420–424).

Firmware
  ESP32-C3 saknar PCNT, så ESP32Encoder fungerar inte. Använd avbrott/polling (t.ex. AiEsp32RotaryEncoder)
  med avstudsning, GPIO7 INPUT_PULLUP, spara färg i NVS.
  Värme: FastLED.setMaxPowerInVoltsAndMilliamps(5, 200) – 8 LED vitt ca 2,4 W i sluten plast.

Monteringsordning
  0. Mät (se ovan). Löd LOSS KY-040:s vinklade stiftlist (den går inte att räta nedåt – benen pekar in i
     mellanväggen). Fila kortets hörn 1,5×45° (kolla att inga ledare går där).
  1. Provtryck: en hylsa, provnaven, schimsen, spetsmallen och en 30 mm-stump av A+B. Provmontera med
     riktiga delar och kör ringen på riktig adapter innan de långa kroppsjobben.
  2. Pressa in 2 insatser M2.5×5×3,5 i kropp B (svalt, plant med ytan).
  3. Klipp DC-förlängningen (honkontakten blir kvar utanför spetsen). Mät polaritet (mitten +).
     Trä kabeln genom spetsen, kropp A och kropp B. Sätt ett buntband på kabeln strax ovanför Ø9-kanalens
     mynning i facket (z ca 424) som stopp. Limma A↔B med epoxi (tappen 25 mm). Limma spetsen mot A och
     en droppe epoxi i spetsens utvidgning runt kabeln.
  4. Trä ringens tre trådar (30 AWG, ca 12 cm, minst 3 cm slack) genom hylsans kabelkanal (+Y) UPPIFRÅN
     och ner, INNAN något löds. Klipp bort ringens kontakt. Vrid ringen så att lödpunkterna ligger över kanalen.
  5. Encodern underifrån i fickan (bussningen genom mellanväggen, ev. låsklack i hålet), bricka + M7-mutter
     uppifrån, en droppe nagellack. Encoderns 5 trådar ner ur fickan.
  6. Löd: skenan (DC +5 V/GND) → 2 × 100 µF + 100 nF, → 1N5819 → ESP 5V, → ringens +5 V, → 74AHCT VCC.
     GPIO10 → 74AHCT 1A, 1Y → 330 Ω → ringens DIN (krympslang). Encodern enligt schemat.
     Lägg ringen i urtaget och reflektorn ovanpå. Testa allt nu (USB-C + adapter samtidigt är OK).
  7. ESP i spåret (USB-C upp), kondensatorerna i sin ficka, 74AHCT + diod i komponentfacket. Varmlim.
  8. Sätt hylsan på kropp B (klacken styr). Lyft ringen åt sidan, skruva 2 × M2.5×20, lägg tillbaka ringen
     (en prick varmlim) och reflektorn.
  9. Lägg en 2,0 mm schims i suddets D-hål, tryck suddet på axeln (planytan mot planytan). Kontrollera
     ca 1 mm luft mot läppen och att knappen klickar. Byt schims vid behov.
  Service: dra av suddet → lyft reflektor/ring (ca 18 mm, därför slack) → 2 skruvar → lyft hylsan →
           ESP:ns USB-C nås.

Filer
  stl/ (utskrift) · assembly/ (monterat läge) · referens/ (elektronik, schims, skruvar) · test/ · *.step ·
  penna_rgb_v2.FCStd · penna_rgb_v2_assembly(.._med_elektronik).step · preview/ · build_report.txt ·
  build_penna_rgb_v2.py · validate_and_preview_rgb_v2.py · ANDRINGAR_v1_v2.md
