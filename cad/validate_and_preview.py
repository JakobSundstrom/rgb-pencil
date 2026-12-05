#!/usr/bin/env python3
"""Validate STLs (watertight, bbox) and render preview PNGs."""
from pathlib import Path
import numpy as np
import trimesh
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d.art3d import Poly3DCollection
from matplotlib.colors import to_rgba

CAD = (Path(__file__).resolve().parents[1] / "cad")
ASM = CAD / "assembly"
STL = CAD / "stl"
PREV = CAD / "preview"
PREV.mkdir(exist_ok=True)

COLORS = {
    "spets": "#1F1F1F",
    "kropp_a": "#E8C200",
    "kropp_b": "#F3D34A",
    "hylsa": "#2A2A2A",
    "lampkapa": "#C51F24",
}
ORDER = ["spets", "kropp_a", "kropp_b", "hylsa", "lampkapa"]
LABELS = {
    "spets": "Spets",
    "kropp_a": "Kropp A",
    "kropp_b": "Kropp B",
    "hylsa": "Hylsa",
    "lampkapa": "Lampkåpa",
}


def load(folder: Path, name: str) -> trimesh.Trimesh:
    m = trimesh.load(folder / f"{name}.stl", force="mesh")
    if isinstance(m, trimesh.Scene):
        m = trimesh.util.concatenate(tuple(m.geometry.values()))
    return m


def report_mesh(name, m, tag):
    m.process(validate=False)
    watertight = bool(m.is_watertight)
    # try a repair if needed
    repaired = False
    if not watertight:
        trimesh.repair.fix_normals(m)
        trimesh.repair.fill_holes(m)
        trimesh.repair.fix_winding(m)
        m.process(validate=False)
        repaired = bool(m.is_watertight)
    b = m.bounds
    ext = m.extents
    print(
        f"{tag:6} {name:10} watertight={watertight} "
        f"{'(repaired OK) ' if repaired else ''}"
        f"faces={len(m.faces):6d}  "
        f"bbox {ext[0]:7.2f} x {ext[1]:7.2f} x {ext[2]:7.2f}  "
        f"z=[{b[0,2]:.2f},{b[1,2]:.2f}]  vol={m.volume:.1f}  "
        f"fit256={np.all(ext <= 256.0 + 1e-3)}"
    )
    return watertight or repaired, ext, b


def slice_outline(m, z, n=720):
    """Return (xy paths) of the mesh sliced at z."""
    try:
        path = m.section(plane_origin=[0, 0, z], plane_normal=[0, 0, 1])
    except Exception:
        return []
    if path is None:
        return []
    try:
        planar, _ = path.to_planar()
        return [np.array(e.vertices) for e in planar.entities] if False else planar
    except Exception:
        # 3D vertices
        return path


def radius_at_angles(m, z, angles):
    """Max radius of the slice at given angles (for scallop check)."""
    path = m.section(plane_origin=[0, 0, z], plane_normal=[0, 0, 1])
    if path is None:
        return None
    v = np.array(path.vertices)
    # project to XY
    xy = v[:, :2]
    r = np.linalg.norm(xy, axis=1)
    th = np.arctan2(xy[:, 1], xy[:, 0])
    out = []
    for a in angles:
        d = np.abs(((th - a + np.pi) % (2 * np.pi)) - np.pi)
        idx = np.where(d < np.deg2rad(8))[0]
        out.append(float(r[idx].max()) if len(idx) else float("nan"))
    return out


def plot_meshes(ax, meshes, colors, alpha=0.92, stride=1):
    for m, c in zip(meshes, colors):
        faces = m.faces[::stride]
        tris = m.vertices[faces]
        # downsample very dense meshes
        if len(tris) > 25000:
            step = int(np.ceil(len(tris) / 25000))
            tris = tris[::step]
        col = to_rgba(c, alpha)
        pc = Poly3DCollection(
            tris,
            facecolors=col,
            edgecolors=(0, 0, 0, 0.03),
            linewidths=0.05,
            shade=False,
        )
        ax.add_collection3d(pc)


def set_iso(ax, bounds, pad=15, cubic=False):
    mn, mx = np.asarray(bounds[0], dtype=float), np.asarray(bounds[1], dtype=float)
    c = (mn + mx) / 2
    ext = np.maximum(mx - mn, 1e-3)
    if cubic:
        size = ext.max() / 2 + pad
        ax.set_xlim(c[0] - size, c[0] + size)
        ax.set_ylim(c[1] - size, c[1] + size)
        ax.set_zlim(c[2] - size, c[2] + size)
        ax.set_box_aspect((1, 1, 1))
    else:
        ax.set_xlim(mn[0] - pad, mx[0] + pad)
        ax.set_ylim(mn[1] - pad, mx[1] + pad)
        ax.set_zlim(mn[2] - pad, mx[2] + pad)
        ax.set_box_aspect(tuple((ext + 2 * pad).tolist()))
    ax.view_init(elev=18, azim=38)
    ax.set_axis_off()


