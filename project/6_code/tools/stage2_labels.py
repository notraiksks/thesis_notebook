"""
stage2_labels.py -- turn the researchers' Stage 2 label sheets into training data, as in ops/configs/preregistration_stage2.json (DRAFT).

  batch:  & $env:THESIS_PY ops/tools/stage2_labels.py batch --batch batch1  [--reference A  (A5 L1: labels_refA.csv)]
          reads data/Stage2-Labelling/Batch-1/labels_{A,B}.csv + data/stage2-crops/batch1/batch1_key.csv and writes
          data/stage2-crops/batch1/labels.csv (one row per crop: final label or the reason it is excluded), splits.csv (train / val by
          quadrat_key, 80/20, stratified by site x depth) and agreement.json (Cohen's kappa on the double-labelled crops)
  test:   & $env:THESIS_PY ops/tools/stage2_labels.py test
          reads data/Stage2-Labelling/Test/labels_{A,B}.csv -> data/stage2-crops/test/disagreements.csv (for the consensus meeting) and
          agreement.json; after the meeting Rai saves the agreed codes in a column 'consensus' of disagreements.csv, then
  test --final  writes data/stage2-crops/test/labels.csv (agreed or consensus label per box). Test labels are never used for training.
  single: & $env:THESIS_PY ops/tools/stage2_labels.py single --batch batch4  [--key data/Stage2-Labelling/Batch-3/key_private.csv]
          amendment A8: a batch labelled by labeller A (Raiken) only -> labels.csv + splits.csv (no agreement figure); 'repeat' rows of
          the key (crops of earlier batches labelled again) -> repeats.csv, applied with
          batch --batch batch1 --reference A --a-updates data/stage2-crops/batch3/repeats.csv --out-suffix _a8  (-> labels_refA_a8.csv;
          the files of earlier runs are not touched)
  batch7: & $env:THESIS_PY ops/tools/stage2_labels.py batch7
          A10 + A11: splits the Batch-7 sheet by test/part_b/batch7_key_full.csv into batch7/labels.csv (A11, train) and
          test/part_b/labels.csv (Part B test patches; their labels are never printed)
  review: & $env:THESIS_PY ops/tools/stage2_labels.py review --batch batch4   (batch5, batch6, batch7)
          amendment A16 (V2-0251/V2-0256): Raiken's review of his batch 4-6 labels and of batch 7's coral training patches
          (Batch-N/labels_A_review.csv, from the app; unsaved rows keep their label) -> <batch>/labels_a16.csv + review_a16.json;
          labels.csv and splits.csv stay as they are
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import v2common as vc  # noqa: E402
from make_stage2_crops import quadrat_splits  # noqa: E402

V2 = vc.V2
CODES = ["LC", "PB", "DC", "DCA", "OTHERS", "UNSURE"]
HEALTH = ["LC", "PB", "DC", "DCA"]
MIN_TRAIN, MIN_VAL = 30, 10


def read_sheet(p: Path) -> pd.DataFrame:
    d = pd.read_csv(p, dtype=str).fillna("")
    d["label"] = d["label"].str.strip().str.upper()
    if bad := sorted(set(d.loc[d.label != "", "label"]) - set(CODES)):
        sys.exit(f"{p.name}: unknown codes {bad} (allowed: {CODES})")
    if missing := (d.label == "").sum():
        sys.exit(f"{p.name}: {missing} rows without a label")
    if d.label_id.duplicated().any():
        sys.exit(f"{p.name}: duplicate label_id")
    return d


def kappa(a: pd.Series, b: pd.Series) -> float | None:
    """Cohen's kappa of two label series (same index)."""
    if len(a) == 0:
        return None
    cats = sorted(set(a) | set(b))
    po = float((a.values == b.values).mean())
    pe = sum(float((a == c).mean()) * float((b == c).mean()) for c in cats)
    return round((po - pe) / (1 - pe), 4) if pe < 1 else 1.0


