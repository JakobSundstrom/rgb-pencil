Lysande blyertspenna — 3D-filer för utskrift
===========================================
Bambu Lab P2S, 0,4 mm munstycke, texturerad PEI.
FreeCAD 1.0-dokument (gränssnittet på engelska).

Mått (monterad, samma som skiss v2)
-----------------------------------
  Total längd              500 mm
  Hex, tvärs över plattor   30 mm
  Kabelkanal                 Ø9 mm  (genom hela pennan)
  Spetshål                   Ø5,2 mm  (grepp om ca Ø5 mm 12 V-kabel — mät kabeln, justera)
  Dragavlastning             12 mm Ø5,2  →  10 mm övergång  →  Ø9
  Spets                      60 mm till sömmen vid plattans mitt
  Vågig skarv (kon ∩ hex)    vågdjup 17,4 mm (hörn når z ≈ 77,4 mm)
  Kropp A                    195 mm + 14,7 mm han-tapp
  Kropp B                    195 mm + 20 mm hals + 10 mm tapp för kåpan
  Hylsa                      20 mm, pressas över halsen
  Lampkåpa                   30 mm, kammare Ø22 mm för 12 V LED

Passningar
----------
  Snäpp / glid          0,2 mm per sida
    Han-tapp hex AF     16,6 mm
    Hon-hylsa hex AF    17,4 mm
    Snäppvulst          0,4 mm radiell höjd (cirkulär, på plattorna)
    Tappen är 14,7 mm, hålet 15,0 mm (0,3 mm bottenlust)
  Presspassning         0,1 mm per sida
    Hals på kropp B     Ø29,0 mm
    Hylsa innermått     Ø28,8 mm
    Tapp för kåpa       Ø26,0 mm
    Kåpans hål          Ø25,8 mm
  Vågig skarvyta        0,15 mm axiellt limgap
  Spets → kropp A       cylindrisk riktningstapp Ø15,6 i hål Ø16,4

Filer
-----
  penna.FCStd              FreeCAD-dokument, delar i monterat läge + kalkylblad Dimensions
  penna_assembly.step      Samma assembly som STEP
  spets.step, kropp_a.step, kropp_b.step, hylsa.step, lampkapa.step
  stl/                     STL i UTSKRIFTSORIENTERING (Z upp, står på plattan)
  assembly/                STL i monterat läge (för kontroll och förhandsvisning)
  preview/                 PNG-förhandsvisningar
  build_penna.py           Skriptet som byggde geometrin (freecadcmd)

Utskrift
--------
  Spets      Konan ner, tappen upp. Brim rekommenderas på den lilla Ø14-ytan.
             Den vågiga ytan vetter uppåt (ingen support i skarven).
  Kropp A    Vågig ände ner, snäpptapp upp. Support behövs under de hängande
             hörnen på vågen (ca 17 mm). Stående, höjd 209,7 mm.
  Kropp B    Sockeln ner, hals/tapp upp. Stående, höjd 225 mm.
  Hylsa      Stående, 20 mm.
  Lampkåpa   Sluten botten ner, öppning upp. 30 mm.

Alla delar ryms i 256 × 256 × 256 mm.

Övrigt
------
  • 12 V tvåledare, typisk ytterdiameter ca 5 mm (kabeln är inte vald än).
  • Mät den verkliga kabeln och justera Ø5,2-hålet vid behov.
  • Första utskriften: testa snäppet — 0,4 mm vulst i PLA ska klicka, men
    skiktbredd kan kräva en lätt skalning av tappen i Bambu Studio.
  • Limma den vågiga skarven (spets / kropp A) efter att kabeln är dragen.
  • Ingen skalning av hela pennan i slicern om måtten ska stämma.
