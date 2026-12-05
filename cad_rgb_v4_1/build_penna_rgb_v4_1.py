#!/usr/bin/env freecadcmd
"""
Build the 3D-printable light-up pencil (lysande blyertspenna) as
solid FreeCAD geometry, STLs in print orientation, and a .FCStd.

RGB v4 (after Rättaren review v3 + matt_kallor.md; v3 after review v2): 35 mm black ferrule with EC11/KY-040 encoder + WS2812 ring,
rotating white translucent eraser, ESP32-C3 bay in Kropp B. Tip / Kropp A
identical to v2; Kropp B identical except its top end.
"""
from __future__ import annotations

from pathlib import Path

import math
import os
import sys
import traceback

import FreeCAD as App
import Mesh
import MeshPart
import Part
from FreeCAD import Vector

OUT = str(Path(__file__).resolve().parents[1] / "cad_rgb_v4_1")
STL = os.path.join(OUT, "stl")
ASM = os.path.join(OUT, "assembly")
os.makedirs(STL, exist_ok=True)
os.makedirs(ASM, exist_ok=True)

# ---------------------------------------------------------------------------
# Dimensions (mm) — identical to v2 sketch
# ---------------------------------------------------------------------------
L_SPETS = 60.0
L_KROPP_A = 195.0
L_KROPP_B = 195.0
L_HYLSA = 20.0
L_KAPA = 30.0
L_SNAP = 25.0      # v2: glued hex tenon A->B, 25 mm
L_TOTAL = 500.0

AF = 30.0
R_CORNER = AF / math.sqrt(3)  # 17.320508...
TIP_OUTER = 14.0
CABLE_D = 3.6      # v4: InLine 26801B datablad: Ø3.5 PVC [KÄLLA] + 0.1 tolerans. MÄT ändå!
TIP_CLEAR = 0.25   # 0.2–0.3 mm över uppmätt kabeldiameter
TIP_INNER = CABLE_D + TIP_CLEAR
TIP_ENTRY_R = 1.2  # v4 (S-B7): radius >= 1 mm at the tip hole
CH_D = 9.0
TAN_A = (AF / 2.0 - TIP_OUTER / 2.0) / L_SPETS  # 8/60
SCALLOP_AMP = (R_CORNER - AF / 2.0) / TAN_A  # ~17.404
Z_FLAT = L_SPETS  # 60, mid-flats
Z_CUSP = L_SPETS + SCALLOP_AMP  # ~77.404, hex vertices
Z_JOIN = L_SPETS + L_KROPP_A  # 255
Z_NECK = Z_JOIN + L_KROPP_B  # 450
Z_FERRULE_END = Z_NECK + L_HYLSA  # 470
Z_END = Z_FERRULE_END + L_KAPA  # 500

GRIP_LEN = 12.0
FLARE_LEN = 10.0

CAP_D = 32.0
FERRULE_OD = 32.0
CHAMBER_D = 22.0
CAP_BACK = 3.0
SPIGOT_LEN = 10.0

# Clearances
SLIP = 0.20   # per side, snap/slip
PRESS = 0.10  # per side, press
AXIAL_WAVE = 0.15  # glue gap on the scalloped face
BEAD_H = 0.40  # radial bead height on the flats
TENON_AXIAL_GAP = 0.30  # male shorter than socket is deep

# Snap: nominal hex AF 17 mm (4 mm wall around Ø9)
SNAP_AF_NOM = 17.0
GLUE_GAP = 0.10    # per side, epoxy/CA joint
SNAP_AF_MALE = SNAP_AF_NOM            # 17.0
SNAP_AF_FEMALE = SNAP_AF_NOM + 2 * GLUE_GAP  # 17.2
SNAP_MALE_LEN = L_SNAP - TENON_AXIAL_GAP  # 14.7
SNAP_FEMALE_DEPTH = L_SNAP  # 15.0
BEAD_Z_FROM_SHOULDER = 9.0
GROOVE_WIDTH = 2.2
GROOVE_EXTRA = 0.20  # radial clearance in the groove around the bead

# Tip-to-A alignment tenon (cylinder)
ALIGN_NOM_D = 16.0
ALIGN_MALE_D = ALIGN_NOM_D - 2.0 * SLIP  # 15.6
ALIGN_FEMALE_D = ALIGN_NOM_D + 2.0 * SLIP  # 16.4
ALIGN_INTO_BODY = 12.0  # engagement past the vertex plane
Z_ALIGN_END = Z_CUSP + ALIGN_INTO_BODY  # ~89.404

# Ferrule press-fit
NECK_D = 29.0
FERRULE_ID = NECK_D - 2.0 * PRESS  # 28.8
SPIGOT_D = 26.0
CAP_BORE_D = SPIGOT_D - 2.0 * PRESS  # 25.8
CAP_BORE_DEPTH = SPIGOT_LEN + 0.2  # 10.2

# Meshing
LIN_DEF = 0.04
ANG_DEF = math.radians(8.0)

N_PER_SECTOR = 28  # sections per 60° flat (sharp cusps at vertices)


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------
def r_hex(theta: float, af: float = AF) -> float:
    """Radius of a regular hexagon with vertices at k*60° (same as hex_wire)."""
    # Flats are at 30° + k*60°; measure the angle from the nearest flat normal.
    a = (theta - math.pi / 6.0) % (math.pi / 3.0)
    if a > math.pi / 6.0:
        a -= math.pi / 3.0
    return (af / 2.0) / math.cos(a)


def z_intersect(theta: float) -> float:
    """Axial position of the cone–hex intersection at angle theta (rad)."""
    return (r_hex(theta) - TIP_OUTER / 2.0) / TAN_A


def hex_wire(af: float, z: float) -> Part.Wire:
    R = af / math.sqrt(3.0)
    pts = [
        Vector(R * math.cos(math.radians(60.0 * i)), R * math.sin(math.radians(60.0 * i)), z)
        for i in range(6)
    ]
    pts.append(pts[0])
    return Part.makePolygon(pts)


def hex_prism(af: float, z0: float, z1: float) -> Part.Shape:
    face = Part.Face(hex_wire(af, z0))
    return face.extrude(Vector(0, 0, z1 - z0))


def cyl(d: float, z0: float, z1: float) -> Part.Shape:
    if z1 < z0:
        z0, z1 = z1, z0
    return Part.makeCylinder(d / 2.0, z1 - z0, Vector(0, 0, z0), Vector(0, 0, 1))


def frustum(r1: float, r2: float, z0: float, z1: float) -> Part.Shape:
    return Part.makeCone(r1, r2, z1 - z0, Vector(0, 0, z0), Vector(0, 0, 1))


def revolve_circle(center_r: float, center_z: float, radius: float) -> Part.Shape:
    """Solid torus-like ring: a circle in the XZ plane revolved about Z."""
    c = Part.makeCircle(radius, Vector(center_r, 0, center_z), Vector(0, 1, 0))
    w = Part.Wire([c])
    f = Part.Face(w)
    return f.revolve(Vector(0, 0, 0), Vector(0, 0, 1), 360)


def merge(shapes):
    if not shapes:
        raise ValueError("no shapes")
    if len(shapes) == 1:
        return shapes[0]
    return shapes[0].multiFuse(shapes[1:]).removeSplitter()


def valid(shape: Part.Shape, name: str) -> Part.Shape:
    shape = shape.removeSplitter()
    if not shape.isValid():
        print(f"WARNING: {name} reported invalid, trying fix...")
        try:
            shape = shape.copy()
            shape.fix(1e-5, 0, 1)
        except Exception as exc:
            print(f"  fix failed: {exc}")
    solids = shape.Solids
    if len(solids) != 1:
        vols = sorted((s.Volume, s.BoundBox.ZMin, s.BoundBox.ZMax) for s in solids)
        print(f"WARNING: {name} has {len(solids)} solids, volumes/z={vols}; keeping the largest")
        shape = max(solids, key=lambda s: s.Volume)
    else:
        shape = solids[0]
    print(f"  {name}: volume={shape.Volume:.1f} mm³  bbox={_bbox_str(shape)}")
    return shape


