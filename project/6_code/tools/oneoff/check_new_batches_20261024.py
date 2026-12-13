"""Read-only integrity check of Stage 2 batches 3-6 (Pipeline-V2). No label values of the test set are read."""
import json
from pathlib import Path
import pandas as pd

R = Path(r"D:\Documents\Thesis\Pipeline-V2")
C = R / "data" / "stage2-crops"
L = R / "data" / "Stage2-Labelling"
VALID = {"LC", "PB", "DC", "DCA", "OTHERS", "UNSURE"}
out = {}

def photo_id(df):  # basename + month, as used in crop ids
    return set(df["image"].str.split("/").str[-1] + "_" + df["month"].astype(str))

crops = {}
for b in ["batch1", "batch2", "batch3", "batch4", "batch5", "batch6"]:
    df = pd.read_csv(C / b / "crops.csv", dtype=str)
    crops[b] = df
sel = {b: df[df["selected"].str.lower() == "true"] for b, df in crops.items()}

# 1. label sheets vs keys
for n in [3, 4, 5, 6]:
    b, pkg = f"batch{n}", L / f"Batch-{n}"
    lab = pd.read_csv(pkg / "labels_A.csv", dtype=str)
    key = pd.read_csv(pkg / "key_private.csv", dtype=str) if (pkg / "key_private.csv").exists() else pd.read_csv(C / b / f"{b}_key.csv", dtype=str)
    r = {"rows": len(lab), "dup_label_id": int(lab["label_id"].duplicated().sum()),
         "invalid_labels": sorted(set(lab["label"].dropna()) - VALID), "blank": int(lab["label"].isna().sum()),
         "unsure": int((lab["label"] == "UNSURE").sum()), "key_rows": len(key),
         "labels_not_in_key": int((~lab["label_id"].isin(key["label_id"])).sum()),
         "key_not_labelled": int((~key["label_id"].isin(lab["label_id"])).sum()),
         "counts": lab["label"].value_counts().to_dict()}
    m = key.merge(lab, on="label_id", how="left")
    if "kind" in key:
        new = m[m["kind"] == "new"]
        r["new_crops_in_batch_selected"] = int(new["crop_id"].isin(sel[b]["crop_id"]).sum())
        rep = m[m["kind"] == "repeat"]
        r["repeat_n"] = len(rep)
        r["repeat_same_as_earlier"] = int((rep["label"] == rep["matthew_earlier_label"]).sum())
        r["repeat_from"] = {bb: int(rep["crop_id"].isin(sel[bb]["crop_id"]).sum()) for bb in ["batch1", "batch2", "batch3"]}
    else:
        r["crops_in_batch_selected"] = int(m["crop_id"].isin(sel[b]["crop_id"]).sum())
    r["selected_in_crops_csv"] = len(sel[b])
    r["crop_files"] = len(list((C / b / "crops").glob("*")))
    out[f"labels_{b}"] = r

# 2. photo overlaps
photos = {b: photo_id(df) for b, df in sel.items()}
db = pd.read_csv(R / "data" / "Detector-Boxing" / "selection.csv", dtype=str)
db["pid"] = db["basename"] + "_" + db["month"]
dbs = {s: set(db.loc[db["det_split"] == s, "pid"]) for s in db["det_split"].unique()}
dbq = {s: set(db.loc[db["det_split"] == s, "quadrat_key"]) for s in db["det_split"].unique()}
coh = pd.read_csv(R.parent / "Phase_2" / "coralnet_test_cohort.csv", dtype=str)
cohort = set(coh["basename"] + "_" + coh["month"])
ov = {}
for b in sel:
    ov[b] = {"photos": len(photos[b]),
             **{f"with_{o}": len(photos[b] & photos[o]) for o in sel if o != b},
             **{f"with_{s}": len(photos[b] & p) for s, p in dbs.items()},
             "with_v1_test_cohort": len(photos[b] & cohort),
             **{f"quadrats_shared_with_{s}": len(set(sel[b]["quadrat_key"]) & q) for s, q in dbq.items()}}
out["overlaps"] = ov

# 3. quadrat split consistency
qs = pd.read_csv(C / "quadrat_splits.csv", dtype=str).set_index("quadrat_key")["split"]
out["quadrat_splits"] = {"rows": int(len(qs)), "dups": int(qs.index.duplicated().sum()), "counts": qs.value_counts().to_dict()}
cons = {}
for b, df in sel.items():
    mapped = df["quadrat_key"].map(qs)
    cons[b] = {"selected": len(df), "quadrat_missing": int(mapped.isna().sum()),
               "crops_csv_split_differs": int((mapped.notna() & (mapped != df["split"])).sum()),
               "split_counts": df["split"].value_counts().to_dict()}
for b in ["batch1", "batch2"]:
    sp = pd.read_csv(C / b / "splits.csv", dtype=str).merge(crops[b][["crop_id", "quadrat_key"]], on="crop_id")
    cons[b]["splits_csv_vs_quadrat_splits_differs"] = int((sp["quadrat_key"].map(qs) != sp["split"]).sum())
cons["b12_consensus_vs_quadrat_splits_differs"] = int((lambda d: (d["quadrat_key"].map(qs) != d["split"]).sum())(
    pd.read_csv(C / "b12" / "labels_consensus.csv", dtype=str)))
# quadrats of batch 4-6 not in batches 1-3
q123 = set().union(*(set(crops[b]["quadrat_key"]) for b in ["batch1", "batch2", "batch3"]))
cons["quadrats_in_b456_not_in_b123_crops"] = len(set().union(*(set(sel[b]["quadrat_key"]) for b in ["batch4", "batch5", "batch6"])) - q123)
out["split_consistency"] = cons
print(json.dumps(out, indent=1, default=str))
