"""
make_stage2_batch.py -- Stage 2 labelling batch 1 for the researchers (Rai, 2026-10-18, V2-0046): 1,200 crops of the frozen detector
(seed 0) on 300 pool images, 4 random crops per image (all if fewer), stratified 25 images per site x depth x month cell; whole images
alternate between labeller A and B; 50 of each labeller's crops are also given to the other (100 double-labelled, for agreement).

Labels (one per crop): LC live, PB partially bleached, DC dead, DCA dead with algae, OTHERS (not a hard coral colony), UNSURE.
Blind: the researchers see a context view (the box drawn on a larger area of the photo) under a random id; no model output is shown
(the detector has no health output) and the image name is hidden.

Output
  data/stage2-crops/batch1/      crops/<crop_id>.jpg (box + 10%, the classifier input), crops.csv (all detector boxes of the 300 images),
                                 batch1_key.csv (label_id -> crop_id, labeller, shared), images.csv, params.json   [never given out]
  data/Stage2-Labelling/Batch-1/ Labeller-A/, Labeller-B/ (views <label_id>.jpg), labels_A.csv, labels_B.csv, README.md   [given out]

  & $env:THESIS_PY ops/tools/make_stage2_batch.py            (refuses to overwrite; laptop CPU ~15 min)
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from PIL import Image, ImageDraw

sys.path.insert(0, str(Path(__file__).resolve().parent))
import v2common as vc  # noqa: E402
from exif_crop import save_with_exif  # noqa: E402
from make_stage2_crops import LIB, crop_box, detector, pool_images, quadrat_splits  # noqa: E402

V2 = vc.V2
CROPS = V2 / "data" / "stage2-crops" / "batch1"
PKG = V2 / "data" / "Stage2-Labelling" / "Batch-1"
SEED = 20261018
PER_CELL, PER_IMAGE, SHARED_EACH, PAD, VIEW_PAD = 25, 4, 50, 0.10, 0.75


def make_view(im: Image.Image, b) -> Image.Image:
    """Context view for the labeller: box +75% each side (at least 400 px), red rectangle on the box, long side <= 900 px."""
    w, h = im.size
    x1, y1, x2, y2 = b
    cx, cy = (x1 + x2) / 2, (y1 + y2) / 2
    half = max((x2 - x1) * (0.5 + VIEW_PAD), (y2 - y1) * (0.5 + VIEW_PAD), 200)
    v = (int(max(0, cx - half)), int(max(0, cy - half)), int(min(w, cx + half)), int(min(h, cy + half)))
    c = im.crop(v).copy()
    ImageDraw.Draw(c).rectangle([x1 - v[0], y1 - v[1], x2 - v[0], y2 - v[1]], outline=(255, 0, 0), width=max(2, c.size[0] // 200))
    c.thumbnail((900, 900))
    return c


def save_crop_and_view(src: Image.Image, im: Image.Image, b, crop: Path, view: Path, source_rel: str, cb: tuple | None = None,
                       box_kind: str = "detector box") -> int:
    """Classifier crop (box + PAD, q95) and labeller view (q92), both with the source photo's EXIF (exif_crop.py)."""
    cb = tuple(int(v) for v in cb) if cb is not None else crop_box(b, *im.size, PAD)
    doc = f"Pipeline-V2 Stage 2 crop of {source_rel}; {box_kind} xyxy {', '.join(f'{v:.1f}' for v in b)}; crop xyxy {cb}"
    n = save_with_exif(src, im.crop(cb), crop, document_name=doc, quality=95)   # q95: the camera tables lose ~2 dB more on unaligned crops
    save_with_exif(src, make_view(im, b), view, quality=92)
    return n