def _bbox_str(shape: Part.Shape) -> str:
    b = shape.BoundBox
    return (
        f"[{b.XMin:.2f},{b.XMax:.2f}] x "
        f"[{b.YMin:.2f},{b.YMax:.2f}] x "
        f"[{b.ZMin:.2f},{b.ZMax:.2f}]  "
        f"({b.XLength:.2f} x {b.YLength:.2f} x {b.ZLength:.2f})"
    )


def make_wavy_solid(z_min: float, r_inner: float, r_outer: float, z_offset: float = 0.0) -> Part.Shape:
    """
    Annular solid: r_inner <= r <= r_outer,  z_min <= z <= z_intersect(θ) + z_offset.

    Built as 6 lofts (one per hex flat) so the vertices stay as sharp cusps.
    """
    sectors = []
    # Flat-top hex: vertices at k*60°, flats centered at 30° + k*60°
    # Sector k covers vertex k*60° to vertex (k+1)*60°, flat at 30°+k*60°.
    for k in range(6):
        th0 = math.radians(60.0 * k)
        wires = []
        for j in range(N_PER_SECTOR + 1):
            th = th0 + math.radians(60.0) * (j / N_PER_SECTOR)
            z_top = z_intersect(th) + z_offset
            if z_top <= z_min + 1e-6:
                z_top = z_min + 0.02
            c, s = math.cos(th), math.sin(th)
            pts = [
                Vector(r_inner * c, r_inner * s, z_min),
                Vector(r_outer * c, r_outer * s, z_min),
                Vector(r_outer * c, r_outer * s, z_top),
                Vector(r_inner * c, r_inner * s, z_top),
            ]
            wires.append(Part.makePolygon(pts + [pts[0]]))
        loft = Part.makeLoft(wires, True, False, False)
        if not loft.Solids:
            raise RuntimeError(f"loft failed for sector {k}")
        sectors.append(loft.Solids[0])
    return merge(sectors)


def export_stl(shape: Part.Shape, path: str) -> None:
    mesh = MeshPart.meshFromShape(
        Shape=shape,
        LinearDeflection=LIN_DEF,
        AngularDeflection=ANG_DEF,
        Relative=False,
    )
    # Make sure the mesh is in mm and binary
    mesh.write(path)
    print(f"  wrote {path}  ({mesh.CountFacets} faces, {mesh.CountPoints} pts)")


def mesh_bbox(shape: Part.Shape):
    msh = MeshPart.meshFromShape(Shape=shape, LinearDeflection=0.15, AngularDeflection=0.5, Relative=False)
    return msh.BoundBox


def clip_below_z(shape: Part.Shape, z0: float = 0.0) -> Part.Shape:
    """Drop any stray geometry below z0 (e.g. boolean leftovers at z=-1)."""
    cutter = Part.makeBox(200, 200, 40, Vector(-100, -100, z0 - 40))
    return shape.cut(cutter)


def placed(shape: Part.Shape, z_shift: float = 0.0, rotate180x: bool = False) -> Part.Shape:
    s = shape.copy()
    if rotate180x:
        b = mesh_bbox(s)
        cz = 0.5 * (b.ZMin + b.ZMax)
        s.rotate(Vector(0, 0, cz), Vector(1, 0, 0), 180)
    if z_shift:
        s.translate(Vector(0, 0, z_shift))
    b = mesh_bbox(s)
    s.translate(Vector(0, 0, -b.ZMin))
    return s


# ---------------------------------------------------------------------------
# Build parts
# ---------------------------------------------------------------------------
def hex_socket(z_mouth: float, direction: int) -> Part.Shape:
    """Hex AF SNAP_AF_FEMALE socket, depth L_SNAP from z_mouth (direction +1 = into +z),
    1 mm 45° mouth chamfer and a 45° pyramid ceiling down to the Ø9 channel (bridge-free)."""
    d = direction
    zb = z_mouth + d * L_SNAP
    z0, z1 = sorted((z_mouth - d * 0.5, zb))
    sock = hex_prism(SNAP_AF_FEMALE, z0, z1)
    ceil_h = (SNAP_AF_FEMALE - CH_D) / 2.0
    roof = Part.makeLoft([hex_wire(SNAP_AF_FEMALE, zb), hex_wire(CH_D, zb + d * ceil_h)], True, True, False)
    mouth = Part.makeLoft([hex_wire(SNAP_AF_FEMALE + 2.0, z_mouth - d * 0.01), hex_wire(SNAP_AF_FEMALE, z_mouth + d * 1.0)],
                          True, True, False)
    return merge([sock, roof, mouth])


def build_koppling() -> Part.Shape:
    """v3: loose hex coupler AF 17.0 x 49.4 joining A and B (glued), Ø9 channel as a truncated
    teardrop (peak towards +y = up when printed lying on a flat), 0.8 mm end chamfers."""
    print("Building Koppling...")
    z0 = Z_JOIN - L_SNAP + TENON_AXIAL_GAP
    z1 = Z_JOIN + L_SNAP - TENON_AXIAL_GAP
    c = 0.8
    k = merge([Part.makeLoft([hex_wire(SNAP_AF_MALE - 2 * c, z0), hex_wire(SNAP_AF_MALE, z0 + c)], True, True, False),
               hex_prism(SNAP_AF_MALE, z0 + c - 0.01, z1 - c + 0.01),
               Part.makeLoft([hex_wire(SNAP_AF_MALE, z1 - c), hex_wire(SNAP_AF_MALE - 2 * c, z1)], True, True, False)])
    r = CH_D / 2.0
    t = r / math.sqrt(2.0)
    ytop = r + 0.7
    xt = r * math.sqrt(2.0) - ytop
    poly = [Vector(t, t, z0 - 1), Vector(xt, ytop, z0 - 1), Vector(-xt, ytop, z0 - 1), Vector(-t, t, z0 - 1), Vector(0, 0, z0 - 1)]
    tear = Part.Face(Part.makePolygon(poly + [poly[0]])).extrude(Vector(0, 0, z1 - z0 + 2))
    k = k.cut(merge([cyl(CH_D, z0 - 1, z1 + 1), tear]))
    return valid(k, "Koppling")


def build_channel_cutter(z0: float, z1: float) -> Part.Shape:
    """Ø5.2 grip + flare + Ø9 through-channel, slightly over-long for clean booleans."""
    grip = cyl(TIP_INNER, z0 - 1.0, GRIP_LEN + 0.2)
    flare = frustum(TIP_INNER / 2.0, CH_D / 2.0, GRIP_LEN, GRIP_LEN + FLARE_LEN)
    through = cyl(CH_D, GRIP_LEN + FLARE_LEN - 0.2, z1 + 1.0)
    # v4 (S-B7): R1.2 rounded entry at the tip hole (bend relief), revolved quarter circle
    r0, rf, n = TIP_INNER / 2.0, TIP_ENTRY_R, 10
    pts = [Vector(0, 0, -1.0), Vector(r0 + rf + 0.6, 0, -1.0), Vector(r0 + rf, 0, 0.0)]
    for i in range(1, n + 1):
        a = math.radians(90.0 * i / n)
        pts.append(Vector(r0 + rf - rf * math.sin(a), 0, rf - rf * math.cos(a)))
    pts += [Vector(r0 - 0.01, 0, rf + 0.01), Vector(0, 0, rf + 0.01)]
    prof = Part.Face(Part.makePolygon(pts + [pts[0]]))
    entry = prof.revolve(Vector(0, 0, 0), Vector(0, 0, 1), 360)
    return merge([grip, flare, through, entry])


