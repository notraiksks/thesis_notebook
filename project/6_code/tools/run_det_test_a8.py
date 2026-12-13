"""
run_det_test_a8.py -- the ONE test of detector amendment A8 (ops/configs/preregistration_v2.json, A8 "test"; Rai, V2-0192), driven
only by ops/configs/final_detector_a8.json (E3x, frozen by Rai, G7).

  rehearsal on det_val30 (no approval; nothing of the test is read): the same code path on the 10 det_val + 20 For_Boxing val photos;
  E3x must reproduce notebook 08 of untrained_models exactly:
    & $env:THESIS_PY ops/tools/run_det_test_a8.py --rehearse
  the single test run (Rai types the phrase; refuses if ops/results/det_test_a8/ exists):
    & $env:THESIS_PY ops/tools/run_det_test_a8.py --approval "APPROVE V2 TEST <config_hash of final_detector_a8.json>"

Test photos (A8): the 20 det_test photos (eval/det_test_gt.json, made by the first test; frozen scoring: both boxers, half weight on the
10 double-boxed photos) + the 10 For_Boxing test photos (Matthew's boxes only: labels/A_test2). Steps: checks (preregistration sha256,
E3x and D3x weights sha256, final_detector.json sha256, For_Boxing photo sha256 against selection.csv) -> approval -> ground truth of
the 30 photos -> E3x predictions on the 30 photos (frozen inference: CPU, whole photo, 1,280 px) -> per seed recall / precision / F1 /
AP50 at its det_val30 threshold, on all 30 photos and on the old 20 / new 10 -> mean over the 3 seeds with the 95% image bootstrap
(2,000 resamples, the same draws for every seed; seed_mean_ci.py) -> the frozen D3x on the 10 new photos (its frozen det_val
thresholds), joined with its saved det_test predictions of the first test (ops/results/det_test, 2026-10-18; not predicted again),
scored the same way on the same 30 photos -> target: mean E3x recall on the 30 photos >= 0.60. Writes ops/results/det_test_a8/
(or ops/results/rehearsal_det_val30_a8/).
"""
from __future__ import annotations

import argparse
import hashlib
import json
import shutil
import sys
from datetime import datetime
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import detector_a8 as da  # noqa: E402
import eval_coralnet as ec  # noqa: E402
from seed_mean_ci import seed_mean_ci  # noqa: E402

V2 = ec.V2
PREREG = V2 / "ops" / "configs" / "preregistration_v2.json"
FINAL_A8 = V2 / "ops" / "configs" / "final_detector_a8.json"
PROPOSED = V2 / "ops" / "configs" / "final_detector_a8.proposed.json"
FB = V2 / "data" / "For_Boxing"
FB_TEST_EXPORT = ec.PKG / "labels" / "A_test2" / "instances_default.json"
OUT = {"test": ec.RESULTS / "det_test_a8", "rehearsal": ec.RESULTS / "rehearsal_det_val30_a8"}
D3X_SAVED = {"test": ec.RESULTS / "det_test", "rehearsal": ec.RESULTS / "det_val_cpu"}
PARTS = {"test": ("det_test (20, frozen scoring)", "For_Boxing test (10, Matthew)"),
         "rehearsal": ("Detector-Boxing det_val", "For_Boxing val")}


def sha256(p: Path) -> str:
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for c in iter(lambda: f.read(1 << 20), b""):
            h.update(c)
    return h.hexdigest()


def config_hash(path: Path = FINAL_A8) -> str | None:
    return sha256(path)[:10] if Path(path).exists() else None


def require_approval(approval: str | None, path: Path = FINAL_A8) -> None:
    h = config_hash(path)
    if h is None:
        sys.exit("the A8 test is locked: ops/configs/final_detector_a8.json does not exist yet (freeze it first, G7)")
    if approval != f"APPROVE V2 TEST {h}":
        sys.exit(f"the A8 test is locked (G1): Rai must type exactly  APPROVE V2 TEST {h}")


