#!/usr/bin/env python3
"""
session_end.py (Pipeline-V2) -- end-of-session routine for a shared machine (internet cafe).

    & $env:THESIS_PY ops/tools/session_end.py --pack [OUT_DIR] [--with-weights]   zip what cannot be regenerated
    & $env:THESIS_PY ops/tools/session_end.py                                     just the checklist and the credential scan

Default OUT_DIR: <Thesis>/_archive/session_packs (shared with version 1). The pack holds: ops/LOG.md, STATUS.md, DEVIATIONS.md,
machine.json, configs/, results/ (run JSONs, runs.csv, calibration), reports/, logs/, CLAUDE.md, README.md, the data reports
(data/detector/report.*, manifest.csv, data.yaml, raw download_info.json), small files of every training run (results.csv,
args.yaml) and a pip freeze. Model weights only with --with-weights. Never images, the raw downloads, `.env` files or any credential.
Copy the zip to storage that survives this machine. Nothing here logs you out of Claude Code: run /logout yourself.
"""
from __future__ import annotations

import argparse
import datetime as dt
import os
import subprocess
import sys
import zipfile
from pathlib import Path

V2 = Path(__file__).resolve().parents[2]
THESIS = V2.parent
OPS = V2 / "ops"
PACK_DIR = THESIS / "_archive" / "session_packs"
SECRET_NAMES = (".credentials.json", ".claude.json", ".env")
CHECKLIST = """
End-of-session checklist (shared machine)
  [ ] pack made and copied OFF this machine (USB drive / cloud)
  [ ] ops/LOG.md entries closed, ops/STATUS.md refreshed (both are in the pack)
  [ ] Claude Code: type /logout
  [ ] browser: signed out of claude.ai, Roboflow, Google; no saved passwords
  [ ] background jobs stopped (Task Manager), GPU free for the next user
  [ ] no credential-like file inside the Thesis folder (checked below)
"""


def secrets_in(root: Path) -> list[str]:
    hits = []
    for dp, dns, fns in os.walk(root):
        dns[:] = [d for d in dns if d not in (".venv", "__pycache__", "images", "labels")]
        for n in fns:
            if n in SECRET_NAMES or n.lower().startswith("id_rsa") or n.lower().endswith((".pem", ".key")):
                hits.append(str(Path(dp, n)))
    return hits


def pack(out_dir: Path, with_weights: bool) -> Path:
    out_dir.mkdir(parents=True, exist_ok=True)
    machine = os.environ.get("THESIS_MACHINE", "machine")
    out = out_dir / f"pipeline_v2_session_{machine}_{dt.datetime.now():%Y%m%d_%H%M}.zip"
    n = 0
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
        def add(p: Path):
            nonlocal n
            if p.is_file() and p.name not in SECRET_NAMES and p.stat().st_size < 200e6:
                z.write(p, ("Pipeline-V2/" + p.relative_to(V2).as_posix())); n += 1
        for f in ("LOG.md", "STATUS.md", "DEVIATIONS.md", "machine.json"):
            add(OPS / f)
        for d in ("configs", "results", "reports", "logs", "docs"):
            for f in (OPS / d).rglob("*") if (OPS / d).exists() else []:
                add(f)
        for f in ("CLAUDE.md", "README.md"):
            add(V2 / f)
        det = V2 / "data" / "detector"
        for f in ("report.md", "report.json", "manifest.csv", "data.yaml"):
            add(det / f)
        for f in (V2 / "data" / "raw").rglob("download_info.json"):
            add(f)
        for f in (V2 / "runs").rglob("*") if (V2 / "runs").exists() else []:
            if f.suffix in (".csv", ".yaml", ".json") or (with_weights and f.suffix == ".pt" and f.name == "best.pt"):
                add(f)
        py = os.environ.get("THESIS_PY") or sys.executable
        z.writestr("Pipeline-V2/ops/reports/pip_freeze_at_pack.txt",
                   subprocess.run([py, "-m", "pip", "freeze"], capture_output=True, text=True).stdout); n += 1
    print(f"packed {n} files -> {out}  ({out.stat().st_size / 1e6:.1f} MB). Copy it to storage that survives this machine.")
    return out


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--pack", nargs="?", const=str(PACK_DIR), default=None, metavar="OUT_DIR")
    ap.add_argument("--with-weights", action="store_true", help="also pack best.pt of every run (~22 MB each)")
    a = ap.parse_args()
    print(f"Pipeline-V2 {V2}")
    if a.pack is not None:
        pack(Path(a.pack), a.with_weights)
    print(CHECKLIST)
    hits = secrets_in(V2)
    if hits:
        print("!! credential-like files inside Pipeline-V2 (never packed; remove them from the shared SSD):", *hits, sep="\n   ")
    else:
        print("ok: no credential-like files found in Pipeline-V2")


if __name__ == "__main__":
    main()