def build_spets(channel: Part.Shape) -> Part.Shape:
    print("Building Spets (black tip)...")
    z_cone = Z_CUSP + 2.0
    r2 = TIP_OUTER / 2.0 + z_cone * TAN_A
    cone = frustum(TIP_OUTER / 2.0, r2, 0.0, z_cone)
    hexclip = hex_prism(AF, -1.0, z_cone + 1.0)
    core = cone.common(hexclip)

    r_inner = ALIGN_MALE_D / 2.0 + 0.15  # just outside the alignment tenon
    r_outer = R_CORNER + 3.0
    # Tip owns the scallop zone up to z_intersect - axial clearance
    tip_mask = make_wavy_solid(-1.0, r_inner, r_outer, z_offset=-AXIAL_WAVE)
    # Also keep the entire cone for z below the mid-flat plane (plus a sliver of core)
    front = cyl(2 * (R_CORNER + 4.0), -1.0, Z_FLAT - AXIAL_WAVE)
    tip_keep = merge([tip_mask, front])
    tip = core.common(tip_keep)

    # Alignment tenon (male), from mid-flat plane into body A
    tenon = cyl(ALIGN_MALE_D, Z_FLAT - 1.0, Z_ALIGN_END)
    # 0.8 mm end chamfer on the alignment tenon
    try:
        capend = cyl(ALIGN_MALE_D + 2.0, Z_ALIGN_END - 0.8, Z_ALIGN_END + 1.0)
        keep = frustum(ALIGN_MALE_D / 2.0 - 0.8, ALIGN_MALE_D / 2.0, Z_ALIGN_END - 0.8, Z_ALIGN_END)
        tenon = tenon.cut(capend.cut(keep))
    except Exception as exc:
        print(f"  align tenon chamfer skipped: {exc}")
    tip = tip.fuse(tenon)

    tip = tip.cut(channel)
    tip = clip_below_z(tip, 0.0)
    return valid(tip, "Spets")


def build_kropp_a(channel: Part.Shape) -> Part.Shape:
    print("Building Kropp A...")
    body = hex_prism(AF, Z_FLAT - 0.5, Z_JOIN)

    r_inner = ALIGN_FEMALE_D / 2.0 - 0.05
    r_outer = R_CORNER + 3.0
    cutter = make_wavy_solid(Z_FLAT - 2.0, r_inner, r_outer, z_offset=0.0)
    body = body.cut(cutter)

    # Female bore for the tip alignment tenon
    bore = cyl(ALIGN_FEMALE_D, Z_FLAT - 2.0, Z_ALIGN_END + 0.3)
    body = body.cut(bore)

    # v3: female hex socket (glued loose coupler), 45° ceiling -> no support when A stands on this end
    body = body.cut(hex_socket(Z_JOIN, -1))
    body = body.cut(channel)
    return valid(body, "KroppA")




# ===========================================================================
# RGB v2 — parameters (mm, global Z: tip = 0, eraser top = 500)
# ===========================================================================
REF = os.path.join(OUT, "referens")
TEST = os.path.join(OUT, "test")
for _d in (REF, TEST):
    os.makedirs(_d, exist_ok=True)

Z_TOP_B = Z_NECK                 # 450: top of Kropp B / bottom of ferrule
Z_F1 = 470.0                     # ferrule main top face
LIP_H = 2.0                      # light-labyrinth lip on the ferrule (black, outer)
Z_LIP = Z_F1 + LIP_H             # 472
LIP_IR = 16.4                    # lip r 16.4..17.5 (1.1 mm)
ERASER_GAP = 1.0                 # lip top -> eraser shoulder (button travel ~0.5)
Z_E_SH = Z_LIP + ERASER_GAP      # 473 eraser shoulder (visible eraser 473..500)
COLLAR_OR = 15.9                 # v3: 0.5 mm radial to the lip (was 16.2 / 0.2)
COLLAR_IR = 14.4                 # thick collar wall (blocks side leakage)
Z_E0 = Z_F1 + 1.0                # 471 collar bottom (0.5 over ring/reflector when pressed)
Z_E1 = L_TOTAL

FERRULE_OD = 35.0
ERASER_OD = 35.0
ERASER_WALL = 1.6
ERASER_TOP = 2.0
ERASER_CHAMFER = 1.5

# LED ring (CUQI WS2812 8 LED)
RING_OD, RING_ID, RING_T, LED_H = 30.0, 15.0, 1.6, 1.6
RING_RECESS_D = RING_OD + 2 * SLIP      # 30.4
RING_RECESS_H = 3.3                     # v4: ring sits 1.5 deeper (0.6 margin LED-collar pressed) (LED r 12.2 -> LED corners r 15.1 under the collar r 14.4)
LED_R = 12.2                            # v4: measured from CUQI listing photo (was 11.25 = (OD+ID)/4)
REFL_OD, REFL_ID, REFL_T, REFL_HOLE = 30.0, 12.0, 1.0, 5.4   # 5050 LED + 0.2/side; v4: holes open through the rim (LED r 12.2)
REFL_IN_OD, REFL_RIM_T = 27.2, 0.5  # full thickness inside r 13.6, thin rim r 13.6..15.0 (clears the collar)

# v4: PLAN B is the default. Two independent drawings (Fritzing KY-040 part 19x26 mm, GERUI listing render)
# put the shaft ~1.5 mm (short axis) and ~2.5-3.5 mm (long axis) off the board centre -> the KY-040 board cannot
# sit centred in the Ø35 ferrule. The EC11 is desoldered from the KY-040 and hangs from the bulkhead by its M7 nut;
# its body sits in a 13.3 square socket (anti-rotation), the old 20 x 27 pocket stays below it as wiring space
# and as the socket for the Kropp B alignment boss.
PLAN_B = True
ENC_SOCK = 13.3                  # body socket (EC11 body 11.7 x 12 Alps, clones <= 12.5) [KÄLLA Alps EC11 catalog]
ENC_SOCK_CH = 0.5
ENC_SOCK_H = 3.0                 # socket depth below the bulkhead (body is 4.5-6.5 tall)
# KY-040 (GERUI B0DH2HB9HD) — board ~26.2 x 19.3 [KÄLLA], header DESOLDERED (only used when PLAN_B = False)
ENC_PCB_X, ENC_PCB_Y, ENC_PCB_T = 19.3, 26.2, 1.6
ENC_OFFSET_X = 0.0               # shaft centre minus board centre, X  (MEASURE)
ENC_OFFSET_Y = 0.0               # shaft centre minus board centre, Y  (MEASURE)
ENC_BODY, ENC_BODY_H = 12.5, 6.5
BUSH_D = 7.0
BUSH_L = 7.0                     # threaded bushing above body (MEASURE, must be >= 5)
SHAFT_D, SHAFT_FLAT = 6.0, 4.5
SHAFT_L = 20.0                   # from body top (MEASURE)
FLAT_LEN = 7.0
POCKET_X, POCKET_Y = 20.0, 27.0  # v2: 0.35/0.4 per side
POCKET_CH = 1.5                  # 45° corner chamfer (file the board corners 1.5x45° too)
POCKET_MOUTH_CH = 0.2
BULK_T = 2.0
BUSH_HOLE_D = 7.2                # v3: tighter centring of the bushing (was 7.4)
LUG_HOLE = True                  # optional hole for the encoder locating lug
LUG_W, LUG_L = 1.8, 2.0          # v4.1 (Rättaren lug55): radial x tangential
LUG_R = 5.5                      # v4.1: Alps EC11 lug at r~5.5 (MEASURE; else break the lug off)
WASHER_T, NUT_T = 0.5, 2.0
NUT_AF = 10.0                    # v4: M7x0.75 panel nut AF 10 x 2 [KÄLLA hestore/synth-parts]
assert BUSH_L >= BULK_T + WASHER_T + NUT_T + 0.5, "bushing too short for wall+washer+nut"

Z_RING0 = Z_F1 - RING_RECESS_H          # 468.2
Z_BULK1 = Z_RING0
Z_BULK0 = Z_BULK1 - BULK_T              # 466.2
Z_PCB1 = Z_BULK0 - ENC_BODY_H           # 459.7
Z_PCB0 = Z_PCB1 - ENC_PCB_T             # 458.1
Z_SHAFT_TIP = Z_BULK0 + SHAFT_L         # 486.2

# Pocket centre (shaft stays on the pen axis)
PCX, PCY = -ENC_OFFSET_X, -ENC_OFFSET_Y

CHASE_X = 6.0
CHASE_Y0, CHASE_Y1 = 13.0, 15.4
CHASE_Z0 = Z_PCB0 - 2.5

