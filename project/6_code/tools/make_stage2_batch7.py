"""
make_stage2_batch7.py -- labelling package 'Batch-7' (preregistration_stage2.json A10 + A11, V2-0115/V2-0118): one package for Matthew (A)
that mixes, in random order, two kinds of patches he cannot tell apart:
  Part B test patches (A10): 4 frozen-detector boxes drawn at random per photo (all if fewer; seed 20261024) from the 173 never-used
      photos in data/stage2-crops/a10_test_photos.csv -> crops in data/stage2-crops/test/part_b/ (the test folder: train_stage2.py and
      colab_sync.py refuse it)
  A11 training patches: every frozen-detector box of the 43 detector-only photos in data/stage2-crops/a11_train_photos.csv
      -> crops in data/stage2-crops/batch7/ (split 'train')
Detector, crop (box + 10%, q95, source EXIF) and labeller view exactly as batches 1-6 (make_stage2_batch.save_crop_and_view); no model
prediction is computed. Package: data/Stage2-Labelling/Batch-7/Labeller-A/S7-xxxx.jpg + labels_A.csv + README.md. Keys stay private:
test/part_b/batch7_key_full.csv (all ids, with part) and batch7/batch7_key.csv (training ids only).

  & $env:THESIS_PY ops/tools/make_stage2_batch7.py        (refuses to overwrite; laptop CPU ~30 min)
"""
from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import v2common as vc  # noqa: E402
from make_stage2_batch import PAD, README, save_crop_and_view  # noqa: E402
from make_stage2_crops import LIB, crop_box, detector  # noqa: E402

V2 = vc.V2
S2 = V2 / "data" / "stage2-crops"
TEST_B, TRAIN, PKG = S2 / "test" / "part_b", S2 / "batch7", V2 / "data" / "Stage2-Labelling" / "Batch-7"
SEED, PER_PHOTO = 20261024, 4
LISTS = {"A10": (S2 / "a10_test_photos.csv", 173), "A11": (S2 / "a11_train_photos.csv", 43)}


def photo_list(tag: str) -> list[str]:
    """The photo list recorded in the pre-registration amendment, checked against its sha256 there."""
    path, n = LISTS[tag]
    pre = json.loads((V2 / "ops" / "configs" / "preregistration_stage2.json").read_text(encoding="utf-8"))
    rec = next(a for a in pre["amendments"] if a["id"] == tag)["change"]
    if hashlib.sha256(path.read_bytes()).hexdigest() not in rec:
        sys.exit(f"{path.name} differs from the list recorded in amendment {tag}")
    ims = pd.read_csv(path).image.tolist()
    assert len(ims) == n == len(set(ims)), (tag, len(ims))
    return ims


