"""Read-only audit of the CoralNet photos in Pipeline-V2 (Rai, 2026-10-24): role of every photo, Stage 2 split, and the detector
boxes left unlabelled. Writes ops/reports/coralnet_audit_20261024/{photos.csv,leftover_boxes.csv,summary.txt}."""
from pathlib import Path

import numpy as np
import pandas as pd

R = Path(__file__).resolve().parents[3]
D, S2 = R / "data", R / "data" / "stage2-crops"
OUT = R / "ops" / "reports" / "coralnet_audit_20261024"
OUT.mkdir(parents=True, exist_ok=True)
BATCHES = [f"batch{n}" for n in range(1, 7)]
lines = []


def say(*a):
    s = " ".join(str(x) for x in a)
    print(s)
    lines.append(s)


# every photo in the library
ph = pd.DataFrame({"image": sorted(str(p.relative_to(D / "Coralnet")).replace("\\", "/") for p in (D / "Coralnet").rglob("*")
                                   if p.suffix.lower() in (".jpg", ".jpeg"))})
ph[["site", "depth", "month"]] = ph.image.str.split("/", expand=True)[[0, 1, 2]]
say(f"CoralNet photos in data/Coralnet: {len(ph)}")

# roles
sel = pd.read_csv(D / "Detector-Boxing" / "selection.csv", dtype=str)
bt2 = pd.read_csv(D / "Detector-Boxing" / "Box-Training-2" / "selection2.csv", dtype=str)
role = {r: set() for r in ["det_test", "det_val", "det_train", "det_train2", "pilot"] + BATCHES}
for s in ("det_test", "det_val", "det_train"):
    role[s] = set(sel.loc[sel.det_split == s, "v2_relpath"])
role["det_train2"] = set(bt2.new_relpath)
role["pilot"] = set(pd.read_csv(S2 / "pilot" / "crops.csv", dtype=str).image)
crops = {b: pd.read_csv(S2 / b / "crops.csv", dtype=str) for b in BATCHES}
for b in BATCHES:
    role[b] = set(pd.read_csv(S2 / b / "images.csv", dtype=str).new_relpath)
for k, v in role.items():
    ph[k] = ph.image.isin(v)
    assert v <= set(ph.image), f"{k}: photos not in data/Coralnet"
ph["stage2_batch"] = ph[BATCHES].idxmax(axis=1).where(ph[BATCHES].any(axis=1), "")
ph["detector_boxed"] = ph[["det_train", "det_train2", "det_val", "det_test"]].any(axis=1)
ph["used"] = ph[list(role)].any(axis=1)
coh = pd.read_csv(R.parent / "Phase_2" / "coralnet_test_cohort.csv", dtype=str)
ph["v1_cohort"] = (ph.image.str.split("/").str[-1].str.upper() + "_" + ph.month).isin(coh.basename.str.upper() + "_" + coh.month)

say("\n== photos per role (a photo can have two roles)")
for k in role:
    say(f"  {k:11s} {int(ph[k].sum()):5d}")
say(f"  Stage 2 batches 1-6 together: {int(ph[BATCHES].any(axis=1).sum())} photos "
    f"({int(ph[BATCHES].sum(axis=1).gt(1).sum())} in more than one batch)")
say(f"  biologist-boxed for the detector: {int(ph.detector_boxed.sum())} (det_train 50 + det_train2 50 + det_val 10 + det_test 20)")
say(f"  overlaps: Stage 2 batch AND detector-boxed: {int((ph[BATCHES].any(axis=1) & ph.detector_boxed).sum())} "
    f"(of which det_test/det_val: {int((ph[BATCHES].any(axis=1) & (ph.det_test | ph.det_val)).sum())}); "
    f"pilot AND a batch: {int((ph.pilot & ph[BATCHES].any(axis=1)).sum())}")
say(f"  NEVER USED: {int((~ph.used).sum())} photos (of which version-1 cohort photos: {int((~ph.used & ph.v1_cohort).sum())})")
say("  never used by site/depth/month: " + str(ph[~ph.used].groupby(["site", "depth", "month"]).size().to_dict()))

