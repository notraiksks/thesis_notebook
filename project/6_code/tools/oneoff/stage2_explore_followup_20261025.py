"""Follow-up of V2-0123 (val only): paired image-clustered bootstrap of D8 vs L3 ensemble; accuracy by batch x stratum (L3 ensemble)."""
import sys
from pathlib import Path
import numpy as np
import pandas as pd
sys.path.insert(0, str(Path(__file__).resolve().parent))
from stage2_explore_analyze_20261025 import OUT, cascade, labels, macro  # noqa: E402

lab = labels()
z = np.load(OUT / "dihedral_val.npz", allow_pickle=True)
va = lab.set_index("crop_id").loc[z["crop_id"]].reset_index()
ens = lambda sel: (np.mean([z[f"filter_s{s}"][:, sel].mean(1) for s in range(3)], 0), np.mean([z[f"health_s{s}"][:, sel].mean(1) for s in range(3)], 0))
pl3, _ = cascade(*ens([0, 4]), va)
pd8, _ = cascade(*ens(list(range(8))), va)
va["l3"], va["d8"] = pl3, pd8
ims = va.image.unique()
rng = np.random.default_rng(20261025)
d = []
for _ in range(2000):
    s = rng.choice(ims, len(ims))
    g = pd.concat([va[va.image == i] for i in s], ignore_index=True)
    d.append(macro(g, g.d8.tolist()) - macro(g, g.l3.tolist()))
print("D8 - L3 ensemble on val:", round(macro(va, pd8) - macro(va, pl3), 4), "95% CI", np.percentile(d, [2.5, 97.5]).round(4), "share > 0", round(float(np.mean(np.array(d) > 0)), 3))
print("labels changed by D8 vs L3:", int((va.l3 != va.d8).sum()), "of", len(va), "; right->wrong", int(((va.l3 == va.label) & (va.d8 != va.label)).sum()), "wrong->right", int(((va.l3 != va.label) & (va.d8 == va.label)).sum()))
va["ok"] = va.l3 == va.label
t = va.groupby(["batch", "stratum"]).agg(n=("ok", "size"), acc=("ok", "mean")).round(3)
print(t.to_string())
r = va[va.stratum.isin(["random", "batch1"])]
print("random-selection crops only, accuracy by batch:\n", r.groupby("batch").ok.agg(["size", "mean"]).round(3).to_string())
print("label mix of random-selection val crops by batch:\n", pd.crosstab(r.batch, r.label, normalize="index").round(2).to_string())