# Screws / inserts (Jakob's hardware)
SCREW_R = 13.0                   # v4 (B1): low-head screws back at ±13.0 (insert wall 2.09, Rättaren v3param/lowhead)
SCREW_CLEAR_D = 2.5 + 2 * SLIP   # 2.9
SCREW_HEAD_D = 5.3               # v4.1 (V1): ISO 7380 M2.5 button head nominal Ø4.7, up to ~Ø5.0 between makers -> 5.3 (Rättaren)
SCREW_HEAD_H = 1.6               # v4: ISO 7380 (1.375–1.5) or DIN 7984 (1.6) M2.5
SCREW_HEAD_SINK = 0.7            # v4 (S-B4): head top 0.7 under the ring board (was 0.2)
SCREW_LEN = 20.0                 # v4.1 (V1): M2.5x20 ISO 7380: tip 444.4, full 5 mm in insert, 0.9 to hole bottom 443.5
INSERT_OD, INSERT_L = 3.5, 5.0   # M2.5x5x3.5
# v4.1 (V2): PTC + TVS placement (Rättaren bayfit_v4; re-checked in interference_v4_1.py: PTC >= 1.0 from the ferrule wall)
PTC_X, PTC_Y, PTC_Z0 = -3.0, -5.0, 452.5    # RXEF050 + kapton envelope 8.5 x 14.3 x 3.6, z 452.5-456.1
TVS_X, TVS_Y, TVS_Z0, TVS_D = -1.5, 8.0, 444.5, 6.3   # 1N5908 standing, Ø5.3 + kapton + margin, z 444.5-454.5
INSERT_HOLE_D = INSERT_OD - 0.2  # 3.3
INSERT_DEPTH = INSERT_L + 1.5    # 6.5

# Boss on Kropp B = pocket - 0.4 (0.2/side), same corner chamfer
BOSS_X, BOSS_Y = POCKET_X - 2 * SLIP, POCKET_Y - 2 * SLIP   # 19.6 x 26.6
BOSS_WALL, BOSS_H = 1.2, 2.0

# Electronics bay in Kropp B
BAY_TOP_DEPTH = 6.0
BAY_DEPTH = 27.5                 # v4: floor at z 422.5 (2 x 100 uF 6.3 x 12 stacked)
ESP_W, ESP_L = 18.0, 22.52
ESP_SLOT_X0, ESP_SLOT_X1 = -7.5, -1.0     # 6.5 wide (moved +1 mm for USB-C)
ESP_SLOT_W = 18.8
CAP_D, CAP_L = 6.3, 12.0         # v4: 100 uF 35 V Ø6.3 x 12 (Jakob: '6x12'), 2 stacked; S-M1: on the 1N4001 cathode
CAP_POCKET_D = 7.0               # v3 (was 6.6)
CAP_X, CAP_Y = 4.4, -5.6
# v3: no 74AHCT125. Diodes DO-41 (body ~Ø2.7 x 5.2):
DIODE_D, DIODE_L = 2.7, 5.2
D4001_X, D4001_Y = 4.6, 6.8      # 1N4001 (ring +5 V) stands in its own pocket
D4001_POCKET_D = 4.4             # safety: ~0.85 mm air round the Ø2.7 body (heat, keep off the PLA)
D4001_Z0 = 432.0                 # pocket z 432..450 (opens into the top bay)
D5819_Y, D5819_Z = -6.0, 449.0   # 1N5819 (ESP 5V) lies along x in the open top bay (z 444..452)
WIRE_MIN = 1.2                   # minimum wall asserted everywhere
TIE_D, TIE_H = 12.0, 4.0         # cable-tie stop pocket at the Ø9 mouth (z 420..424)

# Eraser hub / D-hole (start values from the test hub)
HUB_D = 11.0
HOLE_D = 6.0
FLAT_R = 1.5                     # centre -> flat (shaft 4.5 across flat)
HOLE_EXTRA = 2.0                 # v2: hole 2 mm deeper than the shaft tip -> shims
SHIM_NOM = 2.0                   # 2.0 mm shim = design gap 1.0 mm
Z_HOLE_END = Z_SHAFT_TIP + HOLE_EXTRA
Z_HUB0 = Z_BULK0 + BUSH_L + 0.8 + 0.5 + 0.3
SLIT_W, SLIT_LEN = 0.8, 6.0
TEST_HUBS = [(5.9, 1.45), (6.0, 1.50), (6.1, 1.55)]
SHIMS = [1.25, 1.50, 1.75, 2.00, 2.25, 2.50, 2.75]   # v3: 0.25 steps, gap = shim - 1.0


def box(x0, x1, y0, y1, z0, z1):
    return Part.makeBox(x1 - x0, y1 - y0, z1 - z0, Vector(x0, y0, z0))


def cyl_at(d, x, y, z0, z1):
    return Part.makeCylinder(d / 2.0, z1 - z0, Vector(x, y, z0), Vector(0, 0, 1))


def chamf_rect(w, h, ch, z0, z1, cx=0.0, cy=0.0):
    """Rectangle prism with 45° corner chamfers ch."""
    a, b = w / 2, h / 2
    pts = [(a - ch, -b), (a, -b + ch), (a, b - ch), (a - ch, b), (-a + ch, b), (-a, b - ch), (-a, -b + ch), (-a + ch, -b)]
    wire = Part.makePolygon([Vector(cx + x, cy + y, z0) for x, y in pts] + [Vector(cx + pts[0][0], cy + pts[0][1], z0)])
    return Part.Face(wire).extrude(Vector(0, 0, z1 - z0))


def chamf_rect_wire(w, h, ch, z, cx=0.0, cy=0.0):
    a, b = w / 2, h / 2
    pts = [(a - ch, -b), (a, -b + ch), (a, b - ch), (a - ch, b), (-a + ch, b), (-a, b - ch), (-a, -b + ch), (-a + ch, -b)]
    return Part.makePolygon([Vector(cx + x, cy + y, z) for x, y in pts] + [Vector(cx + pts[0][0], cy + pts[0][1], z)])


def d_hole(d, flat_r, z0, z1, flat_len):
    """Round hole d, with a D-flat (x <= flat_r) over the top flat_len."""
    hole = cyl(d, z0, z1).cut(box(flat_r, 10, -10, 10, z1 - flat_len, z1 + 1))
    return hole


def build_kropp_b_rgb(channel: Part.Shape) -> Part.Shape:
    body = hex_prism(AF, Z_JOIN, Z_NECK)

    # Female hex socket (v3: helper with 45° ceiling)
    body = body.cut(hex_socket(Z_JOIN, +1))
    # v2: no bead groove (glued joint)
    # Alignment boss into the ferrule pocket (chamfered like the pocket) + 0.5 lead-in
    top = Z_TOP_B + BOSS_H
    boss = chamf_rect(BOSS_X, BOSS_Y, POCKET_CH, Z_TOP_B - 0.2, top - 0.5, PCX, PCY)
    boss = boss.fuse(Part.makeLoft([chamf_rect_wire(BOSS_X, BOSS_Y, POCKET_CH, top - 0.5, PCX, PCY),
                                    chamf_rect_wire(BOSS_X - 1.0, BOSS_Y - 1.0, POCKET_CH - 0.2, top, PCX, PCY)],
                                   True, True, False))
    body = body.fuse(boss)

    ix, iy = BOSS_X - 2 * BOSS_WALL, BOSS_Y - 2 * BOSS_WALL
    manifold = chamf_rect(ix, iy, POCKET_CH, Z_TOP_B - BAY_TOP_DEPTH, top + 1, PCX, PCY).common(
        hex_prism(AF - 4.0, Z_TOP_B - 40, Z_TOP_B + 10))
    zf = Z_TOP_B - BAY_DEPTH
    esp_slot = box(ESP_SLOT_X0, ESP_SLOT_X1, -ESP_SLOT_W / 2, ESP_SLOT_W / 2, zf, Z_TOP_B + 1)
    cap_pocket = cyl_at(CAP_POCKET_D, CAP_X, CAP_Y, zf, Z_TOP_B + 1)
    comp = cyl_at(D4001_POCKET_D, D4001_X, D4001_Y, D4001_Z0, Z_TOP_B + 1)
    tie = cyl(TIE_D, zf - TIE_H, zf + 0.5)
    body = body.cut(merge([manifold, esp_slot, cap_pocket, comp, tie]))

    for sx in (-1, 1):
        body = body.cut(cyl_at(INSERT_HOLE_D, sx * SCREW_R, 0, Z_TOP_B - INSERT_DEPTH, Z_TOP_B + 1))
        body = body.cut(Part.makeCone(INSERT_HOLE_D / 2, INSERT_HOLE_D / 2 + 0.5, 0.5,
                                      Vector(sx * SCREW_R, 0, Z_TOP_B - 0.5), Vector(0, 0, 1)))
    body = body.cut(channel)
    return valid(body, "KroppB")


