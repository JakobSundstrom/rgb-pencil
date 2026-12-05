# Provprotokoll – penna nr 1 (Rättarens C9, v4)

Fyll i det här protokollet efter första utskriften och monteringen. **Ingen penna får användas obevakad förrän alla prov är godkända.** Skicka sedan protokollet till Rättaren för granskning.

- **Datum:** ________
- **Rumstemperatur:** ____ °C
- **Firmware:** penna_rgb (git/datum ________)
- **Adapter:** LEYF ZM-10W 5 V 2 A. Märkning kontrollerad enligt README punkt 9: [ ] ja
- **Material:**
  - Kropp B: [ ] PETG [ ] PLA
  - Hylsa: [ ] PETG
  - Sudd: [ ] PETG
- **Tråd:** silikon enligt etiketten [ ] ja (klass/temp: ______)
- **Instrument:** multimeter ________, termometer/IR/termoelement ________, klocka/timer

## 0. Före första inkoppling
| Kontroll | Förväntat | Mätt | OK? |
|---|---|---|---|
| R mellan DC+ och GND (kondensatorerna urladdade) | > 1 kΩ (stiger när kondensatorerna laddas) | | [ ] |
| Adapterns polaritet (mitten) | + | | [ ] |
| Ingen blank ledare. Krympslang över hela 1N4001. PTC och TVS i kapton | ja | | [ ] |
| Luft sudd → läpp (bladmått), med schims ____ mm | 1,0–1,25 mm, **aldrig < 0,9** | | [ ] |
| Knappen klickar, kragen ligger inte an | ja | | [ ] |

## C9.1 Värmeprov
Mät på fyra ställen: ringkortet (genom suddet), hylsan, kropp B vid 1N4001-fickan (z ≈ 440) och vid PTC:n (toppfacket, z ≈ 446).

**a) Normal firmware, 1 h, pennan liggande:**

| Punkt | Start °C | 15 min | 30 min | 60 min | Gräns | OK? |
|---|---|---|---|---|---|---|
| Ringkort/sudd | | | | | ≤ 45 | [ ] |
| Hylsa | | | | | ≤ 45 | [ ] |
| Kropp B, 1N4001 | | | | | ≤ 45 | [ ] |
| Kropp B, PTC | | | | | ≤ 45 | [ ] |

**b) Normal firmware, 1 h, pennan stående:** samma tabell, gräns ≤ 45 °C.

| Punkt | 60 min °C | OK? |
|---|---|---|
| Ringkort/sudd | | [ ] |
| Hylsa | | [ ] |
| 1N4001 | | [ ] |
| PTC | | [ ] |

**c) Fullt vitt utan gräns (testläge enligt firmware/README), 1 h:**

| Punkt | 60 min °C | Gräns | OK? |
|---|---|---|---|
| Ringkort/sudd (PETG) | | ≤ 60 | [ ] |
| Hylsa (PETG) | | ≤ 60 | [ ] |
| Kropp B, 1N4001 | | ≤ 60 PETG / ≤ 50 PLA | [ ] |
| Kropp B, PTC | | ≤ 60 | [ ] |
| Ström från adaptern (A), om den går att mäta | | ≤ 0,5 | [ ] |
| Löste PTC:n ut under provet? (ja/nej, efter ___ min) | | – | – |
| Luft sudd → läpp före / efter | ___ / ___ mm | ingen ändring | [ ] |

## C9.2 Kontrollerad kortslutning efter PTC:n (på bänken, samma kabel och adapter)
| Mätning | Förväntat | Mätt | OK? |
|---|---|---|---|
| Utlösningstid med bygel skena→GND | < 2–3 s | | [ ] |
| PTC-temperatur i utlöst läge | ca 100–125 °C | | [ ] |
| Blir adaptern varm? | nej | | [ ] |
| R över PTC:n 1 h efter nedkylning | ≤ 0,75 Ω (R1max i 1206L050/15-databladet; Rättaren skrev 0,7 för PTTC) | | [ ] |
| Ny kortslutning efter 1 h: löser ut igen | ja | | [ ] |

## C9.3 Gråzonsprov (1–1,5 A)
Lägg ett effektmotstånd på 3,3–5 Ω (≥ 10 W) efter PTC:n.

| Mätning | Förväntat | Mätt | OK? |
|---|---|---|---|
| Tid till utlösning | ≤ ca 1 min | | [ ] |

## C9.4 Fel polaritet (korsad adapter, 1 min)
I v4 sitter TVS:en efter PTC:n. Vid fel polaritet leder den framåt och PTC:n löser ut. Det är säkert, men strömmen blir inte < 2 mA som Rättaren skrev för v3.

| Mätning | Förväntat | Mätt | OK? |
|---|---|---|---|
| PTC:n löser ut | inom några sekunder | | [ ] |
| Någon del varm efter 1 min (TVS, dioder, kondensatorer) | ingen > 50 °C | | [ ] |
| Pennan fungerar normalt efter rätt polaritet och nedkylning | ja | | [ ] |

## C9.5 12 V-förväxling (på bänken: bara kabel + PTC + TVS, INTE ESP och ring)
Kortet kan offras. Använd en 12 V-adapter med samma kontakt i högst 10 s.

| Mätning | Förväntat | Mätt | OK? |
|---|---|---|---|
| Spänning över TVS:en | 6,4–9,2 V tills PTC:n löser ut | | [ ] |
| Tid till utlösning | några sekunder (≤ 1 min) | | [ ] |
| TVS:ens status efter provet (R i båda riktningar) | hel eller kortsluten. Båda är säkra, men en kortsluten TVS måste bytas | | [ ] |
| Ingen rök, ingen lukt, adaptern ok | ja | | [ ] |

## C9.6 Dragprov (C8)
| Mätning | Förväntat | Mätt | OK? |
|---|---|---|---|
| Dra 30 N (ca 3 kg) i kabeln i 1 min | inget rör sig | | [ ] |
| Vrid kabeln 10 gånger ±90° vid spetsen | inget skadat | | [ ] |
| R mellan DC+ och GND efteråt (urladdad) | > 1 kΩ | | [ ] |
| Pennan fungerar | ja | | [ ] |

## C9.7 PTC-partiet (Littelfuse 1206L050/15)
| Mätning | Förväntat | Mätt | OK? |
|---|---|---|---|
| R på 3 av 10 st | 0,15–0,75 Ω (datablad) | ___ / ___ / ___ | [ ] |
| Prov C9.2 och C9.3 gjorda på en av dem | ja | | [ ] |

## Resultat
- **Alla prov godkända:** [ ] ja [ ] nej
- **Avvikelser och åtgärder:** ________________________________________________
- **Signatur:** ____________  **Skickat till Rättaren:** ________ (datum)

> **Om C9.5:** Rättaren vill att ESP och ring överlever 12 V. Med TVS SMAJ5.0A + PTC är det **inte garanterat**. Under utlösningen ser de 6,4–9,2 V, och ME6211 tål 6,5 V. Det är brandsäkert men inte överlevnadssäkert (se README SÄKERHET 3). Vill ni ha garanterad överlevnad behövs ett av två alternativ: kontakten 3,5 × 1,35 (12 V-adaptern går då inte att ansluta) eller ett aktivt OVP-skydd.
