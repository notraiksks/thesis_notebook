"""
make_stage2_b17.py -- amendment A16 (ops/configs/preregistration_stage2.json, V2-0251/V2-0253): the training file of the Stage 2 redo.

  & $env:THESIS_PY ops/tools/stage2_labels.py review --batch batch4      (and batch5, batch6, batch7: after Raiken's review is collected)
  & $env:THESIS_PY ops/tools/make_stage2_b17.py

reads  data/stage2-crops/batch1/labels_refA_a8.csv   batch 1: disagreements -> Raiken (A6), his batch-3 repeats applied (A8)
       data/stage2-crops/batch2/labels_refA_a8.csv   batch 2: disagreements -> Raiken (A9; b16 took Hestia's label on 17 patches)
       data/stage2-crops/batch3/labels.csv           batch 3: Raiken (A8)
       data/stage2-crops/batch4..6/labels_a16.csv    batches 4-6: Raiken's reviewed labels (A16; stage2_labels.py review)
       data/stage2-crops/batch7/labels_a16.csv       batch 7: the 848 A11 training patches, reviewed (A16 revision V2-0257), all 'train'
writes data/stage2-crops/b17/labels_consensus.csv    same columns as b16; no set-aside part: b16's holdout patches are 'val' here
       data/stage2-crops/b17/changes_vs_b16.csv      every b16 patch whose label, status or split differs in b17

Checks (nothing is written unless all pass): one row per patch; every patch file exists; every b16 patch is in b17 and the only new
patches are batch 7's, exactly the 848 A11 patches from the photos of a11_train_photos.csv; the split of every b16 patch is its b16
split with 'holdout' -> 'val'; batches 1-6 follow quadrat_splits.csv, batch 7 is all 'train'; batches 1 and 3 carry exactly b16's
labels and batch 2 differs from b16 on exactly its 17 double-labelled disagreements, each now labeller A's label (A9); no patch from a
Stage 2 test photo (the 20 det_test photos, the 173 Part B photos) and no Part B patch; no photo in two splits. Reported, not refused:
quadrat numbers with patches in both splits (A11 puts batch 7 in training regardless of quadrat). (Code review V2-0255.)

  & $env:THESIS_PY ops/tools/make_stage2_b17.py --pre-review
batches 4-7 from their first-round labels.csv instead (before the review), written to
ops/work/b17_pre_review/labels_pre_review_NOT_FOR_TRAINING.csv: a check of the code only; never a training file.
"""
from __future__ import annotations

import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import v2common as vc  # noqa: E402
from make_stage2_crops import quadrat_splits  # noqa: E402

V2 = vc.V2
S2 = V2 / "data" / "stage2-crops"
OUT = S2 / "b17"
PRE_OUT = V2 / "ops" / "work" / "b17_pre_review"
REVIEWED = ("batch4", "batch5", "batch6", "batch7")      # A16 revisions V2-0256/V2-0257: batch 7 reviewed too
SOURCES = {"batch1": "labels_refA_a8.csv", "batch2": "labels_refA_a8.csv", "batch3": "labels.csv",
           **{b: "labels_a16.csv" for b in REVIEWED}}
PRE_REVIEW = {**SOURCES, **{b: "labels.csv" for b in REVIEWED}}
COLS = ["crop_id", "label", "status", "labels", "double", "reference_override", "image", "site", "depth", "month", "quadrat_key",
        "split", "batch", "crop_dir"]
A11 = "batch7"
N_A11, N_A9 = 848, 17                     # A16: batch 7's training patches; batch-2 patches whose label changes from b16 (A9, V2-0112)
PRE_NAME = "labels_pre_review_NOT_FOR_TRAINING.csv"


def combined(sources: dict[str, str]) -> pd.DataFrame:
    parts = []
    for b, f in sources.items():
        d = pd.read_csv(S2 / b / f)
        if "reference_override" not in d:
            d["reference_override"] = False
        parts.append(d.assign(batch=b, crop_dir=f"data/stage2-crops/{b}/crops")[COLS])
    return pd.concat(parts, ignore_index=True)


def test_photos() -> set[str]:
    sel = pd.read_csv(V2 / "data" / "Detector-Boxing" / "selection.csv", dtype=str)
    det_test = set(sel.loc[sel.det_split == "det_test", "v2_relpath"])
    part_b = set(pd.read_csv(S2 / "a10_test_photos.csv", dtype=str).image)
    assert len(det_test) == 20 and len(part_b) == 173, "the Stage 2 test photo lists changed"
    return det_test | part_b