def main() -> None:
    for p in (CROPS, PKG):
        if p.exists():
            sys.exit(f"{p} exists; refusing to overwrite")
    s, detect = detector(0, "cpu")
    qsplit = dict(quadrat_splits()[["quadrat_key", "split"]].itertuples(index=False))
    pool = pool_images()
    imgs = pool.groupby(["site", "depth", "month"]).sample(n=PER_CELL, random_state=SEED).sort_values("new_relpath").reset_index(drop=True)
    assert len(imgs) == 300 and imgs.quadrat_key.nunique() >= 250, imgs.quadrat_key.nunique()
    imgs["labeller"] = ["A" if i % 2 == 0 else "B" for i in range(len(imgs))]
    rng = np.random.default_rng(SEED)
    (CROPS / "crops").mkdir(parents=True)
    rows = []
    for r in imgs.itertuples(index=False):
        boxes, conf = detect(LIB / r.new_relpath)
        src = Image.open(LIB / r.new_relpath)
        im = src.convert("RGB")
        pick = set(rng.choice(len(boxes), size=min(PER_IMAGE, len(boxes)), replace=False).tolist()) if len(boxes) else set()
        for i, (b, c) in enumerate(zip(boxes, conf)):
            cid = f"{Path(r.photo).stem}_{r.month}_{i:03d}"
            row = dict(crop_id=cid, image=r.new_relpath, site=r.site, depth=r.depth, month=r.month, quadrat_key=r.quadrat_key, split=qsplit[r.quadrat_key],
                       x1=round(float(b[0]), 1), y1=round(float(b[1]), 1), x2=round(float(b[2]), 1), y2=round(float(b[3]), 1),
                       conf=round(float(c), 4), selected=i in pick, labeller=r.labeller if i in pick else "")
            if i in pick:
                cb = crop_box(b, *im.size, PAD)
                (CROPS / "_views").mkdir(exist_ok=True)
                save_crop_and_view(src, im, b, CROPS / "crops" / f"{cid}.jpg", CROPS / "_views" / f"{cid}.jpg", f"data/Coralnet/{r.new_relpath}")
                row.update(cx1=cb[0], cy1=cb[1], cx2=cb[2], cy2=cb[3], sha256=vc.sha256_file(CROPS / "crops" / f"{cid}.jpg"))
            rows.append(row)
        print(f"{r.new_relpath}: {len(boxes)} boxes, {len(pick)} selected")
    crops = pd.DataFrame(rows)
    sel = crops[crops.selected].sample(frac=1, random_state=SEED).reset_index(drop=True)
    sel["label_id"] = [f"S1-{i + 1:04d}" for i in range(len(sel))]
    shared = pd.concat([sel[sel.labeller == x].head(SHARED_EACH) for x in ("A", "B")])
    key = [dict(label_id=r.label_id, crop_id=r.crop_id, labeller=r.labeller, shared=r.label_id in set(shared.label_id)) for r in sel.itertuples()]
    key += [dict(label_id=r.label_id, crop_id=r.crop_id, labeller="B" if r.labeller == "A" else "A", shared=True) for r in shared.itertuples()]
    key = pd.DataFrame(key)
    for x in ("A", "B"):
        d = PKG / f"Labeller-{x}"
        d.mkdir(parents=True)
        mine = key[key.labeller == x].sort_values("label_id")
        for r in mine.itertuples():
            (d / f"{r.label_id}.jpg").write_bytes((CROPS / "_views" / f"{r.crop_id}.jpg").read_bytes())
        pd.DataFrame(dict(label_id=mine.label_id, label="", comment="")).to_csv(PKG / f"labels_{x}.csv", index=False)
    (PKG / "README.md").write_text(README.format(nA=(key.labeller == "A").sum(), nB=(key.labeller == "B").sum()), encoding="utf-8")
    crops.to_csv(CROPS / "crops.csv", index=False)
    key.to_csv(CROPS / "batch1_key.csv", index=False)
    imgs.to_csv(CROPS / "images.csv", index=False)
    (CROPS / "params.json").write_text(json.dumps(dict(run_id=s["run_id"], conf=s["det_val_threshold"], pad=PAD, view_pad=VIEW_PAD,
                                                       per_cell=PER_CELL, per_image=PER_IMAGE, shared_each=SHARED_EACH, seed=SEED,
                                                       inference=s["inference"], final_detector_sha256=s["final_detector_sha256"], n_images=len(imgs),
                                                       n_boxes=len(crops), n_selected=len(sel)), indent=1))
    print(f"{len(imgs)} images, {len(crops)} boxes, {len(sel)} selected crops; A {(key.labeller == 'A').sum()}, B {(key.labeller == 'B').sum()}")


README = """# Stage 2 labelling, batch 1: health state of coral colonies

Each picture shows part of a CoralNet quadrat photo with a **red box**. Give the colony inside the red box **one** label in your sheet.

| Label | Meaning |
|---|---|
| `LC` | live coral (no visible bleaching) |
| `PB` | partially bleached (part of the colony pale/white, part normal) |
| `DC` | dead coral (recently dead, bare white/grey skeleton) |
| `DCA` | dead coral with algae (dead skeleton overgrown by algae/turf) |
| `OTHERS` | not a hard coral colony (soft coral, giant clam, sponge, algae only, rubble, sand, the frame) |
| `UNSURE` | you cannot decide (blurry, too dark, box covers several colonies with different states); say why in `comment` |

- `Labeller-A/` ({nA} pictures) -> fill `labels_A.csv`; `Labeller-B/` ({nB} pictures) -> fill `labels_B.csv`. Column `label`: exactly one
  of the six codes above; `comment` optional.
- If the box covers more than one colony, label the colony that fills most of the box and add a comment.
- Work alone; do not compare answers (about 100 pictures are in both folders, to measure agreement).
- The pictures have their original colours; the names are random on purpose.
- Do not rename, move or delete the pictures.
"""

if __name__ == "__main__":
    main()