def agreement(a: pd.Series, b: pd.Series) -> dict:
    both_health = a.isin(HEALTH) & b.isin(HEALTH)
    return dict(n=len(a), raw_agreement=round(float((a.values == b.values).mean()), 4) if len(a) else None, kappa_6=kappa(a, b),
                n_both_health=int(both_health.sum()), kappa_health=kappa(a[both_health], b[both_health]),
                confusion=pd.crosstab(a.rename("A"), b.rename("B")).to_dict())


def split_by_quadrat(df: pd.DataFrame) -> pd.Series:
    """train / val from the pool-wide quadrat split fixed once in data/stage2-crops/quadrat_splits.csv (same for every batch)."""
    sp = df.quadrat_key.map(dict(quadrat_splits()[["quadrat_key", "split"]].itertuples(index=False)))
    if sp.isna().any():
        sys.exit(f"{sp.isna().sum()} crops from quadrats outside the Stage 2 pool")
    return sp


def status(given: list[str]) -> tuple[str, str]:
    """(final label, status) for the one or two labels a crop received."""
    if "UNSURE" in given:
        return "", "excluded: UNSURE" if len(set(given)) == 1 else "excluded: one labeller UNSURE"
    if len(given) == 2 and given[0] != given[1]:
        return "", "excluded: labellers disagree"
    return given[0], "used"


def report(df: pd.DataFrame) -> None:
    used = df[df.status == "used"]
    print(pd.crosstab(df.status, df.split, margins=True).to_string())
    print(pd.crosstab(used.label, used.split, margins=True).to_string())
    small = [c for c in CODES[:5] if (used[used.split == "train"].label == c).sum() < MIN_TRAIN
             or (used[used.split == "val"].label == c).sum() < MIN_VAL]
    if small:
        print(f"CLASS SIZE CHECK: fewer than {MIN_TRAIN} training or {MIN_VAL} validation crops for {small} -> report to Rai "
              "(preregistration_stage2 data.class_size_check)")


def apply_a_updates(lab: pd.DataFrame, key: pd.DataFrame, updates: Path, name: str) -> pd.DataFrame:
    """A8: labeller A's newer label (batch-3 repeats) replaces the earlier one, in memory only (the sheets stay as returned)."""
    up = pd.read_csv(updates, dtype=str)
    up = up[up.batch == name]
    a_ids = key[key.labeller == "A"].set_index("crop_id").label_id
    if not up.crop_id.isin(a_ids.index).all():
        sys.exit(f"{updates.name}: crops not labelled by A in {name}: {sorted(set(up.crop_id) - set(a_ids.index))}")
    lab = lab.reset_index(drop=True)
    for r in up.itertuples():
        row = (lab.labeller == "A") & (lab.label_id == a_ids[r.crop_id])
        if lab.loc[row, "label"].item() != r.earlier:
            sys.exit(f"{r.crop_id}: sheet label {lab.loc[row, 'label'].item()} != earlier label {r.earlier} in {updates.name}")
        lab.loc[row, "label"] = r.newer
    print(f"{len(up)} labeller-A labels updated from {updates.name}, {int((up.newer != up.earlier).sum())} changed")
    return lab


