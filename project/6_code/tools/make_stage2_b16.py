"""
make_stage2_b16.py -- amendment A8 (ops/configs/preregistration_stage2.json, V2-0095): the combined Stage 2 label file of batches 1-6.

  & $env:THESIS_PY ops/tools/make_stage2_b16.py

reads  data/stage2-crops/batch1/labels_refA_a8.csv, batch2/labels_refB_a8.csv (A6 reference labels + Raiken's batch-3 repeats)
       and batch3..6/labels.csv (Raiken only; stage2_labels.py single)
writes data/stage2-crops/b16/labels_consensus.csv (same columns as b12/labels_consensus.csv)
       data/stage2-crops/b16/eval_natural_<batch>.csv + eval_natural_all.csv: random-stratum crops only (batch 1: all crops, its design
       was random), for the natural-mix numbers of A8; evaluation only
A8 revision (V2-0102): split 'holdout' = half of the batch 3-6 val quadrats without any batch 1-2 crop (seed 20261024). Training ignores
them (train_stage2 uses train / val only), so neither the b12 nor the b1-6 models stop on them; the A8 comparison is scored on them.
Checks: one row per crop, every crop file exists, split = quadrat_splits.csv ('holdout' = val there), no crop from the 20 det_test photos
(the Stage 2 test).

  & $env:THESIS_PY ops/tools/make_stage2_b16.py --a12
amendment A12 (V2-0118) -> data/stage2-crops/b16a11/labels_consensus.csv: as b16 but batch 2 from labels_refA_a8.csv (A9: disagreements
-> Raiken) and + batch7/labels.csv (the A11 crops, all 'train' whatever their quadrat). The holdout quadrats are copied from
b16/labels_consensus.csv and the holdout and val crops must come out identical (same 357 / 910 crop_ids).

  & $env:THESIS_PY ops/tools/make_stage2_b16.py --s224
amendment A15 (V2-0133) -> data/stage2-crops/b16_s224/ and b16a11_s224/labels_consensus.csv: copies of the two files in which every used
crop whose stored crop (box + 10%, crops.csv cx1..cy2) has a long side < 224 px gets status 'excluded: small (< 224 px)'.
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import v2common as vc  # noqa: E402
from make_stage2_crops import quadrat_splits  # noqa: E402

V2 = vc.V2
S2 = V2 / "data" / "stage2-crops"
OUT = S2 / "b16"
SOURCES = {"batch1": "labels_refA_a8.csv", "batch2": "labels_refB_a8.csv",
           **{f"batch{n}": "labels.csv" for n in (3, 4, 5, 6)}}
COLS = ["crop_id", "label", "status", "labels", "double", "reference_override", "image", "site", "depth", "month", "quadrat_key",
        "split", "batch", "crop_dir"]
HOLDOUT_SEED = 20261024
OLD = ["batch1", "batch2"]


def holdout(df: pd.DataFrame) -> set[str]:
    """Half of the batch 3-6 val quadrats that hold no batch 1-2 crop (so the b12 models never saw them in any role)."""
    v = df[(df.status == "used") & (df.split == "val") & ~df.batch.isin(OLD)]
    q = sorted(set(v.quadrat_key) - set(df[df.batch.isin(OLD)].quadrat_key))
    return set(np.random.default_rng(HOLDOUT_SEED).choice(q, len(q) // 2, replace=False))


A12_SOURCES = {**SOURCES, "batch2": "labels_refA_a8.csv", "batch7": "labels.csv"}
A11 = "batch7"


def combined(sources: dict[str, str] = SOURCES) -> pd.DataFrame:
    parts = []
    for b, f in sources.items():
        d = pd.read_csv(S2 / b / f)
        if "reference_override" not in d:
            d["reference_override"] = False
        parts.append(d.assign(batch=b, crop_dir=f"data/stage2-crops/{b}/crops")[COLS])
    return pd.concat(parts, ignore_index=True)


def natural(df: pd.DataFrame) -> pd.Series:
    """True for crops drawn at random (the natural mix); batch 1 had no enriched stratum."""
    rnd = set()
    for b in SOURCES:
        c = pd.read_csv(S2 / b / "crops.csv", dtype=str)
        rnd |= set(c.crop_id) if "stratum" not in c else set(c.loc[c.stratum == "random", "crop_id"])
    return df.crop_id.isin(rnd)


def check(df: pd.DataFrame) -> None:
    assert df.crop_id.is_unique, "a crop appears twice"
    missing = [p for p in (V2 / d / f"{c}.jpg" for d, c in zip(df.crop_dir, df.crop_id)) if not p.exists()]
    assert not missing, f"{len(missing)} crop files missing, e.g. {missing[:3]}"
    qs = dict(quadrat_splits()[["quadrat_key", "split"]].itertuples(index=False))
    pool = df[df.batch != A11]                                          # A11: train regardless of quadrat (preregistration A11)
    assert (pool.quadrat_key.map(qs) == pool.split.replace("holdout", "val")).all(), "split differs from quadrat_splits.csv"
    assert (df.loc[df.batch == A11, "split"] == "train").all(), "A11 crops must be 'train'"
    ho = df[df.split == "holdout"]
    assert len(ho) and not ho.batch.isin(OLD).any() and not ho.quadrat_key.isin(df[df.batch.isin(OLD)].quadrat_key).any(), \
        "holdout must be batch 3-6 quadrats without batch 1-2 crops"
    sel = pd.read_csv(V2 / "data" / "Detector-Boxing" / "selection.csv", dtype=str)
    test_photos = set(sel.loc[sel.det_split == "det_test", "v2_relpath"])
    assert len(test_photos) == 20 and not df.image.isin(test_photos).any(), "a crop from a Stage 2 test photo"


def a12() -> None:
    b16 = pd.read_csv(OUT / "labels_consensus.csv")
    df = combined(A12_SOURCES)
    h = set(b16.loc[b16.split == "holdout", "quadrat_key"])
    df.loc[df.quadrat_key.isin(h) & (df.batch != A11), "split"] = "holdout"
    check(df)
    for s in ("holdout", "val"):
        same = set(df[(df.status == "used") & (df.split == s)].crop_id) == set(b16[(b16.status == "used") & (b16.split == s)].crop_id)
        assert same, f"the {s} crops differ from b16"
    out = S2 / "b16a11"
    out.mkdir(exist_ok=True)
    if (out / "labels_consensus.csv").exists():
        sys.exit(f"{out / 'labels_consensus.csv'} exists; not overwritten")
    df.to_csv(out / "labels_consensus.csv", index=False)
    used = df[df.status == "used"]
    print(f"b16a11/labels_consensus.csv: {len(df)} crops, used {len(used)} (train {(used.split == 'train').sum()} / "
          f"val {(used.split == 'val').sum()} / holdout {(used.split == 'holdout').sum()})")
    print(pd.crosstab([used.batch], [used.split, used.label]).to_string())


MIN_SIDE = 224                                                          # A15: the classifier's input size


def s224() -> None:
    crops = pd.concat([pd.read_csv(S2 / b / "crops.csv") for b in A12_SOURCES]).drop_duplicates("crop_id").set_index("crop_id")
    long_side = np.maximum(crops.cx2 - crops.cx1, crops.cy2 - crops.cy1)
    for src in ("b16", "b16a11"):
        df = pd.read_csv(S2 / src / "labels_consensus.csv")
        side = df.crop_id.map(long_side)
        assert side.notna().all(), f"{src}: crops without a crop box"
        small = (df.status == "used") & (side < MIN_SIDE)
        df.loc[small, "status"] = f"excluded: small (< {MIN_SIDE} px)"
        out = S2 / f"{src}_s224"
        out.mkdir(exist_ok=True)
        if (out / "labels_consensus.csv").exists():
            sys.exit(f"{out / 'labels_consensus.csv'} exists; not overwritten")
        df.to_csv(out / "labels_consensus.csv", index=False)
        used = df[df.status == "used"]
        print(f"{src}_s224: {int(small.sum())} crops excluded as small; used {len(used)} (train {(used.split == 'train').sum()} / "
              f"val {(used.split == 'val').sum()} / holdout {(used.split == 'holdout').sum()})")
        print(pd.crosstab(used.split, used.label).to_string())


def main() -> None:
    if "--a12" in sys.argv[1:]:
        return a12()
    if "--s224" in sys.argv[1:]:
        return s224()
    df = combined()
    h = holdout(df)
    df.loc[df.quadrat_key.isin(h), "split"] = "holdout"
    check(df)
    OUT.mkdir(exist_ok=True)
    df.to_csv(OUT / "labels_consensus.csv", index=False)
    nat = df[natural(df)]
    for b, g in nat.groupby("batch"):
        g.to_csv(OUT / f"eval_natural_{b}.csv", index=False)
    nat.to_csv(OUT / "eval_natural_all.csv", index=False)
    used = df[df.status == "used"]
    print(f"b16/labels_consensus.csv: {len(df)} crops, used {len(used)} (train {(used.split == 'train').sum()} / "
          f"val {(used.split == 'val').sum()} / holdout {(used.split == 'holdout').sum()} from {len(h)} quadrats)")
    print(pd.crosstab([used.batch], [used.split, used.label]).to_string())
    print(pd.crosstab(df.status, df.batch).to_string())
    for s in ("val", "holdout"):
        nu = nat[(nat.status == "used") & (nat.split == s)]
        print(f"natural-mix {s} crops: {len(nu)}", nu.groupby("batch").size().to_dict())


if __name__ == "__main__":
    main()
