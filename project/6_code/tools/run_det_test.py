"""
run_det_test.py -- the ONE evaluation of the frozen detector on det_test (G1), exactly as pre-registered
(ops/configs/preregistration_v2.json, detector section), driven only by ops/configs/final_detector.json.

  rehearsal on det_val (no approval, nothing about det_test is read; proves the code path before the single run):
    & $env:THESIS_PY ops/tools/run_det_test.py --rehearse
  the single test run (Rai types the phrase; refuses if ops/results/det_test/ already exists):
    & $env:THESIS_PY ops/tools/run_det_test.py --approval "APPROVE V2 TEST <config_hash>"

Steps: check final_detector.json (preregistration sha256, weights sha256) -> det_test ground truth (eval_coralnet.build_gt, needs the
phrase) -> predictions of every frozen seed (whole image at the frozen size, on the frozen inference device) -> per seed: recall /
precision / F1 at the frozen det_val threshold, AP50, the 1% width protocol variant -> mean over seeds with the 95% image-bootstrap CI
(2,000 resamples, seed_mean_ci.py) -> inter-boxer ceiling on the double-boxed images (A vs B and B vs A) -> mAP50 on the data/detector
test split (Ultralytics val) -> success = mean recall >= target. Writes ops/results/det_test/ (or ops/results/rehearsal_det_val/).
"""
from __future__ import annotations

import argparse
import hashlib
import json
import sys
from datetime import datetime
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import eval_coralnet as ec  # noqa: E402
from seed_mean_ci import seed_mean_ci  # noqa: E402

V2 = ec.V2
PREREG = V2 / "ops" / "configs" / "preregistration_v2.json"


def sha256(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def check_final(final: dict) -> None:
    if sha256(PREREG) != final["preregistration_sha256"]:
        sys.exit("preregistration_v2.json changed after the freeze")
    for s in final["seeds"]:
        if sha256(V2 / s["weights"]) != s["weights_sha256"]:
            sys.exit(f"{s['weights']}: sha256 differs from final_detector.json")


def inter_boxer(gt: dict) -> dict:
    """Recall of one boxer's boxes against the other's (IoU >= 0.5, one-to-one), pooled over the double-boxed images."""
    out = {}
    dbl = {k: e for k, e in gt["images"].items() if set(e["boxes"]) == {"A", "B"}}
    for ref, other in (("A", "B"), ("B", "A")):
        tp = n = 0
        for e in dbl.values():
            g, p = np.asarray(e["boxes"][ref], float).reshape(-1, 4), np.asarray(e["boxes"][other], float).reshape(-1, 4)
            tp += int(ec.match(p, np.ones(len(p)), g).sum())
            n += len(g)
        out[f"{other}_vs_{ref}"] = round(tp / n, 4) if n else None
    vals = [v for v in out.values() if v is not None]
    return out | dict(mean=round(float(np.mean(vals)), 4) if vals else None, n_images=len(dbl))


def quadrat_map50(weights: Path, imgsz: int, device: str, split: str = "test") -> float:
    from ultralytics import YOLO
    m = YOLO(str(weights)).val(data=str(V2 / "data" / "detector" / "data.yaml"), split=split, imgsz=imgsz, device=device,
                               batch=1, plots=False, verbose=False, project=str(V2 / "ops" / "work" / "quadrat_test_val"))
    return round(float(m.box.map50), 4)


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--approval")
    g.add_argument("--rehearse", action="store_true")
    a = ap.parse_args()
    final_path = ec.FINAL if not a.rehearse or ec.FINAL.exists() else V2 / "ops" / "configs" / "final_detector.proposed.json"
    final = json.loads(final_path.read_text(encoding="utf-8"))
    check_final(final)
    split = "det_val" if a.rehearse else "det_test"
    out = ec.RESULTS / ("rehearsal_det_val" if a.rehearse else "det_test")
    if not a.rehearse:
        ec.require_test_approval(a.approval)
        if out.exists():
            sys.exit(f"{out} exists: det_test has already been evaluated once")
    out.mkdir(parents=True, exist_ok=True)
    gt_path = ec.EVAL / f"{split}_gt.json"
    if not gt_path.exists():
        ec.build_gt(split, a.approval)
    gt = ec.load_gt(gt_path, a.approval)
    inf = final["inference"]
    recs, thr, per_seed = {}, {}, []
    for s in final["seeds"]:
        rid = s["run_id"]
        preds = ec.predict(str(V2 / s["weights"]), gt, inf["mode"], inf["imgsz"], inf["device"], out / f"{rid}_whole.preds.json")
        thr[rid] = s["det_val_threshold"]
        recs[rid] = ec.per_image_records(preds, gt, False)
        row = dict(run_id=rid, seed=s["seed"], score=ec.score(preds, gt, thr[rid]), protocol=ec.score(preds, gt, thr[rid], protocol=True))
        if not a.rehearse:
            row["quadrat_test_mAP50"] = quadrat_map50(V2 / s["weights"], final["train_imgsz"], inf["device"])
        per_seed.append(row)
        print(f"[scored] {rid}: recall {row['score']['recall']} precision {row['score']['precision']} f1 {row['score']['f1']}")
    mean = seed_mean_ci(recs, thr)
    mean_protocol = seed_mean_ci({rid: ec.per_image_records(json.loads((out / f"{rid}_whole.preds.json").read_text()), gt, True)
                                  for rid in recs}, thr)
    target = final["success_target_recall"]
    res = dict(split=split, rehearsal=a.rehearse, finished_at=datetime.now().isoformat(timespec="seconds"),
               final_detector=final_path.name, config_hash=ec.config_hash(), per_seed=per_seed, mean=mean, mean_protocol=mean_protocol,
               inter_boxer_ceiling=inter_boxer(gt), success_target_recall=target, target_met=bool(mean["recall"]["mean"] >= target))
    (out / "result.json").write_text(json.dumps(res, indent=1), encoding="utf-8")
    print(json.dumps({k: res[k] for k in ("split", "mean", "inter_boxer_ceiling", "target_met")}, indent=1))
    print(f"written: {out / 'result.json'}")


if __name__ == "__main__":
    main()