# Stage 2 split per photo (quadrat split; holdout from b16)
b16 = pd.read_csv(S2 / "b16" / "labels_consensus.csv", dtype=str)
hold_q = set(b16.loc[b16.split == "holdout", "quadrat_key"])
qs = pd.read_csv(S2 / "quadrat_splits.csv", dtype=str).set_index("quadrat_key").split
qk = pd.concat([pd.read_csv(S2 / b / "images.csv", dtype=str)[["new_relpath", "quadrat_key"]] for b in BATCHES + ["pilot"]
                if (S2 / b / "images.csv").exists()]).drop_duplicates("new_relpath").set_index("new_relpath").quadrat_key
ph["quadrat_key"] = ph.image.map(qk)
ph["stage2_split"] = np.where(ph.quadrat_key.isin(hold_q), "holdout", ph.quadrat_key.map(qs).fillna(""))
b = ph[ph[BATCHES].any(axis=1)]
say("\n== Stage 2 batch photos by split (quadrat split; 'holdout' = A8 comparison quadrats)")
say("  " + str(pd.crosstab(b.stage2_batch, b.stage2_split).to_dict("index")))

# labelled crops and leftover detector boxes
say("\n== detector boxes in the Stage 2 batch photos (frozen detector seed 0, conf >= 0.447): labelled vs left over")
rows, left = [], []
for bn in BATCHES:
    c = crops[bn].copy()
    for col in ("x1", "y1", "x2", "y2", "conf"):
        c[col] = c[col].astype(float)
    c["selected"] = c.selected.str.lower() == "true"
    c["split"] = np.where(c.quadrat_key.isin(hold_q), "holdout", c.quadrat_key.map(qs))
    # leftover boxes that overlap a labelled box of the same photo (IoU >= 0.5) are probably the same colony
    c["iou_max_labelled"] = 0.0
    for im, g in c.groupby("image"):
        s = g[g.selected][["x1", "y1", "x2", "y2"]].to_numpy()
        if not len(s):
            continue
        for i, r in g[~g.selected].iterrows():
            ix = np.clip(np.minimum(r.x2, s[:, 2]) - np.maximum(r.x1, s[:, 0]), 0, None)
            iy = np.clip(np.minimum(r.y2, s[:, 3]) - np.maximum(r.y1, s[:, 1]), 0, None)
            inter = ix * iy
            union = (r.x2 - r.x1) * (r.y2 - r.y1) + (s[:, 2] - s[:, 0]) * (s[:, 3] - s[:, 1]) - inter
            c.at[i, "iou_max_labelled"] = float((inter / union).max())
    lo = c[~c.selected]
    rows.append(dict(batch=bn, photos=c.image.nunique(), boxes=len(c), labelled=int(c.selected.sum()), left_over=len(lo),
                     left_over_distinct=int((lo.iou_max_labelled < 0.5).sum()), **{f"left_{s}": int((lo.split == s).sum())
                                                                                     for s in ("train", "val", "holdout")}))
    left.append(lo.assign(batch=bn))
t = pd.DataFrame(rows)
t.loc["all"] = ["all"] + t.iloc[:, 1:].sum().tolist()
say(t.to_string(index=False))
lo = pd.concat(left)
lo["long_side"] = np.maximum(lo.x2 - lo.x1, lo.y2 - lo.y1)
say(f"  left-over box long side: median {lo.long_side.median():.0f} px, < 64 px: {int((lo.long_side < 64).sum())}; "
    f"conf median {lo.conf.median():.3f}")
say(f"  labelled crops: {int(t.loc['all', 'labelled'])}; boxes per batch photo: {t.loc['all', 'boxes'] / t.loc['all', 'photos']:.1f}")
pil = pd.read_csv(S2 / "pilot" / "crops.csv", dtype=str)
say(f"  pilot: {pil.image.nunique()} photos, {len(pil)} boxes, none labelled (smoke tests only, V2-0050s)")

# how batch crops were chosen (not by hand)
say("\n== how the labelled crops were chosen (crops.csv 'stratum'; params.json seeds)")
for bn in BATCHES:
    c = crops[bn]
    st = c.loc[c.selected.str.lower() == "true", "stratum"].value_counts().to_dict() if "stratum" in c else {"random (4 per photo)": int((c.selected.str.lower() == "true").sum())}
    say(f"  {bn}: {st}")

ph.to_csv(OUT / "photos.csv", index=False)
lo.drop(columns=["sha256", "cx1", "cy1", "cx2", "cy2"], errors="ignore").to_csv(OUT / "leftover_boxes.csv", index=False)
(OUT / "summary.txt").write_text("\n".join(lines), encoding="utf-8")
print(f"\nwritten {OUT}")