def main():
    print("=== Print-orientation STLs ===")
    print_ok = {}
    for name in ORDER:
        m = load(STL, name)
        ok, ext, b = report_mesh(name, m, "PRINT")
        print_ok[name] = (ok, ext, b, m)

    print("\n=== Assembly-position STLs ===")
    asm = {}
    for name in ORDER:
        m = load(ASM, name)
        ok, ext, b = report_mesh(name, m, "ASM")
        asm[name] = m

    # Scallop check: radius at mid-flat (theta=30°+k*60? vertices at k*60, flats at 30+k*60)
    print("\n=== Scallop / section radii (assembly) ===")
    flats = np.deg2rad([30, 90, 150, 210, 270, 330])
    verts = np.deg2rad([0, 60, 120, 180, 240, 300])
    for z in (50, 60, 65, 70, 77.4, 85):
        for name in ("spets", "kropp_a"):
            rs_f = radius_at_angles(asm[name], z, flats)
            rs_v = radius_at_angles(asm[name], z, verts)
            def fmt(rs):
                if rs is None:
                    return "no slice"
                return " ".join(f"{x:.2f}" if x == x else "-" for x in rs)
            print(f"  z={z:6.1f} {name:8}  flats r={fmt(rs_f)}   verts r={fmt(rs_v)}")

    # Assemblage z-span
    print("\n=== Assembly z spans ===")
    for name in ORDER:
        b = asm[name].bounds
        print(f"  {name:10} z={b[0,2]:.3f} .. {b[1,2]:.3f}")
    zmin = min(asm[n].bounds[0, 2] for n in ORDER)
    zmax = max(asm[n].bounds[1, 2] for n in ORDER)
    print(f"  ASSEMBLED z={zmin:.3f} .. {zmax:.3f}  length={zmax-zmin:.3f} mm (want 500)")

    # ---- Previews ----
    # Assembled: two views
    meshes = [asm[n] for n in ORDER]
    cols = [COLORS[n] for n in ORDER]
    bounds = np.array([
        np.min([m.bounds[0] for m in meshes], axis=0),
        np.max([m.bounds[1] for m in meshes], axis=0),
    ])

    fig = plt.figure(figsize=(11, 12), dpi=120, facecolor="#F4F0E8")
    for i, (elev, azim, title) in enumerate(
        [(18, 35, "Isometrisk"), (2, 90, "Sidovy")]
    ):
        ax = fig.add_subplot(1, 2, i + 1, projection="3d", computed_zorder=False)
        ax.set_facecolor("#F4F0E8")
        plot_meshes(ax, meshes, cols, alpha=1.0)
        set_iso(ax, bounds, pad=12, cubic=False)
        ax.view_init(elev=elev, azim=azim)
        ax.set_title(title, fontsize=12, color="#1B1B1B", pad=6)
    fig.suptitle("Lysande blyertspenna  ·  3D-modell  ·  500 mm", fontsize=15, fontweight="bold", color="#1B1B1B", y=0.98)
    fig.tight_layout(rect=(0, 0, 1, 0.96))
    fig.savefig(PREV / "preview_assembled.png", dpi=130, facecolor=fig.get_facecolor())
    plt.close(fig)
    print(f"wrote {PREV / 'preview_assembled.png'}")

    # Close-up of the scallop joint
    fig = plt.figure(figsize=(9, 8), dpi=120, facecolor="#F4F0E8")
    ax = fig.add_subplot(111, projection="3d", computed_zorder=False)
    ax.set_facecolor("#F4F0E8")
    # only tip + kropp A, cropped mentally by zooming
    plot_meshes(ax, [asm["spets"], asm["kropp_a"]], [COLORS["spets"], COLORS["kropp_a"]], alpha=0.95)
    joint_bounds = np.array([[-22, -22, 40], [22, 22, 110]], dtype=float)
    set_iso(ax, joint_bounds, pad=4, cubic=True)
    ax.view_init(elev=18, azim=32)
    ax.set_title("Detalj  ·  vågig skarv (spets / kropp A)", fontsize=13, color="#1B1B1B")
    fig.tight_layout()
    fig.savefig(PREV / "preview_scallop.png", dpi=120, facecolor=fig.get_facecolor())
    plt.close(fig)
    print(f"wrote {PREV / 'preview_scallop.png'}")

    # Parts in print orientation, laid out in a row
    fig = plt.figure(figsize=(16, 7), dpi=120, facecolor="#F4F0E8")
    for i, name in enumerate(ORDER, 1):
        ax = fig.add_subplot(1, 5, i, projection="3d", computed_zorder=False)
        ax.set_facecolor("#F4F0E8")
        m = print_ok[name][3]
        plot_meshes(ax, [m], [COLORS[name]], alpha=0.95)
        set_iso(ax, m.bounds, pad=6, cubic=False)
        ax.view_init(elev=16, azim=35)
        ext = print_ok[name][1]
        ax.set_title(
            f"{LABELS[name]}\n{ext[0]:.0f}×{ext[1]:.0f}×{ext[2]:.1f} mm",
            fontsize=10,
            color="#1B1B1B",
        )
    fig.suptitle("Delar i utskriftsorientering  (stående, Z upp)", fontsize=14, fontweight="bold", color="#1B1B1B")
    fig.tight_layout()
    fig.savefig(PREV / "preview_parts.png", dpi=120, facecolor=fig.get_facecolor())
    plt.close(fig)
    print(f"wrote {PREV / 'preview_parts.png'}")

    print("\nDone.")


if __name__ == "__main__":
    main()
