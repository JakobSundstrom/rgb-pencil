#!/usr/bin/env freecadcmd
"""
Build the 3D-printable light-up pencil (lysande blyertspenna) as
solid FreeCAD geometry, STLs in print orientation, and a .FCStd.

RGB v2 (after Rättaren review): 35 mm black ferrule with EC11/KY-040 encoder + WS2812 ring,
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

OUT = str(Path(__file__).resolve().parents[1] / "cad_rgb_v2")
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
CABLE_D = 4.0      # [ANTAGANDE] InLine DC-kabel, MÄT med skjutmått!
TIP_CLEAR = 0.25   # 0.2–0.3 mm över uppmätt kabeldiameter
TIP_INNER = CABLE_D + TIP_CLEAR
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
def build_channel_cutter(z0: float, z1: float) -> Part.Shape:
    """Ø5.2 grip + flare + Ø9 through-channel, slightly over-long for clean booleans."""
    grip = cyl(TIP_INNER, z0 - 1.0, GRIP_LEN + 0.2)
    flare = frustum(TIP_INNER / 2.0, CH_D / 2.0, GRIP_LEN, GRIP_LEN + FLARE_LEN)
    through = cyl(CH_D, GRIP_LEN + FLARE_LEN - 0.2, z1 + 1.0)
    # small entry chamfer at the tip hole (0.4 mm)
    entry = frustum(TIP_INNER / 2.0 + 0.45, TIP_INNER / 2.0, -0.5, 0.45)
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

    # Male hex snap tenon
    tenon = hex_prism(SNAP_AF_MALE, Z_JOIN - 0.2, Z_JOIN + SNAP_MALE_LEN)
    body = body.fuse(tenon)

    # v2: no snap bead — the A/B joint is glued

    # Light chamfer on the tenon tip (cut a 1 mm 45° bevel via a hex cone approximation)
    # Use a slightly smaller hex as the end, fused with a short loft
    # Skip if it risks breaking the solid; a 0.8 mm cylindrical-style cut:
    try:
        tip_cut = hex_prism(SNAP_AF_MALE + 2.0, Z_JOIN + SNAP_MALE_LEN - 0.9, Z_JOIN + SNAP_MALE_LEN + 1.0)
        tip_keep = hex_prism(SNAP_AF_MALE - 1.8, Z_JOIN + SNAP_MALE_LEN - 0.9, Z_JOIN + SNAP_MALE_LEN + 1.0)
        # loft between full hex at -0.9 and reduced at the end
        w0 = hex_wire(SNAP_AF_MALE, Z_JOIN + SNAP_MALE_LEN - 0.9)
        w1 = hex_wire(SNAP_AF_MALE - 1.8, Z_JOIN + SNAP_MALE_LEN)
        chamfer_keep = Part.makeLoft([w0, w1], True, True, False)
        body = body.cut(tip_cut.cut(chamfer_keep))
    except Exception as exc:
        print(f"  tenon chamfer skipped: {exc}")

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
COLLAR_OR = LIP_IR - SLIP        # 16.2 eraser collar into the lip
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
RING_RECESS_H = RING_T + 0.2            # 1.8
REFL_OD, REFL_ID, REFL_T, REFL_HOLE = 28.0, 12.0, 1.2, 5.6   # white reflector washer (optional)

# KY-040 (GERUI B0DH2HB9HD) — board ~26.2 x 19.3 [KÄLLA], header DESOLDERED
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
BUSH_HOLE_D = BUSH_D + 2 * SLIP  # 7.4
LUG_HOLE = True                  # optional hole for the encoder locating lug
LUG_W, LUG_L = 1.5, 2.5          # radial x tangential
LUG_R = 6.75                     # centre radius (MEASURE) at -Y
WASHER_T, NUT_T = 0.5, 2.0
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
SCREW_R = 13.0
SCREW_CLEAR_D = 2.5 + 2 * SLIP   # 2.9
SCREW_HEAD_D = 5.0
SCREW_HEAD_H = 2.5               # DIN 912 M2.5: head Ø4.5 x 2.5
SCREW_LEN = 20.0
INSERT_OD, INSERT_L = 3.5, 5.0   # M2.5x5x3.5
INSERT_HOLE_D = INSERT_OD - 0.2  # 3.3
INSERT_DEPTH = INSERT_L + 1.5    # 6.5

# Boss on Kropp B = pocket - 0.4 (0.2/side), same corner chamfer
BOSS_X, BOSS_Y = POCKET_X - 2 * SLIP, POCKET_Y - 2 * SLIP   # 19.6 x 26.6
BOSS_WALL, BOSS_H = 1.2, 2.0

# Electronics bay in Kropp B
BAY_TOP_DEPTH = 6.0
BAY_DEPTH = 26.0                 # floor at z 424
ESP_W, ESP_L = 18.0, 22.52
ESP_SLOT_X0, ESP_SLOT_X1 = -7.5, -1.0     # 6.5 wide (moved +1 mm for USB-C)
ESP_SLOT_W = 18.8
CAP_D, CAP_L = 6.3, 11.0         # 100 uF 35 V (Jakob has these), 2 stacked
CAP_POCKET_D = 6.6
CAP_X, CAP_Y = 4.4, -5.6
COMP_X0, COMP_X1, COMP_Y0, COMP_Y1 = 0.8, 8.2, -1.6, 10.4   # 74AHCT125 DIP-14 + 1N5819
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
SHIMS = [0.5, 1.0, 1.5, 2.0, 2.5, 3.0]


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

    # Female hex socket
    socket = hex_prism(SNAP_AF_FEMALE, Z_JOIN - 0.5, Z_JOIN + SNAP_FEMALE_DEPTH)
    body = body.cut(socket)

    # Mouth chamfer (1 mm)
    try:
        w0 = hex_wire(SNAP_AF_FEMALE, Z_JOIN)
        w1 = hex_wire(SNAP_AF_FEMALE + 2.0, Z_JOIN - 0.02)
        w2 = hex_wire(SNAP_AF_FEMALE + 2.0, Z_JOIN - 1.0)
        # Actually cut a chamfer opening: larger hex at the mouth tapering to the socket
        w_out0 = hex_wire(SNAP_AF_FEMALE + 2.0, Z_JOIN - 0.5)
        w_out1 = hex_wire(SNAP_AF_FEMALE + 2.0, Z_JOIN + 1.0)
        w_in0 = hex_wire(SNAP_AF_FEMALE + 2.0, Z_JOIN - 0.5)
        # simpler: loft from AF+2 at z=JOIN to AF_female at z=JOIN+1, cut that from a short plug? 
        # Cut = hex(AF_female+2, JOIN-0.5, JOIN+1) minus loft(large at JOIN, female at JOIN+1)
        plug = hex_prism(SNAP_AF_FEMALE + 2.2, Z_JOIN - 0.5, Z_JOIN + 1.0)
        keep = Part.makeLoft(
            [hex_wire(SNAP_AF_FEMALE + 2.2, Z_JOIN - 0.05), hex_wire(SNAP_AF_FEMALE, Z_JOIN + 1.0)],
            True,
            True,
            False,
        )
        body = body.cut(plug.cut(keep))
    except Exception as exc:
        print(f"  socket chamfer skipped: {exc}")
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
    comp = box(COMP_X0, COMP_X1, COMP_Y0, COMP_Y1, zf, Z_TOP_B + 1)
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
        f = f.cut(cyl_at(SCREW_HEAD_D, sx * SCREW_R, 0, Z_BULK1 - SCREW_HEAD_H - 0.2, Z_F1 + 1))
    # cosmetic rings ONLY above the pocket (bulkhead / recess height), 0.25 deep
    for zc in (Z_BULK0 + 1.0, Z_F1 - 0.9):
        f = f.cut(cyl(FERRULE_OD + 2.0, zc - 0.3, zc + 0.3).cut(cyl(FERRULE_OD - 0.5, zc - 0.4, zc + 0.4)))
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
    rf = cyl(REFL_OD, z0, z0 + REFL_T).cut(cyl(REFL_ID, z0 - 1, z0 + REFL_T + 1))
    rr = (RING_OD + RING_ID) / 4
    for k in range(8):
        a = 45 * k + 22.5
        s = box(-REFL_HOLE / 2, REFL_HOLE / 2, -REFL_HOLE / 2, REFL_HOLE / 2, z0 - 1, z0 + REFL_T + 1)
        s.rotate(Vector(0, 0, 0), Vector(0, 0, 1), a)
        s.translate(Vector(rr * math.cos(math.radians(a)), rr * math.sin(math.radians(a)), 0))
        rf = rf.cut(s)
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
    refs["ref_encoder"] = merge([pcb, body, bush, shaft])
    nut = Part.Face(hex_wire(9.5, Z_BULK1 + WASHER_T)).extrude(Vector(0, 0, NUT_T)).cut(cyl(BUSH_D, Z_BULK1, Z_BULK1 + 3))
    washer = cyl(10.0, Z_BULK1, Z_BULK1 + WASHER_T).cut(cyl(BUSH_D, Z_BULK1 - 1, Z_BULK1 + 1))
    refs["ref_mutter_m7"] = merge([nut, washer])
    ring = cyl(RING_OD, Z_RING0, Z_RING0 + RING_T).cut(cyl(RING_ID, Z_RING0 - 1, Z_RING0 + 3))
    leds = []
    rr = (RING_OD + RING_ID) / 4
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
    dip = merge([box(COMP_X0 + 0.3, COMP_X0 + 3.6, 4.4 - 3.2, 4.4 + 3.2, zb, zb + 19.3),
                 box(COMP_X0 + 3.6, COMP_X0 + 6.8, 4.4 - 3.9, 4.4 - 3.4, zb + 1, zb + 18),
                 box(COMP_X0 + 3.6, COMP_X0 + 6.8, 4.4 + 3.4, 4.4 + 3.9, zb + 1, zb + 18)])
    refs["ref_74ahct125"] = dip
    screws = []
    for sx in (-1, 1):
        zh = Z_BULK1 - SCREW_HEAD_H - 0.2
        screws.append(cyl_at(4.5, sx * SCREW_R, 0, zh, zh + SCREW_HEAD_H))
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


PARAM_NAMES = ["CABLE_D", "TIP_CLEAR", "TIP_INNER", "L_SNAP", "SNAP_AF_MALE", "SNAP_AF_FEMALE", "POCKET_X", "POCKET_Y",
               "POCKET_CH", "ENC_OFFSET_X", "ENC_OFFSET_Y", "BUSH_L", "SHAFT_L", "BOSS_X", "BOSS_Y", "ESP_SLOT_X0",
               "ESP_SLOT_X1", "ESP_SLOT_W", "CAP_POCKET_D", "HOLE_D", "FLAT_R", "HOLE_EXTRA", "SHIM_NOM",
               "INSERT_HOLE_D", "INSERT_DEPTH", "SCREW_LEN", "Z_LIP", "Z_E_SH", "Z_E0", "Z_HOLE_END", "Z_HUB0"]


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


def main():
    print("Lysande blyertspenna — RGB v2 build")
    doc = App.newDocument("PennaRGBv2")
    channel = build_channel_cutter(0.0, Z_TOP_B + 2.0)
    spets = build_spets(channel)
    kropp_a = build_kropp_a(channel)
    kropp_b = build_kropp_b_rgb(channel)
    hylsa = build_hylsa_rgb()
    sudd = build_sudd_rgb()
    refl = build_reflector()
    refs = ref_parts()

    parts = {"spets": spets, "kropp_a": kropp_a, "kropp_b": kropp_b, "hylsa": hylsa, "sudd": sudd, "reflektor": refl}
    colors = {"spets": (0.12, 0.12, 0.12), "kropp_a": (0.91, 0.76, 0.0), "kropp_b": (0.91, 0.76, 0.0),
              "hylsa": (0.15, 0.15, 0.15), "sudd": (0.95, 0.95, 0.92), "reflektor": (1, 1, 1)}
    for n, sh in parts.items():
        add_part(doc, sh, n, colors[n], 40 if n == "sudd" else 0)
    for n, sh in refs.items():
        add_part(doc, sh, n, (0.2, 0.4, 0.8))
    add_spreadsheet_rgb(doc)
    doc.recompute()
    doc.saveAs(os.path.join(OUT, "penna_rgb_v2.FCStd"))

    for n, sh in parts.items():
        export_stl(sh, os.path.join(ASM, f"{n}.stl"))
        sh.exportStep(os.path.join(OUT, f"{n}.step"))
    for n, sh in refs.items():
        export_stl(sh, os.path.join(REF, f"{n}.stl"))
    Part.Compound(list(parts.values())).exportStep(os.path.join(OUT, "penna_rgb_v2_assembly.step"))
    Part.Compound(list(parts.values()) + list(refs.values())).exportStep(
        os.path.join(OUT, "penna_rgb_v2_assembly_med_elektronik.step"))

    print_shapes = {
        "spets": placed(spets),
        "kropp_a": placed_lying(kropp_a),          # REKOMMENDERAD: liggande
        "kropp_a_staende": placed(kropp_a),        # alternativ: stående + brim 8–10 + stöd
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
    export_stl(build_shims(), os.path.join(TEST, "schims_0.5-3.0mm.stl"))
    export_stl(build_tip_gauge(), os.path.join(TEST, "spetshalsmall_3.5-5.5.stl"))

    with open(os.path.join(OUT, "build_report.txt"), "w", encoding="utf-8") as fh:
        fh.write("Lysande blyertspenna RGB v2 — build report\n")
        for k in PARAM_NAMES + ["Z_RING0", "Z_BULK0", "Z_PCB0", "Z_SHAFT_TIP"]:
            fh.write(f"{k}={globals()[k]}\n")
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