def check(df: pd.DataFrame, b16: pd.DataFrame) -> pd.DataFrame:
    """Refuse the file unless every rule holds; return the b16 patches that changed (label, status or split)."""
    assert df.crop_id.is_unique, "a patch appears twice"
    missing = [p for p in (V2 / d / f"{c}.jpg" for d, c in zip(df.crop_dir, df.crop_id)) if not p.exists()]
    assert not missing, f"{len(missing)} patch files missing, e.g. {missing[:3]}"
    assert set(b16.crop_id) <= set(df.crop_id), "a b16 patch is missing"
    assert set(df.crop_id) - set(b16.crop_id) == set(df.loc[df.batch == A11, "crop_id"]), "patches other than batch 7's were added"
    a11 = set(pd.read_csv(S2 / "a11_train_photos.csv", dtype=str).image)
    assert (df.batch == A11).sum() == N_A11 and set(df.loc[df.batch == A11, "image"]) <= a11, \
        f"batch 7 must be the {N_A11} A11 training patches from a11_train_photos.csv"
    assert set(df.split) <= {"train", "val"}, "only train and val (A16: no set-aside part)"
    qs = dict(quadrat_splits()[["quadrat_key", "split"]].itertuples(index=False))
    pool = df[df.batch != A11]
    assert (pool.quadrat_key.map(qs) == pool.split).all(), "a split differs from quadrat_splits.csv"
    assert (df.loc[df.batch == A11, "split"] == "train").all(), "batch 7 patches must be 'train' (A11)"
    m = b16.merge(df, on="crop_id", suffixes=("_b16", ""), validate="one_to_one")
    assert (m.split == m.split_b16.replace("holdout", "val")).all(), "a b16 patch changed its split (other than holdout -> val)"
    assert (m.batch == m.batch_b16).all() and (m.image == m.image_b16).all(), "a b16 patch changed its batch or photo"
    lab = (m.label.fillna("") != m.label_b16.fillna("")) | (m.status != m.status_b16)
    assert not lab[m.batch.isin(["batch1", "batch3"])].any(), "batch 1 or 3 labels differ from b16"
    b2 = m[(m.batch == "batch2") & lab]
    assert b2.double.astype(str).str.lower().eq("true").all() and (b2.labels.str.split("/").str.len() == 2).all(), \
        "a batch-2 change outside the double-labelled disagreements (A9)"
    assert len(b2) == N_A9 and (b2.label == b2.labels.str.split("/").str[0]).all(), \
        f"batch 2 must differ from b16 on exactly the {N_A9} disagreements, each with labeller A's label (A9)"
    tp = test_photos()
    assert not df.image.isin(tp).any(), "a patch from a Stage 2 test photo"
    part_b = set(pd.read_csv(S2 / "test" / "part_b" / "crops.csv", dtype=str).crop_id)
    assert not df.crop_id.isin(part_b).any(), "a Part B test patch"
    used = df[df.status == "used"]
    assert (used.groupby("image").split.nunique() == 1).all(), "a photo has patches in two splits"
    changed = m[lab | (m.split != m.split_b16)].assign(label_changed=lab[lab | (m.split != m.split_b16)])
    return changed[["crop_id", "batch", "split_b16", "split", "label_b16", "label", "status_b16", "status", "label_changed"]]


def main() -> None:
    pre = "--pre-review" in sys.argv[1:]
    if not pre:
        for b in REVIEWED:
            if not (S2 / b / "labels_a16.csv").exists():
                sys.exit(f"{b}/labels_a16.csv missing: collect Raiken's review (make_stage2_webapp.py --collect) and run "
                         f"stage2_labels.py review --batch {b} first")
    out = PRE_OUT if pre else OUT
    if not pre and (out / "labels_consensus.csv").exists():
        sys.exit(f"{out / 'labels_consensus.csv'} exists; not overwritten")
    df = combined(PRE_REVIEW if pre else SOURCES)
    b16 = pd.read_csv(S2 / "b16" / "labels_consensus.csv")
    changed = check(df, b16)
    out.mkdir(parents=True, exist_ok=True)
    name = PRE_NAME if pre else "labels_consensus.csv"
    df.to_csv(out / name, index=False)
    changed.to_csv(out / "changes_vs_b16.csv", index=False)
    used = df[df.status == "used"]
    print(f"{out.relative_to(V2).as_posix()}/{name}{' (PRE-REVIEW: code check only, not a training file)' if pre else ''}: "
          f"{len(df)} patches, used {len(used)} (train {(used.split == 'train').sum()} / val {(used.split == 'val').sum()})")
    print(pd.crosstab(used.split, used.label, margins=True).to_string())
    print(pd.crosstab(df.status, df.batch).to_string())
    lc = changed[changed.label_changed]
    print(f"changes vs b16: {len(changed)} patches ({int((changed.split != changed.split_b16).sum())} holdout -> val, "
          f"{len(lc)} labels/status), labels by batch: {lc.groupby('batch').size().to_dict()}")
    q = used.groupby("quadrat_key").split.nunique()
    both = sorted(q[q > 1].index)
    print(f"quadrat numbers with patches in both splits (A11, other photos): {len(both)} {both}")


if __name__ == "__main__":
    main()
