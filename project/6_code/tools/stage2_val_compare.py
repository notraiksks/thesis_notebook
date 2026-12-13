"""
stage2_val_compare.py -- the comparison metric of Stage 2 amendments A1-A3 (preregistration_stage2.json, V2-0073): per option and seed,
the CASCADE macro-F1 over LC/PB/DC/DCA on all used Stage 2 val crops (165; stored crops, the classifier input), mean over 3 seeds.

  cascade options (base, px320, gentle): filter seed i + health seed i; filter threshold = the 95%-CORAL-kept rule on the filter's own val
    predictions (stage2_select.filter_threshold); p(OTHERS) >= t -> OTHERS, else health argmax.
  five: one 5-class model; prediction = argmax over LC/PB/DC/DCA/OTHERS.
Scoring = run_stage2_test.scores (same F1 definition as the end-to-end test). CPU is enough (165 crops).
Amendment A5: --labels picks the label file (runs trained on it, val crops and labels from it; results keyed '<option>@<file stem>');
--ensemble also scores L3 = the 3 seeds' softmax averaged over the crop and its horizontal flip (filter and health), threshold by the
95%-CORAL-kept rule on the ensemble's p(OTHERS).
A8 revision (V2-0102): --split holdout scores the 'holdout' crops of b16/labels_consensus.csv (no model stops on them); --split all_val
scores val + holdout (1,267 crops: the A8 filter thresholds if b1-6 is adopted, V2-0104). Result keys
now name the label file as '<folder>/<stem>' (b12 and b16 files share the stem); keys written before 2026-10-24 keep '@<stem>'.

  & $env:THESIS_PY ops/tools/stage2_val_compare.py --options base [px320 gentle five]
  & $env:THESIS_PY ops/tools/stage2_val_compare.py --labels data/stage2-crops/batch1/labels_refA.csv --options base balanced --ensemble
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import numpy as np
import pandas as pd
import torch
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import train_stage2 as ts  # noqa: E402
from run_stage2_test import HEALTH, load_net, scores  # noqa: E402
from stage2_select import filter_threshold  # noqa: E402

V2 = ts.V2
B1 = V2 / "data" / "stage2-crops" / "batch1"
OUT = V2 / "ops" / "results" / "stage2_val_compare.json"


def runs_for(task: str, variant: str, labels: str = "data/stage2-crops/batch1/labels.csv") -> dict[int, dict]:
    out = {}
    for p in (V2 / "runs" / "stage2").glob("*/run.json"):
        r = json.loads(p.read_text(encoding="utf-8"))
        if r["task"] == task and r.get("variant", "base") == variant and r["labels"] == labels and not r.get("smoke"):
            out[r["seed"]] = r
    return out


def predict(run: dict, crops: list[Path], flip: bool = False) -> np.ndarray:
    """softmax per crop; flip=True averages it with the horizontally flipped input (A5 L3 test-time augmentation)."""
    net = load_net(V2 / run["best_weights"], len(run["classes"]))
    tf = ts.transforms(False, run["recipe"]["imgsz"])
    probs = []
    with torch.no_grad():
        for i in range(0, len(crops), 32):
            x = torch.stack([tf(Image.open(p)) for p in crops[i:i + 32]])
            pr = torch.softmax(net(x), 1)
            if flip:
                pr = (pr + torch.softmax(net(torch.flip(x, dims=[3])), 1)) / 2
            probs.append(pr.numpy())
    return np.concatenate(probs)


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--options", nargs="+", required=True, choices=["base", "px320", "gentle", "five", "balanced"])
    ap.add_argument("--labels", default="data/stage2-crops/batch1/labels.csv")
    ap.add_argument("--train-labels", help="A4: score the runs trained on this label file (default: --labels) on the --labels val crops")
    ap.add_argument("--ensemble", action="store_true", help="A5 L3: also score the 3-seed ensemble with flip TTA")
    ap.add_argument("--split", default="val", choices=["val", "holdout", "all_val"],
                    help="A8 revision (V2-0102): 'holdout' = the comparison crops; 'all_val' = val + holdout (A8 thresholds, V2-0104)")
    a = ap.parse_args()
    lab = pd.read_csv(V2 / a.labels)
    tl = a.train_labels or a.labels
    suffix = "" if a.labels == "data/stage2-crops/batch1/labels.csv" else "@" + Path(a.labels).parent.name + "/" + Path(a.labels).stem
    if tl != a.labels:
        suffix += "<trained_on:" + Path(tl).parent.name + "/" + Path(tl).stem
    if a.split != "val":
        suffix += f"[{a.split}]"
    splits = ["val", "holdout"] if a.split == "all_val" else [a.split]
    va = lab[(lab.status == "used") & lab.split.isin(splits)].reset_index(drop=True)
    crops = [(V2 / r.crop_dir if "crop_dir" in va else B1 / "crops") / f"{r.crop_id}.jpg" for r in va.itertuples()]
    res = json.loads(OUT.read_text(encoding="utf-8")) if OUT.exists() else {}
    for opt in a.options:
        per = {}
        if opt == "five":
            for s, r in sorted(runs_for("five", "base", tl).items()):
                p = predict(r, crops)
                per[s] = dict(run=r["run_id"], pred=[r["classes"][k] for k in p.argmax(1)])
        else:
            fr, hr = runs_for("filter", opt, tl), runs_for("health", opt, tl)
            for s in sorted(set(fr) & set(hr)):
                pf, ph = predict(fr[s], crops), predict(hr[s], crops)
                coral = (va.label != "OTHERS").to_numpy()
                t = filter_threshold(pd.DataFrame(dict(y=np.where(coral, 0, 1), p_OTHERS=pf[:, 1])))
                per[s] = dict(run=f"{fr[s]['run_id']}+{hr[s]['run_id']}", threshold=round(t, 6),
                              pred=["OTHERS" if pf[i, 1] >= t else HEALTH[ph[i].argmax()] for i in range(len(va))])
        if len(per) != 3:
            sys.exit(f"{opt}: expected 3 seeds, found {sorted(per)}")
        sc = {s: scores(pd.DataFrame(dict(image=va.image, label=va.label, pred=v["pred"]))) for s, v in per.items()}
        mf = [sc[s]["macro_f1"] for s in sorted(sc)]
        key = opt + suffix
        res[key] = dict(runs={str(s): per[s]["run"] for s in per}, thresholds={str(s): per[s].get("threshold") for s in per},
                        macro_f1_per_seed=[round(x, 4) for x in mf], macro_f1_mean=round(float(np.mean(mf)), 4),
                        macro_f1_sd=round(float(np.std(mf, ddof=1)), 4),
                        f1_mean={c: round(float(np.mean([sc[s]["f1"][c] for s in sc])), 4) for c in HEALTH},
                        coral_rejected_mean=round(float(np.mean([sc[s]["coral_rejected"] for s in sc])), 4),
                        others_rejected_mean=round(float(np.mean([sc[s]["others_rejected"] for s in sc])), 4), n_val=len(va))
        print(key, json.dumps({k: res[key][k] for k in ("macro_f1_per_seed", "macro_f1_mean", "macro_f1_sd", "f1_mean",
                                                        "coral_rejected_mean", "others_rejected_mean")}))
        if a.ensemble and opt != "five":
            coral = (va.label != "OTHERS").to_numpy()
            pf = np.mean([predict(fr[s], crops, flip=True) for s in sorted(fr)], axis=0)
            ph = np.mean([predict(hr[s], crops, flip=True) for s in sorted(hr)], axis=0)
            t = filter_threshold(pd.DataFrame(dict(y=np.where(coral, 0, 1), p_OTHERS=pf[:, 1])))
            pred = ["OTHERS" if pf[i, 1] >= t else HEALTH[ph[i].argmax()] for i in range(len(va))]
            e = scores(pd.DataFrame(dict(image=va.image, label=va.label, pred=pred)))
            res[key + "+ens_tta"] = dict(threshold=round(t, 6), macro_f1=round(e["macro_f1"], 4), single_seed_mean=res[key]["macro_f1_mean"],
                                         adopt_L3=bool(e["macro_f1"] >= res[key]["macro_f1_mean"]),
                                         f1={c: round(float(e["f1"][c]), 4) for c in HEALTH}, coral_rejected=round(float(e["coral_rejected"]), 4),
                                         others_rejected=round(float(e["others_rejected"]), 4), n_val=len(va))
            print(key + "+ens_tta", json.dumps(res[key + "+ens_tta"]))
    OUT.write_text(json.dumps(res, indent=1), encoding="utf-8")


if __name__ == "__main__":
    main()
