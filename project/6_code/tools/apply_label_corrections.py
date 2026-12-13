"""
apply_label_corrections.py -- bring Matthew's post-freeze label corrections (Rai, 2026-10-22, V2-0089) into the Pipeline-V2 record.

Sources (sheets returned by Rai from the annotation app, Coral-Personal copy):
  <app>/sheets/batch1/labels_B.csv  Batch-1 sheet of labeller B with rows corrected by Matthew (labeller_name "Matthew")
  <app>/sheets/test/labels_A.csv    Test sheet of labeller A (Matthew) with some of his own labels corrected
Every file it changes is backed up to ops/work/backups/<name>.<stamp> first. Then:
  1. the package sheets data/Stage2-Labelling/{Batch-1/labels_B.csv, Test/labels_A.csv} are replaced (ids and codes checked);
  2. batch 1 labels are rebuilt with stage2_labels.py (labels.csv, splits.csv, labels_refA.csv); agreement.json is put back to the
     blind first-pass version (the corrected sheet is no longer an independent second opinion) and the recomputed one is saved as
     agreement_after_corrections.json; splits.csv must not change;
  3. b12/labels_consensus.csv gets the new batch-1 rows (batch-2 rows untouched);
  4. test: disagreements.csv is recomputed from the corrected A sheet with consensus = Matthew's label (the V2-0070 meeting rule:
     consensus = Matthew in 141/141), then stage2_labels.py test --final rewrites test/labels.csv. The test agreement.json (blind first
     pass) is kept. Only counts are printed for the test set; tool output goes to ops/logs/label_corrections_<stamp>.log.
  & $env:THESIS_PY ops/tools/apply_label_corrections.py [--apply] [--app <...>/webapp/simpleAnnotation]
"""
from __future__ import annotations

import argparse
import json
import shutil
import subprocess
import sys
from datetime import datetime
from pathlib import Path

import pandas as pd

V2 = Path(__file__).resolve().parents[2]
CODES = {"LC", "PB", "DC", "DCA", "OTHERS", "UNSURE"}
PKG, S2 = V2 / "data" / "Stage2-Labelling", V2 / "data" / "stage2-crops"
TOUCHED = [PKG / "Batch-1" / "labels_B.csv", PKG / "Test" / "labels_A.csv",
           *(S2 / "batch1" / f for f in ("labels.csv", "splits.csv", "agreement.json", "labels_refA.csv")),
           S2 / "b12" / "labels_consensus.csv", *(S2 / "test" / f for f in ("labels.csv", "disagreements.csv", "agreement.json"))]


def sheet(p: Path) -> pd.DataFrame:
    return pd.read_csv(p, dtype=str, keep_default_na=False)


def check(new: pd.DataFrame, old: pd.DataFrame, name: str) -> pd.DataFrame:
    if set(new.label_id) != set(old.label_id) or new.label_id.duplicated().any() or list(new.columns) != list(old.columns):
        sys.exit(f"{name}: ids or columns differ from the package sheet")
    if bad := set(new.label.str.strip().str.upper()) - CODES:
        sys.exit(f"{name}: unknown codes {bad}")
    m = old.merge(new, on="label_id", suffixes=("_old", "_new"))
    return m[m.label_old != m.label_new]


def run(args: list[str], log: Path) -> None:
    with open(log, "a", encoding="utf-8") as f:
        f.write(f"\n$ {' '.join(args)}\n")
        f.flush()
        r = subprocess.run([sys.executable, str(V2 / "ops" / "tools" / "stage2_labels.py"), *args], stdout=f, stderr=subprocess.STDOUT,
                           cwd=V2)
    if r.returncode:
        sys.exit(f"stage2_labels.py {' '.join(args)} failed (see {log})")


ap = argparse.ArgumentParser()
ap.add_argument("--app", default="D:/Documents/Coral-Personal/webapp/simpleAnnotation")
ap.add_argument("--apply", action="store_true")
a = ap.parse_args()
nb, nt = sheet(Path(a.app) / "sheets" / "batch1" / "labels_B.csv"), sheet(Path(a.app) / "sheets" / "test" / "labels_A.csv")
cb = check(nb, sheet(PKG / "Batch-1" / "labels_B.csv"), "batch1 B")
ct = check(nt, sheet(PKG / "Test" / "labels_A.csv"), "test A")
key = pd.read_csv(S2 / "batch1" / "batch1_key.csv")
both = set(key.crop_id[key.crop_id.duplicated(keep=False)])
cid = key[key.labeller == "B"].set_index("label_id").crop_id
print(f"batch1 B: {len(cb)} labels corrected ({cb.groupby(['label_old', 'label_new']).size().to_dict()}), "
      f"{sum(cid[i] in both for i in cb.label_id)} of them on double-labelled crops; names {cb.labeller_name_new.value_counts().to_dict()}")
