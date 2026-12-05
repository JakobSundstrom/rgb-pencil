Lysande blyertspenna RGB v3 — 3D-filer (efter Rättarens granskning v2, 2026-11-25)
=================================================================================
Bambu Lab P2S (256 mm), 0,4 mm munstycke. FreeCAD 1.0: penna_rgb_v3.FCStd (kalkylblad "Parametrar").
v1 (../cad_rgb/) och v2 (../cad_rgb_v2/) ligger kvar. Ändringslista: ANDRINGAR_v2_v3.md.
Alla mått är parametrar i build_penna_rgb_v3.py. Bygget STOPPAR (assert) om något gods blir < 1,2 mm
— se "Minsta gods" i build_report.txt.

MÄT FÖRST (ändra parametern och kör om innan de långa delarna skrivs ut)
  ENC_OFFSET_X/Y Axelcentrum minus kortcentrum på KY-040 (antaget 0/0).
                 Tillåtet utan ändring: X ±0,20 mm, Y ±0,31 mm (annars stoppar bygget). Större → plan B nedan.
  SHAFT_L        Axellängd från encoderhusets ovansida (antagen 20). Schimsen tar −0,75…+0,75 mm.
  BUSH_L         Gängad bussning (antagen 7, måste vara ≥ 5).
  Låsklack       Hål 1,5 × 2,5 (LUG_HOLE, LUG_R = 6,75 på −Y). M7-mutterns nyckelvidd (antagen 9,5; 10 går också).
  CABLE_D        DC-kabelns Ø (antagen 4,0). TIP_INNER = CABLE_D + 0,25. Mall: test/spetshalsmall_3.5-5.5.stl.
  ESP32-C3       22,5 × 18 mm, tjocklek inkl. USB-C ≤ 6,0 (spår 6,5 × 18,8).
  100 µF         Ficka Ø7,0 (för Ø6,3 × 11). Är de Ø8 × 11,5: CAP_POCKET_D = 8,4 och kör om (asserten kontrollerar).
  CUQI-ring      Ø30/Ø15, lysdiodernas radie (antagen 11,25) och vinkel (22,5° + n·45°) – reflektorhålen följer.

PLAN B (om KY-040-axeln sitter > 0,2 mm (X) / 0,3 mm (Y) från kortets mitt)
  Löd loss EC11-encodern från KY-040-kortet och löd 30 AWG direkt på dess ben. Pull-ups: 10 kΩ från CLK/DT/SW
  till 3V3 (eller INPUT_PULLUP + 10 nF mot GND). Sätt POCKET_X = POCKET_Y = 13,3 (huset 12,5), POCKET_CH = 0,5
  och kör om — klacken på B följer automatiskt. Godsen blir då mycket större.

Mått (monterad, z = 0 vid spetsen)
  500 mm · hex 30 · kanal Ø9 · spetshål Ø4,25
  Spets 0–89,4 · Kropp A 60–255 · Koppling 230,3–279,7 (inne) · Kropp B 255–452 · Hylsa 450–472 · Sudd 473–500

Utskrift (stl/ är orienterade, inget stöd på någon del — kontrollerat i Bambu Studio med stöd på: 0 g)
  Spets       34,6×30,0×89,4   konan ner, brim 5 mm                                          18,2 g svart
  Kropp A     34,6×30,0×195,0  STÅENDE på B-änden (hexhålet ner), vågen uppåt, brim 4–5 mm     58,8 g gul
              (461 mm² mot plattan). Hålets tak och Ø16,4-hålet är 45°/uppåt, inget stöd.
  Koppling    19,6×49,4×17,0   LIGGANDE på en plan sida, droppformad kanal uppåt               7,1 g gul
              Skikten går längs skarven → stark. 0,8 mm fas i båda ändar.
  Kropp B     34,6×30,0×197,0  stående, facket upp, brim 4–5 mm, **5 väggar på hela delen**     60,8 g gul
              (ca +3 g; enklare än modifieraren. Modifierare finns: stl/kropp_b_modifierare_inserts.stl,
              kontrollera i förhandsvisningen att den hamnar vid insatserna).
  Hylsa       35×35×22         fickan ner, ingen support, PETG svart                            8,3 g
  Sudd        35×35×29         toppen ner, 100 % fyllnad, PETG vit transparent                  9,8 g
  Reflektor   30×30×1,0        vit, valfri (sluten ytterkant 0,5 mm, hål 5,4 för 5050)          0,4 g
  Per penna ca 163 g, 6 st ca 980 g (ca 760 g gult → 2 gula rullar).
  test/  provnav_1..3 (Ø5,9/1,45 · 6,0/1,50 · 6,1/1,55; 1/2/3 skåror), schims_1.25-2.75mm.stl
         (7 st, 0,25-steg, vänster→höger 1,25…2,75), spetshalsmall_3.5-5.5.stl

