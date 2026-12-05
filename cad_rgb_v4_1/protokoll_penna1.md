# Provprotokoll – pennorna 1–3 (Rättarens C9, v4.1: RXEF050 + 1N5908)

Penna nr 1 får det fullständiga protokollet. Pennorna 2 och 3 får det korta protokollet längst ner.
**Ingen penna används obevakad förrän alla tre är godkända.** Skicka protokollen till Rättaren.

| | |
|---|---|
| Datum | ______ |
| Rumstemperatur | ____ °C |
| Firmware | penna_rgb v4.1, `TESTLAGE 0` (blinkar INTE rött vid start) [ ] |
| Adapter | LEYF ZM-10W 5 V 2 A. Märkning kontrollerad enligt README punkt 9 [ ] |
| Material | Kropp B, hylsa och sudd i PETG [ ] · tråd i silikon enligt etiketten [ ] |
| Instrument | multimeter ______ · IR/termoelement ______ · labbaggregat ______ |

## C9.0 Före första inkoppling
| Kontroll | Förväntat | Mätt | OK? |
|---|---|---|---|
| R DC+ → GND, **röd sond på DC+**, kondensatorerna urladdade | > 1 kΩ, stiger. Bakvänd sond visar TVS:ens framriktning och ser ut som en kortslutning | | [ ] |
| Adapterns polaritet | mitten + | | [ ] |
| RXEF050 och 1N5908 ihop i hylsans ficka, TVS-katoden lödd på PTC:ns utgångsben ≤ 5 mm, båda i kapton, ≥ 1 mm från väggen | ja | | [ ] |
| Ingen blank ledare, krymp över hela 1N4001, kapton runt encoderhuset och flikarna | ja | | [ ] |
| Skruvar M2.5×20 ISO 7380 provskruvade i B-stumpen, går inte i botten | ja | | [ ] |
| Luft sudd → läpp (bladmått), schims ____ | 1,0–1,25, **aldrig < 0,9** | | [ ] |
| Knappen klickar, kragen ligger inte an | ja | | [ ] |

## C9.1 Värmeprov
**Mätpunkter:**
1. ringkort (genom suddet)
2. hylsa utanpå vid PTC/TVS (z ≈ 454)
3. kropp B vid 1N4001 (z ≈ 440)
4. TVS 1N5908 (vid montering: termoelement på kroppen, annars hylsan vid TVS:en)

Mät också ringens VDD vid full ljusstyrka.

**a) Normal firmware, 1 h liggande, och b) 1 h stående**
| Punkt | a 15 min | a 30 min | a 60 min | b 60 min | Gräns | OK? |
|---|---|---|---|---|---|---|
| 1 Ringkort | | | | | ≤ 45 °C | [ ] |
| 2 Hylsa PTC/TVS | | | | | ≤ 45 °C | [ ] |
| 3 1N4001 | | | | | ≤ 45 °C | [ ] |
| 4 TVS | | | | | ≤ 45 °C | [ ] |
| Ringens VDD | | | | | ≥ 3,7 V | [ ] |

**c) `TESTLAGE 1`: fullt vitt, ingen gräns, 1 h.** Seriemonitorn loggar chiptemperaturen.
| Punkt | 60 min | Gräns | OK? |
|---|---|---|---|
| 1 Ringkort (PETG) | | ≤ 60 °C | [ ] |
| 2 Hylsa PTC/TVS (PETG) | | ≤ 60 °C | [ ] |
| 3 1N4001 (PETG) | | ≤ 60 °C, helst ≤ 50 °C (10 K marginal, Rättaren 3.4) | [ ] |
| 4 TVS | | ≤ 60 °C | [ ] |
| Chiptemperatur (seriemonitorn) | | Notera. Firmwarens gräns 70/80 °C ska ligga över normal drift och under detta värde + ca 10 K | – |
| Ringens VDD vid fullt vitt | | ≥ 3,7 V | [ ] |
| Löste PTC:n ut? (ja/nej, efter ___ min) | | Förväntat nej (Ih 0,48 A vid 25 °C) | – |
| Luft sudd → läpp före / efter | ___ / ___ | oförändrad | [ ] |

## C9.2 Kontrollerad kortslutning efter PTC:n
Gör provet på bänken med samma kabel och adapter, bygel skena → GND. Använd ögonskydd.