print(f"test A: {len(ct)} labels corrected (values not shown); names {ct.labeller_name_new.value_counts().to_dict()}")
if not a.apply:
    sys.exit("dry run (add --apply)")

stamp = datetime.now().strftime("%Y%m%d-%H%M%S")
bk = V2 / "ops" / "work" / "backups" / f"label_corrections_{stamp}"
bk.mkdir(parents=True)
for p in TOUCHED:
    shutil.copy2(p, bk / "__".join(p.relative_to(V2).parts))
log = V2 / "ops" / "logs" / f"label_corrections_{stamp}.log"
print("backups ->", bk.relative_to(V2))

# 1. package sheets
shutil.copyfile(Path(a.app) / "sheets" / "batch1" / "labels_B.csv", PKG / "Batch-1" / "labels_B.csv")
shutil.copyfile(Path(a.app) / "sheets" / "test" / "labels_A.csv", PKG / "Test" / "labels_A.csv")

# 2. batch 1
old_lab, old_ref = pd.read_csv(S2 / "batch1" / "labels.csv"), pd.read_csv(S2 / "batch1" / "labels_refA.csv")
run(["batch", "--batch", "batch1"], log)
run(["batch", "--batch", "batch1", "--reference", "A"], log)
shutil.copyfile(S2 / "batch1" / "agreement.json", S2 / "batch1" / "agreement_after_corrections.json")
shutil.copyfile(bk / "data__stage2-crops__batch1__agreement.json", S2 / "batch1" / "agreement.json")
if pd.read_csv(S2 / "batch1" / "splits.csv").equals(pd.read_csv(bk / "data__stage2-crops__batch1__splits.csv")) is False:
    sys.exit("batch1 splits.csv changed: stop and inspect")
new_lab, new_ref = pd.read_csv(S2 / "batch1" / "labels.csv"), pd.read_csv(S2 / "batch1" / "labels_refA.csv")
for name, o, n in (("labels.csv", old_lab, new_lab), ("labels_refA.csv", old_ref, new_ref)):
    m = o.merge(n, on="crop_id", suffixes=("_o", "_n"))
    d = m[(m.label_o.fillna("") != m.label_n.fillna("")) | (m.status_o != m.status_n)]
    print(f"batch1 {name}: {len(d)} crops changed {d.groupby([d.label_o.fillna('-'), d.label_n.fillna('-')]).size().to_dict()}")

# 3. b12 consensus = batch1 refA + batch2 refB
cons = pd.read_csv(S2 / "b12" / "labels_consensus.csv")
b1 = new_ref.assign(batch="batch1", crop_dir="data/stage2-crops/batch1/crops")[cons.columns]
new_cons = pd.concat([b1, cons[cons.batch != "batch1"]], ignore_index=True)
assert len(new_cons) == len(cons) and set(new_cons.crop_id) == set(cons.crop_id), "b12 consensus rows lost"
new_cons.to_csv(S2 / "b12" / "labels_consensus.csv", index=False)
m = cons.merge(new_cons, on="crop_id", suffixes=("_o", "_n"))
print(f"b12 labels_consensus.csv: {int((m.label_o.fillna('') != m.label_n.fillna('')).sum())} crops changed label, "
      f"used {int((new_cons.status == 'used').sum())} (was {int((cons.status == 'used').sum())})")

# 4. test key = Matthew's corrected labels (consensus rule of V2-0070)
A = sheet(PKG / "Test" / "labels_A.csv").set_index("label_id")
B = sheet(PKG / "Test" / "labels_B.csv").set_index("label_id").loc[A.index]
dis = pd.DataFrame(dict(label_id=A.index, A=A.label.str.upper().values, B=B.label.str.upper().values, comment_A=A.comment.values,
                        comment_B=B.comment.values))
dis = dis[dis.A != dis.B].assign(consensus=lambda x: x.A)
dis.to_csv(S2 / "test" / "disagreements.csv", index=False)
run(["test", "--final"], log)
gt, old_gt = pd.read_csv(S2 / "test" / "labels.csv"), pd.read_csv(bk / "data__stage2-crops__test__labels.csv")
g = gt.set_index("label_id").label
assert len(gt) == len(old_gt) == 391 and set(gt.label_id) == set(old_gt.label_id), "test boxes changed"
assert (g.loc[A.index] == A.label.str.upper()).all(), "test key differs from Matthew's corrected labels"
print(f"test labels.csv: {int((old_gt.set_index('label_id').label.loc[g.index] != g).sum())} of 391 boxes changed label (values not "
      f"shown); key = Matthew's corrected labels 391/391; disagreements.csv rewritten (consensus = A)")
json.dump(dict(stamp=stamp, batch1_B_corrected=len(cb), test_A_corrected=len(ct), backups=str(bk.relative_to(V2))),
          open(bk / "summary.json", "w"), indent=1)
print("done; tool output in", log.relative_to(V2))