def batch(name: str, reference: str | None = None, a_updates: Path | None = None, out_suffix: str = "") -> None:
    pkg = V2 / "data" / "Stage2-Labelling" / name.replace("batch", "Batch-")
    crops_dir = V2 / "data" / "stage2-crops" / name
    key = pd.read_csv(crops_dir / f"{name}_key.csv")
    crops = pd.read_csv(crops_dir / "crops.csv")
    lab = pd.concat([read_sheet(pkg / f"labels_{x}.csv").assign(labeller=x) for x in ("A", "B")])
    for x in ("A", "B"):
        if set(lab[lab.labeller == x].label_id) != set(key[key.labeller == x].label_id):
            sys.exit(f"labels_{x}.csv does not list exactly the label_ids given to labeller {x}")
    if a_updates:
        lab = apply_a_updates(lab, key, a_updates, name)
    m = key.merge(lab, on=["label_id", "labeller"], how="left", validate="one_to_one")
    if m.label.isna().any():
        sys.exit(f"{m.label.isna().sum()} key rows have no sheet row")
    w = m.pivot(index="crop_id", columns="labeller", values="label")
    shared = w.dropna()
    out = []
    for cid, r in w.iterrows():
        given = [v for v in (r.get("A"), r.get("B")) if isinstance(v, str)]
        ref = r.get(reference) if reference else None
        override = len(given) == 2 and given[0] != given[1] and isinstance(ref, str) and ref != "UNSURE"
        label, st = (ref, "used") if override else status(given)
        out.append(dict(crop_id=cid, label=label, status=st, labels="/".join(given), double=len(given) == 2, reference_override=override))
    df = pd.DataFrame(out).merge(crops[["crop_id", "image", "site", "depth", "month", "quadrat_key"]], on="crop_id", how="left")
    df["split"] = split_by_quadrat(df)
    ag = agreement(shared["A"], shared["B"])
    if reference:       # amendment A5 L1: a separate file; labels.csv, splits.csv and agreement.json stay as they are
        df.to_csv(crops_dir / f"labels_ref{reference}{out_suffix}.csv", index=False)
        print(f"labels_ref{reference}{out_suffix}.csv: {int(df.reference_override.sum())} disagreements resolved to labeller {reference}")
    elif out_suffix:    # A8: only the suffixed label file; splits.csv and agreement.json (blind first pass) stay as they are
        df.drop(columns="reference_override").to_csv(crops_dir / f"labels{out_suffix}.csv", index=False)
    else:
        df.drop(columns="reference_override").to_csv(crops_dir / "labels.csv", index=False)
        df[["crop_id", "split"]].to_csv(crops_dir / "splits.csv", index=False)
        (crops_dir / "agreement.json").write_text(json.dumps(ag, indent=1), encoding="utf-8")
    report(df)
    print({k: ag[k] for k in ("n", "raw_agreement", "kappa_6", "n_both_health", "kappa_health")})


def single(name: str, key_path: Path | None = None) -> None:
    """A8: one labeller (A). Key = <batch>_key.csv (label_id, crop_id) or a key with a 'kind' column (new / repeat)."""
    pkg = V2 / "data" / "Stage2-Labelling" / name.replace("batch", "Batch-")
    crops_dir = V2 / "data" / "stage2-crops" / name
    if key_path is None and (pkg / "key_private.csv").exists():     # batch 3: package rebuilt elsewhere; <batch>_key.csv is stale (V2-0101)
        sys.exit(f"{pkg / 'key_private.csv'} exists: pass it with --key (the old {name}_key.csv maps the same ids to other crops)")
    key = pd.read_csv(key_path or crops_dir / f"{name}_key.csv", dtype=str)
    crops = pd.read_csv(crops_dir / "crops.csv", dtype=str)
    lab = read_sheet(pkg / "labels_A.csv")
    if set(lab.label_id) != set(key.label_id) or key.label_id.duplicated().any():
        sys.exit("labels_A.csv does not list exactly the label_ids of the key")
    m = key.merge(lab[["label_id", "label"]], on="label_id", how="left", validate="one_to_one")
    rep = m[m.kind == "repeat"] if "kind" in m else m.iloc[:0]
    new = m.drop(rep.index)
    selected = set(crops.loc[crops.selected.str.lower() == "true", "crop_id"])
    if new.crop_id.duplicated().any() or set(new.crop_id) != selected:
        sys.exit(f"the key's new crops are not exactly the {len(selected)} selected crops of {name}/crops.csv")
    st = [status([x]) for x in new.label]
    df = pd.DataFrame(dict(crop_id=new.crop_id.values, label=[s[0] for s in st], status=[s[1] for s in st], labels=new.label.values,
                           double=False)).merge(crops[["crop_id", "image", "site", "depth", "month", "quadrat_key"]], on="crop_id", how="left")
    df["split"] = split_by_quadrat(df)
    df.to_csv(crops_dir / "labels.csv", index=False)
    df[["crop_id", "split"]].to_csv(crops_dir / "splits.csv", index=False)
    if len(rep):
        r = rep.rename(columns=lambda c: {"label": "newer"}.get(c, "earlier" if c.endswith("_earlier_label") else c))[["crop_id", "batch", "label_id", "earlier", "newer"]]
        r.to_csv(crops_dir / "repeats.csv", index=False)
        print(f"repeats.csv: {len(r)} crops of earlier batches labelled again ({r.batch.value_counts().to_dict()}), "
              f"{int((r.earlier != r.newer).sum())} with a different label")
    report(df)