Passningar
  Lim 0,1/sida: Koppling hex 17,0 i hål 17,2 i både A och B (25 mm vardera, 0,3 mm axiellt glapp per ände).
                Spets ↔ A som v2.
  Glid 0,2/sida: encoderficka 20,0×27,0 (fas 1,5×45°) / klack 19,6×26,6; ringurtag Ø30,4; skruvhål Ø2,9.
  Ljuslabyrint: krage r 14,4–15,9 i läppen r 16,4 → 0,5 mm radiellt (skrapar inte).
  Bussningshål Ø7,2 (centrerar suddet bättre). Mutter + bricka ovanpå.
  D-hål sudd Ø6,0/plan 1,5. Hålet slutar 2 mm över axeltoppen. Luft mot läppen = schims − 1,0.
                Sikta på 1,0–1,25 mm luft → schims 2,00 eller 2,25. Kontrollera att knappen klickar.
  Insatshål Ø3,3 × 6,5 (M2.5×5×3,5), x = ±13,8.

Skruv och insatser per penna
  2 × insats M2.5×5×3,5 i kropp B (x = ±13,8). Svalt (ca 200–220 °C för PLA), plant.
  2 × skruv M2.5×20 DIN 912 (skalle Ø4,5 × 2,5) i försänkning Ø4,8 genom hylsan (18 mm är minimum).
  1 × M7-mutter + bricka (medföljer encodern), en droppe nagellack.
  6 pennor: 12 insatser, 12 skruvar. Inget syns utvändigt.

Elektronik (../kopplingsschema_v3.png)
  DC+ → PTC 0,5 A → skena +5 V. Skena → 1N5819 (katod mot ESP) → ESP 5V.
  Skena → 1N4001 (katodranden mot ringen) → ringens +5 V (ca 4,3 V). GPIO10 → 330 Ω → DIN (ingen 74AHCT).
  Encoder + → 3V3, CLK → GPIO5, DT → GPIO6, SW → GPIO7, GND → GND.
  2 × 100 µF + 100 nF i facket, 100 nF vid ringen (efter dioden).
  Placering i kropp B: ESP-spår x −7,5…−1,0; kondensatorer Ø7,0 vid (4,4; −5,6); 1N4001 står i egen ficka
  Ø4,4 vid (4,6; 6,8), z 432–450; 1N5819 ligger längs x i det öppna toppfacket (y −6, z ca 448,6);
  PTC i krympslang i Ø9-kanalen ovanför kabeländen (z ca 431–438); buntband på kabeln mot Ø9-ansatsen (z 420).

Firmware
  ESP32-C3 saknar PCNT: använd avbrott/polling (AiEsp32RotaryEncoder), GPIO7 INPUT_PULLUP, färg i NVS.
  FastLED.setMaxPowerInVoltsAndMilliamps(5, 200) — anropas FÖRE första show().
  WiFi och BT av (WiFi.mode(WIFI_OFF); btStop();) — mindre värme och ström.

