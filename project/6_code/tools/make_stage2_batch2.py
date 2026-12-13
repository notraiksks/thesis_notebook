"""
make_stage2_batch2.py -- Stage 2 labelling batch 2 (amendment A4 of preregistration_stage2.json; Rai 2026-10-21, V2-0075).

~252 new pool photos (21 per site x depth x month cell, never a batch-1 photo); every frozen-detector box (seed 0, frozen inference and
threshold) is scored by the baseline cascade (ops/configs/final_stage2.proposed.json: mean of its 3 filter and 3 health seeds, mean CPU
threshold). ~1,000 crops are selected: N_RANDOM uniformly at random (natural class mix) + N_ENRICHED from boxes predicted PB / DC / DCA /
OTHERS (equal quota per predicted class, shortfall filled at random); at most CAP_PER_IMAGE per photo. Crops and labeller views are made
exactly as in batch 1 (save_crop_and_view: box + 10%, q95, source EXIF). Labellers alternate by photo; 50 + 50 shared crops.
The labellers see only the view: stratum and prediction are stored in data/stage2-crops/batch2/ (never given out).

  & $env:THESIS_PY ops/tools/make_stage2_batch2.py            (refuses to overwrite; laptop CPU ~30-40 min)
  & $env:THESIS_PY ops/tools/make_stage2_batch2.py --batch batch3   (amendment A7: same design, photos from no earlier batch, S3- ids)
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import torch
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import v2common as vc  # noqa: E402
from make_stage2_batch import PAD, README, SHARED_EACH, save_crop_and_view  # noqa: E402
from make_stage2_crops import LIB, crop_box, detector, pool_images, quadrat_splits  # noqa: E402
from run_stage2_test import HEALTH, crop_tensor, load_net  # noqa: E402

V2 = vc.V2
CASCADE = V2 / "ops" / "configs" / "final_stage2.proposed.json"
SEEDS = {"batch2": 20261021, "batch3": 20261022}                     # A4, A7
PER_CELL, N_RANDOM, N_ENRICHED, CAP_PER_IMAGE = 21, 500, 500, 8
RARE = ["PB", "DC", "DCA", "OTHERS"]


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--batch", choices=list(SEEDS), default="batch2")
    name = ap.parse_args().batch
    bn = int(name[-1])
    CROPS, PKG, SEED = V2 / "data" / "stage2-crops" / name, V2 / "data" / "Stage2-Labelling" / f"Batch-{bn}", SEEDS[name]
    for p in (CROPS, PKG):
        if p.exists():
            sys.exit(f"{p} exists; refusing to overwrite")
    s, detect = detector(0, "cpu")
    qsplit = dict(quadrat_splits()[["quadrat_key", "split"]].itertuples(index=False))
    used = set().union(*(set(pd.read_csv(V2 / "data" / "stage2-crops" / f"batch{k}" / "images.csv").new_relpath) for k in range(1, bn)))
    pool = pool_images()
    pool = pool[~pool.new_relpath.isin(used)]
    imgs = pool.groupby(["site", "depth", "month"]).sample(n=PER_CELL, random_state=SEED).sort_values("new_relpath").reset_index(drop=True)
    assert not set(imgs.new_relpath) & used
    imgs["labeller"] = ["A" if i % 2 == 0 else "B" for i in range(len(imgs))]
    cfg = json.loads(CASCADE.read_text(encoding="utf-8"))
    nets = [(load_net(V2 / x["filter_weights"], 2), load_net(V2 / x["health_weights"], 4)) for x in cfg["seeds"]]
    thr = float(np.mean([x["filter_threshold_p_others"] for x in cfg["seeds"]]))
    rows = []
    with torch.no_grad():
        for r in imgs.itertuples(index=False):
            boxes, conf = detect(LIB / r.new_relpath)
            im = Image.open(LIB / r.new_relpath).convert("RGB")
            if len(boxes):
                x = torch.stack([crop_tensor(im, b) for b in boxes])
                po = np.mean([torch.softmax(f(x), 1)[:, 1].numpy() for f, _ in nets], axis=0)
                ph = np.mean([torch.softmax(h(x), 1).numpy() for _, h in nets], axis=0)
            for i, (b, c) in enumerate(zip(boxes, conf)):
                pred = "OTHERS" if po[i] >= thr else HEALTH[int(ph[i].argmax())]
                rows.append(dict(crop_id=f"{Path(r.photo).stem}_{r.month}_{i:03d}", image=r.new_relpath, site=r.site, depth=r.depth,
                                 month=r.month, quadrat_key=r.quadrat_key, split=qsplit[r.quadrat_key], labeller_of_image=r.labeller,
                                 x1=round(float(b[0]), 1), y1=round(float(b[1]), 1), x2=round(float(b[2]), 1), y2=round(float(b[3]), 1),
                                 conf=round(float(c), 4), pred=pred, p_others=round(float(po[i]), 4)))
            print(f"{r.new_relpath}: {len(boxes)} boxes")
    crops = pd.DataFrame(rows)
    rng = np.random.default_rng(SEED)
    crops["stratum"] = ""
    per_img: dict[str, int] = {}

    def take(idx) -> bool:
        im = crops.at[idx, "image"]
        if crops.at[idx, "stratum"] or per_img.get(im, 0) >= CAP_PER_IMAGE:
            return False
        per_img[im] = per_img.get(im, 0) + 1
        return True

    n = 0
    for idx in rng.permutation(crops.index):
        if n == N_RANDOM:
            break
        if take(idx):
            crops.at[idx, "stratum"] = "random"; n += 1
    quota = N_ENRICHED // len(RARE)
    short = 0
    for cls in RARE:
        k = 0
        for idx in rng.permutation(crops.index[crops.pred == cls]):
            if k == quota:
                break
            if take(idx):
                crops.at[idx, "stratum"] = f"enriched:{cls}"; k += 1
        short += quota - k
    for idx in rng.permutation(crops.index):
        if short == 0:
            break
        if take(idx):
            crops.at[idx, "stratum"] = "enriched:fill"; short -= 1
    crops["selected"] = crops.stratum != ""
    crops["labeller"] = np.where(crops.selected, crops.labeller_of_image, "")
    (CROPS / "crops").mkdir(parents=True)
    (CROPS / "_views").mkdir()
    for im_rel, g in crops[crops.selected].groupby("image"):
        src = Image.open(LIB / im_rel)
        im = src.convert("RGB")
        for r in g.itertuples():
            b = (r.x1, r.y1, r.x2, r.y2)
            cb = crop_box(b, *im.size, PAD)
            save_crop_and_view(src, im, b, CROPS / "crops" / f"{r.crop_id}.jpg", CROPS / "_views" / f"{r.crop_id}.jpg",
                               f"data/Coralnet/{im_rel}", cb)
            crops.loc[r.Index, ["cx1", "cy1", "cx2", "cy2"]] = cb
            crops.loc[r.Index, "sha256"] = vc.sha256_file(CROPS / "crops" / f"{r.crop_id}.jpg")
    sel = crops[crops.selected].sample(frac=1, random_state=SEED).reset_index(drop=True)
    sel["label_id"] = [f"S{bn}-{i + 1:04d}" for i in range(len(sel))]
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
    (PKG / "README.md").write_text(README.replace("batch 1", f"batch {bn}").format(nA=(key.labeller == "A").sum(), nB=(key.labeller == "B").sum()),
                                   encoding="utf-8")
    crops.to_csv(CROPS / "crops.csv", index=False)
    key.to_csv(CROPS / f"{name}_key.csv", index=False)
    imgs.to_csv(CROPS / "images.csv", index=False)
    (CROPS / "params.json").write_text(json.dumps(dict(detector_run=s["run_id"], conf=s["det_val_threshold"], pad=PAD, per_cell=PER_CELL,
                                                       n_random=N_RANDOM, n_enriched=N_ENRICHED, cap_per_image=CAP_PER_IMAGE, seed=SEED,
                                                       cascade=CASCADE.name, cascade_sha256=vc.sha256_file(CASCADE), mean_threshold=thr,
                                                       n_images=len(imgs), n_boxes=len(crops), n_selected=len(sel)), indent=1))
    print(crops[crops.selected].groupby(["stratum", "pred"]).size().to_string())
    print(f"{len(imgs)} images, {len(crops)} boxes, {len(sel)} selected; A {(key.labeller == 'A').sum()}, B {(key.labeller == 'B').sum()}; "
          f"split {sel.split.value_counts().to_dict()}")


if __name__ == "__main__":
    main()
