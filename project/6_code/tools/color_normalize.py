"""
*** REJECTED (Rai, 2026-10-16, V2-D016): Pipeline-V2 uses the original colours. Kept only as a record of the test; do not use. ***

color_normalize.py -- colour normalisation for Pipeline-V2 images (no colour reference exists, so this evens out the water cast and
brightness; it does not recover true colours).

Method (whole image):
  1. Clip-safe gray-world white balance: each channel is scaled so the three channel means become equal (their average). A gain above 1
     is capped so that at most CLIP_PCT % of that channel's pixels saturate, and at MAX_GAIN (1.6); a gain below 1 is floored at MIN_GAIN.
  2. Optional CLAHE (contrast-limited adaptive histogram equalisation) on the lightness channel of LAB only (colour channels untouched),
     clip limit 2.0, 8x8 tiles.
The source is never edited. Metadata is kept with jpeg_meta.save_like (EXIF checked tag by tag).

  normalize(rgb_uint8, clahe=True) -> (rgb_uint8, gains_rgb)

CLI:
  & $env:THESIS_PY ops/tools/color_normalize.py coralnet --check N      N sample images -> ops/work/cc_check (nothing in data/)
  & $env:THESIS_PY ops/tools/color_normalize.py coralnet --apply        data/Coralnet -> data/Coralnet-CC (same layout), cc_log.csv
  & $env:THESIS_PY ops/tools/color_normalize.py detector --apply        data/detector images -> data/detector-cc (labels copied as is)
Writes one file at a time, paced, and stops if Windows logs a new disk error (the SSD had a USB failure on 2026-10-16).
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import io
import os
import random
import shutil
import subprocess
import sys
import time
from datetime import datetime
from pathlib import Path

import cv2
import numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))
import jpeg_meta  # noqa: E402

V2 = Path(__file__).resolve().parents[2]
MIN_GAIN, MAX_GAIN, CLIP_PCT = 0.7, 1.6, 1.0      # ceiling 1.6 chosen by Rai 2026-10-16 (V2-D014): avoids pink/orange over-correction
CLAHE_CLIP, CLAHE_TILES = 2.0, (8, 8)


def normalize(rgb: np.ndarray, clahe: bool = True) -> tuple[np.ndarray, tuple[float, float, float]]:
    x = rgb.astype(np.float32)
    means = x.reshape(-1, 3).mean(0)
    target = float(means.mean())
    gains = []
    for c in range(3):
        g = target / max(float(means[c]), 1e-6)
        if g > 1.0:
            hi = float(np.percentile(x[..., c], 100 - CLIP_PCT))
            g = min(g, 255.0 / hi if hi > 0 else g, MAX_GAIN)
        else:
            g = max(g, MIN_GAIN)
        gains.append(g)
    y = np.clip(x * np.array(gains, dtype=np.float32), 0, 255).astype(np.uint8)
    if clahe:
        lab = cv2.cvtColor(y, cv2.COLOR_RGB2LAB)
        lab[..., 0] = cv2.createCLAHE(clipLimit=CLAHE_CLIP, tileGridSize=CLAHE_TILES).apply(lab[..., 0])
        y = cv2.cvtColor(lab, cv2.COLOR_LAB2RGB)
    return y, tuple(round(g, 4) for g in gains)


def process_file(src: Path, dst: Path, clahe: bool = True) -> dict:
    st = src.stat()
    raw = src.read_bytes()
    im = Image.open(io.BytesIO(raw))
    out, gains = normalize(np.asarray(im.convert("RGB")), clahe)
    data = jpeg_meta.save_like(im, out)
    dst.parent.mkdir(parents=True, exist_ok=True)
    tmp = dst.with_suffix(dst.suffix + ".tmp")
    tmp.write_bytes(data)
    os.replace(tmp, dst)
    os.utime(dst, ns=(st.st_atime_ns, st.st_mtime_ns))
    return dict(gain_r=gains[0], gain_g=gains[1], gain_b=gains[2], clahe=clahe, max_gain=MAX_GAIN,
                sha256_source=hashlib.sha256(raw).hexdigest(), sha256_cc=hashlib.sha256(data).hexdigest())


START = datetime.now()


def new_disk_errors() -> int:
    if os.name != "nt":
        return 0
    ps = ("(Get-WinEvent -FilterHashtable @{LogName='System'; StartTime='%s'} -ErrorAction SilentlyContinue | "
          "Where-Object { $_.ProviderName -match '^disk$|Ntfs|UASPStor' -and $_.Id -ne 98 }).Count" % START.strftime("%Y-%m-%dT%H:%M:%S"))
    out = subprocess.run(["powershell", "-NoProfile", "-Command", ps], capture_output=True, text=True).stdout.strip()
    return int(out or 0)


def run(pairs: list[tuple[Path, Path, str]], log_path: Path, clahe: bool, pace: float = 0.05) -> None:
    done = set()
    if log_path.exists():
        with open(log_path, encoding="utf-8") as f:
            done = {r["file"] for r in csv.DictReader(f)}
    todo = [p for p in pairs if p[2] not in done]
    print(f"{len(pairs)} images, {len(done)} done, {len(todo)} to do")
    cols = ["file", "gain_r", "gain_g", "gain_b", "clahe", "max_gain", "sha256_source", "sha256_cc"]
    new = not log_path.exists()
    log_path.parent.mkdir(parents=True, exist_ok=True)
    with open(log_path, "a", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=cols)
        if new:
            w.writeheader()
        for i, (src, dst, key) in enumerate(todo, 1):
            rec = process_file(src, dst, clahe)
            w.writerow(dict(file=key, **rec))
            f.flush()
            time.sleep(pace)
            if i % 200 == 0:
                e = new_disk_errors()
                print(f"{i}/{len(todo)} done, new disk errors {e}", flush=True)
                if e:
                    sys.exit(f"STOPPED: {e} new disk error(s) in the Windows log; resume later with the same command")
    print(f"done; new disk errors {new_disk_errors()}")


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("target", choices=["coralnet", "detector"])
    ap.add_argument("--check", type=int, metavar="N")
    ap.add_argument("--apply", action="store_true")
    ap.add_argument("--no-clahe", action="store_true")
    a = ap.parse_args()
    clahe = not a.no_clahe
    if a.target == "coralnet":
        src_root, dst_root = V2 / "data" / "Coralnet", V2 / "data" / "Coralnet-CC"
        files = sorted(p for p in src_root.rglob("*") if p.suffix.upper() == ".JPG")
    else:
        src_root, dst_root = V2 / "data" / "detector", V2 / "data" / "detector-cc"
        files = sorted(p for p in (src_root / "images").rglob("*") if p.suffix.lower() in (".jpg", ".jpeg", ".png"))
    if a.check:
        out = V2 / "ops" / "work" / "cc_check" / a.target
        for p in random.Random(20261016).sample(files, a.check):
            rec = process_file(p, out / p.name, clahe)
            print(f"{p.relative_to(src_root)}: gains R {rec['gain_r']} G {rec['gain_g']} B {rec['gain_b']}")
        print(f"check OK: {a.check} images -> {out} (data/ untouched)")
        return
    if not a.apply:
        raise SystemExit("give --check N or --apply")
    if a.target == "detector" and not dst_root.exists():
        for name in ("labels", "data.yaml", "manifest.csv", "report.md", "report.json"):     # labels and splits identical to data/detector
            s = src_root / name
            if s.is_dir():
                shutil.copytree(s, dst_root / name, ignore=shutil.ignore_patterns("*.cache"))
            elif s.exists():
                dst_root.mkdir(parents=True, exist_ok=True)
                shutil.copy2(s, dst_root / name)
    pairs = [(p, dst_root / p.relative_to(src_root), str(p.relative_to(src_root)).replace("\\", "/")) for p in files]
    run(pairs, dst_root / "cc_log.csv", clahe)


if __name__ == "__main__":
    main()