SÄKERHET (brand och el)
  Beslut och skäl:
  1. Strömbudget: ring max 200 mA (firmware) + ESP ca 30–60 mA utan WiFi → normalt < 0,3 A.
     Utan firmware-gräns (8 LED fullt vitt) ca 0,45–0,5 A + ESP.
  2. Säkring: återställbar PTC 1206, 0,5 A hållström (ca 1 A utlösning), i DC+ direkt efter kabeln,
     innan något annat. Den skyddar trådarna och dioderna vid kortslutning eller firmware-fel och nollställs
     när strömmen bryts. (Glasrörssäkring valdes bort: kräver hållare, för stor för Ø9-kanalen.)
     Spänningsfall över PTC ca 0,1–0,3 V — ESP och ring klarar det (ringen 3,5–5,3 V).
  3. Adaptern (LEYF) har enligt annonsen skydd mot överspänning, överström, kortslutning och överhettning.
     Allt inne i pennan är 5 V (ingen nätspänning). Använd bara en CE-märkt 5 V-adapter — aldrig 12 V.
  4. Tråd: 30 AWG silikon (ca 0,34 Ω/m) räcker gott till < 0,5 A på de korta längderna (ca 15 cm,
     < 0,03 V fall, försumbar värme). PTC:n utlöser innan tråden blir varm. DC-kabeln är 24 AWG.
  5. Värme:
     - 1N4001 vid 200 mA: ca 0,16 W → ca 15–20 °C över omgivningen. Vid 0,5 A (fel) ca 0,4 W → kan nå
       ca 60–70 °C, nära PLA:s mjukningspunkt (ca 55–60 °C). Därför: egen ficka Ø4,4 med ca 0,85 mm luft
       runt kroppen, dioden hänger i sina ben och har krympslang men ska inte pressas mot väggen; PTC och
       firmware-gräns håller den under 0,5 A.
     - 1N5819 vid ca 60 mA: < 0,03 W, försumbart. ESP utan WiFi: ca 0,15–0,3 W.
     - Ringen (ca 0,9 W vid 200 mA) sitter i hylsan och sudd av PETG (mjuknar ca 75–80 °C).
     - Vill du ha marginal: skriv även kropp B i PETG. Låt inte pennan ligga inlindad/täckt när den lyser.
  6. Kortslutning: alla skarvar och diodben i krympslang, inga blanka ledare. Isolera ESP-kortets baksida
     (kaptontejp) mot fackväggen och USB-C-skalet (= GND). Klipp ringkontakten och krympslang varje tråd.
     Kontrollera med multimeter (ingen kortslutning +5 V–GND) innan adaptern ansluts första gången.
  7. Polaritet: mät adaptern (mitten +). 1N5819 och 1N4001 skyddar ESP och ring vid fel polaritet,
     men elektrolytkondensatorerna gör det inte — fel polaritet kan förstöra dem.
  8. Dragavlastning: buntband runt kabeln som stoppar mot Ø9-ansatsen i facket (z 420) + epoxi i
     spetsens utvidgning. Spetshålets kant har 0,4 mm fas så manteln inte skärs. Ingen utvändig hylsa
     (inget får synas). Dra aldrig i kabeln för att lyfta pennan.
  9. Drift: lägg pennan stående eller liggande fritt, inte i textil. Dra ur adaptern när den inte används
     länge. Inte en leksak för små barn (smådelar, kabel).

Monteringsordning
  0. Mät (se ovan). Löd loss KY-040:s stiftlist. Fila kortets hörn 1,5×45° (kolla att inga ledare går där).
  1. Provtryck: hylsa, provnav, schims, spetsmall och en 30 mm-stump av A + koppling + B.
  2. Pressa in 2 insatser M2.5×5×3,5 i kropp B.
  3. Klipp DC-förlängningen (honkontakten blir kvar utanför spetsen). Mät polaritet. Trä kabeln genom
     spetsen, kropp A, kopplingen och kropp B. Buntband på kabeln strax ovanför Ø9-mynningen (z ca 420).
     Limma kopplingen i A och B med epoxi (hålla i linje, torka stående). Limma spetsen mot A + epoxi i
     spetsens utvidgning runt kabeln.
  4. Löd PTC:n i DC+ direkt efter kabeln, krympslang över (den ligger i Ø9-kanalen ovanför kabeländen).
  5. Trä ringens tre trådar (30 AWG, ca 12 cm, minst 3 cm slack) genom hylsans kanal (+Y) INNAN lödning.
  6. Encodern underifrån i fickan, bricka + M7-mutter, nagellack. Encoderns 5 trådar ner ur fickan.
  7. Löd: skena → 2 × 100 µF + 100 nF; → 1N5819 → ESP 5V; → 1N4001 → ringens +5 V; GPIO10 → 330 Ω → DIN;
     encodern enligt schemat. Krympslang på allt. Multimeterkontroll. Testa med adapter (USB-C samtidigt OK).
  8. ESP i spåret (USB-C upp, kapton på baksidan), kondensatorer i sin ficka, 1N4001 i sin ficka,
     1N5819 i toppfacket. Varmlim sparsamt (inte på dioderna).
  9. Hylsan på kropp B, 2 × M2.5×20. Ringen i urtaget (prick varmlim), reflektorn ovanpå.
  10. Schims (2,00 eller 2,25) i suddets D-hål, tryck på suddet. Kontrollera luft och klick.
  Service: dra av suddet → lyft reflektor/ring → 2 skruvar → lyft hylsan → USB-C på ESP:n nås.

Filer
  stl/ · assembly/ · referens/ (encoder, mutter, ring, ESP, kondensatorer, 1N4001, 1N5819, PTC, DC-kabel,
  schims, skruvar) · test/ · *.step · penna_rgb_v3.FCStd · penna_rgb_v3_assembly(_med_elektronik).step ·
  preview/ · build_report.txt · build_penna_rgb_v3.py · validate_and_preview_rgb_v3.py · ANDRINGAR_v2_v3.md ·
  kopplingsschema_v3.png · inkopslista.md · filament_slice_v3.txt