def seven() -> None:
    """A10 + A11 (V2-0120): Batch 7 is one blind package of labeller A mixing Part B test patches and A11 training patches. The private
    full key splits the sheet: A11 -> batch7/labels.csv + splits.csv (all 'train', A11: regardless of quadrat); Part B -> test/part_b/
    labels.csv (test material, never trained on; UNSURE excluded, A10). Part B labels are written, never printed (counts of status only)."""
    s2 = V2 / "data" / "stage2-crops"
    tb, tr = s2 / "test" / "part_b", s2 / "batch7"
    for p in (tb / "labels.csv", tr / "labels.csv"):
        if p.exists():
            sys.exit(f"{p} exists; not overwritten")
    lab = read_sheet(V2 / "data" / "Stage2-Labelling" / "Batch-7" / "labels_A.csv")
    key = pd.read_csv(tb / "batch7_key_full.csv", dtype=str)
    if key.label_id.duplicated().any() or set(lab.label_id) != set(key.label_id):
        sys.exit("labels_A.csv does not list exactly the label_ids of batch7_key_full.csv")
    k11 = pd.read_csv(tr / "batch7_key.csv", dtype=str)
    if set(zip(k11.label_id, k11.crop_id)) != set(zip(*key.loc[key.part == "A11", ["label_id", "crop_id"]].T.values)):
        sys.exit("batch7/batch7_key.csv differs from the A11 rows of batch7_key_full.csv")
    m = key.merge(lab[["label_id", "label"]], on="label_id", how="left", validate="one_to_one")
    out = {}
    for part, d, split in (("A11", tr, "train"), ("B", tb, "test")):
        g = m[m.part == part]
        crops = pd.read_csv(d / "crops.csv", dtype=str)
        selected = set(crops.loc[crops.selected.str.lower() == "true", "crop_id"])
        if g.crop_id.duplicated().any() or set(g.crop_id) != selected:
            sys.exit(f"part {part}: the key's crops are not exactly the {len(selected)} selected crops of {d.name}/crops.csv")
        st = [status([x]) for x in g.label]
        df = pd.DataFrame(dict(crop_id=g.crop_id.values, label=[s[0] for s in st], status=[s[1] for s in st], labels=g.label.values,
                               double=False)).merge(crops[["crop_id", "image", "site", "depth", "month", "quadrat_key"]], on="crop_id", how="left")
        df["split"] = split
        out[part] = (d, df)
    for part, (d, df) in out.items():                                   # written only after both parts passed the checks
        df.to_csv(d / "labels.csv", index=False)
        if part == "A11":
            df[["crop_id", "split"]].to_csv(d / "splits.csv", index=False)
            report(df)
        else:
            print(f"Part B: {len(df)} test patches -> {d / 'labels.csv'}; status {df.status.value_counts().to_dict()} (labels not shown)")


REVIEWED_BATCHES = ("batch4", "batch5", "batch6", "batch7")


REVIEW_MODE = ("earlier label shown and pre-selected; a label saved only where Raiken changed or re-pressed it; the rest kept, by his "
               "statement that the batch is validated (Rai, V2-0251/V2-0256): a reconfirmation, not an independent second label")