def check(final: dict, d3x: dict) -> None:
    if sha256(PREREG) != final["preregistration_sha256"]:
        sys.exit("preregistration_v2.json changed after the freeze")
    if sha256(ec.FINAL) != final["incumbent"]["final_detector_sha256"]:
        sys.exit("final_detector.json (D3x) differs from the one named in final_detector_a8.json")
    for s in final["seeds"] + d3x["seeds"]:
        if sha256(V2 / s["weights"]) != s["weights_sha256"]:
            sys.exit(f"{s['weights']}: sha256 differs from its frozen file")


def fb_test_gt(export: Path, sel: pd.DataFrame, fb_root: Path = FB) -> dict:
    """Matthew's CVAT COCO export of the 10 For_Boxing test photos -> {name: entry} in the layout of eval_coralnet.build_gt + "file".
    Every test photo exactly once; width/height as selection.csv; photo file (Boxer-A, or Boxer-A-extra for the two Matthew boxed
    later) sha256 as selection.csv."""
    test = sel[sel["split"] == "test"].copy()
    test.index = test["image"].str.lower()
    d = json.loads(Path(export).read_text(encoding="utf-8"))
    if len({c["name"] for c in d["categories"]}) != 1:
        sys.exit(f"{export}: expected one category")
    boxes = {i["id"]: [] for i in d["images"]}
    for a in d["annotations"]:
        if a.get("attributes", {}).get("rotation", 0):
            sys.exit(f"{export}: rotated box")
        x, y, w, h = a["bbox"]
        boxes[a["image_id"]].append([x, y, x + w, y + h])
    out = {}
    for i in d["images"]:
        k = Path(i["file_name"]).name.lower()
        if k not in test.index or test.loc[k, "image"] in out:
            sys.exit(f"{i['file_name']}: not a For_Boxing test photo, or exported twice")
        r = test.loc[k]
        if (i["width"], i["height"]) != (int(r["width"]), int(r["height"])):
            sys.exit(f"{r['image']}: export size {i['width']}x{i['height']} differs from selection.csv")
        f = next((p for p in (fb_root / "Boxer-A" / r["image"], fb_root / "Boxer-A-extra" / r["image"]) if p.exists()), None)
        if f is None or sha256(f) != r["sha256"]:
            sys.exit(f"{r['image']}: photo missing or not the copy in selection.csv")
        out[r["image"]] = {"width": i["width"], "height": i["height"], "assigned": "A", "boxes": {"A": boxes[i["id"]]},
                           "file": (f.relative_to(V2) if f.is_relative_to(V2) else f).as_posix()}
    if missing := sorted(set(test["image"]) - set(out)):
        sys.exit(f"no boxes exported for {missing}")
    return out


def ground_truth(mode: str, approval: str | None) -> dict:
    if mode == "rehearsal":
        gt = ec.load_gt(ec.EVAL / "det_val30_gt.json")
        old, new = (sorted(gt["parts"][p]) for p in PARTS[mode])
        return {**gt, "parts": {PARTS[mode][0]: old, PARTS[mode][1]: new}}
    require_approval(approval)
    old = json.loads((ec.EVAL / "det_test_gt.json").read_text(encoding="utf-8"))
    if old["split"] != "det_test" or len(old["images"]) != 20:
        sys.exit("eval/det_test_gt.json: expected the 20 det_test photos")
    images = {n: {**e, "file": f"data/Detector-Boxing/images/{n}"} for n, e in old["images"].items()}
    sel = pd.read_csv(FB / "selection.csv")
    new = fb_test_gt(FB_TEST_EXPORT, sel)
    if set(new) & set(images):
        sys.exit("a photo is in both parts")
    return {"split": "det_test_a8", "iou_match": ec.IOU_MATCH, "parts": {PARTS[mode][0]: sorted(images), PARTS[mode][1]: sorted(new)},
            "images": dict(sorted({**images, **new}.items()))}


def subset(gt: dict, names: list[str]) -> dict:
    return {**gt, "images": {k: gt["images"][k] for k in names}}


