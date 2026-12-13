"""
make_stage2_test_labels.py -- health labels for the Stage 2 / end-to-end TEST (Rai, 2026-10-18, V2-0046): every biologist box on the 20
det_test images gets a health label (LC / PB / DC / DCA / OTHERS / UNSURE). Boxes: the assigned boxer's; on the 10 double-boxed images,
boxer A's (fixed before any label). Both labellers label ALL test boxes independently; disagreements are settled afterwards by a
consensus session (the consensus label is the test ground truth; agreement is reported). det_test was evaluated for the detector on
2026-10-18 (G1, V2-0044); these labels are never used for training, tuning or selection, only for the one Stage 2 / end-to-end test.

Output
  data/stage2-crops/test/          gt_boxes.csv (label_id -> image, box), crops/<label_id>.jpg (box + 10%)   [never given out]
  data/Stage2-Labelling/Test/      Labeller-A/ and Labeller-B/ (same views <label_id>.jpg), labels_A.csv, labels_B.csv, README.md

  & $env:THESIS_PY ops/tools/make_stage2_test_labels.py
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))
import v2common as vc  # noqa: E402
from make_stage2_batch import README, SEED, save_crop_and_view  # noqa: E402
from make_stage2_crops import crop_box  # noqa: E402

V2 = vc.V2
GT = V2 / "data" / "Detector-Boxing" / "eval" / "det_test_gt.json"
IMAGES = V2 / "data" / "Detector-Boxing" / "images"
CROPS = V2 / "data" / "stage2-crops" / "test"
PKG = V2 / "data" / "Stage2-Labelling" / "Test"


def main() -> None:
    for p in (CROPS, PKG):
        if p.exists():
            sys.exit(f"{p} exists; refusing to overwrite")
    gt = json.loads(GT.read_text(encoding="utf-8"))
    assert gt["split"] == "det_test" and len(gt["images"]) == 20
    rows = []
    for name, e in sorted(gt["images"].items()):
        boxer = "A" if e["assigned"] == "A+B" else e["assigned"]
        for i, b in enumerate(e["boxes"][boxer]):
            rows.append(dict(image=name, boxer=boxer, box_index=i, x1=b[0], y1=b[1], x2=b[2], y2=b[3]))
    df = pd.DataFrame(rows).sample(frac=1, random_state=SEED).reset_index(drop=True)
    df.insert(0, "label_id", [f"T-{i + 1:04d}" for i in range(len(df))])
    (CROPS / "crops").mkdir(parents=True)
    (CROPS / "_views").mkdir()
    for name, g in df.groupby("image"):
        src = Image.open(IMAGES / name)
        im = src.convert("RGB")
        for r in g.itertuples():
            save_crop_and_view(src, im, (r.x1, r.y1, r.x2, r.y2), CROPS / "crops" / f"{r.label_id}.jpg", CROPS / "_views" / f"{r.label_id}.jpg",
                               f"data/Detector-Boxing/images/{name}", box_kind=f"biologist box (boxer {r.boxer})")
    for x in ("A", "B"):
        d = PKG / f"Labeller-{x}"
        d.mkdir(parents=True)
        for r in df.itertuples():
            (d / f"{r.label_id}.jpg").write_bytes((CROPS / "_views" / f"{r.label_id}.jpg").read_bytes())
        pd.DataFrame(dict(label_id=df.label_id.sort_values(), label="", comment="")).to_csv(PKG / f"labels_{x}.csv", index=False)
    readme = README.replace("batch 1", "TEST set").replace(
        "- Work alone; do not compare answers (about 100 pictures are in both folders, to measure agreement).",
        "- Both of you label ALL pictures (the two folders are identical). Work alone; do not compare answers until both sheets are "
        "complete. Afterwards you meet once to agree on a final label where your labels differ (Claude prepares the list).")
    (PKG / "README.md").write_text(readme.format(nA=len(df), nB=len(df)), encoding="utf-8")
    df.to_csv(CROPS / "gt_boxes.csv", index=False)
    print(f"{len(df)} test boxes from {df.image.nunique()} images -> {PKG}")


if __name__ == "__main__":
    main()
