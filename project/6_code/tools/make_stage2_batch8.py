"""
make_stage2_batch8.py -- labelling package Batch-8 (amendment A17 of preregistration_stage2.json, V2-0269): ~2,000 new training patches
enriched for PB / DC / DCA + up to 300 'unclear' training patches, one blind task for labeller A (Matthew).

  & $env:THESIS_PY ops/tools/make_stage2_batch8.py            (refuses to overwrite; laptop CPU ~20 min)

New patches: unlabelled detector boxes (D3x seed 0, as every earlier patch; batch1..7/crops.csv rows with selected False) on photos of
TRAINING quadrats (quadrat_splits.csv), never a photo with a test role (ops/results/coralnet_photo_roles.csv), crop long side >= 100 px
(crop = box + 10%, clipped, as make_stage2_crops.crop_box), at most CAP_PER_IMAGE new patches per photo, seed SEED: N_ENRICHED from boxes
whose stored prediction (batch2..6 crops.csv 'pred', the models of that time) is PB / DC / DCA (equal quota, shortfall filled at random)
+ N_RANDOM at random. Unclear patches: the b17s100 training patches with the lowest cascade probability of their own label under the A16
seed-0 models (reproduction/final_workflow, identity view): p(label) = p_others for OTHERS, (1 - p_others) x p_health(label) else.
Crops and views are made exactly as before (make_stage2_batch.save_crop_and_view). One package, labeller A only, ids S8-0001.. shuffled;
the key (new / unclear) stays in data/stage2-crops/batch8/ (never given out).
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import torch
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import train_stage2 as ts  # noqa: E402
import v2common as vc  # noqa: E402
from make_stage2_batch import PAD, save_crop_and_view  # noqa: E402
from make_stage2_crops import LIB, crop_box, quadrat_splits  # noqa: E402
from run_stage2_test import HEALTH, load_net  # noqa: E402

V2 = vc.V2
S2 = V2 / "data" / "stage2-crops"
CROPS, PKG = S2 / "batch8", V2 / "data" / "Stage2-Labelling" / "Batch-8"
SEED, N_ENRICHED, N_RANDOM, N_UNCLEAR, CAP_PER_IMAGE, MIN_SIDE = 20261107, 1800, 200, 300, 8, 100
RARE = ["PB", "DC", "DCA"]
A16 = V2 / "reproduction" / "final_workflow" / "12_stage2_training" / "runs" / "stage2"
A16_SEED0 = {"filter": A16 / "27d27168d1" / "best.pt", "health": A16 / "6e4dd6ded2" / "best.pt"}
BASE = S2 / "b17s100" / "labels_consensus.csv"
BASE_SHA = "ee02ed9caf0a55ccace023d7d454b69786fc67b2a317777e5422ade135296bee"


def candidates() -> pd.DataFrame:
    parts = []
    for n in range(1, 8):
        c = pd.read_csv(S2 / f"batch{n}" / "crops.csv", dtype={"selected": str})
        parts.append(c.assign(source_batch=f"batch{n}"))
    c = pd.concat(parts, ignore_index=True).drop_duplicates("crop_id")
    labelled = set(pd.read_csv(BASE).crop_id)
    c = c[(c.selected.str.lower() != "true") & ~c.crop_id.isin(labelled)].copy()
    qs = dict(quadrat_splits()[["quadrat_key", "split"]].itertuples(index=False))
    c["split"] = c.quadrat_key.map(qs)
    roles = pd.read_csv(V2 / "ops" / "results" / "coralnet_photo_roles.csv").set_index("new_relpath")
    c = c[(c.split == "train") & ~c.image.map(roles.any_test).fillna(True).astype(bool)].copy()
    size = {im: Image.open(LIB / im).size for im in c.image.unique()}                      # header only
    cb = [crop_box((r.x1, r.y1, r.x2, r.y2), *size[r.image], PAD) for r in c.itertuples()]
    c["side"] = [max(b[2] - b[0], b[3] - b[1]) for b in cb]
    c = c[c.side >= MIN_SIDE].reset_index(drop=True)
    c["pred"] = c["pred"].fillna("")
    return c


def draw(c: pd.DataFrame) -> pd.DataFrame:
    rng = np.random.default_rng(SEED)
    c["stratum"] = ""
    per_img: dict[str, int] = {}

    def take(i) -> bool:
        if c.at[i, "stratum"] or per_img.get(c.at[i, "image"], 0) >= CAP_PER_IMAGE:
            return False
        per_img[c.at[i, "image"]] = per_img.get(c.at[i, "image"], 0) + 1
        return True

    short, quota = 0, N_ENRICHED // len(RARE)
    for cls in RARE:
        k = 0
        for i in rng.permutation(c.index[c.pred == cls]):
            if k == quota:
                break
            if take(i):
                c.at[i, "stratum"] = f"enriched:{cls}"; k += 1
        short += quota - k
    n = 0
    for i in rng.permutation(c.index):
        if n == N_RANDOM + short:
            break
        if take(i):
            c.at[i, "stratum"] = "random" if n < N_RANDOM else "enriched:fill"; n += 1
    return c[c.stratum != ""].copy()


def unclear() -> pd.DataFrame:
    b = pd.read_csv(BASE)
    t = b[(b.status == "used") & (b.split == "train")].reset_index(drop=True)
    tf = ts.transforms(False, 224)
    nf, nh = load_net(A16_SEED0["filter"], 2).eval(), load_net(A16_SEED0["health"], 4).eval()
    po, ph = [], []
    with torch.no_grad():
        for s in range(0, len(t), 64):
            x = torch.stack([tf(Image.open(V2 / r.crop_dir / f"{r.crop_id}.jpg").convert("RGB")) for r in t.iloc[s:s + 64].itertuples()])
            po.append(torch.softmax(nf(x), 1)[:, 1].numpy()); ph.append(torch.softmax(nh(x), 1).numpy())
            print(f"scored {min(s + 64, len(t))}/{len(t)} training patches", flush=True)
    po, ph = np.concatenate(po), np.concatenate(ph)
    p = np.where(t.label == "OTHERS", po, (1 - po) * ph[np.arange(len(t)), [HEALTH.index(l) if l in HEALTH else 0 for l in t.label]])
    t["p_label"] = np.round(p, 5)
    t["model_pred"] = np.where(po >= 0.5, "OTHERS", np.array(HEALTH)[ph.argmax(1)])
    return t.nsmallest(N_UNCLEAR, "p_label")


def main() -> None:
    for p in (CROPS, PKG):
        if p.exists():
            sys.exit(f"{p} exists; refusing to overwrite")
    if vc.sha256_file(BASE) != BASE_SHA:
        sys.exit("b17s100 is not the A17 base file")
    c = candidates()
    print(f"candidates: {len(c)} boxes on {c.image.nunique()} training photos; stored predictions {c.pred.value_counts().to_dict()}")
    new = draw(c)
    unc = unclear()
    (CROPS / "crops").mkdir(parents=True); (CROPS / "_views").mkdir(); (CROPS / "_unclear_crops").mkdir()
    for im_rel, g in new.groupby("image"):
        src = Image.open(LIB / im_rel); im = src.convert("RGB")
        for r in g.itertuples():
            b = (r.x1, r.y1, r.x2, r.y2); cb = crop_box(b, *im.size, PAD)
            save_crop_and_view(src, im, b, CROPS / "crops" / f"{r.crop_id}.jpg", CROPS / "_views" / f"{r.crop_id}.jpg", f"data/Coralnet/{im_rel}", cb)
            new.loc[r.Index, ["cx1", "cy1", "cx2", "cy2"]] = cb
            new.loc[r.Index, "sha256"] = vc.sha256_file(CROPS / "crops" / f"{r.crop_id}.jpg")
    allc = pd.concat([pd.read_csv(S2 / f"batch{n}" / "crops.csv") for n in range(1, 8)]).drop_duplicates("crop_id").set_index("crop_id")
    for r in unc.itertuples():                                      # a fresh view of the same box, made like every other view
        src = Image.open(LIB / r.image); im = src.convert("RGB")
        b = tuple(allc.loc[r.crop_id, ["x1", "y1", "x2", "y2"]]); cb = crop_box(b, *im.size, PAD)
        save_crop_and_view(src, im, b, CROPS / "_unclear_crops" / f"{r.crop_id}.jpg", CROPS / "_views" / f"{r.crop_id}.jpg", f"data/Coralnet/{r.image}", cb)
    key = pd.concat([pd.DataFrame(dict(crop_id=new.crop_id, kind="new")),
                     pd.DataFrame(dict(crop_id=unc.crop_id, kind="unclear"))]).sample(frac=1, random_state=SEED).reset_index(drop=True)
    assert key.crop_id.is_unique
    key["label_id"] = [f"S8-{i + 1:04d}" for i in range(len(key))]
    key["labeller"] = "A"
    d = PKG / "Labeller-A"; d.mkdir(parents=True)
    for r in key.itertuples():
        (d / f"{r.label_id}.jpg").write_bytes((CROPS / "_views" / f"{r.crop_id}.jpg").read_bytes())
    pd.DataFrame(dict(label_id=key.label_id, label="", comment="")).to_csv(PKG / "labels_A.csv", index=False)
    (PKG / "README.md").write_text("# Batch 8 (labeller A)\n\nLabel every picture with one code: LC, PB, DC, DCA, OTHERS or UNSURE (UNSURE needs a "
                                   "comment). Same rules as earlier batches (INSTRUCTIONS.md of the labelling app). "
                                   f"{len(key)} pictures.\n", encoding="utf-8")
    new.assign(selected=True).to_csv(CROPS / "crops.csv", index=False)
    unc.to_csv(CROPS / "unclear.csv", index=False)
    key[["label_id", "crop_id", "kind", "labeller"]].to_csv(CROPS / "batch8_key.csv", index=False)
    (CROPS / "params.json").write_text(json.dumps(dict(amendment="A17", seed=SEED, n_enriched=N_ENRICHED, n_random=N_RANDOM, n_unclear=N_UNCLEAR,
                                                       cap_per_image=CAP_PER_IMAGE, min_side=MIN_SIDE, pad=PAD, base=str(BASE.relative_to(V2)),
                                                       base_sha256=BASE_SHA, n_candidates=len(c), n_new=len(new), n_unclear_selected=len(unc),
                                                       labeller="A (Matthew), blind"), indent=1), encoding="utf-8")
    print(new.groupby(["stratum"]).size().to_string())
    print(f"new {len(new)} on {new.image.nunique()} photos; unclear {len(unc)} (old labels {unc.label.value_counts().to_dict()}, "
          f"p_label max {unc.p_label.max()}); package {len(key)} views -> {PKG}")


if __name__ == "__main__":
    main()