def scores(preds_by_run: dict, thr: dict, gt: dict) -> dict:
    """Per seed and mean over seeds (95% image bootstrap, the same draws for every seed), on all photos and on each part."""
    per_seed = []
    for rid, preds in preds_by_run.items():
        row = {"run_id": rid, "threshold": thr[rid], "all": ec.score(preds, gt, thr[rid])}
        row |= {p: ec.score(preds, subset(gt, names), thr[rid]) for p, names in gt["parts"].items()}
        per_seed.append(row)
    mean = {}
    for part, g in [("all", gt)] + [(p, subset(gt, n)) for p, n in gt["parts"].items()]:
        recs = {rid: ec.per_image_records(preds, g, False) for rid, preds in preds_by_run.items()}
        key = "all" if part == "all" else part
        mean[part] = seed_mean_ci(recs, thr) | {"ap50_mean": round(float(np.mean([r[key]["ap50"] for r in per_seed])), 4)}
    return {"per_seed": per_seed, "mean": mean}


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--approval")
    g.add_argument("--rehearse", action="store_true")
    a = ap.parse_args()
    mode = "rehearsal" if a.rehearse else "test"
    final_path = FINAL_A8 if FINAL_A8.exists() or not a.rehearse else PROPOSED
    final = json.loads(final_path.read_text(encoding="utf-8"))
    d3x = json.loads(ec.FINAL.read_text(encoding="utf-8"))
    check(final, d3x)
    out = OUT[mode]
    if mode == "test":
        require_approval(a.approval)
        if out.exists():
            sys.exit(f"{out} exists: the A8 test has already been run once")
    elif out.exists():
        shutil.rmtree(out)                                     # rehearsal output only (made by this script)
    gt = ground_truth(mode, a.approval)
    out.mkdir(parents=True)
    old_part, new_part = PARTS[mode]
    inf = final["inference"]
    e_preds, e_thr = {}, {}
    for s in final["seeds"]:
        e_preds[s["run_id"]] = da.predict_files(str(V2 / s["weights"]), gt, inf["mode"], inf["imgsz"], inf["device"],
                                                out / f"{s['run_id']}_whole.preds.json")
        e_thr[s["run_id"]] = s["det_val30_threshold"]
        print(f"[E3x predicted] {s['run_id']}", flush=True)
    d_preds, d_thr = {}, {}
    for s in d3x["seeds"]:
        saved = json.loads((D3X_SAVED[mode] / f"{s['run_id']}_whole.preds.json").read_text(encoding="utf-8"))
        if set(gt["parts"][old_part]) - set(saved["images"]):
            sys.exit(f"{s['run_id']}: saved predictions do not cover the {old_part} photos")
        new = da.predict_files(str(V2 / s["weights"]), subset(gt, gt["parts"][new_part]), d3x["inference"]["mode"],
                               d3x["inference"]["imgsz"], d3x["inference"]["device"], out / f"{s['run_id']}_new.preds.json")
        d_preds[s["run_id"]] = {**new, "split": gt["split"], "saved_part_from": D3X_SAVED[mode].relative_to(V2).as_posix(),
                                "images": dict(sorted({**{k: saved["images"][k] for k in gt["parts"][old_part]}, **new["images"]}.items()))}
        d_thr[s["run_id"]] = s["det_val_threshold"]
        print(f"[D3x predicted, new photos] {s['run_id']}", flush=True)
    e, d = scores(e_preds, e_thr, gt), scores(d_preds, d_thr, gt)
    target = final["success_target_recall"]
    res = {"mode": mode, "split": gt["split"], "finished_at": datetime.now().isoformat(timespec="seconds"),
           "final_detector": final_path.name, "config_hash": config_hash(final_path),
           "n_images": {"all": len(gt["images"]), **{p: len(n) for p, n in gt["parts"].items()}},
           "n_gt_weighted": round(sum(sum(len(b) for b in x["boxes"].values()) / len(x["boxes"]) for x in gt["images"].values()), 2),
           "E3x": e, "D3x": d, "success_target_recall": target, "target_met": bool(e["mean"]["all"]["recall"]["mean"] >= target)}
    (out / "result.json").write_text(json.dumps(res, indent=1), encoding="utf-8")
    for name, r in (("E3x", e), ("D3x", d)):
        m = r["mean"]
        print(f"{name}: recall all {m['all']['recall']}, {old_part} {m[old_part]['recall']['mean']}, {new_part} {m[new_part]['recall']['mean']}")
    print(f"target recall >= {target}: {'met' if res['target_met'] else 'NOT met'} | written: {out / 'result.json'}")


if __name__ == "__main__":
    main()
