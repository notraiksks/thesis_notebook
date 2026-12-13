"""
stage2_select.py -- Stage 2 selection summary and the frozen-config proposal (preregistration_stage2.json, FROZEN 2026-10-21).

  & $env:THESIS_PY ops/tools/stage2_select.py                 table of the Stage 2 runs (val, per seed and mean) + filter thresholds
  & $env:THESIS_PY ops/tools/stage2_select.py --propose       also writes ops/configs/final_stage2.proposed.json (G7: Rai approves)
  & $env:THESIS_PY ops/tools/stage2_select.py --propose-a5    proposal after A4-A6 (V2-0083): base recipe on b12/labels_consensus.csv,
        3-seed ensemble + flip TTA; thresholds from ops/results/stage2_val_compare.json (CPU, b12 val)
  & $env:THESIS_PY ops/tools/stage2_select.py --propose-a8    proposal after A8 (V2-0095..V2-0104), only if b1-6 beats b12 on the
        holdout by > 0.02; thresholds from stage2_val_compare.py --split all_val (1,267 b16 val crops)

Filter threshold (pre-registered): per filter run, the probability threshold t on p(OTHERS) chosen on its val predictions so that at least
95% of the CORAL val crops are kept (p(OTHERS) < t). Seeds are paired by seed number: filter seed i + health seed i = cascade i.
val_selected_max is the best-epoch val value (optimistic: the same val data chose the epoch); val_last is the last epoch.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import math
import sys
from datetime import datetime
from pathlib import Path

import numpy as np
import pandas as pd

V2 = Path(__file__).resolve().parents[2]
RUNS = V2 / "ops" / "results" / "stage2_runs.csv"
PREREG = V2 / "ops" / "configs" / "preregistration_stage2.json"
FINAL_DET = V2 / "ops" / "configs" / "final_detector.json"
KEEP = 0.95


def sha(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def filter_threshold(val_pred: pd.DataFrame) -> float:
    """Smallest t with share(p_OTHERS < t | CORAL) >= KEEP; rejection rule is p_OTHERS >= t."""
    p = np.sort(val_pred.loc[val_pred.y == 0, "p_OTHERS"].to_numpy())
    k = math.ceil(KEEP * len(p))
    return float(np.nextafter(p[k - 1], 1.0))


A5_LABELS = "data/stage2-crops/b12/labels_consensus.csv"
A5_KEY = "base@labels_consensus"


def propose_a5() -> None:
    """A4 (batch 1 + 2), A5 (L1 reference labels, L2 not adopted, L3 ensemble + flip TTA), A6 (batch-2 reference = B)."""
    if (V2 / "ops" / "configs" / "final_stage2.json").exists():
        sys.exit("final_stage2.json already exists")
    cmp = json.loads((V2 / "ops" / "results" / "stage2_val_compare.json").read_text(encoding="utf-8"))
    single, ens = cmp[A5_KEY], cmp[A5_KEY + "+ens_tta"]
    r = pd.read_csv(RUNS).drop_duplicates("run_id", keep="last")
    r = r[(r.variant == "base") & (r.labels == A5_LABELS)]
    seeds = []
    for s, pair in sorted(single["runs"].items()):
        fid, hid = pair.split("+")
        assert {fid, hid} <= set(r.run_id), pair
        fw, hw = V2 / "runs" / "stage2" / fid / "best.pt", V2 / "runs" / "stage2" / hid / "best.pt"
        seeds.append(dict(seed=int(s), filter_run=fid, filter_weights=fw.relative_to(V2).as_posix(), filter_weights_sha256=sha(fw),
                          filter_threshold_p_others=single["thresholds"][s], health_run=hid,
                          health_weights=hw.relative_to(V2).as_posix(), health_weights_sha256=sha(hw)))
    det = json.loads(FINAL_DET.read_text(encoding="utf-8"))
    d0 = next(x for x in det["seeds"] if x["seed"] == 0)
    final = {
        "_status": "PROPOSED (G7, not frozen). Renamed to final_stage2.json only after Rai approves; its sha256[:10] is the config_hash for APPROVE V2 TEST.",
        "preregistration_stage2_sha256": sha(PREREG),
        "final_detector_sha256": sha(FINAL_DET),
        "detector": dict(run_id=d0["run_id"], weights=d0["weights"], weights_sha256=d0["weights_sha256"], threshold=d0["det_val_threshold"],
                         inference=det["inference"]),
        "crop": dict(pad=0.10, jpeg_quality=95, classifier_input="letterbox 224 (train_stage2.transforms(train=False))"),
        "cascade": "p(OTHERS) >= filter threshold -> OTHERS, else the health model's argmax over LC/PB/DC/DCA",
        "seeds": seeds,
        "ensemble": dict(tta="hflip", combine="mean of softmax over the 3 seeds x (crop, horizontal flip), filter and health separately",
                         filter_threshold_p_others=ens["threshold"], headline=True,
                         selected_by="A5 L3 on the b12 val set: ensemble 0.6002 >= single-seed mean 0.5957"),
        "labels": dict(train=A5_LABELS, labels_sha256=sha(V2 / A5_LABELS)),
        "test_labels": "data/stage2-crops/test/labels.csv",
        "headline": "A5: the ensemble cascade's macro-F1 over LC/PB/DC/DCA on matched test boxes; PASS if >= 0.60 (point estimate); 95% image-clustered bootstrap CI (2,000); each seed cascade reported",
        "thresholds_note": "per-seed and ensemble filter thresholds derived on CPU predictions of the b12 val crops by the 95%-CORAL-kept rule (stage2_val_compare.py)",
    }
    out = V2 / "ops" / "configs" / "final_stage2.proposed.json"
    out.write_text(json.dumps(final, indent=1), encoding="utf-8")
    print(f"written {out}")


A8_LABELS = "data/stage2-crops/b16/labels_consensus.csv"
A8_HOLDOUT = {"b16": "base@b16/labels_consensus[holdout]", "b12": "base@b16/labels_consensus<trained_on:b12/labels_consensus[holdout]"}
A8_ALL_VAL = "base@b16/labels_consensus[all_val]"


def propose_a8() -> None:
    """A8 (V2-0095..V2-0104): b1-6 replaces b12 only if > 0.02 higher on the holdout (mean of 3 seeds); L3 re-checked on the holdout;
    filter thresholds from all 1,267 b16 val crops (val + holdout). The previous proposal is backed up first."""
    if (V2 / "ops" / "configs" / "final_stage2.json").exists():
        sys.exit("final_stage2.json already exists")
    cmp = json.loads((V2 / "ops" / "results" / "stage2_val_compare.json").read_text(encoding="utf-8"))
    b16, b12, ho_ens = cmp[A8_HOLDOUT["b16"]], cmp[A8_HOLDOUT["b12"]], cmp[A8_HOLDOUT["b16"] + "+ens_tta"]
    gain = b16["macro_f1_mean"] - b12["macro_f1_mean"]
    if gain <= 0.02:
        sys.exit(f"A8: b1-6 {b16['macro_f1_mean']:.4f} vs b12 {b12['macro_f1_mean']:.4f} on the holdout ({gain:+.4f} <= 0.02): b12 stays, "
                 "final_stage2.proposed.json unchanged")
    single, ens = cmp[A8_ALL_VAL], cmp[A8_ALL_VAL + "+ens_tta"]
    r = pd.read_csv(RUNS).drop_duplicates("run_id", keep="last")
    r = r[(r.variant == "base") & (r.labels == A8_LABELS)]
    seeds = []
    for s, pair in sorted(single["runs"].items()):
        fid, hid = pair.split("+")
        assert {fid, hid} <= set(r.run_id), pair
        fw, hw = V2 / "runs" / "stage2" / fid / "best.pt", V2 / "runs" / "stage2" / hid / "best.pt"
        seeds.append(dict(seed=int(s), filter_run=fid, filter_weights=fw.relative_to(V2).as_posix(), filter_weights_sha256=sha(fw),
                          filter_threshold_p_others=single["thresholds"][s], health_run=hid,
                          health_weights=hw.relative_to(V2).as_posix(), health_weights_sha256=sha(hw)))
    det = json.loads(FINAL_DET.read_text(encoding="utf-8"))
    d0 = next(x for x in det["seeds"] if x["seed"] == 0)
    l3 = bool(ho_ens["adopt_L3"])
    final = {
        "_status": "PROPOSED (G7, not frozen). Renamed to final_stage2.json only after Rai approves; its sha256[:10] is the config_hash for APPROVE V2 TEST.",
        "preregistration_stage2_sha256": sha(PREREG),
        "final_detector_sha256": sha(FINAL_DET),
        "detector": dict(run_id=d0["run_id"], weights=d0["weights"], weights_sha256=d0["weights_sha256"], threshold=d0["det_val_threshold"],
                         inference=det["inference"]),
        "crop": dict(pad=0.10, jpeg_quality=95, classifier_input="letterbox 224 (train_stage2.transforms(train=False))"),
        "cascade": "p(OTHERS) >= filter threshold -> OTHERS, else the health model's argmax over LC/PB/DC/DCA",
        "seeds": seeds,
        "ensemble": dict(tta="hflip", combine="mean of softmax over the 3 seeds x (crop, horizontal flip), filter and health separately",
                         filter_threshold_p_others=ens["threshold"], headline=l3,
                         selected_by=f"A8 L3 on the holdout: ensemble {ho_ens['macro_f1']:.4f} vs single-seed mean {ho_ens['single_seed_mean']:.4f}"),
        "selected_by": f"A8 holdout ({b16['n_val']} crops): b1-6 {b16['macro_f1_mean']:.4f} vs b12 {b12['macro_f1_mean']:.4f} ({gain:+.4f} > 0.02)",
        "labels": dict(train=A8_LABELS, labels_sha256=sha(V2 / A8_LABELS)),
        "test_labels": "data/stage2-crops/test/labels.csv",
        "headline": ("A5: the ensemble cascade's" if l3 else "A5: the mean of the 3 seed cascades'") + " macro-F1 over LC/PB/DC/DCA on "
                    "matched test boxes; PASS if >= 0.60 (point estimate); 95% image-clustered bootstrap CI (2,000); each seed cascade reported",
        "thresholds_note": f"per-seed and ensemble filter thresholds derived on CPU predictions of all {single['n_val']} b16 val crops "
                           "(val + holdout, A8 V2-0104) by the 95%-CORAL-kept rule (stage2_val_compare.py --split all_val)",
    }
    out = V2 / "ops" / "configs" / "final_stage2.proposed.json"
    if out.exists():
        bak = V2 / "ops" / "work" / "backups" / f"final_stage2.proposed.json.{datetime.now():%Y%m%d-%H%M%S}"
        bak.write_bytes(out.read_bytes())
        print(f"previous proposal backed up to {bak}")
    out.write_text(json.dumps(final, indent=1), encoding="utf-8")
    print(f"written {out}")


def propose_a14() -> None:
    """A12 + A14 + A15 (V2-0134..V2-0137): the setup chosen by the pre-registered rules in ops/results/stage2_a12_a14.json (session
    V2-0136, numbers re-derived V2-0137). The previous proposal is backed up first."""
    if (V2 / "ops" / "configs" / "final_stage2.json").exists():
        sys.exit("final_stage2.json already exists")
    r = json.loads((V2 / "ops" / "results" / "stage2_a12_a14.json").read_text(encoding="utf-8"))
    for k in ("a12", "a14", "a14_s224", "a15", "session"):
        if k not in r:
            sys.exit(f"stage2_a12_a14.json has no '{k}': the session did not finish")
    fin, a12, a15 = r[r["a15"]["final_key"]], r["a12"], r["a15"]
    labels, f = fin["kept_labels"], fin["final"]
    assert labels == r["a15"]["final_labels"], (labels, r["a15"]["final_labels"])
    seeds = []
    for s, pair in sorted(f["runs"].items(), key=lambda kv: int(kv[0])):
        fid, hid = pair.split("+")
        fw, hw = V2 / "runs" / "stage2" / fid / "best.pt", V2 / "runs" / "stage2" / hid / "best.pt"
        for w in (fw, hw):
            if not w.exists():
                sys.exit(f"{w} missing on this machine (colab_sync pull, or copy from Drive V2-Colab/out/runs/stage2)")
        seeds.append(dict(seed=int(s), filter_run=fid, filter_weights=fw.relative_to(V2).as_posix(), filter_weights_sha256=sha(fw),
                          filter_threshold_p_others=f["per_seed_identity_all_val"][s]["threshold"], health_run=hid,
                          health_weights=hw.relative_to(V2).as_posix(), health_weights_sha256=sha(hw)))
    det = json.loads(FINAL_DET.read_text(encoding="utf-8"))
    d0 = next(x for x in det["seeds"] if x["seed"] == 0)
    h = fin["holdout"]
    final = {
        "_status": "PROPOSED (G7, not frozen). Renamed to final_stage2.json only after Rai approves; its sha256[:10] is the config_hash for APPROVE V2 TEST.",
        "preregistration_stage2_sha256": sha(PREREG),
        "final_detector_sha256": sha(FINAL_DET),
        "detector": dict(run_id=d0["run_id"], weights=d0["weights"], weights_sha256=d0["weights_sha256"], threshold=d0["det_val_threshold"],
                         inference=det["inference"]),
        "crop": dict(pad=0.10, jpeg_quality=95, classifier_input="letterbox 224 (train_stage2.transforms(train=False))"),
        "cascade": "p(OTHERS) >= filter threshold -> OTHERS, else the health model's argmax over LC/PB/DC/DCA",
        "seeds": seeds,
        "ensemble": dict(views=f["views"], tta="D8 = the 8 rotations/flips" if f["views"] == "D8" else "hflip",
                         combine=f"mean of softmax over the {len(seeds)} seeds x the {len(f['view_indices'])} views, filter and health separately",
                         filter_threshold_p_others=f["ensemble_threshold_p_others"], headline=True,
                         selected_by=f"A14 on the holdout ({h['n']}): (a) {h['views']} (3-seed L3 {h['a_ensemble3_L3']['macro_f1']} vs D8 "
                                     f"{h['a_ensemble3_D8']['macro_f1']}); (b) {len(h['seeds'])} seeds (3: {h['b_ensemble3']['macro_f1']}, 5: "
                                     f"{h['b_ensemble5']['macro_f1']})"),
        "selected_by": f"A12: {a12['rule']} -> {'b1-6+A11' if a12['adopted'] else 'b1-6 kept'}; A15: {a15['rule']} -> "
                       f"{'S224' if a15['adopted'] else 'normal kept'} (stage2_a12_a14.json, V2-0136; re-derived V2-0137)",
        "labels": dict(train=labels, labels_sha256=sha(V2 / labels)),
        "test_labels": "data/stage2-crops/test/labels.csv",
        "part_b": dict(labels="data/stage2-crops/test/part_b/labels.csv", crops_csv="data/stage2-crops/test/part_b/crops.csv",
                       crops_dir="data/stage2-crops/test/part_b/crops", amendment="A10"),
        "headline": "A10: the ensemble cascade's macro-F1 over LC/PB/DC/DCA on Part A (matched test boxes) + Part B scored as one set; "
                    "PASS if >= 0.60 (point estimate); 95% image-clustered bootstrap CI (2,000); Part A and Part B and each seed reported; "
                    "A15: the same score on patches whose crop long side >= 224 px and the number below, reported beside it",
        "thresholds_note": f"per-seed (identity view) and ensemble ({f['views']}) filter thresholds by the 95%-CORAL-kept rule on all "
                           f"{f['n_all_val']} b16 val crops (val + holdout, A8 rule), from GPU (L4) predictions (A12 device check: CPU and GPU "
                           "holdout macro-F1 identical)",
    }
    out = V2 / "ops" / "configs" / "final_stage2.proposed.json"
    if out.exists():
        bak = V2 / "ops" / "work" / "backups" / f"final_stage2.proposed.json.{datetime.now():%Y%m%d-%H%M%S}"
        bak.write_bytes(out.read_bytes())
        print(f"previous proposal backed up to {bak}")
    out.write_text(json.dumps(final, indent=1), encoding="utf-8")
    print(f"written {out}")


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--propose", action="store_true")
    ap.add_argument("--propose-a5", action="store_true")
    ap.add_argument("--propose-a8", action="store_true")
    ap.add_argument("--propose-a14", action="store_true", help="A12 + A14 + A15 (V2-0138)")
    a = ap.parse_args()
    if a.propose_a5:
        return propose_a5()
    if a.propose_a8:
        return propose_a8()
    if a.propose_a14:
        return propose_a14()
    r = pd.read_csv(RUNS)
    r = r.drop_duplicates("run_id", keep="last")
    if "variant" not in r:
        r["variant"] = "base"
    r = r[(r.variant == "base") & r.task.isin(["filter", "health"])]     # amendments A1-A3 did not win (V2-0074): the baseline cascade
    pd.set_option("display.width", 200)
    print(r[["run_id", "task", "seed", "n_train", "n_val", "epochs_run", "best_epoch", "val_metric", "val_selected_max", "val_last", "seconds"]]
          .sort_values(["task", "seed"]).to_string(index=False))
    print(r.groupby("task")[["val_selected_max", "val_last"]].agg(["mean", "std"]).round(4).to_string())
    rows = []
    for x in r[r.task == "filter"].itertuples():
        vp = pd.read_csv(V2 / "runs" / "stage2" / x.run_id / "val_predictions.csv")
        t = filter_threshold(vp)
        coral, oth = vp[vp.y == 0], vp[vp.y == 1]
        rows.append(dict(seed=x.seed, run_id=x.run_id, threshold=round(t, 6), coral_kept=round(float((coral.p_OTHERS < t).mean()), 4),
                         others_rejected=round(float((oth.p_OTHERS >= t).mean()), 4), n_coral=len(coral), n_others=len(oth)))
    th = pd.DataFrame(rows).sort_values("seed")
    print(th.to_string(index=False))
    if not a.propose:
        return
    out = V2 / "ops" / "configs" / "final_stage2.proposed.json"
    if (V2 / "ops" / "configs" / "final_stage2.json").exists():
        sys.exit("final_stage2.json already exists")
    seeds = []
    for s in sorted(set(r.seed)):
        f = r[(r.task == "filter") & (r.seed == s)].iloc[0]
        h = r[(r.task == "health") & (r.seed == s)].iloc[0]
        fw, hw = V2 / "runs" / "stage2" / f.run_id / "best.pt", V2 / "runs" / "stage2" / h.run_id / "best.pt"
        seeds.append(dict(seed=int(s), filter_run=f.run_id, filter_weights=fw.relative_to(V2).as_posix(), filter_weights_sha256=sha(fw),
                          filter_threshold_p_others=float(th[th.seed == s].threshold.iloc[0]),
                          health_run=h.run_id, health_weights=hw.relative_to(V2).as_posix(), health_weights_sha256=sha(hw)))
    det = json.loads(FINAL_DET.read_text(encoding="utf-8"))
    d0 = next(x for x in det["seeds"] if x["seed"] == 0)
    final = {
        "_status": "PROPOSED (G7, not frozen). Renamed to final_stage2.json only after Rai approves; its sha256[:10] is the config_hash for APPROVE V2 TEST.",
        "preregistration_stage2_sha256": sha(PREREG),
        "final_detector_sha256": sha(FINAL_DET),
        "detector": dict(run_id=d0["run_id"], weights=d0["weights"], weights_sha256=d0["weights_sha256"], threshold=d0["det_val_threshold"],
                         inference=det["inference"]),
        "crop": dict(pad=0.10, jpeg_quality=95, classifier_input="letterbox 224 (train_stage2.transforms(train=False))"),
        "cascade": "p(OTHERS) >= filter threshold -> OTHERS, else the health model's argmax over LC/PB/DC/DCA",
        "seeds": seeds,
        "labels": dict(train="data/stage2-crops/batch1/labels.csv", labels_sha256=sha(V2 / "data" / "stage2-crops" / "batch1" / "labels.csv")),
        "test_labels": "data/stage2-crops/test/labels.csv",
        "headline": "mean over the 3 cascades; 95% image-clustered bootstrap CIs (2,000); each seed reported",
    }
    out.write_text(json.dumps(final, indent=1), encoding="utf-8")
    print(f"written {out} (sha256[:10] would be {sha(out)[:10]}; final hash after the freeze edit)")


if __name__ == "__main__":
    main()
