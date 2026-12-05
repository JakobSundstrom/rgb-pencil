# RGB pencil (v4.1)

![Exploded drawing, v4.1](cad_rgb_v4_1/preview/sprangskiss_ritning_v4_1.png)

A 500 mm 3D-printed giant light-up pencil (decorative RGB lamp) with an 8-LED WS2812 ring in the ferrule (35 mm, hex body 30 mm), driven by an ESP32-C3 Super Mini and an EC11 rotary encoder. Power is **5 V only** (the barrel jack matches common 12 V LED adapters — use the labelled 5 V supply). Designed for a Bambu Lab P2S with a 0.4 mm nozzle.

The current mechanical revision unsolders the EC11 from a KY-040 board and wires it directly (plan B), because a typical KY-040 module does not fit in the Ø35 ferrule.

## Status (as of 2 December 2026)

- Design v4.1 was reviewed and approved for a first prototype build (three pens planned). On 2 December Jakob started by printing one test body (parts A and B) in yellow PLA. That print is for fit only; body B must be PETG on the real pencils because the electronics get warm (see [`cad_rgb_v4_1/README.txt`](cad_rgb_v4_1/README.txt)).
- Firmware v4.1 compiles for ESP32-C3 with FastLED. It had not been run on hardware when the parts were still incoming.
- Do not leave a finished pen unattended overnight until pen 1 has completed the supervised test protocol in [`cad_rgb_v4_1/protokoll_penna1.md`](cad_rgb_v4_1/protokoll_penna1.md).

## What’s in the repo

| Path | Contents |
|---|---|
| [`cad_rgb_v4_1/`](cad_rgb_v4_1/) | Current CAD: FreeCAD model, STL/STEP, assembly, build scripts, interference report |
| [`cad_rgb_v4/`](cad_rgb_v4/) … [`cad/`](cad/) | Earlier revisions, left intact |
| [`firmware/penna_rgb/`](firmware/penna_rgb/) | Current Arduino firmware (v4 archived beside it) |
| [`kopplingsschema_v4_1.png`](kopplingsschema_v4_1.png) | Wiring diagram |
| [`cad_rgb_v4_1/inkopslista.md`](cad_rgb_v4_1/inkopslista.md) | Parts list for the first three pens |
| [`cad_rgb_v4_1/protokoll_penna1.md`](cad_rgb_v4_1/protokoll_penna1.md) | Safety and acceptance tests |
| [`filament_slice_v4/`](filament_slice_v4/) | Slicer projects (`.3mf`); raw G-code is omitted |

![Wiring diagram, v4.1](kopplingsschema_v4_1.png)

See `cad_rgb_v4_1/README.txt` for print settings, assembly order, and safety notes.