def build_hylsa_rgb() -> Part.Shape:
    print("Building Hylsa v2...")
    f = cyl(FERRULE_OD, Z_TOP_B, Z_F1)
    f = f.fuse(cyl(FERRULE_OD, Z_F1 - 0.2, Z_LIP).cut(cyl(2 * LIP_IR, Z_F1 - 1, Z_LIP + 1)))
    # encoder pocket (chamfered corners), open downwards
    if PLAN_B:
        f = f.cut(chamf_rect(POCKET_X, POCKET_Y, POCKET_CH, Z_TOP_B - 1, Z_BULK0 - ENC_SOCK_H, PCX, PCY))
        f = f.cut(chamf_rect(ENC_SOCK, ENC_SOCK, ENC_SOCK_CH, Z_BULK0 - ENC_SOCK_H - 0.01, Z_BULK0, 0, 0))
    else:
        f = f.cut(chamf_rect(POCKET_X, POCKET_Y, POCKET_CH, Z_TOP_B - 1, Z_BULK0, PCX, PCY))
    # 0.2 mouth chamfer
    try:
        f = f.cut(Part.makeLoft([chamf_rect_wire(POCKET_X + 2 * POCKET_MOUTH_CH, POCKET_Y + 2 * POCKET_MOUTH_CH, POCKET_CH, Z_TOP_B - 0.01, PCX, PCY),
                                 chamf_rect_wire(POCKET_X, POCKET_Y, POCKET_CH, Z_TOP_B + POCKET_MOUTH_CH, PCX, PCY)], True, True, False))
    except Exception as exc:
        print(f"  mouth chamfer skipped: {exc}")
    f = f.cut(cyl(BUSH_HOLE_D, Z_BULK0 - 1, Z_F1 + 1))
    if LUG_HOLE:
        f = f.cut(box(-LUG_L / 2, LUG_L / 2, -LUG_R - LUG_W / 2, -LUG_R + LUG_W / 2, Z_BULK0 - 1, Z_BULK1 + 0.01))
    f = f.cut(cyl(RING_RECESS_D, Z_RING0, Z_F1 + 1))
    f = f.cut(box(-CHASE_X / 2, CHASE_X / 2, CHASE_Y0, CHASE_Y1, CHASE_Z0, Z_F1 + 1))
    f = f.cut(box(-CHASE_X / 2, CHASE_X / 2, -CHASE_Y1, -CHASE_Y0, CHASE_Z0, Z_F1 + 1))
    for sx in (-1, 1):
        f = f.cut(cyl_at(SCREW_CLEAR_D, sx * SCREW_R, 0, Z_TOP_B - 1, Z_F1 + 1))
        f = f.cut(cyl_at(SCREW_HEAD_D, sx * SCREW_R, 0, Z_BULK1 - SCREW_HEAD_H - SCREW_HEAD_SINK, Z_F1 + 1))
    # v3: no cosmetic rings (they cut the 1.3 mm wall outside the screw counterbores)
    return valid(f, "Hylsa")


def build_sudd_rgb() -> Part.Shape:
    print("Building Sudd v2...")
    e = cyl(ERASER_OD, Z_E_SH, Z_E1)
    r = ERASER_OD / 2
    e = e.cut(cyl(ERASER_OD + 2, Z_E1 - ERASER_CHAMFER, Z_E1 + 1).cut(
        frustum(r, r - ERASER_CHAMFER - 1.0, Z_E1 - ERASER_CHAMFER, Z_E1 + 1.0)))
    # collar that drops into the ferrule lip (light labyrinth)
    e = e.fuse(cyl(2 * COLLAR_OR, Z_E0, Z_E_SH + 0.2))
    # hollow: collar bore, 45° transition, main cavity
    rin = ERASER_OD / 2 - ERASER_WALL
    e = e.cut(cyl(2 * COLLAR_IR, Z_E0 - 1, Z_E_SH + 0.01))
    e = e.cut(frustum(COLLAR_IR, rin, Z_E_SH, Z_E_SH + (rin - COLLAR_IR)))
    e = e.cut(cyl(2 * rin, Z_E_SH + (rin - COLLAR_IR) - 0.01, Z_E1 - ERASER_TOP))
    hub = cyl(HUB_D, Z_HUB0, Z_E1 - ERASER_TOP + 0.5)
    gus = frustum(HUB_D / 2, HUB_D / 2 + 3.0, Z_E1 - ERASER_TOP - 3.0, Z_E1 - ERASER_TOP + 0.2)
    e = e.fuse(merge([hub, gus]))
    e = e.cut(d_hole(HOLE_D, FLAT_R, Z_HUB0 - 1, Z_HOLE_END, FLAT_LEN + HOLE_EXTRA))
    e = e.cut(frustum(HOLE_D / 2 + 0.6, HOLE_D / 2, Z_HUB0 - 0.01, Z_HUB0 + 0.6))
    for sy in (-1, 1):
        e = e.cut(box(-SLIT_W / 2, SLIT_W / 2, min(sy * 2.0, sy * HUB_D), max(sy * 2.0, sy * HUB_D),
                      Z_HUB0 - 1, Z_HUB0 + SLIT_LEN))
    return valid(e, "Sudd")


def build_reflector() -> Part.Shape:
    z0 = Z_RING0 + RING_T
    rf = merge([cyl(REFL_OD, z0, z0 + REFL_RIM_T), cyl(REFL_IN_OD, z0, z0 + REFL_T)]).cut(cyl(REFL_ID, z0 - 1, z0 + REFL_T + 1))
    rr = LED_R
    for k in range(8):
        a = 45 * k + 22.5
        # radial x tangential; v4: runs out through the rim (open notch) because LED_R + 2.7 > 15.0
        sq = box(rr - REFL_HOLE / 2, REFL_OD, -REFL_HOLE / 2, REFL_HOLE / 2, z0 - 1, z0 + REFL_T + 1)
        sq.rotate(Vector(0, 0, 0), Vector(0, 0, 1), a)
        rf = rf.cut(sq)
    return valid(rf, "Reflektor")


def build_test_hub(d, fr, idx):
    h = cyl(HUB_D, 0, 14)
    h = h.cut(d_hole(d, fr, -1, 12.0, 9.0))     # closed top 2 mm, like the eraser
    h = h.cut(frustum(d / 2 + 0.6, d / 2, -0.01, 0.6))
    for sy in (-1, 1):
        h = h.cut(box(-SLIT_W / 2, SLIT_W / 2, min(sy * 2.0, sy * HUB_D), max(sy * 2.0, sy * HUB_D), -1, SLIT_LEN))
    # variant marks: idx notches on the top rim
    for k in range(idx):
        n = box(-0.6, 0.6, HUB_D / 2 - 1.0, HUB_D / 2 + 1, 13.2, 15)
        n.rotate(Vector(0, 0, 0), Vector(0, 0, 1), 180 + 30 * k)
        h = h.cut(n)
    return valid(h, f"Provnav {d}")


def build_shims():
    out = []
    for i, t in enumerate(SHIMS):
        s = cyl(HOLE_D - 0.2, 0, t).cut(box(FLAT_R - 0.1, 10, -10, 10, -1, t + 1))
        s.translate(Vector(i * 9.0, 0, 0))
        out.append(s)
    return Part.Compound(out)


def build_tip_gauge():
    ds = [3.5 + 0.25 * i for i in range(9)]
    p = box(0, 9 * 8 + 4, 0, 14, 0, 4)
    for i, d in enumerate(ds):
        p = p.cut(cyl_at(d, 6 + 8 * i, 7, -1, 5))
        for k in range(i + 1 if i < 4 else 0):
            pass
    # mark smallest end with a corner chamfer
    p = p.cut(box(-1, 2.5, -1, 2.5, -1, 5))
    return valid(p, "Spetshålsmall")


