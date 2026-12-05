#!/usr/bin/env freecadcmd
"""
Build the 3D-printable light-up pencil (lysande blyertspenna) as
solid FreeCAD geometry, STLs in print orientation, and a .FCStd.

RGB version: 35 mm black ferrule with EC11/KY-040 encoder + WS2812 ring,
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

OUT = str(Path(__file__).resolve().parents[1] / "cad_rgb")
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
L_SNAP = 15.0
L_TOTAL = 500.0

AF = 30.0
R_CORNER = AF / math.sqrt(3)  # 17.320508...
TIP_OUTER = 14.0
TIP_INNER = 5.2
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
SNAP_AF_MALE = SNAP_AF_NOM - 2.0 * SLIP  # 16.6
SNAP_AF_FEMALE = SNAP_AF_NOM + 2.0 * SLIP  # 17.4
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

    # Snap bead: circular half-round on the flats (crest = r_flat + BEAD_H)
    r_flat_male = SNAP_AF_MALE / 2.0
    z_bead = Z_JOIN + BEAD_Z_FROM_SHOULDER
    bead = revolve_circle(r_flat_male, z_bead, BEAD_H)
    body = body.fuse(bead)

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
# RGB VERSION — new parameters (all mm, global Z: tip = 0, eraser top = 500)
# ===========================================================================
REF = os.path.join(OUT, "referens")
os.makedirs(REF, exist_ok=True)

Z_TOP_B = Z_NECK                # 450: top face of Kropp B = bottom of ferrule
Z_F1 = 470.0                    # ferrule top (visible ferrule 450..470 = 20 mm)
ERASER_GAP = 1.0                # axial gap ferrule -> eraser (button travel ~0.5)
Z_E0 = Z_F1 + ERASER_GAP        # 471: eraser bottom
Z_E1 = L_TOTAL                  # 500: eraser top

FERRULE_OD = 35.0               # ~ hex corners 34.64
ERASER_OD = 35.0
ERASER_WALL = 1.6               # translucent white: 1.2–2 mm diffuses well
ERASER_TOP = 2.0
ERASER_CHAMFER = 1.5            # top edge bevel (prints on the bed, no support)

# --- LED ring: CUQI WS2812 8-LED ring
RING_OD = 30.0
RING_ID = 15.0
RING_T = 1.6
LED_H = 1.6
RING_RECESS_D = RING_OD + 2 * SLIP          # 30.4
RING_RECESS_H = RING_T + 0.2                # 1.8

# --- Encoder module: KY-040 (GERUI, B0DH2HB9HD) — board 26 x 19, EC11 encoder
ENC_PCB_X = 19.0                # short side (along X)
ENC_PCB_Y = 26.0                # long side (along Y)  (header pins removed/bent down)
ENC_PCB_T = 1.6
ENC_BODY = 12.5                 # EC11 body square
ENC_BODY_H = 6.5                # body height above PCB
BUSH_D = 7.0                    # M7x0.75 bushing
BUSH_L = 7.0                    # bushing length above body (5–7 typical)
SHAFT_D = 6.0                   # D-shaft
SHAFT_FLAT = 4.5                # across flat
SHAFT_L = 20.0                  # shaft length from body top (measure! 15/20 exist)
FLAT_LEN = 7.0                  # D-flat engaged in the eraser
POCKET_X = ENC_PCB_X + 2 * SLIP   # 19.4
POCKET_Y = ENC_PCB_Y + 2 * SLIP   # 26.4
BULK_T = 2.0                    # bulkhead under the ring (bushing passes through)
BUSH_HOLE_D = BUSH_D + 2 * SLIP   # 7.4

Z_RING0 = Z_F1 - RING_RECESS_H          # 468.2 ring sits here
Z_BULK1 = Z_RING0                       # bulkhead top
Z_BULK0 = Z_BULK1 - BULK_T              # 466.2 bulkhead bottom = encoder body top
Z_PCB1 = Z_BULK0 - ENC_BODY_H           # 459.7
Z_PCB0 = Z_PCB1 - ENC_PCB_T             # 458.1
Z_SHAFT_TIP = Z_BULK0 + SHAFT_L         # 486.2

# Wire chase (ring wires down past the encoder PCB edge)
CHASE_X = 5.0
CHASE_Y0, CHASE_Y1 = 12.2, 15.0
CHASE_Z0 = Z_PCB0 - 2.5

# --- Ferrule -> Kropp B: 2 x M2.5 screws from the top (hidden under the LED ring)
SCREW_R = 13.0                  # at (+-13, 0) — toward the hex vertices
SCREW_CLEAR_D = 2.5 + 2 * SLIP  # 2.9
SCREW_HEAD_D = 4.5 + 2 * 0.25   # 5.0 counterbore (DIN 912 / ISO 7380 head 4.5)
SCREW_HEAD_H = 2.5
INSERT_OD = 3.5                 # Jakob's M2.5x5x3.5 heat-set insert
INSERT_L = 5.0
INSERT_HOLE_D = INSERT_OD - 0.2 # 3.3
INSERT_DEPTH = INSERT_L + 1.5   # 6.5 (>= L + 0.5, room for the screw tip)
SCREW_LEN = 20.0                # M2.5x20 (18 = minimum)

# --- Alignment boss on Kropp B (into the ferrule pocket)
BOSS_X = POCKET_X - 2 * SLIP    # 19.0
BOSS_Y = POCKET_Y - 2 * SLIP    # 26.0
BOSS_WALL = 1.2
BOSS_H = 2.0

# --- Electronics bay in the top of Kropp B
BAY_TOP_DEPTH = 6.0             # open manifold for wiring
ESP_W = 18.0                    # ESP32-C3 Super Mini 22.52 x 18
ESP_L = 22.52
ESP_T = 4.8                     # PCB + parts + USB-C
ESP_SLOT_X0 = -8.0
ESP_SLOT_X1 = ESP_SLOT_X0 + ESP_T + 2 * SLIP   # 5.2 wide
BAY_DEPTH = 26.0                # slot/cap pocket depth below 450
CAP_D = 10.0                    # 1000 uF electrolytic (10x16..10x20 typical)
CAP_POCKET_D = CAP_D + 2 * 0.3
CAP_X = 3.0

# --- Eraser hub / D-hole
HUB_D = 11.0
HOLE_D = SHAFT_D - 2 * PRESS            # 5.8 press on the D-shaft
FLAT_R = SHAFT_FLAT - SHAFT_D / 2.0 - PRESS   # 1.5 - 0.1 = 1.4 from center
Z_HUB0 = Z_BULK0 + BUSH_L + 0.8 + 0.5 + 0.3   # clears bushing top + travel -> ~475.0
SLIT_W = 0.8
SLIT_LEN = 6.0


def box(x0, x1, y0, y1, z0, z1):
    return Part.makeBox(x1 - x0, y1 - y0, z1 - z0, Vector(x0, y0, z0))


def cyl_at(d, x, y, z0, z1):
    return Part.makeCylinder(d / 2.0, z1 - z0, Vector(x, y, z0), Vector(0, 0, 1))


def build_kropp_b_rgb(channel: Part.Shape) -> Part.Shape:
    print("Building Kropp B...")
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

    # Groove for the bead
    r_flat_male = SNAP_AF_MALE / 2.0
    bead_crest = r_flat_male + BEAD_H
    z_bead = Z_JOIN + BEAD_Z_FROM_SHOULDER
    groove = revolve_circle(bead_crest + GROOVE_EXTRA, z_bead, BEAD_H + GROOVE_EXTRA + 0.15)
    # The torus might not open into the hex socket if its inner radius is too large;
    # use a slightly more aggressive cutter: a disk-like revolve of a rectangle.
    # Rectangle in XZ: r from (SNAP_AF_FEMALE/2 - 0.2) to (bead_crest + GROOVE_EXTRA + BEAD_H),
    # z from z_bead - GROOVE_WIDTH/2 to z_bead + GROOVE_WIDTH/2
    r0 = SNAP_AF_FEMALE / 2.0 - 0.4
    r1 = bead_crest + GROOVE_EXTRA + 0.35
    z0, z1 = z_bead - GROOVE_WIDTH / 2.0, z_bead + GROOVE_WIDTH / 2.0
    rect = Part.makePolygon(
        [
            Vector(r0, 0, z0),
            Vector(r1, 0, z0),
            Vector(r1, 0, z1),
            Vector(r0, 0, z1),
            Vector(r0, 0, z0),
        ]
    )
    groove = Part.Face(rect).revolve(Vector(0, 0, 0), Vector(0, 0, 1), 360)
    body = body.cut(groove)
    # --- RGB top end: alignment boss (fits into the ferrule's encoder pocket)
    boss = box(-BOSS_X / 2, BOSS_X / 2, -BOSS_Y / 2, BOSS_Y / 2, Z_TOP_B - 0.2, Z_TOP_B + BOSS_H)
    try:  # 0.5 mm lead-in chamfer on the boss top
        top = Z_TOP_B + BOSS_H
        w0 = Part.makePolygon([Vector(sx * BOSS_X / 2, sy * BOSS_Y / 2, top - 0.5) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1), (-1, -1))])
        w1 = Part.makePolygon([Vector(sx * (BOSS_X / 2 - 0.5), sy * (BOSS_Y / 2 - 0.5), top) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1), (-1, -1))])
        keep = Part.makeLoft([w0, w1], True, True, False)
        boss = boss.cut(box(-20, 20, -20, 20, top - 0.5, top + 1).cut(keep))
    except Exception as exc:
        print(f"  boss chamfer skipped: {exc}")
    body = body.fuse(boss)

    # Electronics bay
    ix, iy = BOSS_X / 2 - BOSS_WALL, BOSS_Y / 2 - BOSS_WALL
    manifold = box(-ix, ix, -iy, iy, Z_TOP_B - BAY_TOP_DEPTH, Z_TOP_B + BOSS_H + 1).common(
        hex_prism(AF - 4.0, Z_TOP_B - 40, Z_TOP_B + 10))
    esp_slot = box(ESP_SLOT_X0, ESP_SLOT_X1, -(ESP_W / 2 + SLIP), ESP_W / 2 + SLIP,
                   Z_TOP_B - BAY_DEPTH, Z_TOP_B + 1)
    cap_pocket = cyl_at(CAP_POCKET_D, CAP_X, 0, Z_TOP_B - BAY_DEPTH, Z_TOP_B + 1)
    # funnel from the Ø9 channel into the bay floor (no flat ceilings -> no support)
    body = body.cut(merge([manifold, esp_slot, cap_pocket]))

    # Heat-set insert holes (M2.5) for the ferrule screws
    for sx in (-1, 1):
        body = body.cut(cyl_at(INSERT_HOLE_D, sx * SCREW_R, 0, Z_TOP_B - INSERT_DEPTH, Z_TOP_B + 1))
        # 0.4 mm lead-in
        body = body.cut(Part.makeCone(INSERT_HOLE_D / 2, INSERT_HOLE_D / 2 + 0.5, 0.5,
                                      Vector(sx * SCREW_R, 0, Z_TOP_B - 0.5), Vector(0, 0, 1)))

    body = body.cut(channel)
    return valid(body, "KroppB")


def build_hylsa_rgb() -> Part.Shape:
    print("Building Hylsa RGB (black ferrule / encoder + ring carrier)...")
    f = cyl(FERRULE_OD, Z_TOP_B, Z_F1)
    # encoder PCB pocket (open downwards), anti-rotation by its rectangular shape
    f = f.cut(box(-POCKET_X / 2, POCKET_X / 2, -POCKET_Y / 2, POCKET_Y / 2, Z_TOP_B - 1, Z_BULK0))
    # bushing hole through the bulkhead
    f = f.cut(cyl(BUSH_HOLE_D, Z_BULK0 - 1, Z_F1 + 1))
    # LED ring recess on top
    f = f.cut(cyl(RING_RECESS_D, Z_RING0, Z_F1 + 1))
    # wire chase for the ring wires (through bulkhead, down past the PCB edge)
    f = f.cut(box(-CHASE_X / 2, CHASE_X / 2, CHASE_Y0, CHASE_Y1, CHASE_Z0, Z_F1 + 1))
    # second, smaller chase on the opposite side (spare / capacitor leads)
    f = f.cut(box(-CHASE_X / 2, CHASE_X / 2, -CHASE_Y1, -CHASE_Y0, CHASE_Z0, Z_F1 + 1))
    # screws: clearance through, counterbore from the bulkhead top (hidden under the ring)
    for sx in (-1, 1):
        f = f.cut(cyl_at(SCREW_CLEAR_D, sx * SCREW_R, 0, Z_TOP_B - 1, Z_F1 + 1))
        f = f.cut(cyl_at(SCREW_HEAD_D, sx * SCREW_R, 0, Z_BULK1 - SCREW_HEAD_H - 0.2, Z_F1 + 1))
    # lead-in chamfer at the pocket mouth (bottom) 0.5 mm
    try:
        w0 = Part.makePolygon([Vector(sx * (POCKET_X / 2 + 0.5), sy * (POCKET_Y / 2 + 0.5), Z_TOP_B - 0.01) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1), (-1, -1))])
        w1 = Part.makePolygon([Vector(sx * POCKET_X / 2, sy * POCKET_Y / 2, Z_TOP_B + 0.5) for sx, sy in ((-1, -1), (1, -1), (1, 1), (-1, 1), (-1, -1))])
        f = f.cut(Part.makeLoft([w0, w1], True, True, False))
    except Exception as exc:
        print(f"  pocket chamfer skipped: {exc}")
    # cosmetic ferrule rings (shallow, 0.25 mm)
    for zc in (Z_TOP_B + 6.0, Z_TOP_B + 10.0, Z_TOP_B + 14.0):
        f = f.cut(cyl(FERRULE_OD + 2.0, zc - 0.3, zc + 0.3).cut(cyl(FERRULE_OD - 0.5, zc - 0.4, zc + 0.4)))
    return valid(f, "Hylsa")


def build_sudd_rgb() -> Part.Shape:
    print("Building Sudd RGB (white translucent, rotating)...")
    e = cyl(ERASER_OD, Z_E0, Z_E1)
    # top edge chamfer
    r = ERASER_OD / 2
    ring = cyl(ERASER_OD + 2, Z_E1 - ERASER_CHAMFER, Z_E1 + 1).cut(
        frustum(r, r - ERASER_CHAMFER - 1.0, Z_E1 - ERASER_CHAMFER, Z_E1 + 1.0))
    e = e.cut(ring)
    # hollow (diffuser shell)
    e = e.cut(cyl(ERASER_OD - 2 * ERASER_WALL, Z_E0 - 1, Z_E1 - ERASER_TOP))
    # hub hanging from the top
    hub = cyl(HUB_D, Z_HUB0, Z_E1 - ERASER_TOP + 0.5)
    # 45° gusset cone where the hub meets the roof (stronger, prints fine upside-down)
    gus = frustum(HUB_D / 2, HUB_D / 2 + 3.0, Z_E1 - ERASER_TOP - 3.0, Z_E1 - ERASER_TOP + 0.2)
    e = e.fuse(merge([hub, gus]))
    # D-hole: round part (press) + D-flat on the top FLAT_LEN
    hole = cyl(HOLE_D, Z_HUB0 - 1, Z_SHAFT_TIP)
    dpart = box(FLAT_R, 5, -5, 5, Z_SHAFT_TIP - FLAT_LEN, Z_SHAFT_TIP + 1)
    hole = hole.cut(dpart)
    lower = cyl(HOLE_D, Z_HUB0 - 1, Z_SHAFT_TIP - FLAT_LEN + 0.01)
    hole = merge([hole, lower])
    e = e.cut(hole)
    # entry chamfer
    e = e.cut(frustum(HOLE_D / 2 + 0.6, HOLE_D / 2, Z_HUB0 - 0.01, Z_HUB0 + 0.6))
    # two compliance slits (perpendicular to the flat)
    for sy in (-1, 1):
        y0 = 0 if sy > 0 else -HUB_D
        e = e.cut(box(-SLIT_W / 2, SLIT_W / 2, min(sy * 2.0, sy * HUB_D), max(sy * 2.0, sy * HUB_D),
                      Z_HUB0 - 1, Z_HUB0 + SLIT_LEN))
    return valid(e, "Sudd")


# --------------------------- reference (non-printed) parts -----------------
def ref_parts():
    refs = {}
    pcb = box(-ENC_PCB_X / 2, ENC_PCB_X / 2, -ENC_PCB_Y / 2, ENC_PCB_Y / 2, Z_PCB0, Z_PCB1)
    body = box(-ENC_BODY / 2, ENC_BODY / 2, -ENC_BODY / 2, ENC_BODY / 2, Z_PCB1, Z_BULK0)
    bush = cyl(BUSH_D, Z_BULK0, Z_BULK0 + BUSH_L)
    shaft = cyl(SHAFT_D, Z_BULK0 + BUSH_L - 0.1, Z_SHAFT_TIP).cut(
        box(SHAFT_FLAT - SHAFT_D / 2, 5, -5, 5, Z_SHAFT_TIP - FLAT_LEN - 3, Z_SHAFT_TIP + 1))
    pins = merge([cyl_at(1.0, -5 + 2.5 * i, -11.5, Z_PCB0 - 3, Z_PCB0) for i in range(5)])
    refs["ref_encoder"] = merge([pcb, body, bush, shaft, pins])
    # M7 nut + washer
    nut_face = Part.Face(hex_wire(9.5, Z_BULK1 + 0.5))
    nut = nut_face.extrude(Vector(0, 0, 2.0)).cut(cyl(BUSH_D, Z_BULK1, Z_BULK1 + 3))
    washer = cyl(10.0, Z_BULK1, Z_BULK1 + 0.5).cut(cyl(BUSH_D, Z_BULK1 - 1, Z_BULK1 + 1))
    refs["ref_mutter_m7"] = merge([nut, washer])
    ring = cyl(RING_OD, Z_RING0, Z_RING0 + RING_T).cut(cyl(RING_ID, Z_RING0 - 1, Z_RING0 + 3))
    leds = []
    for k in range(8):
        a = math.radians(45 * k + 22.5)
        rr = (RING_OD + RING_ID) / 4
        s = box(-2.5, 2.5, -2.5, 2.5, Z_RING0 + RING_T, Z_RING0 + RING_T + LED_H)
        s.rotate(Vector(0, 0, 0), Vector(0, 0, 1), 45 * k + 22.5)
        s.translate(Vector(rr * math.cos(a), rr * math.sin(a), 0))
        leds.append(s)
    refs["ref_ledring"] = merge([ring] + leds)
    zb = Z_TOP_B - BAY_DEPTH + 0.5
    esp_pcb = box(ESP_SLOT_X0 + 0.25, ESP_SLOT_X0 + 1.25, -ESP_W / 2, ESP_W / 2, zb, zb + ESP_L)
    esp_parts = box(ESP_SLOT_X0 + 1.25, ESP_SLOT_X0 + 3.0, -6, 6, zb + 3, zb + 16)
    usb = box(ESP_SLOT_X0 + 1.25, ESP_SLOT_X0 + 1.25 + 3.2, -4.5, 4.5, zb + ESP_L - 7.3, zb + ESP_L + 0.5)
    refs["ref_esp32c3"] = merge([esp_pcb, esp_parts, usb])
    refs["ref_kondensator"] = cyl_at(CAP_D, CAP_X, 0, zb, zb + 17)
    screws = []
    for sx in (-1, 1):
        zh = Z_BULK1 - SCREW_HEAD_H - 0.2
        screws.append(cyl_at(4.5, sx * SCREW_R, 0, zh, zh + SCREW_HEAD_H))
        screws.append(cyl_at(2.5, sx * SCREW_R, 0, zh - SCREW_LEN, zh))
        screws.append(cyl_at(INSERT_OD, sx * SCREW_R, 0, Z_TOP_B - INSERT_L - 0.2, Z_TOP_B - 0.2).cut(
            cyl_at(2.4, sx * SCREW_R, 0, Z_TOP_B - 5, Z_TOP_B)))
    refs["ref_skruv_insert"] = merge(screws)
    return refs


def add_spreadsheet_rgb(doc):
    try:
        sheet = doc.addObject("Spreadsheet::Sheet", "Dimensions")
    except Exception:
        return
    rows = [
        ("Parameter", "Value", "Unit", "Note"),
        ("Total length", L_TOTAL, "mm", ""),
        ("Hex AF", AF, "mm", "corners 34.64"),
        ("Tip hole", TIP_INNER, "mm", "measure cable, adjust TIP_INNER"),
        ("Channel", CH_D, "mm", ""),
        ("Ferrule OD", FERRULE_OD, "mm", "z 450..470"),
        ("Eraser OD", ERASER_OD, "mm", "z 471..500, white translucent"),
        ("Eraser gap", ERASER_GAP, "mm", "button travel ~0.5"),
        ("Encoder pocket", f"{POCKET_X} x {POCKET_Y}", "mm", "KY-040 19x26 +0.2/side"),
        ("Bulkhead", BULK_T, "mm", "M7 bushing through Ø7.4"),
        ("Ring recess", f"Ø{RING_RECESS_D} x {RING_RECESS_H}", "mm", "ring Ø30/Ø15 x1.6"),
        ("Shaft length", SHAFT_L, "mm", "from encoder body top - measure"),
        ("D-hole", f"Ø{HOLE_D}, flat {FLAT_R} from c.", "mm", "press 0.1/side"),
        ("Boss", f"{BOSS_X} x {BOSS_Y} x {BOSS_H}", "mm", "slip 0.2/side in pocket"),
        ("Screws", f"2x M2.5x{SCREW_LEN:.0f}", "", "at x=±13, under LED ring"),
        ("Inserts", "2x M2.5x5x3.5", "", "in Kropp B top"),
        ("Insert hole", f"Ø{INSERT_HOLE_D} x {INSERT_DEPTH}", "mm", "M2.5 heat-set"),
        ("ESP32 slot", f"{ESP_SLOT_X1-ESP_SLOT_X0:.1f} x {ESP_W+2*SLIP} x {BAY_DEPTH}", "mm", ""),
        ("Cap pocket", f"Ø{CAP_POCKET_D} x {BAY_DEPTH}", "mm", "1000 uF Ø10"),
    ]
    for i, row in enumerate(rows, start=1):
        for c, v in zip("ABCD", row):
            sheet.set(f"{c}{i}", str(v))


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


def main():
    print("Lysande blyertspenna — RGB build")
    doc = App.newDocument("PennaRGB")
    channel = build_channel_cutter(0.0, Z_TOP_B + 2.0)
    spets = build_spets(channel)
    kropp_a = build_kropp_a(channel)
    kropp_b = build_kropp_b_rgb(channel)
    hylsa = build_hylsa_rgb()
    sudd = build_sudd_rgb()
    refs = ref_parts()

    parts = {"spets": spets, "kropp_a": kropp_a, "kropp_b": kropp_b, "hylsa": hylsa, "sudd": sudd}
    colors = {"spets": (0.12, 0.12, 0.12), "kropp_a": (0.91, 0.76, 0.0), "kropp_b": (0.91, 0.76, 0.0),
              "hylsa": (0.15, 0.15, 0.15), "sudd": (0.95, 0.95, 0.92)}
    labels = {"spets": "Spets", "kropp_a": "KroppA", "kropp_b": "KroppB", "hylsa": "Hylsa", "sudd": "Sudd"}
    for n, sh in parts.items():
        add_part(doc, sh, labels[n], colors[n], 40 if n == "sudd" else 0)
    for n, sh in refs.items():
        add_part(doc, sh, n, (0.2, 0.4, 0.8))
    add_spreadsheet_rgb(doc)
    doc.recompute()
    doc.saveAs(os.path.join(OUT, "penna_rgb.FCStd"))

    for n, sh in parts.items():
        export_stl(sh, os.path.join(ASM, f"{n}.stl"))
        sh.exportStep(os.path.join(OUT, f"{n}.step"))
    for n, sh in refs.items():
        export_stl(sh, os.path.join(REF, f"{n}.stl"))
    Part.Compound(list(parts.values())).exportStep(os.path.join(OUT, "penna_rgb_assembly.step"))
    Part.Compound(list(parts.values()) + list(refs.values())).exportStep(
        os.path.join(OUT, "penna_rgb_assembly_med_elektronik.step"))

    print_shapes = {
        "spets": placed(spets),
        "kropp_a": placed(kropp_a),
        "kropp_b": placed(kropp_b),
        "hylsa": placed(hylsa),                    # bottom (pocket mouth) on the bed
        "sudd": placed(sudd, rotate180x=True),     # top face on the bed
    }
    with open(os.path.join(OUT, "build_report.txt"), "w", encoding="utf-8") as fh:
        fh.write("Lysande blyertspenna RGB — build report\n")
        for k in ("Z_TOP_B", "Z_F1", "Z_E0", "Z_RING0", "Z_BULK0", "Z_PCB0", "Z_PCB1", "Z_SHAFT_TIP", "Z_HUB0",
                  "POCKET_X", "POCKET_Y", "BOSS_X", "BOSS_Y", "HOLE_D", "FLAT_R", "RING_RECESS_D"):
            fh.write(f"{k}={globals()[k]:.3f}\n")
        for n, sh in print_shapes.items():
            export_stl(sh, os.path.join(STL, f"{n}.stl"))
            b = sh.BoundBox
            fh.write(f"PRINT {n} {b.XLength:.2f} x {b.YLength:.2f} x {b.ZLength:.2f} vol={sh.Volume:.1f}\n")
        for n, sh in parts.items():
            b = sh.BoundBox
            fh.write(f"ASM {n} z={b.ZMin:.2f}..{b.ZMax:.2f} vol={sh.Volume:.1f}\n")
        # interference checks part vs part and part vs reference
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
