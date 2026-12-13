"""
make_stage2_lc.py -- amendment A13 (preregistration_stage2.json, V2-0118): learning-curve label files, a DIAGNOSTIC only.

  & $env:THESIS_PY ops/tools/make_stage2_lc.py
reads  data/stage2-crops/b16/labels_consensus.csv (the A8 training file)
writes data/stage2-crops/lc/labels_f25.csv, labels_f50.csv, labels_f75.csv: the same rows, but only 25 / 50 / 75% of the used 'train'
       crops keep split 'train' (nested subsets, stratified by label, seed 20261024); the others get split 'unused' (train_stage2.py reads
       train / val only). val (910) and holdout (357) are unchanged, so every point stops on the same val and is scored on the same holdout.
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import v2common as vc  # noqa: E402

S2 = vc.V2 / "data" / "stage2-crops"
SEED, FRACTIONS = 20261024, (25, 50, 75)


def main() -> None:
    df = pd.read_csv(S2 / "b16" / "labels_consensus.csv")
    tr = df[(df.status == "used") & (df.split == "train")]
    rng = np.random.default_rng(SEED)
    rank = pd.Series(np.nan, index=df.index)            # position of each train crop within its label, after one shuffle
    for _, g in tr.groupby("label"):
        order = rng.permutation(g.index.to_numpy())
        rank[order] = np.arange(len(order)) / len(order)
    out = S2 / "lc"
    out.mkdir(exist_ok=True)
    for f in FRACTIONS:
        d = df.copy()
        drop = d.index.isin(tr.index) & ~(rank < f / 100)
        d.loc[drop, "split"] = "unused"
        d.to_csv(out / f"labels_f{f}.csv", index=False)
        kept = d[(d.status == "used") & (d.split == "train")]
        assert (d.split == "val").sum() == (df.split == "val").sum() and (d.split == "holdout").sum() == (df.split == "holdout").sum()
        print(f"labels_f{f}.csv: train {len(kept)} ({len(kept) / len(tr):.1%}) {kept.label.value_counts().to_dict()}")
    a, b, c = (set(pd.read_csv(out / f"labels_f{f}.csv").query("split == 'train'").crop_id) for f in FRACTIONS)
    assert a <= b <= c, "subsets are not nested"


if __name__ == "__main__":
    main()
