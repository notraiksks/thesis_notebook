"""Find large colonies the frozen detector scores below its threshold, on the 300 batch-1 CoralNet photos (V2-0059 follow-up).

Step 1 (slow, CPU, cached): frozen seed-0 detector, same inference as make_stage2_crops, conf >= 0.01 -> ops/results/batch1_lowconf/preds.json.
Step 2: candidate = box with area >= --min-area of the photo, conf in [--lo, threshold), not already covered by a kept box
(no kept box with IoU >= 0.5 or covering >= 70 % of it). Candidates in one photo are merged by NMS (IoU 0.3) into regions.
Outputs ops/reports/missed_large_20261018/: candidates.csv, summary.json, contact sheets (largest regions first) for Rai to judge.
Diagnostic only: no threshold or detector change (frozen, V2-0042). Batch-1 photos are pool images (no test cohort, no det_test).

    & $env:THESIS_PY ops/tools/scan_missed_large.py
"""
import argparse
import csv
import json
import sys
from pathlib import Path

import cv2
import numpy as np

V2 = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(V2 / "ops" / "tools"))
import eval_coralnet as ec  # noqa: E402
import v2common as vc  # noqa: E402

BATCH = V2 / "data" / "stage2-crops" / "batch1"
IMAGES = V2 / "data" / "Coralnet"
PREDS = V2 / "ops" / "results" / "batch1_lowconf" / "preds.json"


def predict_all(rels: list[str]) -> dict:
    if PREDS.exists():
        return json.loads(PREDS.read_text())
    final = json.loads((V2 / "ops" / "configs" / "final_detector.json").read_text())
    s = final["seeds"][0]
    if vc.sha256_file(V2 / s["weights"]) != s["weights_sha256"]:
        sys.exit("weights differ from final_detector.json")
    fn = ec.ultralytics_predict_fn(str(V2 / s["weights"]), "cpu")
    inf = final["inference"]
    out = {"run_id": s["run_id"], "threshold": s["det_val_threshold"], "inference": inf, "conf_min": 0.01, "images": {}}
    for k, rel in enumerate(rels, 1):
        img = cv2.imread(str(IMAGES / rel))                           # BGR, as eval_coralnet.predict
        b, c = ec.predict_image(fn, img, inf["mode"], inf["imgsz"])
        out["images"][rel] = {"width": img.shape[1], "height": img.shape[0],
                              "boxes": np.round(b, 1).tolist(), "conf": np.round(c, 5).tolist()}
        if k % 25 == 0:
            print(f"{k}/{len(rels)}", flush=True)
    PREDS.parent.mkdir(parents=True, exist_ok=True)
    PREDS.write_text(json.dumps(out))
    return out