def ref_parts():
    refs = {}
    pcb = chamf_rect(ENC_PCB_X, ENC_PCB_Y, POCKET_CH, Z_PCB0, Z_PCB1, PCX, PCY)   # board corners filed 1.5x45°
    body = box(-ENC_BODY / 2, ENC_BODY / 2, -ENC_BODY / 2, ENC_BODY / 2, Z_PCB1, Z_BULK0)
    bush = cyl(BUSH_D, Z_BULK0, Z_BULK0 + BUSH_L)
    shaft = cyl(SHAFT_D, Z_BULK0 + BUSH_L - 0.1, Z_SHAFT_TIP).cut(
        box(SHAFT_FLAT - SHAFT_D / 2, 5, -5, 5, Z_SHAFT_TIP - FLAT_LEN - 3, Z_SHAFT_TIP + 1))
    refs["ref_encoder"] = merge([body, bush, shaft] if PLAN_B else [pcb, body, bush, shaft])
    nut = Part.Face(hex_wire(NUT_AF, Z_BULK1 + WASHER_T)).extrude(Vector(0, 0, NUT_T)).cut(cyl(BUSH_D, Z_BULK1, Z_BULK1 + 3))
    washer = cyl(10.0, Z_BULK1, Z_BULK1 + WASHER_T).cut(cyl(BUSH_D, Z_BULK1 - 1, Z_BULK1 + 1))
    refs["ref_mutter_m7"] = merge([nut, washer])
    ring = cyl(RING_OD, Z_RING0, Z_RING0 + RING_T).cut(cyl(RING_ID, Z_RING0 - 1, Z_RING0 + 3))
    leds = []
    rr = LED_R
    for k in range(8):
        a = 45 * k + 22.5
        s = box(-2.5, 2.5, -2.5, 2.5, Z_RING0 + RING_T, Z_RING0 + RING_T + LED_H)
        s.rotate(Vector(0, 0, 0), Vector(0, 0, 1), a)
        s.translate(Vector(rr * math.cos(math.radians(a)), rr * math.sin(math.radians(a)), 0))
        leds.append(s)
    refs["ref_ledring"] = merge([ring] + leds)
    shim = cyl(HOLE_D - 0.2, Z_SHAFT_TIP, Z_SHAFT_TIP + SHIM_NOM).cut(box(FLAT_R - 0.1, 10, -10, 10, Z_SHAFT_TIP - 1, Z_SHAFT_TIP + 5))
    refs["ref_schims"] = shim
    zb = Z_TOP_B - BAY_DEPTH + 0.3
    x0 = ESP_SLOT_X0 + 0.3
    esp = merge([box(x0, x0 + 1.0, -ESP_W / 2, ESP_W / 2, zb, zb + ESP_L),
                 box(x0 + 1.0, x0 + 2.6, -6, 6, zb + 3, zb + 16),
                 box(x0 + 1.0, x0 + 4.2, -4.5, 4.5, zb + ESP_L - 7.3, zb + ESP_L + 0.5)])
    refs["ref_esp32c3"] = esp
    refs["ref_kondensator"] = merge([cyl_at(CAP_D, CAP_X, CAP_Y, zb, zb + CAP_L), cyl_at(CAP_D, CAP_X, CAP_Y, zb + CAP_L + 0.5, zb + 2 * CAP_L + 0.5)])
    # 1N4001 standing in its pocket (stripe/cathode up towards the ring wire)
    zd = D4001_Z0 + 6.0
    refs["ref_1n4001"] = merge([cyl_at(DIODE_D, D4001_X, D4001_Y, zd, zd + DIODE_L),
                               cyl_at(0.8, D4001_X, D4001_Y, D4001_Z0 + 0.5, zd + 0.01),
                               cyl_at(0.8, D4001_X, D4001_Y, zd + DIODE_L - 0.01, Z_TOP_B - 0.5)])
    # 1N5819 lying along x in the top bay
    d = Part.makeCylinder(DIODE_D / 2, DIODE_L, Vector(-DIODE_L / 2, D5819_Y, D5819_Z), Vector(1, 0, 0))
    leads = Part.makeCylinder(0.4, 11.0, Vector(-5.5, D5819_Y, D5819_Z), Vector(1, 0, 0))
    refs["ref_1n5819"] = merge([d, leads])
    # DC cable (CABLE_D, assumed 4.0) from the tip up to the bay + cable-tie stop on the Ø9 shoulder
    zt = Z_TOP_B - BAY_DEPTH - TIE_H
    cab = cyl(CABLE_D, 0.5, zt + 6.0)
    cores = [cyl_at(1.4, sx * 0.9, 0, zt + 6.0 - 0.01, zt + 11.0) for sx in (-1, 1)]
    tie = cyl(8.0, zt + 0.2, zt + 2.7).cut(cyl(CABLE_D + 0.02, zt, zt + 3)).fuse(box(2.0, 5.4, -2.0, 2.0, zt + 0.2, zt + 2.7))
    refs["ref_dc_kabel"] = merge([cab] + cores + [tie])
    # v4.1 (V2): RXEF050 (13.7 x 7.9 x 3.0, kapton) lying in the ferrule pocket, legs toward +Y,
    # and 1N5908 (DO-201 Ø5.3 x 9.5, kapton) standing next to it; TVS cathode lead soldered to the PTC output leg (<= 5 mm)
    refs["ref_ptc"] = box(PTC_X - 4.25, PTC_X + 4.25, PTC_Y - 7.15, PTC_Y + 7.15, PTC_Z0, PTC_Z0 + 3.6)
    refs["ref_tvs"] = cyl_at(TVS_D, TVS_X, TVS_Y, TVS_Z0, TVS_Z0 + 10.0)
    screws = []
    for sx in (-1, 1):
        zh = Z_BULK1 - SCREW_HEAD_H - SCREW_HEAD_SINK
        screws.append(cyl_at(4.7, sx * SCREW_R, 0, zh, zh + SCREW_HEAD_H))
        screws.append(cyl_at(2.5, sx * SCREW_R, 0, zh - SCREW_LEN, zh))
        screws.append(cyl_at(INSERT_OD, sx * SCREW_R, 0, Z_TOP_B - INSERT_L - 0.2, Z_TOP_B - 0.2).cut(
            cyl_at(2.4, sx * SCREW_R, 0, Z_TOP_B - 6, Z_TOP_B)))
    refs["ref_skruv_insert"] = merge(screws)
    return refs


def add_part(doc, shape, name, color, transparency=0):
    obj = doc.addObject("Part::Feature", name)
    obj.Shape = shape
    obj.Label = name
    try:
        obj.ViewObject.ShapeColor = color
        obj.ViewObject.Transparency = transparency
    except Exception:
        pass
    return obj


PARAM_NAMES = ["PTC_X", "PTC_Y", "PTC_Z0", "TVS_X", "TVS_Y", "TVS_Z0", "TVS_D", "LUG_R", "LUG_W", "LUG_L", "PLAN_B", "ENC_SOCK", "ENC_SOCK_H", "LED_R", "RING_RECESS_H", "NUT_AF", "SCREW_HEAD_H", "SCREW_HEAD_SINK", "SCREW_LEN", "CAP_L", "BAY_DEPTH", "TIP_ENTRY_R", "CABLE_D", "TIP_CLEAR", "TIP_INNER", "L_SNAP", "SNAP_AF_MALE", "SNAP_AF_FEMALE", "POCKET_X", "POCKET_Y",
               "POCKET_CH", "ENC_OFFSET_X", "ENC_OFFSET_Y", "BUSH_L", "SHAFT_L", "BOSS_X", "BOSS_Y", "ESP_SLOT_X0",
               "ESP_SLOT_X1", "ESP_SLOT_W", "CAP_POCKET_D", "HOLE_D", "FLAT_R", "HOLE_EXTRA", "SHIM_NOM",
               "INSERT_HOLE_D", "INSERT_DEPTH", "SCREW_LEN", "SCREW_R", "SCREW_HEAD_D", "COLLAR_OR", "COLLAR_IR", "LIP_IR", "BUSH_HOLE_D", "REFL_OD", "REFL_HOLE", "D4001_X", "D4001_Y", "D5819_Y", "D5819_Z", "Z_LIP", "Z_E_SH", "Z_E0", "Z_HOLE_END", "Z_HUB0"]


