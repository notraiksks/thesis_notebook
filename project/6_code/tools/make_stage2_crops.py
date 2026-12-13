"""
make_stage2_crops.py -- Stage 2 input: crops of the frozen V2 detector's boxes on CoralNet images (data/Coralnet, original colours).

Image pool (never a photo on the exclusion list, its quadrats, or det_val/det_test quadrats, any month): pool_images() below; 1,500 images /
752 quadrats on 2026-10-18 (V2-0045). Train / val split: quadrat_splits() fixes the split of EVERY pool quadrat once (80/20 per
site x depth, seed 20261018) in data/stage2-crops/quadrat_splits.csv, so all labelling batches share it (review V2-0047).
Detector: detector() = one seed of ops/configs/final_detector.json with EXACTLY the inference used to score it (eval_coralnet:
cv2 read, conf >= 0.01, NMS IoU 0.6, max_det 1000, frozen mode and size), then the seed's det_val threshold.
Crop = the box enlarged by --pad (fraction of the box side, each side), clipped to the image, JPEG q95 at native resolution.

  pilot:  & $env:THESIS_PY ops/tools/make_stage2_crops.py --sample 36 --out data/stage2-crops/pilot
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))
import eval_coralnet as ec  # noqa: E402
import v2common as vc  # noqa: E402

V2 = vc.V2
LIB = V2 / "data" / "Coralnet"
PKG = V2 / "data" / "Detector-Boxing"
EXCLUDED = vc.EXCLUDED_PHOTOS
FINAL = V2 / "ops" / "configs" / "final_detector.json"
QSPLIT = V2 / "data" / "stage2-crops" / "quadrat_splits.csv"
SEED = 20261018
SPLIT_SEED, VAL_FRAC = 20261018, 0.20


def norm(s: str) -> str:
    return s.replace("\\", "/").lower()


def pool_images() -> pd.DataFrame:
    pm = pd.read_csv(LIB / "path_map.csv")
    pm["quadrat_key"] = pm.station + "|" + pm.transect + "|" + pm.quadrat.astype(str)
    excluded = set(pd.read_csv(EXCLUDED)["processed_relpath"].map(norm))
    is_excluded = pm.source_relpath.map(norm).isin(excluded)
    sel = pd.read_csv(PKG / "selection.csv")
    blocked = set(pm[is_excluded].quadrat_key) | set(sel[sel.det_split.isin(["det_val", "det_test"])].quadrat_key)
    pool = pm[~is_excluded & ~pm.quadrat_key.isin(blocked)].copy()
    assert not pool.source_relpath.map(norm).isin(excluded).any()
    return pool


def quadrat_splits() -> pd.DataFrame:
    """train / val for every pool quadrat, drawn once (stratified by site x depth) and persisted; later calls read the file."""
    if QSPLIT.exists():
        return pd.read_csv(QSPLIT)
    q = pool_images().groupby("quadrat_key")[["site", "depth"]].first().reset_index().sort_values("quadrat_key")
    rng = np.random.default_rng(SPLIT_SEED)
    val = set()
    for _, g in q.groupby(["site", "depth"]):
        keys = g.quadrat_key.to_numpy()
        val |= set(rng.choice(keys, size=max(1, round(VAL_FRAC * len(keys))), replace=False))
    q["split"] = np.where(q.quadrat_key.isin(val), "val", "train")
    QSPLIT.parent.mkdir(parents=True, exist_ok=True)
    q.to_csv(QSPLIT, index=False)
    return q


def detector(seed: int = 0, device: str = "cpu"):
    """(seed record, detect(path) -> (boxes xyxy, conf)) with the frozen inference settings and det_val threshold."""
    final = json.loads(FINAL.read_text(encoding="utf-8"))
    s = next(x for x in final["seeds"] if x["seed"] == seed)
    if vc.sha256_file(V2 / s["weights"]) != s["weights_sha256"]:
        sys.exit("weights differ from final_detector.json")
    fn = ec.ultralytics_predict_fn(str(V2 / s["weights"]), device)
    inf = final["inference"]

    def detect(path: Path) -> tuple[np.ndarray, np.ndarray]:
        import cv2
        img = cv2.imread(str(path))                                   # BGR, exactly as eval_coralnet.predict
        if img is None:
            sys.exit(f"cannot read {path}")
        b, c = ec.predict_image(fn, img, inf["mode"], inf["imgsz"])
        k = c >= s["det_val_threshold"]
        return b[k], c[k]
    return s | dict(inference=inf, final_detector_sha256=vc.sha256_file(FINAL)), detect


def crop_box(b, w: int, h: int, pad: float) -> tuple[int, int, int, int]:
    x1, y1, x2, y2 = b
    px, py = pad * (x2 - x1), pad * (y2 - y1)
    return int(max(0, np.floor(x1 - px))), int(max(0, np.floor(y1 - py))), int(min(w, np.ceil(x2 + px))), int(min(h, np.ceil(y2 + py)))


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--out", type=Path, required=True)
    ap.add_argument("--sample", type=int, help="stratified sample of N pool images (site x depth x month); default: all")
    ap.add_argument("--run", type=int, default=0, help="which seed of final_detector.json")
    ap.add_argument("--pad", type=float, default=0.10)
    ap.add_argument("--device", default="cpu")
    a = ap.parse_args()
    out = a.out if a.out.is_absolute() else V2 / a.out
    if out.exists():
        sys.exit(f"{out} exists; refusing to overwrite")
    s, detect = detector(a.run, a.device)
    pool = pool_images()
    if a.sample:
        g = pool.groupby(["site", "depth", "month"])
        k = int(np.ceil(a.sample / g.ngroups))
        pool = g.sample(n=k, random_state=SEED).sample(frac=1, random_state=SEED).head(a.sample)
    (out / "crops").mkdir(parents=True)
    rows = []
    for r in pool.sort_values("new_relpath").itertuples(index=False):
        boxes, conf = detect(LIB / r.new_relpath)
        src = Image.open(LIB / r.new_relpath)
        im = src.convert("RGB")
        for i, (b, c) in enumerate(zip(boxes, conf)):
            cb = crop_box(b, *im.size, a.pad)
            cid = f"{Path(r.photo).stem}_{r.month}_{i:03d}"
            p = out / "crops" / f"{cid}.jpg"
            from exif_crop import save_with_exif
            save_with_exif(src, im.crop(cb), p, document_name=f"Pipeline-V2 Stage 2 crop of data/Coralnet/{r.new_relpath}; detector box xyxy "
                           f"{', '.join(f'{v:.1f}' for v in b)}; crop xyxy {cb}", quality=95)
            rows.append(dict(crop_id=cid, image=r.new_relpath, site=r.site, depth=r.depth, month=r.month, quadrat_key=r.quadrat_key,
                             x1=round(float(b[0]), 1), y1=round(float(b[1]), 1), x2=round(float(b[2]), 1), y2=round(float(b[3]), 1),
                             conf=round(float(c), 4), cx1=cb[0], cy1=cb[1], cx2=cb[2], cy2=cb[3], crop_w=cb[2] - cb[0], crop_h=cb[3] - cb[1],
                             sha256=vc.sha256_file(p)))
        print(f"{r.new_relpath}: {len(boxes)} boxes")
    df = pd.DataFrame(rows)
    df.to_csv(out / "crops.csv", index=False)
    pool.to_csv(out / "images.csv", index=False)
    (out / "params.json").write_text(json.dumps(dict(run_id=s["run_id"], seed=s["seed"], conf=s["det_val_threshold"], pad=a.pad,
                                                     inference=s["inference"], final_detector_sha256=s["final_detector_sha256"],
                                                     sample=a.sample, sample_seed=SEED, n_images=len(pool), n_crops=len(df)), indent=1))
    print(f"{len(pool)} images, {len(df)} crops -> {out}")


if __name__ == "__main__":
    main()
