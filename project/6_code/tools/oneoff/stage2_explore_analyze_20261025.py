"""
stage2_explore_analyze_20261025.py -- analyses on the caches of stage2_explore_20261025.py (V2-0123). Screening on the 910 VAL crops only;
the holdout is never read here. Diagnostics, not selection: nothing found here is adopted without an amendment and the holdout comparison.
  kmeans : Rai's idea. Stand-in for fine-tuning (CPU): logistic regression on frozen ImageNet ResNet50 features (health crops, train -> val),
           class handling none / loss weights / random under- and over-sampling / k-means under-sampling (nearest real crop to each
           centroid) / k-means cluster-balanced over-sampling; plus how k-means clusters line up with health, site, month and photo (NMI).
  tta    : the six A8 models on val: L3 (identity + flip, the current headline) vs all 8 rotations/flips; cross-fitted per-class bias for
           macro-F1 (fit on half of the val quadrats, scored on the other half, 20 random halvings); error breakdown of the L3 ensemble.
  & $env:THESIS_PY ops/tools/oneoff/stage2_explore_analyze_20261025.py kmeans tta
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from sklearn.cluster import KMeans, MiniBatchKMeans
from sklearn.decomposition import PCA
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import f1_score, normalized_mutual_info_score
from sklearn.neighbors import KNeighborsClassifier
from sklearn.preprocessing import StandardScaler

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from run_stage2_test import scores  # noqa: E402
from stage2_select import filter_threshold  # noqa: E402

V2 = Path(__file__).resolve().parents[3]
OUT = V2 / "ops" / "work" / "explore_20261025"
H = ["LC", "PB", "DC", "DCA"]
RES = OUT / "results.json"


def labels() -> pd.DataFrame:
    lab = pd.read_csv(V2 / "data" / "stage2-crops" / "b16" / "labels_consensus.csv")
    lab = lab[lab.status == "used"].reset_index(drop=True)
    meta = pd.concat([pd.read_csv(V2 / "data" / "stage2-crops" / f"batch{i}" / "crops.csv") for i in range(1, 7)])
    meta = meta.drop_duplicates("crop_id").set_index("crop_id")
    lab["conf"] = lab.crop_id.map(meta.conf)
    lab["area"] = lab.crop_id.map((meta.x2 - meta.x1) * (meta.y2 - meta.y1))
    lab["stratum"] = lab.crop_id.map(meta.get("stratum")).fillna("batch1")
    return lab


def mf1(y, p) -> float:
    return float(f1_score(y, p, labels=list(range(4)), average="macro"))


def kmeans_under(X, y, rng, n_min):
    keep = []
    for c in range(4):
        idx = np.flatnonzero(y == c)
        if len(idx) <= n_min:
            keep += idx.tolist()
            continue
        km = MiniBatchKMeans(n_clusters=n_min, random_state=int(rng.integers(1e9)), n_init=3, batch_size=1024).fit(X[idx])
        d = ((X[idx][:, None, :] - km.cluster_centers_[None]) ** 2).sum(-1)       # nearest real crop to each centroid
        keep += np.unique(idx[d.argmin(0)]).tolist()
    return np.array(keep)


def kmeans_over(X, y, rng, n_max, k=10):
    out = []
    for c in range(4):
        idx = np.flatnonzero(y == c)
        lab = KMeans(n_clusters=k, random_state=int(rng.integers(1e9)), n_init=3).fit_predict(X[idx])
        per = [idx[lab == j] for j in range(k) if (lab == j).any()]
        out += idx.tolist()
        need, j = n_max - len(idx), 0
        while need > 0:                                                              # draw round-robin across the class's clusters
            out.append(int(rng.choice(per[j % len(per)])))
            need, j = need - 1, j + 1
    return np.array(out)


def kmeans_part(lab: pd.DataFrame) -> dict:
    z = np.load(OUT / "feat_imagenet.npz", allow_pickle=True)
    F = pd.DataFrame(z["feat"], index=z["crop_id"])
    h = lab[lab.label.isin(H)]
    tr, va = h[h.split == "train"], h[h.split == "val"]
    sc = StandardScaler().fit(F.loc[tr.crop_id])
    pca = PCA(256, random_state=0).fit(sc.transform(F.loc[tr.crop_id]))
    Xtr, Xva = pca.transform(sc.transform(F.loc[tr.crop_id])), pca.transform(sc.transform(F.loc[va.crop_id]))
    ytr, yva = tr.label.map(H.index).to_numpy(), va.label.map(H.index).to_numpy()
    n_min, n_max = np.bincount(ytr).min(), np.bincount(ytr).max()
    out = {"n_train": len(ytr), "n_val": len(yva), "train_counts": dict(zip(H, np.bincount(ytr).tolist()))}

    def fit(X, y, w=None):
        return LogisticRegression(C=0.05, max_iter=3000, class_weight=w).fit(X, y).predict(Xva)

    out["none"] = mf1(yva, fit(Xtr, ytr))
    out["loss_weights"] = mf1(yva, fit(Xtr, ytr, "balanced"))
    for name, fn in (("random_under", lambda r: np.concatenate([r.choice(np.flatnonzero(ytr == c), n_min, replace=False) for c in range(4)])),
                     ("kmeans_under", lambda r: kmeans_under(Xtr, ytr, r, n_min)),
                     ("random_over", lambda r: np.concatenate([np.flatnonzero(ytr == c).tolist() + r.choice(np.flatnonzero(ytr == c),
                                                               n_max - (ytr == c).sum()).tolist() for c in range(4)]).astype(int)),
                     ("kmeans_over", lambda r: kmeans_over(Xtr, ytr, r, n_max))):
        v = [mf1(yva, fit(Xtr[i], ytr[i])) for i in (fn(np.random.default_rng(s)) for s in range(5))]
        out[name] = dict(mean=float(np.mean(v)), sd=float(np.std(v, ddof=1)))
    out["kNN_15"] = mf1(yva, KNeighborsClassifier(15, weights="distance").fit(Xtr, ytr).predict(Xva))
    nmi = {}
    for k in (4, 8, 20):
        cl = KMeans(n_clusters=k, random_state=0, n_init=5).fit_predict(Xtr)
        nmi[k] = {a: round(float(normalized_mutual_info_score(tr[a].astype(str), cl)), 3) for a in ("label", "site", "month", "depth")}
    out["cluster_NMI_train"] = nmi
    return out


def cascade(pf: np.ndarray, ph: np.ndarray, va: pd.DataFrame, bias: np.ndarray | None = None) -> tuple[list[str], float]:
    coral = (va.label != "OTHERS").to_numpy()
    t = filter_threshold(pd.DataFrame(dict(y=np.where(coral, 0, 1), p_OTHERS=pf[:, 1])))
    lh = np.log(ph + 1e-9) + (0 if bias is None else bias)
    pred = ["OTHERS" if pf[i, 1] >= t else H[lh[i].argmax()] for i in range(len(va))]
    return pred, t


def macro(va: pd.DataFrame, pred) -> float:
    return scores(pd.DataFrame(dict(image=va.image, label=va.label, pred=pred)))["macro_f1"]


def fit_bias(pf, ph, va) -> np.ndarray:
    b = np.zeros(4)
    grid = np.arange(-1.0, 1.01, 0.1)
    for _ in range(3):
        for c in (1, 2, 3):                                                          # LC fixed at 0
            best = (macro(va, cascade(pf, ph, va, b)[0]), b[c])
            for g in grid:
                bb = b.copy()
                bb[c] = g
                m = macro(va, cascade(pf, ph, va, bb)[0])
                if m > best[0] + 1e-9:
                    best = (m, g)
            b[c] = best[1]
    return b


def tta_part(lab: pd.DataFrame) -> dict:
    z = np.load(OUT / "dihedral_val.npz", allow_pickle=True)
    va = lab.set_index("crop_id").loc[z["crop_id"]].reset_index()
    assert (va.split == "val").all() and len(va) == 910
    out = {}
    for name, sel in (("identity", [0]), ("L3_flip", [0, 4]), ("D8", list(range(8)))):
        per = [macro(va, cascade(z[f"filter_s{s}"][:, sel].mean(1), z[f"health_s{s}"][:, sel].mean(1), va)[0]) for s in range(3)]
        pf = np.mean([z[f"filter_s{s}"][:, sel].mean(1) for s in range(3)], 0)
        ph = np.mean([z[f"health_s{s}"][:, sel].mean(1) for s in range(3)], 0)
        pred, _ = cascade(pf, ph, va)
        e = scores(pd.DataFrame(dict(image=va.image, label=va.label, pred=pred)))
        out[name] = dict(per_seed=[round(x, 4) for x in per], seed_mean=round(float(np.mean(per)), 4), ensemble=round(e["macro_f1"], 4),
                         ensemble_f1={c: round(float(e["f1"][c]), 3) for c in H})
        if name == "L3_flip":
            l3 = (pf, ph, pred)
        if name == "D8":
            d8 = (pf, ph)
    # cross-fitted bias: fit on half of the val quadrats, score the other half (both arms scored on the same half)
    q = va.quadrat_key.unique()
    gains = {"L3_flip": [], "D8": []}
    for rep in range(20):
        rng = np.random.default_rng(rep)
        a = set(rng.choice(q, len(q) // 2, replace=False))
        ia, ib = va.quadrat_key.isin(a).to_numpy(), ~va.quadrat_key.isin(a).to_numpy()
        for name, (pf, ph) in (("L3_flip", l3[:2]), ("D8", d8)):
            b = fit_bias(pf[ia], ph[ia], va[ia].reset_index(drop=True))
            vb = va[ib].reset_index(drop=True)
            gains[name].append(macro(vb, cascade(pf[ib], ph[ib], vb, b)[0]) - macro(vb, cascade(pf[ib], ph[ib], vb)[0]))
    out["bias_crossfit_gain"] = {k: dict(mean=round(float(np.mean(v)), 4), sd=round(float(np.std(v, ddof=1)), 4),
                                         share_positive=float(np.mean(np.array(v) > 0))) for k, v in gains.items()}
    out["bias_full_val_D8"] = fit_bias(*d8, va).round(2).tolist()
    # error breakdown of the current headline (L3 ensemble) on val
    pred = np.array(l3[2])
    va = va.assign(pred=pred)
    out["confusion_L3"] = pd.crosstab(va.label, va.pred).to_dict()
    brk = {}
    for col, bins in (("conf", 3), ("area", 3)):
        va[col + "_bin"] = pd.qcut(va[col], bins, labels=["low", "mid", "high"])
    for col in ("conf_bin", "area_bin", "site", "month", "stratum", "batch"):
        brk[col] = {str(k): dict(n=int(len(g)), macro_f1=round(macro(g.reset_index(drop=True), g.pred.tolist()), 3),
                                 acc=round(float((g.label == g.pred).mean()), 3)) for k, g in va.groupby(col, observed=True)}
    out["breakdown_L3"] = brk
    return out


def main() -> None:
    lab = labels()
    res = json.loads(RES.read_text(encoding="utf-8")) if RES.exists() else {}
    for step in sys.argv[1:]:
        res[step] = {"kmeans": kmeans_part, "tta": tta_part}[step](lab)
        print(step, json.dumps(res[step], indent=1, default=str), flush=True)
    RES.write_text(json.dumps(res, indent=1, default=str), encoding="utf-8")


if __name__ == "__main__":
    main()