def review(name: str) -> None:
    """A16 (V2-0251; revisions 2026-11-06 V2-0256 and V2-0257): Raiken's review of his labels in the app, earlier label shown and
    pre-selected, a label saved only where he changed (or re-pressed) it; an unsaved patch keeps its earlier label. Batches 4-6: every
    patch. Batch 7: all 1,484 patches of the original package, its 848 A11 training patches and its 636 Part B test patches (option 3).
    Reads Batch-N/labels_A_review.csv: exactly the patches of the batch, label_before = the first-round code of labels.csv (batch 7:
    batch7/labels.csv and test/part_b/labels.csv). Writes, per part, labels_a16.csv (same columns and splits as the first-round file)
    and review_a16.json (saved / changed / kept; earlier -> saved for training parts only: test labels are never printed or summarised
    by class). The first-round files stay as they are."""
    if name not in REVIEWED_BATCHES:
        sys.exit(f"{name}: not a reviewed batch {REVIEWED_BATCHES}")
    pkg = V2 / "data" / "Stage2-Labelling" / name.replace("batch", "Batch-")
    s2 = V2 / "data" / "stage2-crops"
    sheet = pkg / "labels_A_review.csv"
    if not sheet.exists():
        sys.exit(f"{name}: no {pkg.name}/labels_A_review.csv yet: collect Raiken's review first (make_stage2_webapp.py --collect)")
    rev = pd.read_csv(sheet, dtype=str).fillna("")
    if "label_before" not in rev or rev.label_id.duplicated().any():
        sys.exit(f"{name}: labels_A_review.csv is not a review sheet (label_before column, one row per label_id)")
    rev["label"] = rev.label.str.strip().str.upper()
    if bad := sorted(set(rev.loc[rev.label != "", "label"]) - set(CODES)):
        sys.exit(f"{sheet.name}: unknown codes {bad} (allowed: {CODES})")
    if name == "batch7":                                               # (part, first-round dir, key, its rows of the key, split)
        full = pd.read_csv(s2 / "test" / "part_b" / "batch7_key_full.csv", dtype=str)
        parts = [("train", s2 / "batch7", full[full.part == "A11"], "train"), ("test", s2 / "test" / "part_b", full[full.part == "B"], "test")]
    else:
        parts = [("train", s2 / name, pd.read_csv(s2 / name / f"{name}_key.csv", dtype=str), None)]
    firsts = []
    for part, d, key, split in parts:
        old = pd.read_csv(d / "labels.csv", dtype=str).fillna("")      # first round: same patches, same splits, raw code in 'labels'
        f = old.merge(key[["label_id", "crop_id"]], on="crop_id", how="left", validate="one_to_one")
        if f.label_id.isna().any() or len(f) != len(key):
            sys.exit(f"{name}: {d.name}/labels.csv and the key list different patches")
        sp = split_by_quadrat(f) if split is None else pd.Series(split, index=f.index)
        if not (sp == f.split).all():
            sys.exit(f"{name}: a split in {d.name}/labels.csv differs from the rule")
        firsts.append((part, d, f))
    allf = pd.concat([f for _, _, f in firsts])
    if set(rev.label_id) != set(allf.label_id):
        sys.exit(f"{name}: labels_A_review.csv does not list exactly the {len(allf)} patches of the batch")
    before = rev.set_index("label_id").label_before.str.strip().str.upper()
    if not (before == allf.set_index("label_id").labels.reindex(before.index)).all():
        sys.exit(f"{name}: label_before in labels_A_review.csv differs from the first-round labels")
    saved = rev.set_index("label_id").label
    saved = saved[saved != ""]
    outs = [d / "labels_a16.csv" for _, d, _ in firsts]
    if any(o.exists() for o in outs):
        sys.exit(f"{[str(o) for o in outs if o.exists()]} exists; not overwritten")
    made = []                                                          # every part is built first, then written (review V2-0258)
    for part, d, f in firsts:
        new = f.label_id.map(saved).fillna(f.labels)
        st = [status([x]) for x in new]
        df = f.assign(label=[s[0] for s in st], status=[s[1] for s in st], labels=new.values, double=False)[
            ["crop_id", "label", "status", "labels", "double", "image", "site", "depth", "month", "quadrat_key", "split"]]
        s = f.assign(new=new.values)[f.label_id.isin(saved.index)]
        summary = dict(batch=name, part=part, n=len(f), saved=len(s), changed=int((s.labels != s.new).sum()), kept=len(f) - len(s),
                       review_mode=REVIEW_MODE)
        if part == "train":
            ct = pd.crosstab(s.labels.rename("earlier"), s.new.rename("saved"))
            summary["earlier_to_saved"] = {str(e): {str(r): int(ct.loc[e, r]) for r in ct.columns if ct.loc[e, r]} for e in ct.index}
        made.append((part, d, df, s, summary))
    for (part, d, df, s, summary), out in zip(made, outs):
        df.to_csv(out, index=False)
        (d / "review_a16.json").write_text(json.dumps(summary, indent=1), encoding="utf-8")
        print(f"{d.name}/{out.name} ({part}): {summary['n']} patches, {summary['saved']} saved ({summary['changed']} changed), "
              f"{summary['kept']} kept")
        if part == "train":
            if len(s):
                print(pd.crosstab(s.labels.rename("earlier"), s.new.rename("saved"), margins=True).to_string())
            report(df)


