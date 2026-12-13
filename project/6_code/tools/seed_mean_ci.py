"""
seed_mean_ci.py -- 95% image-bootstrap CI of the MEAN over seeds (the pre-registered success rule reports the frozen configuration's
mean det_test recall over its 3 seeds "with the 95% image-bootstrap CI (2,000 resamples)"). Each resample draws images with
replacement once and applies the same draw to every seed; each seed keeps its own fixed threshold (its det_val max-F1 threshold).
Scoring functions are those of eval_coralnet.py (same matching, weights and pooling).

  & $env:THESIS_PY ops/tools/seed_mean_ci.py --runs <rid> <rid> <rid>                      det_val (thresholds = max pooled F1)
  & $env:THESIS_PY ops/tools/seed_mean_ci.py --runs ... --split det_test --preds-dir <dir> --approval "APPROVE V2 TEST <hash>"
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import eval_coralnet as ec  # noqa: E402


def det_val_threshold(rid: str) -> float:
    return json.loads((ec.RESULTS / "det_val" / f"{rid}_whole.json").read_text(encoding="utf-8"))["score"]["conf"]


def seed_mean_ci(recs_by_run: dict[str, list[dict]], thr: dict[str, float], n: int = ec.N_BOOT, seed: int = 0) -> dict:
    images = sorted({r["image"] for recs in recs_by_run.values() for r in recs})
    by = {rid: {im: [r for r in recs if r["image"] == im] for im in images} for rid, recs in recs_by_run.items()}
    point = np.mean([ec.prf(*ec.counts_at(recs, thr[rid])) for rid, recs in recs_by_run.items()], axis=0)
    rng = np.random.default_rng(seed)
    vals = []
    for _ in range(n):
        pick = rng.integers(0, len(images), len(images))
        vals.append(np.mean([ec.prf(*ec.counts_at([r for k in pick for r in by[rid][images[k]]], thr[rid])) for rid in by], axis=0))
    lo, hi = np.percentile(np.asarray(vals), [2.5, 97.5], axis=0)
    return {m: dict(mean=round(float(point[i]), 4), ci95=[round(float(lo[i]), 4), round(float(hi[i]), 4)])
            for i, m in enumerate(("recall", "precision", "f1"))} | dict(n_images=len(images), n_seeds=len(by), resamples=n)


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--runs", nargs="+", required=True)
    ap.add_argument("--split", choices=["det_val", "det_test"], default="det_val")
    ap.add_argument("--preds-dir", type=Path, help="holds <run_id>_whole.preds.json (default ops/results/det_val; required for det_test)")
    ap.add_argument("--protocol", action="store_true", help="drop boxes narrower than 1%% of the image width")
    ap.add_argument("--approval")
    a = ap.parse_args()
    if a.split == "det_test" and a.preds_dir is None:
        sys.exit("--preds-dir is required for det_test")
    a.preds_dir = a.preds_dir or ec.RESULTS / "det_val"
    gt = ec.load_gt(ec.EVAL / f"{a.split}_gt.json", a.approval)
    recs, thr = {}, {}
    for rid in a.runs:
        preds = json.loads((a.preds_dir / f"{rid}_whole.preds.json").read_text(encoding="utf-8"))
        if preds.get("split") != a.split or set(gt["images"]) - set(preds["images"]):
            sys.exit(f"{rid}: predictions are not for every {a.split} image")
        recs[rid] = ec.per_image_records(preds, gt, a.protocol)
        thr[rid] = det_val_threshold(rid)        # always the det_val max-F1 threshold, also on det_test
    print(json.dumps(dict(split=a.split, protocol=a.protocol, runs=a.runs, thresholds=thr) | seed_mean_ci(recs, thr), indent=1))


if __name__ == "__main__":
    main()
