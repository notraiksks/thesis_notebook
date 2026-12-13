"""Read-only: sample of batch 4-6 crops from version-1 cohort photos vs other batch 4-6 crops, with Matthew's labels."""
from pathlib import Path
import pandas as pd
from PIL import Image, ImageDraw
R = Path(r"D:\Documents\Thesis\Pipeline-V2"); C = R/"data"/"stage2-crops"; L = R/"data"/"Stage2-Labelling"
OUT = R/"ops"/"reports"/"cohort_crops_sample_20261024.jpg"
coh = pd.read_csv(R.parent/"Phase_2"/"coralnet_test_cohort.csv", dtype=str); cohort = set(coh.basename + "_" + coh.month)
rows = []
for n in (4, 5, 6):
    d = pd.read_csv(C/f"batch{n}"/"crops.csv", dtype=str); d = d[d.selected.str.lower() == "true"]
    k = pd.read_csv(C/f"batch{n}"/f"batch{n}_key.csv", dtype=str); lab = pd.read_csv(L/f"Batch-{n}"/"labels_A.csv", dtype=str)
    d = d.merge(k, on="crop_id").merge(lab[["label_id", "label"]], on="label_id"); d["batch"] = n; rows.append(d)
a = pd.concat(rows); a["cohort"] = (a.image.str.split("/").str[-1] + "_" + a.month).isin(cohort)
print("crops:", a.cohort.value_counts().to_dict())
print("labels, cohort crops:", a[a.cohort].label.value_counts().to_dict())
print("labels, other crops: ", a[~a.cohort].label.value_counts().to_dict())
print("cohort crops by site/month:", a[a.cohort].groupby(["site", "month"]).size().to_dict())
T = 200
def sheet(df, title):
    cols = 8; rws = (len(df)+cols-1)//cols
    im = Image.new("RGB", (cols*(T+6), rws*(T+22)+28), "white"); dr = ImageDraw.Draw(im); dr.text((6, 8), title, fill="black")
    for i, r in enumerate(df.itertuples()):
        t = Image.open(C/f"batch{r.batch}"/"crops"/f"{r.crop_id}.jpg").convert("RGB"); t.thumbnail((T, T))
        x, y = (i % cols)*(T+6), 28 + (i//cols)*(T+22); im.paste(t, (x, y+18))
        dr.text((x+2, y+4), f"{r.label} | {r.site[:12]} {r.month}", fill="black")
    return im
s1 = sheet(a[a.cohort].sample(24, random_state=1), "24 random crops from the 129 version-1 cohort photos (Matthew's label | site month)")
s2 = sheet(a[~a.cohort].sample(16, random_state=1), "16 random crops from the other batch 4-6 photos, for comparison")
out = Image.new("RGB", (s1.width, s1.height+s2.height+10), "white"); out.paste(s1, (0, 0)); out.paste(s2, (0, s1.height+10))
out.save(OUT, quality=85); print("saved", OUT)
