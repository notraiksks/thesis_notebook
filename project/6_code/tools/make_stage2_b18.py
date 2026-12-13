"""
make_stage2_b18.py -- amendment A17 (preregistration_stage2.json, V2-0269/0270/0271): the training file b18.

  & $env:THESIS_PY ops/tools/make_stage2_b18.py

reads  data/stage2-crops/b17s100/labels_consensus.csv (base, S100), data/stage2-crops/batch8/batch8_key.csv + crops.csv,
       data/Stage2-Labelling/Batch-8/labels_A.csv (2,000 new patches) and Batch-8U/labels_A.csv (300 unclear training patches)
writes data/stage2-crops/b18/labels_consensus.csv (columns of b16/b17), b18/changes.csv (every unclear patch: old -> new label;
       every new patch: its label and whether it is used), b18/summary.json
Rules (A17): new patches labelled PB / DC / DCA -> added as training patches (split 'train', batch 'batch8'); LC / OTHERS / UNSURE ->
recorded, not used. Unclear patches: the new label replaces the old one (UNSURE -> 'excluded: UNSURE'). Validation rows must stay identical
to b17s100 (crop ids, labels, statuses); no patch from a test photo; new patches >= 100 px (A17 draw) and on training quadrats only.
"""
from __future__ import annotations

import hashlib
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import v2common as vc  # noqa: E402
from make_stage2_crops import quadrat_splits  # noqa: E402

V2 = vc.V2
S2 = V2 / "data" / "stage2-crops"
BASE = S2 / "b17s100" / "labels_consensus.csv"
BASE_SHA = "ee02ed9caf0a55ccace023d7d454b69786fc67b2a317777e5422ade135296bee"
KEEP_NEW = ("PB", "DC", "DCA")
CODES = {"LC", "PB", "DC", "DCA", "OTHERS", "UNSURE"}


def sheet(p: Path) -> pd.Series:
    d = pd.read_csv(p, dtype=str).fillna("")
    lab = d.label.str.strip().str.upper()
    if (lab == "").any() or not set(lab) <= CODES or d.label_id.duplicated().any():
        sys.exit(f"{p}: empty, unknown or repeated labels")
    return pd.Series(lab.values, index=d.label_id)


def main() -> None:
    out = S2 / "b18"
    if (out / "labels_consensus.csv").exists():
        sys.exit(f"{out / 'labels_consensus.csv'} exists; not overwritten")
    if hashlib.sha256(BASE.read_bytes()).hexdigest() != BASE_SHA:
        sys.exit("b17s100 is not the A17 base file")
    base = pd.read_csv(BASE)
    key = pd.read_csv(S2 / "batch8" / "batch8_key.csv")
    lab = pd.concat([sheet(V2 / "data/Stage2-Labelling/Batch-8/labels_A.csv"), sheet(V2 / "data/Stage2-Labelling/Batch-8U/labels_A.csv")])
    if set(lab.index) != set(key.label_id):
        sys.exit("the two sheets do not list exactly the label_ids of batch8_key.csv")
    key["new_label"] = key.label_id.map(lab)
    b = base.copy()
    # unclear: the new label replaces the old one
    unc = key[key.kind == "unclear"].set_index("crop_id")
    rows = b.crop_id.isin(unc.index)
    assert rows.sum() == len(unc) and (b.loc[rows, "split"] == "train").all() and (b.loc[rows, "status"] == "used").all()
    old = b.loc[rows, ["crop_id", "label"]].set_index("crop_id").label
    newl = b.loc[rows, "crop_id"].map(unc.new_label)
    b.loc[rows, "labels"] = newl.values
    b.loc[rows, "label"] = np.where(newl == "UNSURE", "", newl)
    b.loc[rows, "status"] = np.where(newl == "UNSURE", "excluded: UNSURE", "used")
    ch_unc = pd.DataFrame(dict(crop_id=old.index, kind="unclear", old_label=old.values, new_label=unc.loc[old.index, "new_label"].values))
    ch_unc["used"] = ch_unc.new_label != "UNSURE"
    # new patches: PB / DC / DCA added for training
    c8 = pd.read_csv(S2 / "batch8" / "crops.csv")
    new = key[key.kind == "new"].merge(c8, on="crop_id", how="left", validate="one_to_one")
    assert new.image.notna().all()
    qs = dict(quadrat_splits()[["quadrat_key", "split"]].itertuples(index=False))
    assert (new.quadrat_key.map(qs) == "train").all(), "a new patch outside the training quadrats"
    side = np.maximum(new.cx2 - new.cx1, new.cy2 - new.cy1)
    assert (side >= 100).all()
    add = new[new.new_label.isin(KEEP_NEW)]
    add_rows = pd.DataFrame(dict(crop_id=add.crop_id, label=add.new_label, status="used", labels=add.new_label, double=False,
                                 reference_override=False, image=add.image, site=add.site, depth=add.depth, month=add.month,
                                 quadrat_key=add.quadrat_key, split="train", batch="batch8", crop_dir="data/stage2-crops/batch8/crops"))
    b = pd.concat([b, add_rows[b.columns]], ignore_index=True)
    ch_new = pd.DataFrame(dict(crop_id=new.crop_id, kind="new", old_label="", new_label=new.new_label, used=new.new_label.isin(KEEP_NEW)))
    # checks
    assert b.crop_id.is_unique
    missing = [c for d, c in zip(b.crop_dir, b.crop_id) if not (V2 / d / f"{c}.jpg").exists()]
    assert not missing, f"{len(missing)} patch files missing"
    roles = pd.read_csv(V2 / "ops" / "results" / "coralnet_photo_roles.csv").set_index("new_relpath")
    s2_test = roles.s2_test_partA | roles.s2_test_partB                # the Stage 2 test photos (20 det_test + 173 Part B)
    assert not b.image.map(s2_test).fillna(False).astype(bool).any(), "a patch from a Stage 2 test photo"
    assert not add_rows.image.map(roles.any_test).fillna(False).astype(bool).any(), "a new patch from a photo with any test role"
    v0 = base[base.split == "val"].reset_index(drop=True)
    v1 = b[b.split == "val"].reset_index(drop=True)
    assert v0[["crop_id", "label", "status"]].fillna("").equals(v1[["crop_id", "label", "status"]].fillna("")), "validation changed"
    out.mkdir()
    b.to_csv(out / "labels_consensus.csv", index=False)
    pd.concat([ch_unc, ch_new]).to_csv(out / "changes.csv", index=False)
    used = b[b.status == "used"]
    summ = dict(amendment="A17", base_sha256=BASE_SHA, rows=len(b), used=len(used), train=int((used.split == "train").sum()),
                val=int((used.split == "val").sum()), train_by_class=used[used.split == "train"].label.value_counts().to_dict(),
                new_labelled=new.new_label.value_counts().to_dict(), new_added=len(add), unclear=len(unc),
                unclear_changed=int((ch_unc.old_label != ch_unc.new_label).sum()), unclear_unsure=int((ch_unc.new_label == "UNSURE").sum()),
                unclear_old_to_new=pd.crosstab(ch_unc.old_label, ch_unc.new_label).to_dict(),
                sha256=hashlib.sha256((out / "labels_consensus.csv").read_bytes()).hexdigest())
    summ["unclear_old_to_new"] = {str(k): {str(r): int(v) for r, v in d.items() if v} for k, d in summ["unclear_old_to_new"].items()}
    (out / "summary.json").write_text(json.dumps(summ, indent=1), encoding="utf-8")
    print(json.dumps(summ, indent=1))


if __name__ == "__main__":
    main()