def add_spreadsheet_rgb(doc):
    try:
        sheet = doc.addObject("Spreadsheet::Sheet", "Parametrar")
    except Exception:
        return
    sheet.set("A1", "Parameter"); sheet.set("B1", "Värde (mm)")
    for i, n in enumerate(PARAM_NAMES, start=2):
        sheet.set(f"A{i}", n); sheet.set(f"B{i}", str(globals()[n]))


def placed_lying(shape):
    """Kropp A lying on a hex flat (axis along Y), centred on the plate."""
    s = shape.copy()
    s.rotate(Vector(0, 0, 0), Vector(1, 0, 0), 90)   # y -> z: flat y=-15 becomes the bottom
    b = mesh_bbox(s)
    s.translate(Vector(-(b.XMin + b.XMax) / 2, -(b.YMin + b.YMax) / 2, -b.ZMin))
    return s


# ---------------------------------------------------------------------------
# v3: minimum-wall checks (2D, per z band) — asserted, written to build_report
# ---------------------------------------------------------------------------
def _crect_pts(w, h, ch, cx=0.0, cy=0.0):
    a, b = w / 2, h / 2
    return [(cx + x, cy + y) for x, y in [(a - ch, -b), (a, -b + ch), (a, b - ch), (a - ch, b), (-a + ch, b), (-a, b - ch), (-a, -b + ch), (-a + ch, -b)]]


def _box_pts(x0, x1, y0, y1):
    return [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]


def _seg_dist(p, a, b):
    ax, ay = a; bx, by = b; px, py = p
    dx, dy = bx - ax, by - ay
    t = max(0.0, min(1.0, ((px - ax) * dx + (py - ay) * dy) / (dx * dx + dy * dy)))
    return math.hypot(px - ax - t * dx, py - ay - t * dy)


def _inside(p, poly):
    # convex polygon, either winding
    sgn = 0
    for i in range(len(poly)):
        ax, ay = poly[i]; bx, by = poly[(i + 1) % len(poly)]
        c = (bx - ax) * (p[1] - ay) - (by - ay) * (p[0] - ax)
        if abs(c) < 1e-12:
            continue
        if sgn == 0:
            sgn = 1 if c > 0 else -1
        elif (c > 0) != (sgn > 0):
            return False
    return True


def poly_circle_gap(poly, c, r):
    """Wall between a convex polygon hole and a circular hole (negative = they merge)."""
    if _inside(c, poly):
        return -r
    return min(_seg_dist(c, poly[i], poly[(i + 1) % len(poly)]) for i in range(len(poly))) - r


def poly_poly_gap(p1, p2):
    d = min(min(_seg_dist(v, p2[i], p2[(i + 1) % len(p2)]) for i in range(len(p2)) for v in p1),
            min(_seg_dist(v, p1[i], p1[(i + 1) % len(p1)]) for i in range(len(p1)) for v in p2))
    if any(_inside(v, p2) for v in p1) or any(_inside(v, p1) for v in p2):
        return -d
    return d


def circle_wall_to_od(poly_or_circle, R):
    """Wall from a feature to an outer cylinder of radius R."""
    if isinstance(poly_or_circle, tuple) and len(poly_or_circle) == 3:
        x, y, r = poly_or_circle
        return R - math.hypot(x, y) - r
    return R - max(math.hypot(x, y) for x, y in poly_or_circle)


def hex_wall(feature, af=AF):
    """Wall from a feature to the outside of a hex prism AF (vertices on x, flats at y=±af/2)."""
    worst = 1e9
    for k in range(6):
        a = math.radians(90 + 60 * k)
        nx, ny = math.cos(a), math.sin(a)
        if isinstance(feature, tuple) and len(feature) == 3:
            x, y, r = feature
            m = x * nx + y * ny + r
        else:
            m = max(x * nx + y * ny for x, y in feature)
        worst = min(worst, af / 2 - m)
    return worst


def wall_checks():
    R = FERRULE_OD / 2
    pocket = _crect_pts(POCKET_X, POCKET_Y, POCKET_CH, PCX, PCY)
    mouth = _crect_pts(POCKET_X + 2 * POCKET_MOUTH_CH, POCKET_Y + 2 * POCKET_MOUTH_CH, POCKET_CH, PCX, PCY)
    z_cb0 = Z_BULK1 - SCREW_HEAD_H - SCREW_HEAD_SINK
    sock = _crect_pts(ENC_SOCK, ENC_SOCK, ENC_SOCK_CH)
    rows = []   # (name, value, min, structural)
    if PLAN_B:
        rows.append(("Hylsa: encoderhylsa 13,3 -> ringkanal", poly_poly_gap(sock, _box_pts(-CHASE_X / 2, CHASE_X / 2, CHASE_Y0, CHASE_Y1)), WIRE_MIN))
    # v4: LED top vs eraser collar when the eraser is pressed 0.5 mm (min 0.3), LED corner radius vs collar IR
    led_top = Z_RING0 + RING_T + LED_H
    rows.append((f"LED-topp -> krage, axiellt vid nedtryckt sudd (LED r {LED_R})", Z_E0 - 0.5 - led_top, 0.3))
    rows.append(("Hylsa: ficka -> OD", circle_wall_to_od(pocket, R), WIRE_MIN))
    rows.append(("Hylsa: fickans mynningsfas 0,2 -> OD (z 450,0–450,2)", circle_wall_to_od(mouth, R), 1.0))
    for sx in (-1, 1):
        rows.append((f"Hylsa: ficka -> skruvhål Ø{SCREW_CLEAR_D:.1f} x={sx * SCREW_R:+.1f}",
                     poly_circle_gap(pocket, (sx * SCREW_R, 0), SCREW_CLEAR_D / 2), WIRE_MIN))
        if z_cb0 < Z_BULK0:   # counterbore reaches down into the pocket height band
            band_poly = sock if (PLAN_B and z_cb0 >= Z_BULK0 - ENC_SOCK_H) else pocket
            nm = "encoderhylsa" if band_poly is sock else "ficka"
            rows.append((f"Hylsa: {nm} -> försänkning Ø{SCREW_HEAD_D:.1f} x={sx * SCREW_R:+.1f} (z {z_cb0:.1f}–{Z_BULK0:.1f})",
                         poly_circle_gap(band_poly, (sx * SCREW_R, 0), SCREW_HEAD_D / 2), WIRE_MIN))
    rows.append(("Hylsa: försänkning -> OD", circle_wall_to_od((SCREW_R, 0, SCREW_HEAD_D / 2), R), WIRE_MIN))
    rows.append(("Hylsa: ringkanal -> OD", circle_wall_to_od(_box_pts(-CHASE_X / 2, CHASE_X / 2, CHASE_Y0, CHASE_Y1), R), WIRE_MIN))
    rows.append(("Hylsa: ringurtag -> OD", R - RING_RECESS_D / 2, WIRE_MIN))
    rows.append(("Hylsa: ljusläpp (ej bärande, godkänd 1,1)", R - LIP_IR, 1.0))
    rows.append(("Sudd: krage", COLLAR_OR - COLLAR_IR, WIRE_MIN))
    rows.append(("Sudd: krage -> läpp, radiellt spel", LIP_IR - COLLAR_OR, 0.5))
    rows.append(("Sudd: vägg", ERASER_WALL, WIRE_MIN))
    # Kropp B top / bay
    zf = Z_TOP_B - BAY_DEPTH
    esp = _box_pts(ESP_SLOT_X0, ESP_SLOT_X1, -ESP_SLOT_W / 2, ESP_SLOT_W / 2)
    capc = (CAP_X, CAP_Y, CAP_POCKET_D / 2)
    d41 = (D4001_X, D4001_Y, D4001_POCKET_D / 2)
    ch = (0.0, 0.0, CH_D / 2)
    manif = _crect_pts(BOSS_X - 2 * BOSS_WALL, BOSS_Y - 2 * BOSS_WALL, POCKET_CH, PCX, PCY)
    for sx in (-1, 1):
        ins = (sx * SCREW_R, 0.0, INSERT_HOLE_D / 2)
        rows.append((f"Kropp B: insats x={sx * SCREW_R:+.1f} -> hexsida", hex_wall(ins), WIRE_MIN))
        rows.append((f"Kropp B: insats x={sx * SCREW_R:+.1f} -> toppfacket", poly_circle_gap(manif, ins[:2], ins[2]), WIRE_MIN))
        rows.append((f"Kropp B: insats x={sx * SCREW_R:+.1f} -> ESP-spår", poly_circle_gap(esp, ins[:2], ins[2]), WIRE_MIN))
    rows.append(("Kropp B: ESP-spår -> hexsida", hex_wall(esp), WIRE_MIN))
    rows.append(("Kropp B: kondensatorficka -> hexsida", hex_wall(capc), WIRE_MIN))
    rows.append(("Kropp B: 1N4001-ficka -> hexsida", hex_wall(d41), WIRE_MIN))
    rows.append(("Kropp B: toppfack -> hexsida", hex_wall(manif), WIRE_MIN))
    rows.append(("Kropp B: kondensatorficka -> ESP-spår", poly_circle_gap(esp, capc[:2], capc[2]), WIRE_MIN))
    rows.append(("Kropp B: 1N4001-ficka -> ESP-spår", poly_circle_gap(esp, d41[:2], d41[2]), WIRE_MIN))
    rows.append(("Kropp B: 1N4001-ficka -> kondensatorficka", math.hypot(D4001_X - CAP_X, D4001_Y - CAP_Y) - d41[2] - capc[2], WIRE_MIN))
    rows.append(("Kropp B: 1N4001-ficka -> Ø9-kanal", math.hypot(D4001_X, D4001_Y) - d41[2] - ch[2], WIRE_MIN))
    rows.append(("Kropp B: buntbandsficka -> hexsida", hex_wall((0, 0, TIE_D / 2)), WIRE_MIN))
    rows.append(("Kropp A/B: hexhål 17,2 -> hexsida", (AF - SNAP_AF_FEMALE) / 2, WIRE_MIN))
    rows.append(("Koppling: Ø9-kanal (droppform) -> hexsida", SNAP_AF_MALE / 2 - (CH_D / 2 + 0.7), WIRE_MIN))
    fails = [r for r in rows if r[1] < r[2] - 1e-6]
    return rows, fails


