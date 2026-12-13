"""
eval_coralnet.py -- score the V2 detector on the researchers' CoralNet boxes (data/Detector-Boxing), as pre-registered
(ops/configs/preregistration_v2.json, FROZEN 2026-10-17).

  build the ground truth (det_val; det_test only with the approval phrase):
    & $env:THESIS_PY ops/tools/eval_coralnet.py gt --split det_val
  every finished, non-pilot run x inference mode on det_val (GPU; used on Colab):
    python ops/tools/eval_coralnet.py sweep --modes whole tiled --device 0
  one run (any machine):
    python ops/tools/eval_coralnet.py predict --weights runs/detector/<rid>/weights/best.pt --mode tiled --out preds.json
    python ops/tools/eval_coralnet.py score --preds preds.json --choose-conf

Scoring (frozen): one-to-one greedy matching in order of confidence at IoU >= 0.5; recall / precision / F1 at the operating
threshold = the threshold that maximises pooled F1 on det_val (applied unchanged to det_test); AP50 with all-point interpolation;
95% image-bootstrap CI (2,000 resamples, seed 0); 'protocol' variant drops GT boxes and detections narrower than 1% of the image width.
Inference: 'whole' = one pass on the whole image at the training size; 'tiled' = overlapping 640 px tiles (20% overlap) plus the
whole-image pass, merged by class-agnostic NMS at IoU 0.5 (in-house slicing, no SAHI dependency).
det_test (G1): the GT file is only built, and only scored, with --approval "APPROVE V2 TEST <config_hash>", where config_hash is
sha256(ops/configs/final_detector.json)[:10]. Nothing else counts.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import sys
from pathlib import Path

import numpy as np

V2 = Path(__file__).resolve().parents[2]
PKG = V2 / "data" / "Detector-Boxing"
EVAL = PKG / "eval"
RESULTS = V2 / "ops" / "results"
FINAL = V2 / "ops" / "configs" / "final_detector.json"
IOU_MATCH = 0.5
MIN_W_FRAC = 0.01
N_BOOT = 2000


# ------------------------------------------------------------------------------------------------------------- G1 guard
def config_hash() -> str | None:
    return hashlib.sha256(FINAL.read_bytes()).hexdigest()[:10] if FINAL.exists() else None


def require_test_approval(approval: str | None) -> None:
    h = config_hash()
    if h is None:
        sys.exit("det_test is locked: ops/configs/final_detector.json does not exist yet (freeze the final configuration first, G7)")
    if approval != f"APPROVE V2 TEST {h}":
        sys.exit(f"det_test is locked (G1): Rai must type exactly  APPROVE V2 TEST {h}")


# ------------------------------------------------------------------------------------------------------------- ground truth
def build_gt(split: str, approval: str | None = None) -> Path:
    """CVAT COCO exports (labels/A, labels/B) -> eval/<split>_gt.json with xyxy boxes per image and per boxer."""
    import pandas as pd
    if split == "det_test":
        require_test_approval(approval)
    sel = pd.read_csv(PKG / "selection.csv")
    sel["key"] = (sel["db_id"] + "_" + sel["basename"]).str.lower()
    want = sel[sel["det_split"] == split].set_index("key")
    out = {"split": split, "iou_match": IOU_MATCH, "images": {}}
    for boxer in ("A", "B"):
        coco = json.loads((PKG / "labels" / boxer / "instances_default.json").read_text(encoding="utf-8"))
        ims = {i["id"]: i for i in coco["images"]}
        boxes: dict[str, list] = {}
        for i in coco["images"]:
            if i["file_name"].lower() in want.index:
                boxes.setdefault(i["file_name"].lower(), [])
        for a in coco["annotations"]:
            if a.get("attributes", {}).get("rotation", 0):
                sys.exit(f"rotated box in {boxer}: not supported")
            k = ims[a["image_id"]]["file_name"].lower()
            if k in want.index:
                x, y, w, h = a["bbox"]
                boxes[k].append([x, y, x + w, y + h])
        for k, b in boxes.items():
            r = want.loc[k]
            name = f"{r['db_id']}_{r['basename']}"
            im = next(i for i in coco["images"] if i["file_name"].lower() == k)
            e = out["images"].setdefault(name, {"width": im["width"], "height": im["height"], "assigned": r["boxer"], "boxes": {}})
            e["boxes"][boxer] = b
    missing = [f"{r.db_id}_{r.basename}" for r in want.reset_index().itertuples() if f"{r.db_id}_{r.basename}" not in out["images"]]
    if missing:
        sys.exit(f"no boxes exported for {missing}")
    for name, e in out["images"].items():
        need = set(e["assigned"].split("+"))
        if set(e["boxes"]) != need:
            sys.exit(f"{name}: boxed by {sorted(e['boxes'])}, assigned to {sorted(need)}")
    EVAL.mkdir(parents=True, exist_ok=True)
    p = EVAL / f"{split}_gt.json"
    p.write_text(json.dumps(out, indent=1), encoding="utf-8")
    n = sum(len(b) for e in out["images"].values() for b in e["boxes"].values())
    print(f"{p}: {len(out['images'])} images, {n} boxes")
    return p


def load_gt(path: Path, approval: str | None = None) -> dict:
    gt = json.loads(Path(path).read_text(encoding="utf-8"))
    if gt["split"] != "det_val":
        require_test_approval(approval)
    return gt


# ------------------------------------------------------------------------------------------------------------- geometry
def iou_matrix(a: np.ndarray, b: np.ndarray) -> np.ndarray:
    a, b = np.asarray(a, float).reshape(-1, 4), np.asarray(b, float).reshape(-1, 4)
    x1 = np.maximum(a[:, None, 0], b[None, :, 0]); y1 = np.maximum(a[:, None, 1], b[None, :, 1])
    x2 = np.minimum(a[:, None, 2], b[None, :, 2]); y2 = np.minimum(a[:, None, 3], b[None, :, 3])
    inter = np.clip(x2 - x1, 0, None) * np.clip(y2 - y1, 0, None)
    area = lambda z: (z[:, 2] - z[:, 0]) * (z[:, 3] - z[:, 1])                       # noqa: E731
    union = area(a)[:, None] + area(b)[None, :] - inter
    return np.where(union > 0, inter / np.where(union > 0, union, 1), 0.0)


def match(pred_boxes, pred_conf, gt_boxes, thr: float = IOU_MATCH) -> np.ndarray:
    """Greedy one-to-one matching in order of confidence. Returns a TP flag per prediction (in the given order)."""
    pred_boxes = np.asarray(pred_boxes, float).reshape(-1, 4)
    tp = np.zeros(len(pred_boxes), bool)
    if len(pred_boxes) == 0 or len(gt_boxes) == 0:
        return tp
    ious = iou_matrix(pred_boxes, gt_boxes)
    used = np.zeros(ious.shape[1], bool)
    for i in np.argsort(-np.asarray(pred_conf, float), kind="stable"):
        cand = np.where(~used, ious[i], -1.0)
        j = int(np.argmax(cand))
        if cand[j] >= thr:
            tp[i], used[j] = True, True
    return tp


def nms(boxes: np.ndarray, conf: np.ndarray, thr: float = 0.5) -> np.ndarray:
    """Class-agnostic NMS; returns kept indices (highest confidence first)."""
    order = np.argsort(-conf, kind="stable")
    keep = []
    while len(order):
        i = order[0]
        keep.append(i)
        if len(order) == 1:
            break
        rest = order[1:]
        order = rest[iou_matrix(boxes[i:i + 1], boxes[rest])[0] < thr]
    return np.asarray(keep, int)


def tile_origins(size: int, tile: int, overlap: float) -> list[int]:
    if size <= tile:
        return [0]
    stride = max(1, int(round(tile * (1 - overlap))))
    xs = list(range(0, size - tile + 1, stride))
    if xs[-1] != size - tile:
        xs.append(size - tile)
    return xs


# ------------------------------------------------------------------------------------------------------------- inference
def predict_image(predict_fn, img: np.ndarray, mode: str, imgsz: int, tile: int = 640, overlap: float = 0.2) -> tuple:
    """predict_fn(list_of_HxWx3, imgsz) -> list of (xyxy Nx4, conf N). Returns merged (boxes, conf) in image pixels."""
    H, W = img.shape[:2]
    boxes, conf = [np.zeros((0, 4))], [np.zeros(0)]
    b, c = predict_fn([img], imgsz)[0]
    boxes.append(np.asarray(b, float).reshape(-1, 4)); conf.append(np.asarray(c, float))
    if mode == "tiled":
        origins = [(x, y) for y in tile_origins(H, tile, overlap) for x in tile_origins(W, tile, overlap)]
        crops = [img[y:y + tile, x:x + tile] for x, y in origins]
        for (x, y), (b, c) in zip(origins, predict_fn(crops, tile)):
            b = np.asarray(b, float).reshape(-1, 4) + [x, y, x, y]
            boxes.append(b); conf.append(np.asarray(c, float))
        B, C = np.concatenate(boxes), np.concatenate(conf)
        k = nms(B, C, 0.5)
        return B[k], C[k]
    elif mode != "whole":
        raise ValueError(mode)
    return np.concatenate(boxes), np.concatenate(conf)


def ultralytics_predict_fn(weights: str, device: str, conf_min: float = 0.01, augment: bool = False):
    from ultralytics import YOLO
    m = YOLO(weights)
    def fn(imgs, imgsz):
        out = []
        for i in range(0, len(imgs), 16):
            for r in m.predict(imgs[i:i + 16], imgsz=imgsz, conf=conf_min, iou=0.6, max_det=1000, device=device,
                                   augment=augment, verbose=False):
                out.append((r.boxes.xyxy.cpu().numpy(), r.boxes.conf.cpu().numpy()))
        return out
    return fn


def predict(weights: str, gt: dict, mode: str, imgsz: int, device: str, out: Path, images_dir: Path = PKG / "images",
            augment: bool = False) -> dict:
    import cv2
    fn = ultralytics_predict_fn(weights, device, augment=augment)
    preds = {"weights": str(weights), "mode": mode, "imgsz": imgsz, "tta": augment, "tile": 640, "overlap": 0.2, "split": gt["split"],
             "images": {}}
    for name in sorted(gt["images"]):
        img = cv2.imread(str(images_dir / name))                      # BGR, as Ultralytics reads files
        if img is None:
            sys.exit(f"cannot read {images_dir / name}")
        b, c = predict_image(fn, img, mode, imgsz)
        preds["images"][name] = {"boxes": np.round(b, 2).tolist(), "conf": np.round(c, 5).tolist()}
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(preds), encoding="utf-8")
    return preds


# ------------------------------------------------------------------------------------------------------------- scoring
def per_image_records(preds: dict, gt: dict, protocol: bool) -> list[dict]:
    """One record per (image, reference boxer): conf and TP flags of every prediction, number of GT boxes."""
    recs = []
    for name, g in sorted(gt["images"].items()):
        p = preds["images"].get(name, {"boxes": [], "conf": []})
        pb, pc = np.asarray(p["boxes"], float).reshape(-1, 4), np.asarray(p["conf"], float)
        for boxer, gb in sorted(g["boxes"].items()):
            gb = np.asarray(gb, float).reshape(-1, 4)
            pbx, pcx = pb, pc
            if protocol:
                lim = MIN_W_FRAC * g["width"]
                gb = gb[(gb[:, 2] - gb[:, 0]) >= lim]
                keep = (pbx[:, 2] - pbx[:, 0]) >= lim
                pbx, pcx = pbx[keep], pcx[keep]
            recs.append(dict(image=name, boxer=boxer, weight=1.0 / len(g["boxes"]), conf=pcx, tp=match(pbx, pcx, gb), n_gt=len(gb)))
    return recs


def counts_at(recs: list[dict], thr: float) -> tuple[float, float, float]:
    tp = sum(r["weight"] * r["tp"][r["conf"] >= thr].sum() for r in recs)
    npred = sum(r["weight"] * (r["conf"] >= thr).sum() for r in recs)
    ngt = sum(r["weight"] * r["n_gt"] for r in recs)
    return tp, npred, ngt


def prf(tp, npred, ngt):
    rec = tp / ngt if ngt else 0.0
    prec = tp / npred if npred else 0.0
    f1 = 2 * prec * rec / (prec + rec) if prec + rec else 0.0
    return rec, prec, f1


def best_f1_threshold(recs: list[dict]) -> float:
    cands = np.unique(np.concatenate([r["conf"] for r in recs] + [np.zeros(0)]))
    best, best_t = -1.0, 1.0
    for t in cands[::-1]:                                             # high -> low: ties keep the higher threshold
        f1 = prf(*counts_at(recs, t))[2]
        if f1 > best + 1e-12:
            best, best_t = f1, float(t)
    return best_t


def ap50(recs: list[dict]) -> float:
    conf = np.concatenate([r["conf"] for r in recs] + [np.zeros(0)])
    tp = np.concatenate([r["tp"].astype(float) for r in recs] + [np.zeros(0)])
    w = np.concatenate([np.full(len(r["conf"]), r["weight"]) for r in recs] + [np.zeros(0)])
    ngt = sum(r["weight"] * r["n_gt"] for r in recs)
    if ngt == 0 or len(conf) == 0:
        return 0.0
    o = np.argsort(-conf, kind="stable")
    ctp, cfp = np.cumsum(tp[o] * w[o]), np.cumsum((1 - tp[o]) * w[o])
    rec, prec = ctp / ngt, ctp / np.maximum(ctp + cfp, 1e-12)
    mrec = np.concatenate([[0.0], rec, [rec[-1]]])
    mpre = np.concatenate([[1.0], prec, [0.0]])
    mpre = np.maximum.accumulate(mpre[::-1])[::-1]
    i = np.where(mrec[1:] != mrec[:-1])[0]
    return float(np.sum((mrec[i + 1] - mrec[i]) * mpre[i + 1]))


def bootstrap(recs: list[dict], thr: float, n: int = N_BOOT, seed: int = 0) -> dict:
    images = sorted({r["image"] for r in recs})
    by = {im: [r for r in recs if r["image"] == im] for im in images}
    rng = np.random.default_rng(seed)
    vals = []
    for _ in range(n):
        pick = rng.integers(0, len(images), len(images))
        vals.append(prf(*counts_at([r for k in pick for r in by[images[k]]], thr)))
    v = np.asarray(vals)
    lo, hi = np.percentile(v, [2.5, 97.5], axis=0)
    return {m: [round(float(lo[i]), 4), round(float(hi[i]), 4)] for i, m in enumerate(("recall", "precision", "f1"))}


def score(preds: dict, gt: dict, conf: float | None = None, protocol: bool = False) -> dict:
    recs = per_image_records(preds, gt, protocol)
    thr = best_f1_threshold(recs) if conf is None else conf
    r, p, f = prf(*counts_at(recs, thr))
    return dict(split=gt["split"], mode=preds.get("mode"), protocol=protocol, conf=round(thr, 5),
                threshold_rule="max pooled F1 on this split" if conf is None else "given (from det_val)",
                recall=round(r, 4), precision=round(p, 4), f1=round(f, 4), ap50=round(ap50(recs), 4),
                n_images=len(gt["images"]), n_gt=round(counts_at(recs, 0)[2], 2), ci95=bootstrap(recs, thr))


# ------------------------------------------------------------------------------------------------------------- sweep
def result_name(run_id: str, mode: str, infer: int, train_imgsz: int, tta: bool) -> str:
    """<run>_<mode>[_i<size> if not the training size][_tta]; the plain name is the default setting."""
    return f"{run_id}_{mode}" + (f"_i{infer}" if infer != train_imgsz else "") + ("_tta" if tta else "")


def parse_result_name(stem: str, train_imgsz: int) -> tuple[str, int, bool]:
    parts = stem.split("_")[1:]
    mode, infer, tta = parts[0], train_imgsz, False
    for x in parts[1:]:
        if x == "tta":
            tta = True
        elif x.startswith("i") and x[1:].isdigit():
            infer = int(x[1:])
    return mode, infer, tta


def sweep(modes: list[str], device: str, infer_sizes: list[int] | None = None, tta: list[bool] = (False,),
          runs: list[str] | None = None) -> Path:
    """Finished non-pilot runs (optionally only --runs) x modes x inference sizes (default: the training size) x TTA on det_val ->
    ops/results/det_val/<name>.json; then det_val_table.csv / det_val_summary.csv are rebuilt from ALL cached results."""
    import pandas as pd
    gt = load_gt(EVAL / "det_val_gt.json")
    recs = []
    for rp in sorted((RESULTS / "runs").glob("*.json")):
        rec = json.loads(rp.read_text(encoding="utf-8"))
        if rec.get("status") == "done" and not rec.get("pilot"):
            recs.append(rec)
    if not recs:
        sys.exit("no finished non-pilot runs in ops/results/runs")
    for rec in recs:
        if runs and rec["run_id"] not in runs:
            continue
        tr = rec["config"]["train"]["imgsz"]
        for mode in modes:
            for infer in (infer_sizes or [tr]):
                for aug in tta:
                    out = RESULTS / "det_val" / (result_name(rec["run_id"], mode, infer, tr, aug) + ".json")
                    if out.exists():
                        continue
                    w = V2 / rec["best_weights"] if not Path(rec["best_weights"]).is_absolute() else Path(rec["best_weights"])
                    pr = predict(str(w), gt, mode, infer, device, out.with_suffix(".preds.json"), augment=aug)
                    out.write_text(json.dumps(dict(score=score(pr, gt), protocol=score(pr, gt, protocol=True)), indent=1), encoding="utf-8")
                    print(f"[scored] {out.name}")
    rows = []
    for rec in recs:
        tr = rec["config"]["train"]["imgsz"]
        for f in sorted((RESULTS / "det_val").glob(f"{rec['run_id']}_*.json")):
            if f.name.endswith(".preds.json"):
                continue
            s = json.loads(f.read_text(encoding="utf-8"))
            mode, infer, aug = parse_result_name(f.stem, tr)
            rows.append(dict(run_id=rec["run_id"], config_name=rec["config_name"], model=rec["config"]["model"], data=rec["data_yaml"],
                             imgsz=tr, infer_imgsz=infer,
                             tta=aug, seed=rec["seed"], machine=rec["machine"], mode=mode, conf=s["score"]["conf"],
                             recall=s["score"]["recall"], precision=s["score"]["precision"], f1=s["score"]["f1"], ap50=s["score"]["ap50"],
                             recall_protocol=s["protocol"]["recall"], quadrat_val_mAP50=rec["val_mAP50"]))
    df = pd.DataFrame(rows)
    p = RESULTS / "det_val_table.csv"
    df.to_csv(p, index=False)
    g = df.groupby(["model", "data", "imgsz", "mode", "infer_imgsz", "tta"]).agg(       # model: yolov8s vs yolov8m (A4)
        n_seeds=("seed", "nunique"), recall_mean=("recall", "mean"), recall_sd=("recall", "std"), precision_mean=("precision", "mean"),
        f1_mean=("f1", "mean"), ap50_mean=("ap50", "mean"), quadrat_val_mAP50=("quadrat_val_mAP50", "mean")).round(4)
    g.to_csv(RESULTS / "det_val_summary.csv")
    print(g.to_string())
    return p


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    a = sub.add_parser("gt"); a.add_argument("--split", choices=["det_val", "det_test"], required=True); a.add_argument("--approval")
    a = sub.add_parser("predict"); a.add_argument("--weights", required=True); a.add_argument("--gt", type=Path, default=EVAL / "det_val_gt.json")
    a.add_argument("--mode", choices=["whole", "tiled"], required=True); a.add_argument("--imgsz", type=int, default=640)
    a.add_argument("--device", default="0"); a.add_argument("--out", type=Path, required=True); a.add_argument("--approval")
    a = sub.add_parser("score"); a.add_argument("--preds", type=Path, required=True); a.add_argument("--gt", type=Path, default=EVAL / "det_val_gt.json")
    a.add_argument("--conf", type=float, help="fixed threshold (from det_val); default: choose the max-F1 threshold (det_val only)")
    a.add_argument("--approval")
    a = sub.add_parser("sweep"); a.add_argument("--modes", nargs="+", default=["whole", "tiled"]); a.add_argument("--device", default="0")
    a.add_argument("--infer-sizes", type=int, nargs="+", help="inference sizes (default: each run's training size)")
    a.add_argument("--tta", choices=["off", "on", "both"], default="off"); a.add_argument("--runs", nargs="+", help="only these run_ids")
    a = sub.add_parser("hash")
    a = ap.parse_args()
    if a.cmd == "gt":
        build_gt(a.split, a.approval)
    elif a.cmd == "predict":
        predict(a.weights, load_gt(a.gt, a.approval), a.mode, a.imgsz, a.device, a.out)
    elif a.cmd == "score":
        gt = load_gt(a.gt, a.approval)
        if gt["split"] != "det_val" and a.conf is None:
            sys.exit("on det_test the threshold must be given (--conf, chosen on det_val)")
        preds = json.loads(a.preds.read_text(encoding="utf-8"))
        print(json.dumps(dict(score=score(preds, gt, a.conf), protocol=score(preds, gt, a.conf, protocol=True)), indent=1))
    elif a.cmd == "sweep":
        sweep(a.modes, a.device, a.infer_sizes, {"off": (False,), "on": (True,), "both": (False, True)}[a.tta], a.runs)
    elif a.cmd == "hash":
        print(config_hash() or "ops/configs/final_detector.json not written yet")


if __name__ == "__main__":
    main()
