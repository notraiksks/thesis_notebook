from pathlib import Path
import pandas as pd
R = Path(r"D:\Documents\Thesis\Pipeline-V2"); C = R/"data"/"stage2-crops"
db = pd.read_csv(R/"data"/"Detector-Boxing"/"selection.csv", dtype=str)
coh = pd.read_csv(R.parent/"Phase_2"/"coralnet_test_cohort.csv", dtype=str)
cohort = set(coh["basename"] + "_" + coh["month"])
tq = set(db.loc[db.det_split=="det_test","quadrat_key"]); vq = set(db.loc[db.det_split=="det_val","quadrat_key"])
qs = pd.read_csv(C/"quadrat_splits.csv", dtype=str).set_index("quadrat_key")["split"]
print("det_test quadrats:", len(tq), "in quadrat_splits:", qs.reindex(sorted(tq)).value_counts(dropna=False).to_dict())
print("det_val quadrats:", len(vq), "in quadrat_splits:", qs.reindex(sorted(vq)).value_counts(dropna=False).to_dict())
tot = {"all":0,"cohort":0,"testq":0,"valq":0,"any":0}
for b in ["batch4","batch5","batch6"]:
    d = pd.read_csv(C/b/"crops.csv", dtype=str); d = d[d.selected.str.lower()=="true"].copy()
    d["pid"] = d.image.str.split("/").str[-1] + "_" + d.month
    a = d.pid.isin(cohort); t = d.quadrat_key.isin(tq); v = d.quadrat_key.isin(vq); q = d.quadrat_key.map(qs)
    print(b, "crops", len(d), "| cohort photos crops", a.sum(), "| det_test-quadrat crops", t.sum(), "(split now:", q[t].value_counts().to_dict(), ")",
          "| det_val-quadrat crops", v.sum(), "| any of these", (a|t|v).sum(), "| split now", q.value_counts().to_dict())
    for k,m in [("all",d.index==d.index),("cohort",a),("testq",t),("valq",v),("any",a|t|v)]: tot[k]+=int(m.sum())
print("total b456:", tot)