def main():
    print("Lysande blyertspenna — RGB v4 build")
    wrows, wfails = wall_checks()
    for n, v, m in wrows:
        print(f"  WALL {n}: {v:.2f} (min {m:.2f}){'  <-- FAIL' if v < m - 1e-6 else ''}")
    assert not wfails, "minimum wall violated: " + "; ".join(f"{n}={v:.2f}<{m}" for n, v, m in wfails) + \
        " — check ENC_OFFSET_X/Y (plan B: bare EC11, see README)"
    doc = App.newDocument("PennaRGBv4")
    channel = build_channel_cutter(0.0, Z_TOP_B + 2.0)
    spets = build_spets(channel)
    kropp_a = build_kropp_a(channel)
    kropp_b = build_kropp_b_rgb(channel)
    hylsa = build_hylsa_rgb()
    sudd = build_sudd_rgb()
    refl = build_reflector()
    refs = ref_parts()
    koppling = build_koppling()

    parts = {"spets": spets, "kropp_a": kropp_a, "koppling": koppling, "kropp_b": kropp_b, "hylsa": hylsa, "sudd": sudd, "reflektor": refl}
    colors = {"spets": (0.12, 0.12, 0.12), "kropp_a": (0.91, 0.76, 0.0), "kropp_b": (0.91, 0.76, 0.0),
              "koppling": (0.91, 0.76, 0.0), "hylsa": (0.15, 0.15, 0.15), "sudd": (0.95, 0.95, 0.92), "reflektor": (1, 1, 1)}
    for n, sh in parts.items():
        add_part(doc, sh, n, colors[n], 40 if n == "sudd" else 0)
    for n, sh in refs.items():
        add_part(doc, sh, n, (0.2, 0.4, 0.8))
    add_spreadsheet_rgb(doc)
    doc.recompute()
    doc.saveAs(os.path.join(OUT, "penna_rgb_v4_1.FCStd"))

    for n, sh in parts.items():
        export_stl(sh, os.path.join(ASM, f"{n}.stl"))
        sh.exportStep(os.path.join(OUT, f"{n}.step"))
    for n, sh in refs.items():
        export_stl(sh, os.path.join(REF, f"{n}.stl"))
    Part.Compound(list(parts.values())).exportStep(os.path.join(OUT, "penna_rgb_v4_1_assembly.step"))
    Part.Compound(list(parts.values()) + list(refs.values())).exportStep(
        os.path.join(OUT, "penna_rgb_v4_1_assembly_med_elektronik.step"))

    print_shapes = {
        "spets": placed(spets),
        "kropp_a": placed(kropp_a, rotate180x=True),   # v3: stående på B-änden (hålet ner), vågen upp, brim 4–5
        "koppling": placed_lying(koppling),            # v3: liggande på en platt sida, droppkanalen uppåt
        "kropp_b": placed(kropp_b),                # stående + brim 4–5
        "hylsa": placed(hylsa),
        "sudd": placed(sudd, rotate180x=True),
        "reflektor": placed(refl),
    }
    # insert modifier (5 walls) in Kropp B print coordinates
    shift = -mesh_bbox(kropp_b).ZMin
    mod = merge([cyl_at(8.0, sx * SCREW_R, 0, Z_TOP_B - INSERT_DEPTH - 2.0, Z_TOP_B + 0.5) for sx in (-1, 1)])
    mod.translate(Vector(0, 0, shift))
    export_stl(mod, os.path.join(STL, "kropp_b_modifierare_inserts.stl"))

    # test pieces
    for i, (d, fr) in enumerate(TEST_HUBS, start=1):
        export_stl(build_test_hub(d, fr, i), os.path.join(TEST, f"provnav_{i}_D{d:.1f}_plan{fr:.2f}.stl"))
    export_stl(build_shims(), os.path.join(TEST, "schims_1.25-2.75mm.stl"))
    export_stl(build_tip_gauge(), os.path.join(TEST, "spetshalsmall_3.5-5.5.stl"))

    with open(os.path.join(OUT, "build_report.txt"), "w", encoding="utf-8") as fh:
        fh.write("Lysande blyertspenna RGB v4 — build report\n")
        for k in PARAM_NAMES + ["Z_RING0", "Z_BULK0", "Z_PCB0", "Z_SHAFT_TIP"]:
            fh.write(f"{k}={globals()[k]}\n")
        fh.write("\n# Minsta gods (assert: alla >= min, annars stoppar bygget)\n")
        for n, v, m in wrows:
            fh.write(f"WALL {n}: {v:.2f} mm (min {m:.2f}) {'OK' if v >= m - 1e-6 else 'FAIL'}\n")
        fh.write("\n")
        for n, sh in print_shapes.items():
            export_stl(sh, os.path.join(STL, f"{n}.stl"))
            b = sh.BoundBox
            fh.write(f"PRINT {n} {b.XLength:.2f} x {b.YLength:.2f} x {b.ZLength:.2f} vol={sh.Volume:.1f}\n")
        for n, sh in parts.items():
            b = sh.BoundBox
            fh.write(f"ASM {n} z={b.ZMin:.2f}..{b.ZMax:.2f} vol={sh.Volume:.1f}\n")
        allp = dict(parts); allp.update(refs)
        names = list(allp)
        for i in range(len(names)):
            for j in range(i + 1, len(names)):
                a, b2 = allp[names[i]], allp[names[j]]
                if not a.BoundBox.intersect(b2.BoundBox):
                    continue
                v = a.common(b2).Volume
                if v > 0.01:
                    fh.write(f"INTERFERENCE {names[i]} x {names[j]} = {v:.3f} mm3\n")
    print("Build complete.")


try:
    main()
except Exception:
    traceback.print_exc()
    sys.exit(1)
