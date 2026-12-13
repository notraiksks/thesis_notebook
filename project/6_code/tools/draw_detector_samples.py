"""Draw the frozen detector's boxes on a sample of batch-1 CoralNet photos (for showing, not for evaluation).

Boxes come from data/stage2-crops/batch1/crops.csv (frozen detector 1a74128a7c, conf >= 0.44701, see params.json);
no new inference. Only batch-1 photos (pool images: no test cohort, no det_test). One photo per site x depth first,
then random fill, seeded.

    & $env:THESIS_PY ops/tools/draw_detector_samples.py --n 12
"""
import argparse
import csv
import json
import random
from collections import defaultdict
from pathlib import Path

import cv2

ROOT = Path(__file__).resolve().parents[2]
BATCH = ROOT / "data" / "stage2-crops" / "batch1"
IMAGES = ROOT / "data" / "Coralnet"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--n", type=int, default=12)
    ap.add_argument("--seed", type=int, default=20261018)
    ap.add_argument("--long-side", type=int, default=2048)
    ap.add_argument("--out", default=str(ROOT / "ops" / "reports" / "detector_samples_20261018"))
    a = ap.parse_args()

    params = json.loads((BATCH / "params.json").read_text())
    boxes = defaultdict(list)
    meta = {}
    with open(BATCH / "crops.csv", newline="") as f:
        for r in csv.DictReader(f):
            boxes[r["image"]].append(r)
            meta[r["image"]] = (r["site"], r["depth"], r["month"])

    rng = random.Random(a.seed)
    groups = defaultdict(list)
    for img in sorted(boxes):
        groups[meta[img][:2]].append(img)
    picked = [rng.choice(groups[g]) for g in sorted(groups)]
    rest = [i for i in sorted(boxes) if i not in picked]
    rng.shuffle(rest)
    picked = (picked + rest)[: a.n] if len(picked) < a.n else rng.sample(picked, a.n)

    out = Path(a.out)
    out.mkdir(parents=True, exist_ok=True)
    rows = []
    for k, img_rel in enumerate(sorted(picked, key=lambda p: meta[p]), 1):
        img = cv2.imread(str(IMAGES / img_rel))                       # BGR, same read as eval_coralnet
        assert img is not None, img_rel
        s = a.long_side / max(img.shape[:2])
        img = cv2.resize(img, None, fx=s, fy=s, interpolation=cv2.INTER_AREA)
        th = max(2, round(img.shape[1] / 700))
        for r in boxes[img_rel]:
            x1, y1, x2, y2 = (round(float(r[c]) * s) for c in ("x1", "y1", "x2", "y2"))
            cv2.rectangle(img, (x1, y1), (x2, y2), (0, 255, 255), th)
            cv2.putText(img, f"{float(r['conf']):.2f}", (x1 + th, max(y1 - th, 14)),
                        cv2.FONT_HERSHEY_SIMPLEX, 0.5 * th / 2, (0, 255, 255), th // 2 + 1, cv2.LINE_AA)
        site, depth, month = meta[img_rel]
        caption = f"{site} | {depth} | {month} | {Path(img_rel).name} | {len(boxes[img_rel])} detector boxes"
        img = cv2.copyMakeBorder(img, 40, 0, 0, 0, cv2.BORDER_CONSTANT, value=(0, 0, 0))  # caption above, not over boxes
        cv2.putText(img, caption, (10, 28), cv2.FONT_HERSHEY_SIMPLEX, 0.8, (255, 255, 255), 2, cv2.LINE_AA)
        name = f"{k:02d}_{site}_{depth}_{month}_{Path(img_rel).stem}.jpg"
        cv2.imwrite(str(out / name), img, [cv2.IMWRITE_JPEG_QUALITY, 90])
        rows.append({"file": name, "image": img_rel, "site": site, "depth": depth, "month": month,
                     "n_boxes": len(boxes[img_rel])})

    with open(out / "index.csv", "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    (out / "README.txt").write_text(
        "Frozen V2 detector (YOLOv8m, run 1a74128a7c, final_detector sha256 "
        f"{params['final_detector_sha256'][:10]}) on CoralNet batch-1 photos, original colours.\n"
        f"Yellow = detector box with confidence >= {params['conf']} (number = confidence). No biologist boxes shown.\n"
        "Detector recall on the biologists' det_test boxes was 0.558: some colonies are missed, some boxes are not coral.\n")
    print(f"{len(rows)} images -> {out}")
    for r in rows:
        print(r["file"], r["n_boxes"])


if __name__ == "__main__":
    main()
