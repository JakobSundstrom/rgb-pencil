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
print(txt); (CAD/"interference_v4.txt").write_text(txt + "\n")
