Lysande blyertspenna RGB — 3D-filer
===================================
Bambu Lab P2S, 0,4 mm munstycke. FreeCAD 1.0 (penna_rgb.FCStd), STEP per del + assembly.
Spets och kropp A är oförändrade från v2. Kropp B är samma förutom toppen. Hylsa och sudd är nya.

Mått (monterad, z = 0 vid spetsen)
  Total längd 500 mm · hex 30 mm (hörn 34,64) · kanal Ø9 · spetshål Ø5,2 (TIP_INNER, mät kabeln)
  Spets 0–89,4 (synlig 0–60) · Kropp A 60–269,7 · Kropp B 255–452 (hex till 450 + 2 mm styrklack)
  Hylsa, svart, Ø35: 450–470 · Sudd, vitt transparent, Ø35: 471–500 (1,0 mm luft = knapprörelse)

Utskrift (STL i stl/ är redan orienterade)
  Spets    34,6×30,0×89,4   konan ner, brim
  Kropp A  34,6×30,0×209,7  vågen ner, support under vågens hörn (som v2)
  Kropp B  34,6×30,0×197,0  snäpphålet ner, elektronikfacket uppåt, ingen support
  Hylsa    35,0×35,0×20,0   undersidan (encoderfickan) ner. Mellanväggen brygger 19,4 mm, ingen support
  Sudd     35,0×35,0×29,0   toppen ner på plattan (fas 1,5 mm), navet växer uppåt, ingen support
  Sudd: vit transparent PLA/PETG, 1,6 mm vägg. Färre väggar + 15 % gyroid sprider ljuset jämnt.

Passningar
  Glid/snäpp 0,2 mm/sida: encoderficka 19,4×26,4 / styrklack 19,0×26,0, ringurtag Ø30,4×1,8,
    bussninghål Ø7,4 (M7), skruvhål Ø2,9, ESP32-spår 5,2×18,4, snäpp A/B som v2
  Press 0,1 mm/sida: D-hål i suddet Ø5,8 med planyta 1,4 mm från centrum (axel Ø6 / 4,5),
    D-delen 7 mm överst, två slitsar ger fjädring. Sudd → axel: tryck på, dra av för service.
  Insatshål Ø3,3 × 6,5 djup (insats M2.5×5×3,5)

Skruv och insatser per penna
  2 × insats M2.5×5×3,5   i kropp B:s toppyta (x = ±13 mm), hål Ø3,3 × 6,5
  2 × skruv M2.5×20 (cylinder- eller låg kullrig skalle Ø ≤ 4,5, höjd ≤ 2,5)
       genom hylsan, skallen sänkt under LED-ringen. 18 mm går också (kortare gängingrepp).
  1 × M7-mutter + bricka (följer med encodern) låser encodern i hylsans mellanvägg
  Lim: spets ↔ kropp A (vågskarven, efter att kabeln är dragen, som v2). Varm­lim: en prick
       under LED-ringen och ESP32 i spåret (lossas lätt vid service).
  Inget syns utvändigt: alla skruvar sitter under ringen, som döljs av suddet.

Elektronikens plats
  LED-ring: ligger i urtaget överst i hylsan, lysdioderna mot suddet. Står still.
  Encoder (KY-040, kortet 19×26): i fickan under mellanväggen. Bussningen går upp genom
       väggen och mutter + bricka sitter inne i ringens hål. Bara axeln + suddet roterar.
  ESP32-C3: stående i spår i toppen av kropp B, USB-C uppåt (nås när hylsan lyfts).
  1000 µF: ficka Ø10,6 × 26 bredvid ESP32. 330 Ω: på DIN-tråden, under krympslang.
  Kablar: DC-kabeln går in genom spetsen, upp i Ø9-kanalen till facket.
       Ringens 3 trådar går ner i kabelkanalen (y+) förbi encoderkortets kant.

Monteringsordning
  0. Mät: kabelns Ø (justera TIP_INNER), encoderaxelns längd från encoderhuset (SHAFT_L = 20)
     och KY-040-kortet (19×26). Klipp eller räta ut encoderns vinklade stiftlist så att stiften
     pekar rakt ner, eller ta bort den och löd trådar direkt.
  1. Skriv ut. Testa snäppet A/B och att suddet går på axeln innan allt monteras.
  2. Pressa in 2 st M2.5×5 insatser med lödkolv i kropp B:s topp (plant med ytan).
  3. Klipp DC-förlängningen och trä den genom spetsen, kropp A och kropp B upp till facket
     (ca 10 cm överskott). Snäpp ihop A och B. Limma spetsen mot kropp A när kabeln sitter.
  4. Löd: 5V/GND till ESP32 5V/GND och kondensatorn (+ mot 5V). Löd ringen (5V, GND, DIN via
     330 Ω till t.ex. GPIO 10) och encodern (+ 3V3, GND, CLK, DT, SW till lediga GPIO).
     Lämna 6–8 cm slack så att hylsan kan lyftas med allt kopplat.
  5. Encodern underifrån in i hylsans ficka, bussningen genom mellanväggen. Bricka + M7-mutter
     uppifrån, dra åt lätt.
  6. Ringens trådar genom kabelkanalen. Lägg ringen i urtaget runt muttern, lysdioderna uppåt.
     Testa allt nu.
  7. ESP32 i spåret (USB-C upp) och kondensatorn i sin ficka. Vik in slacket i facket.
  8. Sätt hylsan på kropp B (klacken styr). Lyft ringen åt sidan, skruva 2 × M2.5×20 genom
     hylsan i insatserna, lägg tillbaka ringen (en prick varmlim).
  9. Tryck suddet på axeln (planytan mot axelns planyta) tills det tar stopp mot axeltoppen.
     Kontrollera att det går ca 1 mm luft mot hylsan och att knappen klickar.
  Service: dra av suddet → lyft ringen → 2 skruvar → lyft hylsan med encodern →
           ESP32:ns USB-C nås för omprogrammering.

Kontroller (FreeCAD, build_report.txt)
  Alla STL är vattentäta, största mått 209,7 mm (≤ 256). Ingen kollision mellan delarna.
  Avsiktlig överlapp: sudd/axel (press) och insats/kropp B (smälts in).

Filer
  stl/ (utskrift) · assembly/ (monterat läge) · referens/ (elektronik, skruvar) · *.step
  penna_rgb.FCStd · penna_rgb_assembly(.._med_elektronik).step · preview/ ·
  build_penna_rgb.py (alla mått är parametrar högst upp i RGB-sektionen) · validate_and_preview_rgb.py
