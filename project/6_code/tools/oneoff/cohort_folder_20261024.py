"""Copy the 531 batch 4-6 crops from version-1 cohort photos into one browsable folder (label in the file name) + list; count unused photos."""
from pathlib import Path
import shutil
import pandas as pd
R = Path(r"D:\Documents\Thesis\Pipeline-V2"); C = R/"data"/"stage2-crops"; L = R/"data"/"Stage2-Labelling"
OUT = R/"ops"/"reports"/"cohort_crops_20261024"; OUT.mkdir(exist_ok=False)
coh = pd.read_csv(R.parent/"Phase_2"/"coralnet_test_cohort.csv", dtype=str); cohort = set(coh.basename + "_" + coh.month)
rows = []
for n in (4, 5, 6):
    d = pd.read_csv(C/f"batch{n}"/"crops.csv", dtype=str); d = d[d.selected.str.lower() == "true"]
    k = pd.read_csv(C/f"batch{n}"/f"batch{n}_key.csv", dtype=str); lab = pd.read_csv(L/f"Batch-{n}"/"labels_A.csv", dtype=str)
    d = d.merge(k, on="crop_id").merge(lab[["label_id", "label"]], on="label_id"); d["batch"] = f"batch{n}"; rows.append(d)
a = pd.concat(rows); a = a[(a.image.str.split("/").str[-1] + "_" + a.month).isin(cohort)].copy()
a["source_file"] = [str(C/b/"crops"/f"{c}.jpg") for b, c in zip(a.batch, a.crop_id)]
a["copy_file"] = [str(OUT/f"{l}_{c}.jpg") for l, c in zip(a.label, a.crop_id)]
for s, t in zip(a.source_file, a.copy_file): shutil.copy2(s, t)
a[["label", "crop_id", "label_id", "batch", "image", "site", "depth", "month", "source_file", "copy_file"]].sort_values(["label", "crop_id"]).to_csv(OUT/"_list.csv", index=False)
print("copied", len(a), "->", OUT, "| MB", round(sum(Path(f).stat().st_size for f in a.copy_file)/1e6, 1))
# unused photos for a possible extra test
allp = {str(p.relative_to(R/"data"/"Coralnet")).replace("\\", "/") for p in (R/"data"/"Coralnet").rglob("*") if p.suffix.lower() in (".jpg", ".jpeg", ".png")}
used = set()
for b in ["batch1", "batch2", "batch3", "batch4", "batch5", "batch6", "pilot"]:
    f = C/b/"images.csv"
    used |= set(pd.read_csv(f, dtype=str)["image"]) if f.exists() and "image" in pd.read_csv(f, nrows=0).columns else set(pd.read_csv(C/b/"crops.csv", dtype=str)["image"])
db = set(pd.read_csv(R/"data"/"Detector-Boxing"/"selection.csv", dtype=str)["v2_relpath"])
extra = set()
for d in ["Box-Training", "Box-Training-2"]:
    for p in (R/"data"/"Detector-Boxing"/d).rglob("*.csv"):
        df = pd.read_csv(p, dtype=str)
        for col in df.columns:
            if "relpath" in col or col == "image": extra |= set(df[col].dropna())
free = allp - used - db - extra
fp = pd.DataFrame({"image": sorted(free)}); fp["site"] = fp.image.str.split("/").str[0]; fp["depth"] = fp.image.str.split("/").str[1]; fp["month"] = fp.image.str.split("/").str[2]
print("CoralNet photos", len(allp), "| in batches 1-6/pilot", len(used & allp), "| Detector-Boxing", len(db & allp), "| box-training extra", len(extra & allp), "| never used:", len(free))
print(fp.groupby(["site", "depth", "month"]).size().to_string())
