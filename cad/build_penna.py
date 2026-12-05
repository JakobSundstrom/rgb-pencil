#!/usr/bin/env freecadcmd
"""
Build the 3D-printable light-up pencil (lysande blyertspenna) as
solid FreeCAD geometry, STLs in print orientation, and a .FCStd.

Dimensions match the approved v2 concept sketch exactly.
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

OUT = str(Path(__file__).resolve().parents[1] / "cad")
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


def build_kropp_b(channel: Part.Shape) -> Part.Shape:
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

    # Neck (press-fit for ferrule) and cap spigot
    neck = cyl(NECK_D, Z_NECK - 0.2, Z_FERRULE_END)
    # small lead-in chamfer on the neck (0.4 mm) so the ferrule starts
    body = body.fuse(neck)
    spigot = cyl(SPIGOT_D, Z_FERRULE_END - 0.2, Z_FERRULE_END + SPIGOT_LEN)
    # spigot end chamfer 0.8 mm
    try:
        ch = frustum(SPIGOT_D / 2.0 - 0.8, SPIGOT_D / 2.0, Z_FERRULE_END + SPIGOT_LEN - 0.8, Z_FERRULE_END + SPIGOT_LEN + 0.02)
        capend = cyl(SPIGOT_D + 1.0, Z_FERRULE_END + SPIGOT_LEN - 0.8, Z_FERRULE_END + SPIGOT_LEN + 1.0)
        spigot = spigot.cut(capend.cut(ch))
    except Exception as exc:
        print(f"  spigot chamfer skipped: {exc}")
    body = body.fuse(spigot)

    # Lead-in on the neck at z=NECK (0.5 mm x 45°)
    try:
        chn = frustum(NECK_D / 2.0, NECK_D / 2.0 + 0.6, Z_NECK - 0.05, Z_NECK + 0.5)
        # This *adds* a chamfer fillet of extra material? For a press-fit we want the NECK reduced at the start.
        # Cut a cone ring at the start of the neck (from hex shoulder toward the neck).
        cutter = cyl(NECK_D + 2.0, Z_NECK - 0.05, Z_NECK + 0.5).cut(
            frustum(NECK_D / 2.0 + 0.5, NECK_D / 2.0, Z_NECK - 0.05, Z_NECK + 0.5)
        )
        body = body.cut(cutter)
    except Exception as exc:
        print(f"  neck chamfer skipped: {exc}")

    body = body.cut(channel)
    return valid(body, "KroppB")


def build_hylsa() -> Part.Shape:
    print("Building Hylsa (ferrule)...")
    outer = cyl(FERRULE_OD, Z_NECK, Z_FERRULE_END)
    inner = cyl(FERRULE_ID, Z_NECK - 1.0, Z_FERRULE_END + 1.0)
    ring = outer.cut(inner)
    # Lead-in chamfer on the ID at the entry (hex side), 0.4 mm
    try:
        ch = frustum(FERRULE_ID / 2.0, FERRULE_ID / 2.0 + 0.45, Z_NECK - 0.2, Z_NECK + 0.4)
        ring = ring.cut(ch)
    except Exception as exc:
        print(f"  ferrule chamfer skipped: {exc}")
    # Cosmetic outer grooves like a ferrule (0.35 mm deep rectangular rings)
    try:
        for frac in (0.30, 0.50, 0.70):
            zc = Z_NECK + L_HYLSA * frac
            ring_cut = cyl(FERRULE_OD + 2.0, zc - 0.30, zc + 0.30).cut(
                cyl(FERRULE_OD - 0.70, zc - 0.40, zc + 0.40)
            )
            ring = ring.cut(ring_cut)
    except Exception as exc:
        print(f"  ferrule grooves skipped: {exc}")
    return valid(ring, "Hylsa")


def build_lampkapa() -> Part.Shape:
    print("Building Lampkåpa...")
    cap = cyl(CAP_D, Z_FERRULE_END, Z_END)
    # Press-fit bore for the spigot
    bore = cyl(CAP_BORE_D, Z_FERRULE_END - 1.0, Z_FERRULE_END + CAP_BORE_DEPTH)
    cap = cap.cut(bore)
    # LED chamber
    z_ch0 = Z_FERRULE_END + CAP_BORE_DEPTH
    z_ch1 = Z_END - CAP_BACK
    chamber = cyl(CHAMBER_D, z_ch0 - 0.2, z_ch1)
    cap = cap.cut(chamber)
    # Wire passage already open: the bore (Ø25.8) is larger than the chamber step;
    # add an explicit Ø11 opening from bore into chamber so a 12 V pigtail can pass
    # even if we later change dimensions. The spigot (hollow Ø9) opens into the bore.
    # Lead-in on the bore
    try:
        ch = frustum(CAP_BORE_D / 2.0, CAP_BORE_D / 2.0 + 0.4, Z_FERRULE_END - 0.2, Z_FERRULE_END + 0.4)
        cap = cap.cut(ch)
    except Exception as exc:
        print(f"  cap chamfer skipped: {exc}")
    # Slight outer rounding is skipped (print on the flat back).
    return valid(cap, "Lampkapa")


# ---------------------------------------------------------------------------
# Document, export, report
# ---------------------------------------------------------------------------
def add_part(doc, shape, name, color, transparency=0):
    obj = doc.addObject("Part::Feature", name)
    obj.Shape = shape
    obj.Label = name
    try:
        obj.ViewObject.ShapeColor = color
        obj.ViewObject.Transparency = transparency
    except Exception:
        pass  # headless: no ViewObject
    return obj


def add_spreadsheet(doc):
    try:
        sheet = doc.addObject("Spreadsheet::Sheet", "Dimensions")
    except Exception:
        print("Spreadsheet workbench not available, skipping.")
        return
    rows = [
        ("Parameter", "Value", "Unit", "Note"),
        ("Total assembled length", L_TOTAL, "mm", "tip to cap"),
        ("Hex across flats", AF, "mm", ""),
        ("Hex across corners", 2 * R_CORNER, "mm", ""),
        ("Cable channel", CH_D, "mm", "through body"),
        ("Tip hole", TIP_INNER, "mm", "tight grip; measure cable and adjust"),
        ("Tip outer at opening", TIP_OUTER, "mm", ""),
        ("Grip length", GRIP_LEN, "mm", "Ø5.2 zone"),
        ("Flare length", FLARE_LEN, "mm", "Ø5.2 to Ø9 strain relief"),
        ("Tip (to mid-flat seam)", L_SPETS, "mm", ""),
        ("Scallop amplitude", round(SCALLOP_AMP, 3), "mm", "vertex minus mid-flat"),
        ("Kropp A assembled", L_KROPP_A, "mm", "from mid-flat seam to snap plane"),
        ("Kropp B assembled", L_KROPP_B, "mm", "snap plane to ferrule shoulder"),
        ("Ferrule length", L_HYLSA, "mm", ""),
        ("Cap length", L_KAPA, "mm", ""),
        ("Snap overlap (nominal)", L_SNAP, "mm", "female depth 15; male 14.7"),
        ("Slip clearance", SLIP, "mm", "per side"),
        ("Press clearance", PRESS, "mm", "per side (actually interference)"),
        ("Snap bead height", BEAD_H, "mm", "radial, on flats"),
        ("Wavy-face axial gap", AXIAL_WAVE, "mm", "glue joint"),
        ("Snap male AF", SNAP_AF_MALE, "mm", ""),
        ("Snap female AF", SNAP_AF_FEMALE, "mm", ""),
        ("Align male Ø", ALIGN_MALE_D, "mm", "tip into Kropp A"),
        ("Align female Ø", ALIGN_FEMALE_D, "mm", ""),
        ("Neck Ø", NECK_D, "mm", "on Kropp B"),
        ("Ferrule ID", FERRULE_ID, "mm", "0.1 mm/side press on neck"),
        ("Ferrule OD", FERRULE_OD, "mm", ""),
        ("Spigot Ø", SPIGOT_D, "mm", ""),
        ("Cap bore Ø", CAP_BORE_D, "mm", "0.1 mm/side press on spigot"),
        ("LED chamber Ø", CHAMBER_D, "mm", "12 V LED"),
        ("Cap back wall", CAP_BACK, "mm", ""),
    ]
    for i, row in enumerate(rows, start=1):
        sheet.set(f"A{i}", str(row[0]))
        sheet.set(f"B{i}", str(row[1]))
        sheet.set(f"C{i}", str(row[2]))
        sheet.set(f"D{i}", str(row[3]))
    try:
        sheet.recompute()
    except Exception:
        pass


def main():
    print("=" * 60)
    print("Lysande blyertspenna — CAD build")
    print(f"  SCALLOP_AMP = {SCALLOP_AMP:.4f} mm")
    print(f"  Z_CUSP      = {Z_CUSP:.4f} mm")
    print(f"  Z_ALIGN_END = {Z_ALIGN_END:.4f} mm")
    print("=" * 60)

    doc = App.newDocument("Penna")

    channel = build_channel_cutter(0.0, Z_FERRULE_END + SPIGOT_LEN)

    spets = build_spets(channel)
    kropp_a = build_kropp_a(channel)
    kropp_b = build_kropp_b(channel)
    hylsa = build_hylsa()
    kapa = build_lampkapa()

    # Colors approx. filament: yellow / black / red
    add_part(doc, spets, "Spets", (0.12, 0.12, 0.12))
    add_part(doc, kropp_a, "KroppA", (0.91, 0.76, 0.0))
    add_part(doc, kropp_b, "KroppB", (0.91, 0.76, 0.0))
    add_part(doc, hylsa, "Hylsa", (0.15, 0.15, 0.15))
    add_part(doc, kapa, "Lampkapa", (0.77, 0.12, 0.14))
    add_spreadsheet(doc)
    doc.recompute()

    fcstd = os.path.join(OUT, "penna.FCStd")
    doc.saveAs(fcstd)
    print(f"Saved {fcstd}")

    # Assembly-position STLs (for preview and fit check)
    print("Exporting assembly-position STLs and STEP...")
    assembly_shapes = {
        "spets": spets,
        "kropp_a": kropp_a,
        "kropp_b": kropp_b,
        "hylsa": hylsa,
        "lampkapa": kapa,
    }
    for name, sh in assembly_shapes.items():
        export_stl(sh, os.path.join(ASM, f"{name}.stl"))
    try:
        compound = Part.Compound([spets, kropp_a, kropp_b, hylsa, kapa])
        compound.exportStep(os.path.join(OUT, "penna_assembly.step"))
        print("  wrote penna_assembly.step")
        for name, sh in assembly_shapes.items():
            sh.exportStep(os.path.join(OUT, f"{name}.step"))
    except Exception as exc:
        print(f"  STEP export issue: {exc}")

    # Print-orientation STLs
    print("Exporting print-orientation STLs...")
    print_shapes = {
        # Cone down, tenon up — wavy face prints facing up (no support on the seam)
        "spets": placed(spets, z_shift=0.0, rotate180x=False),
        # Scallop / lobe tips down, snap tenon up
        "kropp_a": placed(kropp_a, z_shift=0.0, rotate180x=False),  # already z>=~60; placed() sits on ZMin
        # Socket rim down, neck/spigot up
        "kropp_b": placed(kropp_b, z_shift=0.0, rotate180x=False),
        "hylsa": placed(hylsa, z_shift=0.0, rotate180x=False),
        # Closed back down, opening up
        "lampkapa": placed(kapa, z_shift=0.0, rotate180x=True),
    }
    for name, sh in print_shapes.items():
        export_stl(sh, os.path.join(STL, f"{name}.stl"))
        b = sh.BoundBox
        fits = max(b.XLength, b.YLength, b.ZLength) <= 256.0 + 1e-6
        print(f"    print bbox {name}: {b.XLength:.2f} x {b.YLength:.2f} x {b.ZLength:.2f} mm  fit256={fits}")

    # Write a bbox report for the validation script
    report = os.path.join(OUT, "build_report.txt")
    with open(report, "w", encoding="utf-8") as f:
        f.write("Lysande blyertspenna — build report\n")
        f.write(f"SCALLOP_AMP={SCALLOP_AMP:.5f}\n")
        f.write(f"Z_CUSP={Z_CUSP:.5f}\n")
        f.write(f"SLIP={SLIP} PRESS={PRESS} BEAD_H={BEAD_H} AXIAL_WAVE={AXIAL_WAVE}\n")
        f.write(f"SNAP_AF_MALE={SNAP_AF_MALE} SNAP_AF_FEMALE={SNAP_AF_FEMALE}\n")
        f.write(f"ALIGN_MALE_D={ALIGN_MALE_D} ALIGN_FEMALE_D={ALIGN_FEMALE_D}\n")
        f.write(f"NECK_D={NECK_D} FERRULE_ID={FERRULE_ID} SPIGOT_D={SPIGOT_D} CAP_BORE_D={CAP_BORE_D}\n")
        for name, sh in print_shapes.items():
            b = sh.BoundBox
            f.write(
                f"PRINT {name} {b.XMin:.4f} {b.XMax:.4f} {b.YMin:.4f} {b.YMax:.4f} "
                f"{b.ZMin:.4f} {b.ZMax:.4f} {b.XLength:.4f} {b.YLength:.4f} {b.ZLength:.4f} vol={sh.Volume:.2f}\n"
            )
        for name, sh in assembly_shapes.items():
            b = sh.BoundBox
            f.write(
                f"ASM {name} {b.XMin:.4f} {b.XMax:.4f} {b.YMin:.4f} {b.YMax:.4f} "
                f"{b.ZMin:.4f} {b.ZMax:.4f} {b.XLength:.4f} {b.YLength:.4f} {b.ZLength:.4f} vol={sh.Volume:.2f}\n"
            )
    print(f"Wrote {report}")
    print("Build complete.")
    App.closeDocument(doc.Name)


if __name__ == "__main__" or True:
    try:
        main()
    except Exception:
        traceback.print_exc()
        sys.exit(1)