| Mätning | Förväntat | Mätt | OK? |
|---|---|---|---|
| Tid till utlösning | **≤ 6 s** (RXEF050: ≤ 4,0 s vid 2,5 A, LEYF ger 2,2–3 A) | | [ ] |
| PTC-temperatur i utlöst läge | ca 100–125 °C | | [ ] |
| Adaptern blir inte varm | ja | | [ ] |
| R över PTC:n 1 h efter nedkylning | **≤ 1,17 Ω** (R1max) | | [ ] |
| Ny kortslutning efter 1 h löser ut igen | ja | | [ ] |

## C9.3 Gråzonsprov
Lägg **2,2 Ω ≥ 10 W** efter PTC:n (ca 1,5 A).

| Mätning | Förväntat | Mätt | OK? |
|---|---|---|---|
| Tid till utlösning med 2,2 Ω | **≤ 60 s** | | [ ] |
| (Information) med 3,3 Ω, ca 1,1 A | kan ta minuter eller inte lösa ut. Det underkänner inte | | – |

## C9.4 Fel polaritet
Använd ett **labbaggregat 5 V med strömgräns 3 A och omvänd polaritet**. Bryt 10 s efter utlösningen.

| Mätning | Förväntat | Mätt | OK? |
|---|---|---|---|
| PTC:n löser ut (eller aggregatet pulsar) | ≤ 6 s | | [ ] |
| TVS-temperatur | ≤ 50 °C | | [ ] |
| Pennan fungerar normalt efter nedkylning | ja | | [ ] |

## C9.5 12 V-förväxling
Bygg uppställningen som i pennan: RXEF050 och 1N5908 ihop enligt V2, med samma ledare, men **utan ESP och ring**. Bryt efter **10 s**.
Använd keramisk platta och ögonskydd, och håll inte i delarna. TVS-huset kan spricka.

| Mätning | 12 V ≥ 2 A | 12 V ca 1 A | Förväntat | OK? |
|---|---|---|---|---|
| Klämspänning över TVS:en | | | **6,0–7,6 V** | [ ] |
| Tid till utlösning | | | ≤ 10 s. **Ingen utlösning inom 10 s med 1 A-adaptern = UNDERKÄNT** | [ ] |
| TVS-temperatur (IR) direkt efter | | | notera | – |
| TVS efter provet (R båda håll) | | | hel eller kortsluten. Byt om den är kortsluten | [ ] |
| Ingen rök eller lukt, adaptern ok | | | ja | [ ] |

ESP:ns och ringens överlevnad provas inte. Den är inte garanterad (6,0–7,6 V på skenan).

## C9.6 Dragprov
| Mätning | Förväntat | Mätt | OK? |
|---|---|---|---|
| 30 N (ca 3 kg) i kabeln, 1 min | inget rör sig | | [ ] |
| 10 vridningar ±90° vid spetsen | inget skadat | | [ ] |
| R DC+ → GND efteråt (röd på DC+) | > 1 kΩ | | [ ] |
| Pennan fungerar | ja | | [ ] |

## C9.7 PTC-partiet
| Mätning | Förväntat | Mätt | OK? |
|---|---|---|---|
| R på **alla 4 RXEF050** vid leverans | **0,50–0,77 Ω** | ___ / ___ / ___ / ___ | [ ] |
| C9.2 och C9.3 gjorda på en av dem (den kan sedan användas, R ≤ 1,17 efter 1 h) | ja | | [ ] |

## Resultat penna 1
Alla godkända: [ ] ja [ ] nej · Avvikelser: ______________________ · Signatur: ______

---

# Kort protokoll – penna 2 och 3
| Kontroll | Förväntat | Penna 2 | Penna 3 |
|---|---|---|---|
| C9.0: R DC+ → GND (röd på DC+) | > 1 kΩ | | |
| C9.0: PTC + TVS ihop i hylsan, kapton | ja | | |
| C9.0: luft sudd → läpp | 1,0–1,25 (≥ 0,9) | | |
| C9.0: knappen klickar | ja | | |
| Firmware `TESTLAGE 0` (ingen röd blink vid start) | ja | | |
| 15 min normal drift: ringkort / hylsa / 1N4001 | ≤ 45 °C | | |
| Ringens VDD vid full ljusstyrka | ≥ 3,7 V | | |
| Dragprov 30 N, 1 min | inget rör sig | | |
| **Godkänd** | | [ ] | [ ] |