def main() -> None:
    for p in (TEST_B, TRAIN, PKG):
        if p.exists():
            sys.exit(f"{p} exists; refusing to overwrite")
    test_ims, train_ims = photo_list("A10"), photo_list("A11")
    assert not set(test_ims) & set(train_ims)
    pm = pd.read_csv(LIB / "path_map.csv")
    pm["quadrat_key"] = pm.station + "|" + pm.transect + "|" + pm.quadrat.astype(str)
    pm = pm.set_index("new_relpath")
    s, detect = detector(0, "cpu")
    rows = []
    for part, ims in (("B", test_ims), ("A11", train_ims)):
        for rel in ims:
            boxes, conf = detect(LIB / rel)
            r = pm.loc[rel]
            for i, (b, c) in enumerate(zip(boxes, conf)):
                rows.append(dict(crop_id=f"{Path(rel).stem}_{r.month}_{i:03d}", part=part, image=rel, site=r.site, depth=r.depth,
                                 month=r.month, quadrat_key=r.quadrat_key, x1=round(float(b[0]), 1), y1=round(float(b[1]), 1),
                                 x2=round(float(b[2]), 1), y2=round(float(b[3]), 1), conf=round(float(c), 4)))
            print(f"{part} {rel}: {len(boxes)} boxes", flush=True)
    crops = pd.DataFrame(rows)
    assert crops.crop_id.is_unique
    rng = np.random.default_rng(SEED)
    crops["selected"] = crops.part == "A11"                       # A11: every box
    for rel in test_ims:                                          # A10: 4 at random per photo (all if fewer), photos in list order
        idx = crops.index[(crops.part == "B") & (crops.image == rel)].to_numpy()
        if len(idx):
            crops.loc[rng.choice(idx, size=min(PER_PHOTO, len(idx)), replace=False), "selected"] = True
    for d in (TEST_B, TRAIN):
        (d / "crops").mkdir(parents=True)
        (d / "_views").mkdir()
    for rel, g in crops[crops.selected].groupby("image"):
        src = Image.open(LIB / rel)
        im = src.convert("RGB")
        for r in g.itertuples():
            d = TEST_B if r.part == "B" else TRAIN
            b = (r.x1, r.y1, r.x2, r.y2)
            cb = crop_box(b, *im.size, PAD)
            save_crop_and_view(src, im, b, d / "crops" / f"{r.crop_id}.jpg", d / "_views" / f"{r.crop_id}.jpg", f"data/Coralnet/{rel}", cb)
            crops.loc[r.Index, ["cx1", "cy1", "cx2", "cy2"]] = cb
            crops.loc[r.Index, "sha256"] = vc.sha256_file(d / "crops" / f"{r.crop_id}.jpg")
    sel = crops[crops.selected].sample(frac=1, random_state=SEED).reset_index(drop=True)
    sel["label_id"] = [f"S7-{i + 1:04d}" for i in range(len(sel))]
    (PKG / "Labeller-A").mkdir(parents=True)
    for r in sel.itertuples():
        d = TEST_B if r.part == "B" else TRAIN
        (PKG / "Labeller-A" / f"{r.label_id}.jpg").write_bytes((d / "_views" / f"{r.crop_id}.jpg").read_bytes())
    pd.DataFrame(dict(label_id=sel.label_id, label="", comment="")).to_csv(PKG / "labels_A.csv", index=False)
    readme = README.split("- `Labeller-A/`")[0].replace("batch 1", "batch 7") + (
        f"- `Labeller-A/` ({len(sel)} pictures) -> fill `labels_A.csv`. Column `label`: exactly one of the six codes above; `comment`\n"
        "  optional.\n- If the box covers more than one colony, label the colony that fills most of the box and add a comment.\n"
        "- Work alone. The pictures have their original colours; the names are random on purpose.\n"
        "- Do not rename, move or delete the pictures.\n")
    (PKG / "README.md").write_text(readme, encoding="utf-8")
    sel[["label_id", "crop_id", "part"]].to_csv(TEST_B / "batch7_key_full.csv", index=False)
    sel.loc[sel.part == "A11", ["label_id", "crop_id"]].assign(labeller="A").to_csv(TRAIN / "batch7_key.csv", index=False)
    for d, part in ((TEST_B, "B"), (TRAIN, "A11")):
        c = crops[crops.part == part].drop(columns="part")
        c.to_csv(d / "crops.csv", index=False)
        pd.DataFrame({"new_relpath": sorted(c.image.unique())}).to_csv(d / "images.csv", index=False)
        (d / "params.json").write_text(json.dumps(dict(
            amendment="A10" if part == "B" else "A11", detector_run=s["run_id"], conf=s["det_val_threshold"], device="cpu", pad=PAD,
            seed=SEED, per_photo=PER_PHOTO if part == "B" else "all", labeller="Matthew (A), blind, mixed with the other part",
            n_photos=len(test_ims if part == "B" else train_ims), n_boxes=len(c), n_selected=int(c.selected.sum()),
            photos_with_boxes=int(c.image.nunique())), indent=1))
    print(f"Part B: {int(crops[(crops.part == 'B')].selected.sum())} patches from {crops[crops.part == 'B'].image.nunique()} photos "
          f"with boxes ({len(test_ims)} photos); A11: {int((crops.part == 'A11').sum())} patches from "
          f"{crops[crops.part == 'A11'].image.nunique()} photos; package {len(sel)} views -> {PKG}")


if __name__ == "__main__":
    main()
