# Ändringar v3 → v4 (2026-11-25)
Underlag: Rättarens granskning v3 (intern) och måttkällor (`../matt_kallor.md`). v3 ligger kvar orörd.

## Måste (säkerhet)
- **S-M1 — Kondensatorerna efter dioden.**
  - 2 × 100 µF + 100 nF sitter nu på 1N4001:s katod (ringsidan).
  - Ingen extra Schottky.
  - Schema, README (el och montering) och fickorna är oförändrade, bara trådningen är ny.
  - Vid fel polaritet får elkondensatorerna inte längre backspänning.
- **S-M2 — Ny PTC.**
  - Littelfuse 1206L050/15YR: Ihold 0,5 A, Itrip 1,0 A, Vmax 15 V, R 0,15–0,75 Ω.
  - Mouser.se: 4,40 kr/st, 3,99 kr/st vid 10 st, 31 473 i lager.
  - Bourns MF-NSMF050-2 valdes bort. Den har Vmax 13,2 V (TME), alltså under kravet ≥ 15 V.
  - Reserv: Electrokit RXEF050 (radial, 72 V, 7,50 kr). Den är för stor för toppfacket och måste ligga i Ø9-kanalen.
  - cizihuu-satsen är struken.
- **S-M3 — Skydd mot 12 V.**
  - TVS SMAJ5.0A från skenan (efter PTC:n) till GND. Ritad i schemat och har en egen ref-volym i toppfacket.
  - "ENDAST 5 V"-ruta i README, plus dekal på adaptern och lapp vid honkontakten. Kontakten är kvar: 5,5 × 2,1.
  - Analysen av vad 12 V gör står ärligt i README SÄKERHET 3: brandsäkert ja, ESP och ring överlever inte garanterat.
- **S-M4 — Adapterns märkning.** Checklista i README punkt 9: CE, tillverkarens namn och adress, ⧈ (klass II), märkdata och polaritet. Saknas något: retur, och köp Mean Well GST/GS.
- **S-M5 — Provprotokoll.** `protokoll_penna1.md` är ett ifyllbart protokoll för C9.0–C9.7 med Rättarens godkännandegränser.
  - C9.4 är anpassad till TVS:en: PTC:n löser ut, så det blir inte "< 2 mA".
  - C9.5 görs på bänken utan ESP och ring.
- **S-M6 — Firmware.** `../firmware/penna_rgb/` (Arduino ESP32-core 4.0.0 + FastLED 3.10.10). Kompilerad med 0 varningar.
  - GPIO10 är låg vid start. WiFi och BT är av.
  - setMaxPowerInVoltsAndMilliamps(5, 200) körs före första show(). BRIGHT_MAX är 160.
  - Encodern läses med interrupt och kvadraturtabell. Knappen avstudsas 30 ms.
  - Vrid = färghjul, kort tryck = på/av, långt tryck = byt till ljusstyrka.
  - Auto-av efter 3 h.
  - NVS sparas efter 5 s utan ändring och bara om något ändrats.
  - Testläge för C9.1 finns.

## Bör (säkerhet)
- **S-B1 — Kropp B i PETG.** Står i README och inköpslistan. Kropp A och kopplingen i samma gula PETG.
- **S-B2 — PTC:n i toppfacket** intill 1N4001-fickan, i kapton. Ref-volym ref_ptc, krockfri.
- **S-B3 — Krympslang.** Över hela 1N4001. Flamskyddad krympslang (UL224 VW-1, ISOLATECH B088MGXQ53) på DC-skarvarna, PTC:n och TVS:en.
- **S-B4 — Skruvskallarna.** Låg skalle (ISO 14580 / DIN 7984 / ISO 7380) som sitter 0,7 mm under ringkortet (var 0,2).
- **S-B5 — Bruksregler.** README punkt 10: bara den medföljande adaptern, 3 h-timer, ingen sol, inte täckt, dra ur på natten.
- **S-B6 — Rättad PTC-text.** Säker utlösning först över ca 1 A. Firmwaregränsen är komfort, inget skydd.
- **S-B7 — Spetshålet.** Ø3,85 med R1,2-rundning vid mynningen (var 0,45 fas). Dragprov 30 N (C9.6) och böjskydd.
- **S-B8 — Tråden.** 30 AWG silikon är ok. PVC-tråd får inte användas.

## Bör (mekanik, från Rättarens v3-granskning)
- **B1 — Skruvar.** Låg skalle på x = ±13,0 (var 13,8). Godset insats → hexsida blir 2,09 mm (var 1,29).
- **B2 — Skruvlängd 18 mm.** Ger 2,9 mm kvar till hålets botten. 20 mm går också med 0,9 mm kvar. Sats: SECCARO M2.5 × 18 TX (B0DLBW24GN).
- **B4 — Luft ≥ 0,9 mm.** Kontrolleras med bladmått. Sikta på 1,0–1,25 mm med schims 2,00/2,25.

## Ändringar från måttkällorna
- **Plan B är standard.** EC11 löds loss och sitter i en encoderhylsa 13,3 × 13,3 × 3. ESP:ns interna pull-ups används. Ref-encodern saknar kort.
- **NUT_AF 10** (M7-mutter 10 × 2).
- **CABLE_D 3,6** → TIP_INNER 3,85.
- **LED_R 12,2.**
  - RING_RECESS_H 3,3 (var 1,8), så att LED-topparna går fria från kragen. Marginalen är 0,6 mm med suddet intryckt; bygget stoppar under 0,3.
  - Alla z-värden ovanför följer: Z_RING0 466,7, mellanvägg 464,7, axeltopp 484,7.
- **Reflektorhålen** ligger på r 12,2 och är öppna ut mot kanten.
- **CAP_L 12 och BAY_DEPTH 27,5** (golv z 422,5, var 424). D5819_Z flyttad till 449,0 så den går fri från kondensatorerna.
- **Byggkontroller.** Väggkontroll med encoderhylsa ("encoderhylsa → ringkanal" 6,35) och "LED-topp → krage pressad" 0,60. Ny krockkontroll: `interference_v4.py`.

## Resultat
- Alla gods ≥ 1,2 mm. Läppen är 1,10 mm (godkänd av Rättaren).
- Alla STL-filer är vattentäta och ryms på bädden. Längd 500,00 mm.
- Inga oavsiktliga krockar.
- Slice: 163,8 g/penna (PLA-bas), 0 g stöd.
