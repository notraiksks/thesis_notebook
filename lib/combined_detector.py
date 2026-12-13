"""
combined_detector.py -- E3x combined: the 3 frozen A8 detectors (E3x seeds, final_detector_a8.json) combined into one detector
(Rai, 2026-11-03: "Let's adopt that workflow in our A8", ops/LOG.md V2-0221). Developed and scored in the exploration branch
(EX-0021..EX-0024), ported here; the branch was deleted afterwards at Rai's request.

E3x combined: each photo goes through the 3 detectors (whole photo, 1,280 px, CPU, exactly as eval_coralnet.predict); boxes of the 3 are taken
from high to low confidence and each joins the first group whose current box overlaps it with IoU >= 0.50 (the group box is the
confidence-weighted mean of its members); a group's score = its highest member confidence x min(detectors that found it, 3) / 3; a
group is kept only if all 3 detectors found it, and reported if its score >= the threshold. Threshold = highest pooled recall with
precision >= 0.67 on the 30 det_val30 photos.

  & $env:THESIS_PY ops/tools/combined_detector.py run --images <file|folder> ... --out <file.json>
  & $env:THESIS_PY ops/tools/combined_detector.py check [--from-scratch]
        det_val30 only (no test labels are read here, G1): recompute the threshold from the saved det_val30 predictions and compare
        with the config; --from-scratch also re-runs the 3 detectors on the 30 photos (~4 min, laptop CPU) and compares.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import sys
import time
from datetime import datetime
from pathlib import Path

import numpy as np

V2 = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(Path(__file__).resolve().parent))
import eval_coralnet as ec  # noqa: E402

CFG = V2 / "ops" / "configs" / "final_detector_e3x_combined.json"
VAL_PREDS = V2 / "ops" / "results" / "rehearsal_det_val30_a8"          # saved CPU predictions of the 3 seeds on det_val30
OUT = V2 / "ops" / "results" / "detector_e3x_combined"
EXT = {".jpg", ".jpeg", ".png"}


def sha256(p: Path) -> str:
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


# ------------------------------------------------------------------------------------------------------------- combining
def combine(img_preds: list[dict], box_iou: float = 0.50, min_detectors: int = 3, n: int = 3) -> dict:
    """img_preds: one {"boxes", "conf"} per detector for one photo. Returns the groups that min_detectors detectors found."""
    parts = [(np.asarray(p["boxes"], float).reshape(-1, 4), np.asarray(p["conf"], float)) for p in img_preds]
    Bx = np.concatenate([b for b, _ in parts]); C = np.concatenate([c for _, c in parts])
    M = np.concatenate([np.full(len(c), m) for m, (_, c) in enumerate(parts)])
    if not len(C):
        return {"boxes": [], "conf": []}
    cb = np.zeros((len(C), 4)); ws = np.zeros((len(C), 4)); wsum = np.zeros(len(C)); members = [[] for _ in range(len(C))]
    k = 0
    for i in np.argsort(-C, kind="stable"):
        b, c = Bx[i], C[i]; j = -1
        if k:
            q = cb[:k]
            iw = np.clip(np.minimum(q[:, 2], b[2]) - np.maximum(q[:, 0], b[0]), 0, None)
            ih = np.clip(np.minimum(q[:, 3], b[3]) - np.maximum(q[:, 1], b[1]), 0, None)
            inter = iw * ih
            union = (q[:, 2] - q[:, 0]) * (q[:, 3] - q[:, 1]) + (b[2] - b[0]) * (b[3] - b[1]) - inter
            hit = np.nonzero(np.divide(inter, union, out=np.zeros_like(inter), where=union > 0) >= box_iou)[0]
            j = int(hit[0]) if len(hit) else -1
        if j < 0:
            j = k; k += 1
        ws[j] += b * c; wsum[j] += c; members[j].append(i)
        cb[j] = ws[j] / wsum[j] if len(members[j]) > 1 else b
    boxes, conf = [], []
    for j in range(k):
        found_by = len(set(M[members[j]].tolist()))
        if found_by >= min_detectors:
            boxes.append(cb[j].tolist()); conf.append(float(C[members[j]].max() * min(found_by, n) / n))
    return {"boxes": boxes, "conf": conf}


def combine_all(preds_by_detector: list[dict], names, box_iou: float = 0.50, min_detectors: int = 3) -> dict:
    empty = {"boxes": [], "conf": []}
    return {"mode": "whole", "images": {k: combine([p["images"].get(k, empty) for p in preds_by_detector], box_iou, min_detectors)
                                        for k in names}}


# ------------------------------------------------------------------------------------------------------------- threshold
class Counts:
    """Per-photo weighted TP / predictions / GT at every candidate threshold (frozen eval_coralnet matching and weighting)."""

    def __init__(self, preds: dict, gt: dict):
        recs = ec.per_image_records(preds, gt, False)
        self.names = sorted(gt["images"])
        self.c = np.unique(np.concatenate([r["conf"] for r in recs] + [np.zeros(1)]))[::-1]
        self.tp, self.np_, self.ng = np.zeros((len(self.names), len(self.c))), np.zeros((len(self.names), len(self.c))), np.zeros(len(self.names))
        idx = {k: i for i, k in enumerate(self.names)}
        for r in recs:
            i = idx[r["image"]]; o = np.argsort(-r["conf"], kind="stable")
            k = np.searchsorted(-r["conf"][o], -self.c, side="right")
            ctp = np.concatenate([[0.0], np.cumsum(r["tp"][o].astype(float))])
            self.tp[i] += r["weight"] * ctp[k]; self.np_[i] += r["weight"] * k; self.ng[i] += r["weight"] * r["n_gt"]

    def pick(self, rows: np.ndarray, floor: float) -> float:
        """Highest pooled recall with precision >= floor over the given photos (ties: the higher threshold)."""
        tp, npd, ng = self.tp[rows].sum(0), self.np_[rows].sum(0), self.ng[rows].sum()
        rec = tp / ng; prec = np.divide(tp, npd, out=np.zeros_like(tp), where=npd > 0)
        ok = prec >= floor
        return float(self.c[int(np.argmax(np.where(ok, rec, -1.0)))]) if ok.any() else 1.0

    def at(self, i: int, thr: float) -> np.ndarray:
        j = int(np.searchsorted(-self.c, -thr, side="right")) - 1
        return np.array([self.tp[i, j], self.np_[i, j], self.ng[i]])


def rpf(rows: np.ndarray) -> list[float]:
    tp, npd, ng = np.asarray(rows).reshape(-1, 3).sum(0)
    r = tp / ng; p = tp / npd if npd else 0.0
    return [round(float(x), 4) for x in (r, p, 2 * p * r / (p + r) if p + r else 0.0)]


def threshold_and_loo(combined: dict, gt: dict, floor: float) -> dict:
    t = Counts(combined, gt); allv = np.arange(len(t.names))
    thr = t.pick(allv, floor)
    loo = np.array([t.at(i, t.pick(allv[allv != i], floor)) for i in allv])
    return {"threshold": thr, "pooled_RPF1": rpf(np.array([t.at(i, thr) for i in allv])), "leave_one_photo_out_RPF1": rpf(loo)}


# ------------------------------------------------------------------------------------------------------------- the detector
class CombinedDetector:
    def __init__(self, cfg_path: Path = CFG):
        self.cfg = json.loads(Path(cfg_path).read_text(encoding="utf-8"))
        inf, c = self.cfg["inference"], self.cfg["combine"]
        assert (inf["mode"], inf["imgsz"], inf["tta"], c["confidence"]) == ("whole", 1280, False, "max")
        self.fns = []
        for d in self.cfg["detectors"]:
            w = V2 / d["weights"]
            if sha256(w) != d["weights_sha256"]:
                sys.exit(f"{w}: sha256 differs from {cfg_path.name}")
            self.fns.append(ec.ultralytics_predict_fn(str(w), inf["device"]))
        self.box_iou, self.min_detectors, self.thr = c["box_iou"], c["min_detectors"], self.cfg["threshold"]

    def raw(self, img) -> list[dict]:
        out = []
        for fn in self.fns:
            b, c = ec.predict_image(fn, img, "whole", 1280)
            out.append({"boxes": np.round(b, 2).tolist(), "conf": np.round(c, 5).tolist()})   # as eval_coralnet.predict saves them
        return out

    def photo(self, path: Path) -> dict:
        import cv2
        img = cv2.imread(str(path))                                    # BGR, as eval_coralnet.predict
        if img is None:
            sys.exit(f"cannot read {path}")
        raw = self.raw(img)
        g = combine(raw, self.box_iou, self.min_detectors)
        keep = [i for i, c in enumerate(g["conf"]) if c >= self.thr]
        return {"raw": raw, "all": g, "boxes": [g["boxes"][i] for i in keep], "conf": [g["conf"][i] for i in keep]}


def run(images: list[str], out: Path) -> None:
    files = []
    for p in map(Path, images):
        files += sorted(q for q in p.rglob("*") if q.suffix.lower() in EXT) if p.is_dir() else [p]
    if not files:
        sys.exit("no images")
    det = CombinedDetector(); t0 = time.time(); res = {}
    for k, f in enumerate(files, 1):
        r = det.photo(f)
        res[str(f)] = {"boxes": r["boxes"], "conf": r["conf"]}
        print(f"[{k}/{len(files)}] {f.name}: {len(r['boxes'])} corals, {(time.time() - t0) / 60:.1f} min", flush=True)
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps({"config": CFG.relative_to(V2).as_posix(), "config_sha256": sha256(CFG), "threshold": det.thr,
                               "box_format": "x1 y1 x2 y2, image pixels", "images": res}, indent=1), encoding="utf-8")
    print("->", out)


def check(from_scratch: bool) -> dict:
    cfg = json.loads(CFG.read_text(encoding="utf-8")); c = cfg["combine"]
    gt = ec.load_gt(ec.EVAL / "det_val30_gt.json")                     # det_val only (load_gt refuses test splits without approval)
    assert gt["split"] == "det_val" and len(gt["images"]) == 30
    saved = [json.loads((VAL_PREDS / f"{d['run_id']}_whole.preds.json").read_text(encoding="utf-8")) for d in cfg["detectors"]]
    s = threshold_and_loo(combine_all(saved, gt["images"], c["box_iou"], c["min_detectors"]), gt, cfg["threshold_floor"])
    res = {"made_at": datetime.now().isoformat(timespec="seconds"), "config_sha256": sha256(CFG), "from_saved_predictions": s,
           "threshold_equals_config": abs(s["threshold"] - cfg["threshold"]) < 1e-9,
           "val_equals_config": s["leave_one_photo_out_RPF1"] == cfg["evidence"]["det_val30"]["leave_one_photo_out_RPF1"]}
    if from_scratch:
        det = CombinedDetector(); t0 = time.time(); diff = {"boxes_max_abs": 0.0, "conf_max_abs": 0.0, "count_mismatch": 0}
        fresh = []
        for name, e in sorted(gt["images"].items()):
            r = det.photo(V2 / e["file"]); fresh.append((name, r))
            for k, sp in enumerate(saved):
                a, b = np.asarray(r["raw"][k]["boxes"]).reshape(-1, 4), np.asarray(sp["images"][name]["boxes"]).reshape(-1, 4)
                if len(a) != len(b):
                    diff["count_mismatch"] += 1
                elif len(a):
                    diff["boxes_max_abs"] = max(diff["boxes_max_abs"], float(np.abs(a - b).max()))
                    diff["conf_max_abs"] = max(diff["conf_max_abs"], float(np.abs(np.asarray(r["raw"][k]["conf"])
                                                                                    - np.asarray(sp["images"][name]["conf"])).max()))
        f = threshold_and_loo({"mode": "whole", "images": {n: r["all"] for n, r in fresh}}, gt, cfg["threshold_floor"])
        res["from_scratch"] = {"raw_vs_saved": diff, **f, "minutes": round((time.time() - t0) / 60, 1),
                               "equal_to_saved": f == s and diff["count_mismatch"] == 0 and diff["boxes_max_abs"] == 0 and diff["conf_max_abs"] == 0}
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "check_det_val30.json").write_text(json.dumps(res, indent=1, default=lambda o: o.item()), encoding="utf-8")
    print(json.dumps(res, indent=1, default=lambda o: o.item()))
    return res


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sp = ap.add_subparsers(dest="cmd", required=True)
    r = sp.add_parser("run"); r.add_argument("--images", nargs="+", required=True); r.add_argument("--out", type=Path, required=True)
    k = sp.add_parser("check"); k.add_argument("--from-scratch", action="store_true")
    a = ap.parse_args()
    if a.cmd == "run":
        run(a.images, a.out)
    else:
        res = check(a.from_scratch)
        ok = res["threshold_equals_config"] and res["val_equals_config"] and res.get("from_scratch", {}).get("equal_to_saved", True)
        sys.exit(0 if ok else 1)


if __name__ == "__main__":
    main()