def test(final: bool) -> None:
    pkg = V2 / "data" / "Stage2-Labelling" / "Test"
    crops_dir = V2 / "data" / "stage2-crops" / "test"
    a, b = (read_sheet(pkg / f"labels_{x}.csv").set_index("label_id") for x in ("A", "B"))
    boxes = pd.read_csv(crops_dir / "gt_boxes.csv")
    if not set(a.index) == set(b.index) == set(boxes.label_id):
        sys.exit("the two test sheets and gt_boxes.csv must list exactly the same label_ids")
    b = b.loc[a.index]
    dis = pd.DataFrame(dict(label_id=a.index, A=a.label.values, B=b.label.values, comment_A=a.comment.values, comment_B=b.comment.values))
    dis = dis[dis.A != dis.B]
    p = crops_dir / "disagreements.csv"
    if not final:
        (crops_dir / "agreement.json").write_text(json.dumps(agreement(a.label, b.label), indent=1), encoding="utf-8")
        if p.exists():
            sys.exit(f"{p} exists (it may hold consensus labels): not overwritten")
        dis.assign(consensus="").to_csv(p, index=False)
        print(f"{len(dis)} of {len(a)} test boxes differ -> {p} (fill 'consensus' at the meeting); agreement.json written")
        return
    c = pd.read_csv(p, dtype=str).fillna("").set_index("label_id")
    if (c.consensus.str.strip() == "").any() or not set(c.consensus.str.upper()) <= set(CODES):
        sys.exit("every disagreement needs a valid consensus code")
    lab = a.label.copy()
    lab.loc[c.index] = c.consensus.str.upper()
    gt = boxes.merge(lab.rename("label").reset_index(), on="label_id", validate="one_to_one")
    assert len(gt) == len(boxes), "test boxes lost in the merge"
    gt.to_csv(crops_dir / "labels.csv", index=False)
    print(gt.label.value_counts().to_string())


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    pb = sub.add_parser("batch")
    pb.add_argument("--batch", default="batch1")
    pb.add_argument("--reference", choices=["A", "B"], help="amendment A5 L1: resolve disagreements to this labeller -> labels_ref<X>.csv")
    pb.add_argument("--a-updates", type=Path, help="A8: repeats.csv with labeller A's newer labels for crops of this batch")
    pb.add_argument("--out-suffix", default="", help="A8: write labels<suffix>.csv / labels_ref<X><suffix>.csv only")
    ps = sub.add_parser("single")
    ps.add_argument("--batch", required=True)
    ps.add_argument("--key", type=Path, help="key with label_id, crop_id[, kind] (default: data/stage2-crops/<batch>/<batch>_key.csv)")
    sub.add_parser("test").add_argument("--final", action="store_true")
    sub.add_parser("batch7")
    sub.add_parser("review").add_argument("--batch", required=True, choices=list(REVIEWED_BATCHES))
    a = ap.parse_args()
    if a.cmd == "batch":
        batch(a.batch, a.reference, a.a_updates, a.out_suffix)
    elif a.cmd == "single":
        single(a.batch, a.key)
    elif a.cmd == "batch7":
        seven()
    elif a.cmd == "review":
        review(a.batch)
    else:
        test(a.final)


if __name__ == "__main__":
    main()
