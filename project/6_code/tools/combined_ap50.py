"""
combined_ap50.py -- AP50 (and recall / precision / F1 at the adopted threshold, with the 95% image bootstrap) of E3x combined
(ops/configs/final_detector_e3x_combined.json), from the SAVED CPU predictions of its 3 detectors. No model runs, no training.
Rai, 2026-11-05: "We need AP50. Please do it." (ops/LOG.md V2-0241). The combined detector's records only held R / P / F1.

  & $env:THESIS_PY ops/tools/combined_ap50.py val
        det_val30 (10 det_val + 20 For_Boxing val; no test data is read).
  & $env:THESIS_PY ops/tools/combined_ap50.py test --approval "APPROVE V2 TEST <sha256[:10] of final_detector_e3x_combined.json>"
        the 30 A8 test photos (20 det_test, frozen scoring + 10 For_Boxing test, Matthew), the same ground truth as
        run_det_test_a8.ground_truth. Locked (G1) without the phrase; runs once (refuses if its output exists).

Check: recall / precision / F1 at the threshold must equal the recorded values (det_val30 pooled, A8 test), else nothing is written.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import sys
from datetime import datetime
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import combined_detector as cd  # noqa: E402
import eval_coralnet as ec  # noqa: E402
import run_det_test_a8 as rd  # noqa: E402

V2 = ec.V2
CFG = cd.CFG
PREDS = {"val": ec.RESULTS / "rehearsal_det_val30_a8", "test": ec.RESULTS / "det_test_a8"}
OUT = {"val": cd.OUT / "ap50_det_val30.json", "test": cd.OUT / "ap50_test30.json"}
PARTS = {"val": rd.PARTS["rehearsal"], "test": rd.PARTS["test"]}


def config_hash() -> str:
    return hashlib.sha256(CFG.read_bytes()).hexdigest()[:10]


def require_approval(approval: str | None) -> None:
    h = config_hash()
    if approval != f"APPROVE V2 TEST {h}":
        sys.exit(f"the test photos are locked (G1): Rai must type exactly  APPROVE V2 TEST {h}")


def ground_truth(mode: str) -> dict:
    if mode == "val":
        gt = ec.load_gt(ec.EVAL / "det_val30_gt.json")
        assert gt["split"] == "det_val" and len(gt["images"]) == 30
        return {**gt, "parts": {p: sorted(gt["parts"][p]) for p in PARTS[mode]}}
    # test: the body of run_det_test_a8.ground_truth("test") after its approval step (its phrase is for final_detector_a8.json;
    # this script is gated by the phrase for the combined detector's config instead, checked before this call)
    old = json.loads((ec.EVAL / "det_test_gt.json").read_text(encoding="utf-8"))
    if old["split"] != "det_test" or len(old["images"]) != 20:
        sys.exit("eval/det_test_gt.json: expected the 20 det_test photos")
    images = {n: {**e, "file": f"data/Detector-Boxing/images/{n}"} for n, e in old["images"].items()}
    new = rd.fb_test_gt(rd.FB_TEST_EXPORT, pd.read_csv(rd.FB / "selection.csv"))
    if set(new) & set(images):
        sys.exit("a photo is in both parts")
    return {"split": "det_test_a8", "iou_match": ec.IOU_MATCH, "parts": {PARTS[mode][0]: sorted(images), PARTS[mode][1]: sorted(new)},
            "images": dict(sorted({**images, **new}.items()))}


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("mode", choices=["val", "test"])
    ap.add_argument("--approval")
    a = ap.parse_args()
    cfg = json.loads(CFG.read_text(encoding="utf-8"))
    out = OUT[a.mode]
    if a.mode == "test":
        require_approval(a.approval)
        if out.exists():
            sys.exit(f"{out} exists: already run once")
    expected = (cfg["evidence"]["det_val30"]["pooled_RPF1"] if a.mode == "val" else cfg["evidence"]["a8_test_30_photos"]["RPF1"])
    gt = ground_truth(a.mode)
    for d in cfg["detectors"]:                                       # the saved predictions are of the frozen weights
        if cd.sha256(V2 / d["weights"]) != d["weights_sha256"]:
            sys.exit(f"{d['weights']}: sha256 differs from {CFG.name}")
    saved = [json.loads((PREDS[a.mode] / f"{d['run_id']}_whole.preds.json").read_text(encoding="utf-8")) for d in cfg["detectors"]]
    missing = [k for k in gt["images"] for s in saved if k not in s["images"]]
    if missing:
        sys.exit(f"saved predictions miss {len(missing)} photo(s), e.g. {missing[0]}")
    c = cfg["combine"]
    comb = cd.combine_all(saved, sorted(gt["images"]), c["box_iou"], c["min_detectors"])
    thr = cfg["threshold"]
    allp = ec.score(comb, gt, thr)
    rpf = [allp["recall"], allp["precision"], allp["f1"]]
    if rpf != expected:
        sys.exit(f"R/P/F1 at the threshold {rpf} differ from the recorded {expected}: nothing written")
    parts = {p: ec.score(comb, {**gt, "images": {k: gt["images"][k] for k in names}}, thr) for p, names in gt["parts"].items()}
    res = {"made_at": datetime.now().isoformat(timespec="seconds"), "mode": a.mode,
           "label": "det_val30 (selection data)" if a.mode == "val" else
                    "the 30 A8 test photos, re-used: E3x combined was chosen after these photos had been scored (V2-0221)",
           "config": CFG.relative_to(V2).as_posix(), "config_sha256": hashlib.sha256(CFG.read_bytes()).hexdigest(),
           "predictions_from": PREDS[a.mode].relative_to(V2).as_posix(), "threshold": thr,
           "rpf_equals_record": True, "all": allp, **parts}
    out.write_text(json.dumps(res, indent=1, default=lambda o: o.item()), encoding="utf-8")
    print(json.dumps({k: res[k] for k in ("mode", "threshold")} | {p: {m: res[p][m] for m in ("recall", "precision", "f1", "ap50", "ci95")}
                                                                   for p in ["all", *gt["parts"]]}, indent=1))
    print("->", out)


if __name__ == "__main__":
    main()