def coverage(a: np.ndarray, b: np.ndarray) -> np.ndarray:
    """Fraction of each box in a covered by each box in b."""
    ix1 = np.maximum(a[:, None, 0], b[None, :, 0]); iy1 = np.maximum(a[:, None, 1], b[None, :, 1])
    ix2 = np.minimum(a[:, None, 2], b[None, :, 2]); iy2 = np.minimum(a[:, None, 3], b[None, :, 3])
    inter = np.clip(ix2 - ix1, 0, None) * np.clip(iy2 - iy1, 0, None)
    return inter / ((a[:, 2] - a[:, 0]) * (a[:, 3] - a[:, 1]))[:, None]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--min-area", type=float, default=0.05)
    ap.add_argument("--lo", type=float, default=0.15)
    ap.add_argument("--out", default=str(V2 / "ops" / "reports" / "missed_large_20261018"))
    a = ap.parse_args()

    meta = {r["new_relpath"]: r for r in csv.DictReader(open(BATCH / "images.csv", newline=""))}
    preds = predict_all(sorted(meta))
    thr = preds["threshold"]
    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)

    rows = []
    for rel, p in preds["images"].items():
        W, H = p["width"], p["height"]
        b = np.array(p["boxes"], float).reshape(-1, 4); c = np.array(p["conf"], float)
        area = (b[:, 2] - b[:, 0]) * (b[:, 3] - b[:, 1]) / (W * H)
        kept = b[c >= thr]
        cand = (c >= a.lo) & (c < thr) & (area >= a.min_area)
        if not cand.any():
            continue
        cb, cc, ca = b[cand], c[cand], area[cand]
        if len(kept):
            covered = (ec.iou_matrix(cb, kept).max(1) >= 0.5) | (coverage(cb, kept).max(1) >= 0.7)
            cb, cc, ca = cb[~covered], cc[~covered], ca[~covered]
        if not len(cb):
            continue
        for i in ec.nms(cb, cc, 0.3):
            m = meta[rel]
            rows.append(dict(image=rel, site=m["site"], depth=m["depth"], month=m["month"], conf=round(float(cc[i]), 3),
                             area=round(float(ca[i]), 3), x1=cb[i, 0], y1=cb[i, 1], x2=cb[i, 2], y2=cb[i, 3],
                             n_kept_in_photo=int(len(kept))))

    rows.sort(key=lambda r: -r["area"])
    for k, r in enumerate(rows, 1):
        r["region_id"] = k
    fields = ["region_id", "image", "site", "depth", "month", "conf", "area", "x1", "y1", "x2", "y2", "n_kept_in_photo"]
    with open(out / "candidates.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=fields)
        w.writeheader()
        w.writerows(rows)

    # contact sheets: 4 x 3 tiles, each = region with 15 % context, red box = candidate, yellow = kept boxes overlapping the tile
    tile, per = 480, 12
    for s0 in range(0, len(rows), per):
        sheet = np.zeros((3 * (tile + 30), 4 * tile, 3), np.uint8)
        for j, r in enumerate(rows[s0:s0 + per]):
            img = cv2.imread(str(IMAGES / r["image"]))
            H, W = img.shape[:2]
            bw, bh = r["x2"] - r["x1"], r["y2"] - r["y1"]
            side = max(bw, bh) * 1.3
            cx, cy = (r["x1"] + r["x2"]) / 2, (r["y1"] + r["y2"]) / 2
            X1, Y1 = int(max(0, cx - side / 2)), int(max(0, cy - side / 2))
            X2, Y2 = int(min(W, cx + side / 2)), int(min(H, cy + side / 2))
            p = preds["images"][r["image"]]
            for bb, cc in zip(p["boxes"], p["conf"]):
                if cc >= thr:
                    cv2.rectangle(img, tuple(map(int, bb[:2])), tuple(map(int, bb[2:])), (0, 255, 255), 6)
            cv2.rectangle(img, (int(r["x1"]), int(r["y1"])), (int(r["x2"]), int(r["y2"])), (0, 0, 255), 10)
            crop = img[Y1:Y2, X1:X2]
            sc = tile / max(crop.shape[:2])
            crop = cv2.resize(crop, None, fx=sc, fy=sc, interpolation=cv2.INTER_AREA)
            gy, gx = divmod(j, 4)
            y0, x0 = gy * (tile + 30), gx * tile
            sheet[y0 + 30:y0 + 30 + crop.shape[0], x0:x0 + crop.shape[1]] = crop
            cv2.putText(sheet, f"#{r['region_id']} {Path(r['image']).stem} conf {r['conf']:.2f} area {r['area']:.2f}",
                        (x0 + 6, y0 + 21), cv2.FONT_HERSHEY_SIMPLEX, 0.55, (255, 255, 255), 1, cv2.LINE_AA)
        cv2.imwrite(str(out / f"sheet_{s0 // per + 1:02d}.jpg"), sheet, [cv2.IMWRITE_JPEG_QUALITY, 88])

    imgs = {r["image"] for r in rows}
    by_cell = {}
    for r in rows:
        k = f"{r['site']}|{r['depth']}"
        by_cell[k] = by_cell.get(k, 0) + 1
    summary = dict(n_photos=len(preds["images"]), threshold=thr, lo=a.lo, min_area=a.min_area,
                   n_regions=len(rows), n_photos_with_region=len(imgs),
                   n_regions_area_ge_0_10=sum(r["area"] >= 0.10 for r in rows),
                   n_regions_area_ge_0_20=sum(r["area"] >= 0.20 for r in rows),
                   regions_by_site_depth=by_cell, preds=str(PREDS.relative_to(V2)))
    (out / "summary.json").write_text(json.dumps(summary, indent=1))
    print(json.dumps(summary, indent=1))


if __name__ == "__main__":
    main()
