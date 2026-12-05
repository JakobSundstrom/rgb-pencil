#!/usr/bin/env python3
"""Pairwise interference volumes between assembled parts and reference parts (manifold3d)."""
from pathlib import Path
import itertools, trimesh
CAD = Path(__file__).parent
ms = {p.stem: trimesh.load(p, force="mesh") for p in sorted((CAD/"assembly").glob("*.stl"))}
ms.update({p.stem: trimesh.load(p, force="mesh") for p in sorted((CAD/"referens").glob("ref_*.stl"))})
out = []
for a, b in itertools.combinations(ms, 2):
    A, B = ms[a], ms[b]
    if not (A.bounds[0] < B.bounds[1]).all() or not (B.bounds[0] < A.bounds[1]).all():
        continue
    try:
        v = trimesh.boolean.intersection([A, B], engine="manifold").volume
    except Exception as e:
        v = float("nan")
    if v != v or v > 1e-3:
        out.append(f"{a} x {b}: {v:.3f} mm3")
txt = "\n".join(out) or "inga krockar"
print(txt); (CAD/"interference_v4_1.txt").write_text(txt + "\n")

# v4.1 (V2): clearance asserts for the RXEF050 + 1N5908 envelopes (2D sections every 0.5 mm)
import numpy as np
from shapely.ops import unary_union
def sec(m, z):
    s = m.section(plane_origin=[0, 0, z], plane_normal=[0, 0, 1])
    if s is None: return None
    p, _ = s.to_2D(to_2D=np.eye(4)); return unary_union(list(p.polygons_full))
parts = [n for n in ms if not n.startswith("ref_")]
rules = {"ref_ptc": (1.0, 0.3), "ref_tvs": (0.5, 0.3)}   # (min to printed part, min to other refs)
lines = []; ok = True
for r, (wmin, rmin) in rules.items():
    R = ms[r]; z0, z1 = R.bounds[0][2] + 0.05, R.bounds[1][2] - 0.05
    dpart, drefs = 99.0, 99.0; wp = wr = ""
    for z in np.arange(z0, z1 + 1e-6, 0.5):
        P = sec(R, z)
        if P is None: continue
        for n in ms:
            if n == r or (n.startswith("ref_") and {n, r} == {"ref_ptc", "ref_tvs"} and False): continue
            Q = sec(ms[n], z)
            if Q is None or Q.is_empty: continue
            if n in parts:
                # distance from the component to the solid printed material
                d = P.distance(Q) if not P.intersects(Q) else -P.intersection(Q).area
                if d < dpart: dpart, wp = d, f"{n} z{z:.1f}"
            else:
                d = P.distance(Q) if not P.intersects(Q) else -P.intersection(Q).area
                if d < drefs: drefs, wr = d, f"{n} z{z:.1f}"
    good = dpart >= wmin and drefs >= rmin
    ok &= good
    lines.append(f"SPEL {r}: mot utskriven del {dpart:.2f} mm ({wp}, min {wmin}) · mot andra ref {drefs:.2f} mm ({wr}, min {rmin}) {'OK' if good else 'FAIL'}")
txt2 = "\n".join(lines); print(txt2)
with open(CAD/"interference_v4_1.txt", "a") as f: f.write(txt2 + "\n")
assert ok, "PTC/TVS clearance assert failed"
