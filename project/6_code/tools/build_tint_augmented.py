"""
build_tint_augmented.py -- training-side answer to the water-colour gap (decision V2-D017).

CoralNet pictures carry a strong blue-green water tint (median distance from neutral 24.2) that the Roboflow training pictures almost
never show (5.8; ops/reports/color2_20261016). Instead of altering CoralNet, this adds to the TRAIN split one tinted copy of every
Roboflow training picture: the copy gets the water tint of a randomly chosen real CoralNet scene (Reinhard colour transfer on the a*/b*
channels of LAB: mean and spread matched; lightness untouched, so shapes and haze stay as they were). Validation and test stay raw.

Tint references: CoralNet images (data/Coralnet, original colours) that are NOT in the CoralNet test cohort and NOT Detector-Boxing
det_test / det_val images, so no evaluation image contributes anything to training. Only their colour statistics are used.

Output data/detector-tint/:
  images/train/<stem>__tint.jpg, labels/train/<stem>__tint.txt (labels copied: geometry is unchanged)
  data.yaml   train = [../detector/images/train, images/train]; val/test = ../detector/images/{val,test}  (no 'path' key)
  tint_log.csv  copy, source image, reference image, reference a*/b* mean and std, sha256
  references.csv  the reference pool with its statistics

  & $env:THESIS_PY ops/tools/build_tint_augmented.py            dry run (counts, reference pool)
  & $env:THESIS_PY ops/tools/build_tint_augmented.py --apply    writes data/detector-tint (refuses to overwrite)
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import io
import random
import shutil
import sys
import time
from datetime import datetime
from pathlib import Path

import cv2
import numpy as np
import pandas as pd
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))
import jpeg_meta  # noqa: E402
import v2common as vc  # noqa: E402

V2 = vc.V2
DET = V2 / "data" / "detector"
OUT = V2 / "data" / "detector-tint"
SEED = 20261016


def ab_stats(rgb: np.ndarray) -> tuple[float, float, float, float]:
    lab = cv2.cvtColor(rgb, cv2.COLOR_RGB2LAB).astype(np.float32)
    return (float(lab[..., 1].mean()), float(lab[..., 1].std()), float(lab[..., 2].mean()), float(lab[..., 2].std()))


def tint(rgb: np.ndarray, ref: tuple[float, float, float, float]) -> np.ndarray:
    """Reinhard transfer on a* and b* only (mean and std matched to the reference); L (lightness) unchanged."""
    lab = cv2.cvtColor(rgb, cv2.COLOR_RGB2LAB).astype(np.float32)
    for c, (m, s) in ((1, ref[0:2]), (2, ref[2:4])):
        ch = lab[..., c]
        lab[..., c] = (ch - ch.mean()) / (ch.std() + 1e-6) * s + m
    return cv2.cvtColor(np.clip(lab, 0, 255).astype(np.uint8), cv2.COLOR_LAB2RGB)


def excluded_photos() -> set:
    """Photo names that may never serve as references: the CoralNet test cohort and Detector-Boxing det_test / det_val."""
    ex = set(pd.read_csv(vc.EXCLUDED_PHOTOS)["basename"].str.upper())
    sel = pd.read_csv(V2 / "data" / "Detector-Boxing" / "selection.csv")
    ex |= set(sel.loc[sel["det_split"].isin(["det_test", "det_val"]), "basename"].str.upper())
    return ex


def reference_pool(n: int, rng: random.Random) -> pd.DataFrame:
    ex = excluded_photos()
    files = [p for p in sorted((V2 / "data" / "Coralnet").rglob("*.JPG")) if p.name.upper() not in ex]
    rows = []
    for p in rng.sample(files, min(n, len(files))):
        with Image.open(p) as im:
            im.draft("RGB", (im.width // 4, im.height // 4))
            a = np.asarray(im.convert("RGB"))
        am, asd, bm, bsd = ab_stats(a)
        rows.append(dict(reference=str(p.relative_to(V2)).replace("\\", "/"), a_mean=am, a_std=asd, b_mean=bm, b_std=bsd))
    return pd.DataFrame(rows)


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--apply", action="store_true")
    ap.add_argument("--n-references", type=int, default=300)
    a = ap.parse_args()
    rng = random.Random(SEED)
    train = sorted(p for p in (DET / "images" / "train").glob("*") if p.suffix.lower() in vc.IMG_EXT)
    print(f"train pictures {len(train)} -> {len(train)} tinted copies; excluded from references: {len(excluded_photos())} photo names")
    if not a.apply:
        print("dry run: nothing written (use --apply)")
        return
    if OUT.exists():
        raise SystemExit(f"{OUT} exists; refusing to overwrite")
    start = datetime.now()
    refs = reference_pool(a.n_references, rng)
    (OUT / "images" / "train").mkdir(parents=True)
    (OUT / "labels" / "train").mkdir(parents=True)
    refs.to_csv(OUT / "references.csv", index=False)
    with open(OUT / "tint_log.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=["copy", "source", "reference", "a_mean", "a_std", "b_mean", "b_std", "sha256"])
        w.writeheader()
        for i, p in enumerate(train, 1):
            r = refs.iloc[rng.randrange(len(refs))]
            src = Image.open(io.BytesIO(p.read_bytes()))
            out = tint(np.asarray(src.convert("RGB")), (r.a_mean, r.a_std, r.b_mean, r.b_std))
            name = f"{p.stem}__tint.jpg"
            data = jpeg_meta.save_like(src, out) if src.format == "JPEG" else _png_to_jpg(out)
            (OUT / "images" / "train" / name).write_bytes(data)
            lab = DET / "labels" / "train" / f"{p.stem}.txt"
            shutil.copy2(lab, OUT / "labels" / "train" / f"{p.stem}__tint.txt")
            w.writerow(dict(copy=name, source=p.name, reference=r.reference, a_mean=round(r.a_mean, 2), a_std=round(r.a_std, 2),
                            b_mean=round(r.b_mean, 2), b_std=round(r.b_std, 2), sha256=hashlib.sha256(data).hexdigest()))
            time.sleep(0.05)
            if i % 100 == 0 and vc.new_disk_errors(start):
                sys.exit("STOPPED: new disk errors in the Windows log")
    (OUT / "data.yaml").write_text("train:\n  - ../detector/images/train\n  - images/train\nval: ../detector/images/val\n"
                                   "test: ../detector/images/test\nnc: 1\nnames:\n  0: coral\n", encoding="utf-8")
    print(f"wrote {OUT}: {len(train)} tinted copies; references {len(refs)}; new disk errors {vc.new_disk_errors(start)}")


def _png_to_jpg(arr: np.ndarray) -> bytes:
    b = io.BytesIO()
    Image.fromarray(arr).save(b, format="JPEG", quality=95)
    return b.getvalue()


if __name__ == "__main__":
    main()
