#!/usr/bin/env python3
"""Validate RGB STLs and render previews (assembled, exploded, sections)."""
from pathlib import Path
import numpy as np, trimesh, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d.art3d import Poly3DCollection
from matplotlib.colors import to_rgba
from shapely.geometry import LineString, MultiLineString
from shapely.ops import polygonize, unary_union

CAD = (Path(__file__).resolve().parents[1] / "cad_rgb_v4_1"); ASM = CAD/"assembly"; STL = CAD/"stl"; REF = CAD/"referens"
PREV = CAD/"preview"; PREV.mkdir(exist_ok=True)
BG = "#F4F0E8"
PARTS = ["spets", "kropp_a", "koppling", "kropp_b", "hylsa", "sudd", "reflektor"]
PRINTS = ["spets", "kropp_a", "koppling", "kropp_b", "hylsa", "sudd", "reflektor"]
REFS = ["ref_encoder", "ref_mutter_m7", "ref_ledring", "ref_esp32c3", "ref_kondensator", "ref_1n4001", "ref_1n5819", "ref_dc_kabel", "ref_ptc", "ref_tvs", "ref_schims", "ref_skruv_insert"]
COL = {"spets": "#1F1F1F", "kropp_a": "#E8C200", "kropp_b": "#F3D34A", "hylsa": "#2A2A2A", "sudd": "#E9EEF2",
       "ref_encoder": "#1565C0", "ref_mutter_m7": "#9E9E9E", "ref_ledring": "#2E7D32", "ref_esp32c3": "#6A1B9A",
       "ref_kondensator": "#0D47A1", "ref_skruv_insert": "#B0803A", "reflektor": "#FFFFFF", "ref_1n4001": "#37474F", "ref_1n5819": "#B71C1C", "ref_dc_kabel": "#424242", "ref_ptc": "#F9A825", "ref_tvs": "#D84315", "koppling": "#C9A400", "ref_schims": "#FF7043"}
LAB = {"spets": "Spets", "kropp_a": "Kropp A", "kropp_b": "Kropp B", "hylsa": "Hylsa", "sudd": "Sudd",
       "ref_encoder": "EC11 (plan B, utan KY-040-kort)", "ref_mutter_m7": "M7-mutter", "ref_ledring": "LED-ring",
       "ref_esp32c3": "ESP32-C3", "ref_kondensator": "1000 µF", "ref_skruv_insert": "M2.5×18 låg skalle + insert M2.5×5×3,5", "reflektor": "Reflektor (vit)", "ref_1n4001": "1N4001 (ring +5 V)", "ref_1n5819": "1N5819 (ESP 5V)", "ref_dc_kabel": "DC-kabel Ø3,5 + buntband", "ref_ptc": "PTC 0,5 A/15 V (kapton, toppfack)", "ref_tvs": "TVS SMAJ5.0A", "koppling": "Koppling A/B", "ref_schims": "Schims 2,0", "ref_kondensator": "2× 100 µF"}

def load(p):
    m = trimesh.load(p, force="mesh"); return m

def plot(ax, m, c, a=1.0, off=(0, 0, 0)):
    tris = m.vertices[m.faces] + np.array(off)
    if len(tris) > 25000: tris = tris[::int(np.ceil(len(tris)/25000))]
    ax.add_collection3d(Poly3DCollection(tris, facecolors=to_rgba(c, a), edgecolors=(0,0,0,0.04), linewidths=0.05))

def lim(ax, mn, mx, pad=5):
    mn, mx = np.array(mn, float) - pad, np.array(mx, float) + pad
    ax.set_xlim(mn[0], mx[0]); ax.set_ylim(mn[1], mx[1]); ax.set_zlim(mn[2], mx[2])
    ax.set_box_aspect(tuple(mx - mn)); ax.set_axis_off()

