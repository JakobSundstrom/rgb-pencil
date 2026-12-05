#!/usr/bin/env python3
import os, sys, subprocess, shutil, time
from pathlib import Path

BIN = os.environ.get("BAMBU_STUDIO", "bambu-studio")
PRO = (Path(__file__).resolve().parents[1] / "filament_slice/profiles")
STL = (Path(__file__).resolve().parents[1] / "cad_rgb_v4_1/stl")
OUT = (Path(__file__).resolve().parents[1] / "filament_slice_v4_1")
MACHINE = PRO / "machine_p2s_04.json"
FILAMENT = PRO / "filament_pla_124.json"

JOBS = [
    ("spets",     STL/"spets.stl",     PRO/"process_020_pla_gyroid_brim.json", "svart"),
    ("kropp_a",   STL/"kropp_a.stl",   PRO/"process_020_pla_gyroid_brim.json", "gul"),
    ("koppling",  STL/"koppling.stl",  PRO/"process_020_pla_gyroid.json",      "gul"),
    ("kropp_b",   STL/"kropp_b.stl",   PRO/"process_020_pla_gyroid_brim.json", "gul"),
    ("hylsa",     STL/"hylsa.stl",     PRO/"process_020_pla_gyroid.json",      "svart"),
    ("sudd_100",  STL/"sudd.stl",      PRO/"process_020_pla_sudd_100.json",    "vit"),
    ("reflektor", STL/"reflektor.stl", PRO/"process_020_pla_gyroid.json",      "vit"),
]

def env():
    e = os.environ.copy()
    lib = os.environ.get("BAMBU_STUDIO_LIB")
    if lib:
        e["LD_LIBRARY_PATH"] = lib + ((":" + e["LD_LIBRARY_PATH"]) if e.get("LD_LIBRARY_PATH") else "")
    e["LC_ALL"] = "C"
    e["DISPLAY"] = os.environ.get("DISPLAY", ":99")
    return e

def slice_one(name, stl, process, selected=None):
    if selected and name not in selected:
        return 0
    outdir = OUT / "gcode" / name
    datadir = OUT / "datadir" / name
    logdir = OUT / "logs"
    logdir.mkdir(parents=True, exist_ok=True)
    if outdir.exists():
        shutil.rmtree(outdir)
    outdir.mkdir(parents=True)
    datadir.mkdir(parents=True, exist_ok=True)
    argv = [
        "xvfb-run", "-a",
        BIN,
        "--datadir", str(datadir),
        "--load-settings", f"{MACHINE};{process}",
        "--load-filaments", str(FILAMENT),
        "--orient", "0",
        "--arrange", "1",
        "--ensure-on-bed",
        "--slice", "0",
        "--outputdir", str(outdir),
        "--export-3mf", f"{name}.3mf",
        "--debug", "2",
        str(stl),
    ]
    log = logdir / f"{name}.log"
    print(f"=== slicing {name} ===", flush=True)
    print("  " + " ".join(argv), flush=True)
    t0 = time.time()
    with log.open("w") as f:
        r = subprocess.run(argv, env=env(), stdout=f, stderr=subprocess.STDOUT, text=True)
    dt = time.time() - t0
    print(f"  exit={r.returncode} elapsed={dt:.1f}s log={log}", flush=True)
    # list outputs
    for p in sorted(outdir.rglob("*")):
        if p.is_file():
            print(f"    {p.relative_to(outdir)}  {p.stat().st_size}", flush=True)
    return r.returncode

if __name__ == "__main__":
    selected = sys.argv[1:] or None
    rc = 0
    for name, stl, process, color in JOBS:
        r = slice_one(name, stl, process, selected)
        if r:
            rc = r
    sys.exit(rc)