def main():
    print("=== Print STLs ===")
    for n in PRINTS + ["kropp_b_modifierare_inserts"]:
        m = load(STL/f"{n}.stl"); e = m.extents
        z0 = m.bounds[0, 2]; fz = m.triangles[:, :, 2].max(axis=1) < z0 + 0.01
        area = m.area_faces[fz].sum() / 1.0
        print(f"{n:8} watertight={m.is_watertight} bbox {e[0]:.2f} x {e[1]:.2f} x {e[2]:.2f} zmin={z0:.3f} vol={m.volume:.0f} bed={area:.0f} mm2 fit256={bool(np.all(e<=256))}")
    asm = {n: load(ASM/f"{n}.stl") for n in PARTS}
    ref = {n: load(REF/f"{n}.stl") for n in REFS}
    zmin = min(m.bounds[0,2] for m in asm.values()); zmax = max(m.bounds[1,2] for m in asm.values())
    print(f"assembled length {zmax-zmin:.2f} mm")

    # 1) assembled
    fig = plt.figure(figsize=(12, 11), facecolor=BG)
    for i, (el, az, t) in enumerate([(18, 35, "Isometrisk"), (2, 90, "Sidovy")]):
        ax = fig.add_subplot(1, 2, i+1, projection="3d", computed_zorder=False); ax.set_facecolor(BG)
        for n in PARTS:
            if n == "koppling": continue   # inne i kroppen (matplotlib saknar djupsortering)
            plot(ax, asm[n], COL[n], 0.97 if n != "sudd" else 0.85)
        lim(ax, (-18, -18, 0), (18, 18, 500), 10); ax.view_init(el, az); ax.set_title(t)
    fig.suptitle("Lysande blyertspenna RGB v4  ·  500 mm  ·  vitt vridbart sudd", fontsize=15, fontweight="bold")
    fig.tight_layout(); fig.savefig(PREV/"preview_v4_1_monterad.png", dpi=120, facecolor=BG); plt.close(fig)

    # 2) exploded top end with electronics
    fig = plt.figure(figsize=(9, 13), facecolor=BG)
    ax = fig.add_subplot(111, projection="3d", computed_zorder=False); ax.set_facecolor(BG)
    offs = {"kropp_b": 0, "ref_esp32c3": 45, "ref_kondensator": 45, "ref_1n4001": 45, "ref_1n5819": 45, "ref_dc_kabel": 0, "ref_ptc": 45, "ref_tvs": 45, "ref_skruv_insert": 0,
            "ref_encoder": 85, "hylsa": 120, "ref_ledring": 150, "reflektor": 158, "ref_mutter_m7": 166, "ref_schims": 205, "sudd": 215}
    items = [("kropp_b", asm["kropp_b"])] + [(n, ref[n]) for n in REFS] + [("hylsa", asm["hylsa"]), ("reflektor", asm["reflektor"]), ("sudd", asm["sudd"])]
    for n, m in items:
        if n == "ref_dc_kabel":
            continue
        if n == "ref_skruv_insert":
            # split: inserts stay at kropp B, screws float above hylsa
            plot(ax, m, COL[n], 1.0, (0, 0, 135))
            continue
        plot(ax, m, COL[n], 0.9 if n == "sudd" else 1.0, (0, 0, offs[n]))
    labels = [("Kropp B (topp, elektronikfack + buntbandsficka)", 440), ("ESP32-C3, 2×100 µF, 1N4001, 1N5819, PTC", 490), ("KY-040 (stiftlist bortlödd)", 545),
              ("Hylsa (svart, ljusläpp)", 580), ("2× M2.5×20 DIN 912", 600), ("LED-ring", 620), ("Reflektor (vit)", 630), ("M7-mutter + bricka", 640), ("Schims 2,0 mm", 693), ("Sudd (vitt)", 705)]
    for t, z in labels: ax.text(24, 0, z, t, fontsize=9)
    lim(ax, (-20, -20, 405), (45, 20, 718), 2); ax.view_init(12, -60)
    ax.set_title("Sprängskiss  ·  toppen med elektronik", fontsize=13, fontweight="bold")
    fig.tight_layout(); fig.savefig(PREV/"preview_v4_1_sprangskiss.png", dpi=120, facecolor=BG); plt.close(fig)

    # 3) sections through ferrule/eraser (XZ and YZ planes)
    fig, axs = plt.subplots(1, 2, figsize=(14, 10), facecolor=BG)
    for ax, (normal, idx, title) in zip(axs, [((0, 1, 0), 0, "Snitt XZ (genom skruvarna)"), ((1, 0, 0), 1, "Snitt YZ (ringkanal, ESP32/komponentfack)")]):
        ax.set_facecolor("white")
        for n, m in list(asm.items()) + list(ref.items()):
            if m.bounds[1, 2] < 405: continue
            if n == "ref_dc_kabel": m = m.slice_plane((0, 0, 405), (0, 0, 1))
            sec = m.section(plane_normal=normal, plane_origin=(0, 0, 0))
            if sec is None: continue
            T = np.eye(4)
            T[:3, :3] = np.array([[1, 0, 0], [0, 0, 1], [0, -1, 0]]) if idx == 0 else np.array([[0, 1, 0], [0, 0, 1], [1, 0, 0]])
            p2, _ = sec.to_2D(to_2D=T)
            for g in p2.polygons_full:
                x, y = g.exterior.xy
                ax.fill(x, y, color=COL[n], alpha=0.9 if n != "sudd" else 0.55, lw=0.4, ec="k")
                for hole in g.interiors:
                    hx, hy = hole.xy; ax.fill(hx, hy, color="white", lw=0.3, ec="k")
        ax.set_aspect("equal"); ax.set_xlim(-22, 22); ax.set_ylim(416, 503); ax.set_title(title)
        ax.grid(alpha=0.25); ax.set_xlabel("mm"); ax.set_ylabel("z (mm från spetsen)")
    from matplotlib.patches import Patch
    fig.legend(handles=[Patch(color=COL[n], label=LAB[n]) for n in ["kropp_b", "hylsa", "sudd", "reflektor"] + REFS], loc="lower center", ncol=6)
    fig.suptitle("Tvärsnitt hylsa / sudd / elektronikfack", fontsize=14, fontweight="bold")
    fig.tight_layout(rect=(0, 0.06, 1, 0.96)); fig.savefig(PREV/"preview_v4_1_tvarsnitt.png", dpi=120, facecolor=BG); plt.close(fig)

    # 4) parts in print orientation
    fig = plt.figure(figsize=(18, 7), facecolor=BG)
    for i, n in enumerate(PRINTS, 1):
        ax = fig.add_subplot(1, 7, i, projection="3d", computed_zorder=False); ax.set_facecolor(BG)
        m = load(STL/f"{n}.stl"); plot(ax, m, COL[n] if n != "sudd" else "#C9D3DA")
        lim(ax, m.bounds[0], m.bounds[1], 4); ax.view_init(25, 35); e = m.extents
        ax.set_title(f"{LAB[n]}\n{e[0]:.1f}×{e[1]:.1f}×{e[2]:.1f} mm", fontsize=10)
    fig.suptitle("Delar i utskriftsorientering", fontsize=14, fontweight="bold")
    fig.tight_layout(); fig.savefig(PREV/"preview_v4_1_delar.png", dpi=110, facecolor=BG); plt.close(fig)
    from PIL import Image, ImageChops
    for f in PREV.glob("preview_v4_1_*.png"):
        im = Image.open(f).convert("RGB"); bg = Image.new("RGB", im.size, BG)
        bb = ImageChops.difference(im, bg).getbbox()
        if bb:
            im.crop((max(bb[0]-20, 0), max(bb[1]-20, 0), min(bb[2]+20, im.width), min(bb[3]+20, im.height))).save(f)
    print("previews written")

main()
