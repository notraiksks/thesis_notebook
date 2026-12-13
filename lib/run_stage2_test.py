"""
run_stage2_test.py -- the ONE end-to-end Stage 2 test (preregistration_stage2.json "test"), driven only by ops/configs/final_stage2.json.

  rehearsal on the Stage 2 VAL split (no approval; uses batch-1 val crops' labelled boxes as the reference; proves the code path):
    & $env:THESIS_PY ops/tools/run_stage2_test.py --rehearse
  the single test run (refuses if ops/results/stage2_test/ exists):
    & $env:THESIS_PY ops/tools/run_stage2_test.py --approval "APPROVE V2 TEST <config_hash>"

Per image: frozen detector (seed 0, frozen inference + threshold) -> each labelled reference box is matched one-to-one to a detection at
IoU >= 0.5, greedy by detection confidence -> a matched detection is cropped exactly like the training crops (box + 10%, JPEG q95,
letterbox 224) -> cascade: p(OTHERS) >= the filter threshold -> OTHERS, else health argmax. Unmatched reference boxes = missed; detections
matching no reference box are counted, never scored as a class.
Metrics per cascade seed and mean over seeds (95% image-clustered bootstrap, 2,000 resamples, same draws for every seed):
  health macro-F1 over LC/PB/DC/DCA on matched boxes (5 x 5 confusion incl. OTHERS), per-class recall on matched boxes,
  end-to-end per-class recall (missed = error), filter: CORAL wrongly rejected, OTHERS rejected; whether mean macro-F1 reached 0.60.
V2-0138 (amendments A10, A14, A15): the ensemble averages softmax over the config's views ('hflip' = identity + horizontal flip, the
A5 L3; 'D8' = the 8 rotations/flips); seeds keep the identity view. Part B (A10) = the stored crops of config 'part_b' (detector boxes of
the 173 never-used photos, labelled blind), classified as they are (no matching). Reported: Part A, Part B, Part A + B pooled (the A10
pass rule: macro-F1 >= 0.60, point estimate, on the headline cascade), and the pooled score on patches whose crop long side >= 224 px
with the number below (A15; Part A: the matched detection's crop). Rehearsal: Part A on val photos, Part B = the stored val crops of the
same photos, plus their parity (same boxes, two code paths); --limit-images N for a quick code check. --device for a GPU.
V2-0142 (checkpoints, Rai: the laptop may be shut down mid-run): every finished photo (Part A) and batch of UNIT_B stored crops
(Part B) is saved at once in <run>/units/ (temp file, flushed, renamed: never half written). After a stop, the same command with
--resume keeps the saved units (same config hash, runner version, device and photo limit, else refused), recomputes the last saved
unit and refuses unless it comes out the same, then computes the rest. No score exists before every unit is done, so a resumed test
is still the one test.
"""
from __future__ import annotations

import argparse
import hashlib
import io
import json
import os
import platform
import sys
import time
from datetime import datetime
from pathlib import Path

import numpy as np
import pandas as pd
import torch
from PIL import Image
from torch import nn
from torchvision.models import resnet50

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import eval_coralnet as ec  # noqa: E402
import train_stage2 as ts  # noqa: E402
from make_stage2_crops import LIB, crop_box, detector  # noqa: E402

V2 = ec.V2
FINAL = V2 / "ops" / "configs" / "final_stage2.json"
PROPOSED = V2 / "ops" / "configs" / "final_stage2.proposed.json"
PREREG = V2 / "ops" / "configs" / "preregistration_stage2.json"
FINAL_DET = V2 / "ops" / "configs" / "final_detector.json"
CLS5 = ["LC", "PB", "DC", "DCA", "OTHERS"]
HEALTH = CLS5[:4]
N_BOOT, REF = 2000, 0.60
VIEWS = {"hflip": [0, 4], "L3": [0, 4], "D8": list(range(8))}    # indices into dihedral()
MIN_SIDE = 224                                                    # A15 secondary score
UNIT_B = 32                                                       # Part B crops per checkpoint unit (V2-0142)


def dihedral(x: torch.Tensor) -> list[torch.Tensor]:
    """identity, rot90, rot180, rot270, then the same four of the horizontally flipped crop (index 4 = the A5 L3 flip)."""
    f = torch.flip(x, dims=[3])
    return [torch.rot90(x, k, dims=[2, 3]) for k in range(4)] + [torch.rot90(f, k, dims=[2, 3]) for k in range(4)]


def long_side(b, w: int, h: int) -> int:
    x1, y1, x2, y2 = crop_box(b, w, h, 0.10)
    return max(x2 - x1, y2 - y1)


def sha(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def config_hash() -> str | None:
    return sha(FINAL)[:10] if FINAL.exists() else None


def load_net(path: Path, k: int) -> nn.Module:
    m = resnet50()
    m.fc = nn.Linear(m.fc.in_features, k)
    m.load_state_dict(torch.load(path, map_location="cpu"))
    return m.eval()


def match(det_b: np.ndarray, det_c: np.ndarray, ref_b: np.ndarray) -> dict[int, int]:
    """reference index -> detection index; detections in descending confidence take their best unmatched reference at IoU >= 0.5."""
    if len(det_b) == 0 or len(ref_b) == 0:
        return {}
    iou = ec.iou_matrix(det_b, ref_b)
    out, used = {}, set()
    for d in np.argsort(-det_c, kind="stable"):
        cand = [(iou[d, g], g) for g in range(len(ref_b)) if g not in used and iou[d, g] >= ec.IOU_MATCH]
        if cand:
            g = max(cand)[1]
            used.add(g)
            out[g] = int(d)
    return out


def crop_tensor(im: Image.Image, b) -> torch.Tensor:
    """Same as the training crops: box + 10% (crop_box), JPEG q95 round trip, eval transform."""
    buf = io.BytesIO()
    im.crop(crop_box(b, *im.size, 0.10)).save(buf, format="JPEG", quality=95)
    return ts.transforms(False, 224)(Image.open(io.BytesIO(buf.getvalue())))


def scores(rows: pd.DataFrame) -> dict:
    """rows: one per reference box (image, label, pred or '' when missed)."""
    m = rows[rows.pred != ""]
    cm = pd.crosstab(pd.Categorical(m.label, CLS5), pd.Categorical(m.pred, CLS5), dropna=False)
    f1 = {}
    for c in HEALTH:
        tp = int(((m.label == c) & (m.pred == c)).sum())
        fp, fn = int(((m.label != c) & (m.pred == c)).sum()), int(((m.label == c) & (m.pred != c)).sum())
        f1[c] = 2 * tp / (2 * tp + fp + fn) if tp + fp + fn else float("nan")
    rec_m = {c: float((m[m.label == c].pred == c).mean()) if (m.label == c).any() else float("nan") for c in CLS5}
    rec_e = {c: float((rows[rows.label == c].pred == c).mean()) if (rows.label == c).any() else float("nan") for c in CLS5}
    coral = m[m.label.isin(HEALTH)]
    oth = m[m.label == "OTHERS"]
    return dict(macro_f1=float(np.nanmean([f1[c] for c in HEALTH])), f1=f1, recall_matched=rec_m, recall_end_to_end=rec_e,
                coral_rejected=float((coral.pred == "OTHERS").mean()) if len(coral) else float("nan"),
                others_rejected=float((oth.pred == "OTHERS").mean()) if len(oth) else float("nan"),
                n_ref=len(rows), n_matched=len(m), confusion=cm.values.tolist())


def boot(per_seed: dict[int, pd.DataFrame], n: int = N_BOOT, seed: int = 0) -> dict:
    images = sorted(next(iter(per_seed.values())).image.unique())
    groups = {s: {im: g for im, g in df.groupby("image")} for s, df in per_seed.items()}
    rng = np.random.default_rng(seed)
    vals = {"macro_f1": [], "e2e_mean_recall_health": []}
    for _ in range(n):
        pick = rng.integers(0, len(images), len(images))
        mf, er = [], []
        for s in per_seed:
            sc = scores(pd.concat([groups[s][images[k]] for k in pick if images[k] in groups[s]]))
            mf.append(sc["macro_f1"]); er.append(np.nanmean([sc["recall_end_to_end"][c] for c in HEALTH]))
        vals["macro_f1"].append(np.nanmean(mf)); vals["e2e_mean_recall_health"].append(np.nanmean(er))
    return {k: [round(float(np.nanpercentile(v, 2.5)), 4), round(float(np.nanpercentile(v, 97.5)), 4)] for k, v in vals.items()}


def reference(rehearse: bool, train_labels: str = "data/stage2-crops/batch1/labels.csv") -> tuple[pd.DataFrame, callable]:
    """(reference boxes: image, label, x1..y2[, crop_id, crop_path, crop_long_side]; image path function). Rehearsal: the val crops of
    the config's own label file (with their stored crop, the Part B analogue)."""
    if rehearse:
        lab = pd.read_csv(V2 / train_labels)
        dirs = lab.crop_dir.map(lambda c: Path(c).parent.name).unique() if "crop_dir" in lab else ["batch1"]
        crops = pd.concat([pd.read_csv(V2 / "data" / "stage2-crops" / b / "crops.csv") for b in dirs]).drop_duplicates("crop_id")
        d = lab[(lab.status == "used") & (lab.split == "val")].merge(crops[["crop_id", "x1", "y1", "x2", "y2", "cx1", "cy1", "cx2", "cy2"]],
                                                                       on="crop_id")
        cdir = d.crop_dir if "crop_dir" in d else pd.Series("data/stage2-crops/batch1/crops", index=d.index)
        d["crop_path"] = [V2 / c / f"{i}.jpg" for c, i in zip(cdir, d.crop_id)]
        d["crop_long_side"] = np.maximum(d.cx2 - d.cx1, d.cy2 - d.cy1)
        return d[["image", "label", "x1", "y1", "x2", "y2", "crop_id", "crop_path", "crop_long_side"]], lambda name: LIB / name
    d = pd.read_csv(V2 / "data" / "stage2-crops" / "test" / "labels.csv")
    if d.label.eq("UNSURE").any():
        sys.exit("UNSURE in the test answer key")
    return d[["image", "label", "x1", "y1", "x2", "y2"]], lambda name: V2 / "data" / "Detector-Boxing" / "images" / name


def part_b(cfg: dict) -> pd.DataFrame:
    """A10 Part B: stored crops (crop_id, image, label, crop_path, crop_long_side). Checked before anything runs (review V2-0139): labels
    in CLS5 (UNSURE was excluded at import), unique crop_ids, every crop file present with the sha256 recorded in crops.csv."""
    pb = cfg["part_b"]
    lab = pd.read_csv(V2 / pb["labels"], dtype=str, keep_default_na=False)
    crops = pd.read_csv(V2 / pb["crops_csv"], dtype={"crop_id": str, "sha256": str})
    used = lab[lab.status == "used"]
    if used.crop_id.duplicated().any():
        sys.exit("Part B: duplicate crop_id among the used rows")
    if not used.label.isin(CLS5).all():
        sys.exit("Part B: UNSURE, empty or unknown label among the used rows")
    d = used.merge(crops[["crop_id", "cx1", "cy1", "cx2", "cy2", "sha256"]], on="crop_id", how="inner", validate="one_to_one")
    if len(d) != len(used):
        sys.exit(f"Part B: {len(used) - len(d)} used crops are not in crops.csv")
    d["crop_path"] = [V2 / pb["crops_dir"] / f"{c}.jpg" for c in d.crop_id]
    bad = [c for c, p, h in zip(d.crop_id, d.crop_path, d.sha256) if not p.exists() or sha(p) != h]
    if bad:
        sys.exit(f"Part B: {len(bad)} crop files missing or changed since they were made, e.g. {bad[:3]}")
    d["crop_long_side"] = np.maximum(d.cx2.astype(float) - d.cx1.astype(float), d.cy2.astype(float) - d.cy1.astype(float))
    return d[["crop_id", "image", "label", "crop_path", "crop_long_side"]]


def classify(nets: dict, views: list[int] | None, x: torch.Tensor, dev: torch.device) -> tuple[dict, tuple | None]:
    """per seed (identity view): {seed: (p_OTHERS, health softmax)}; ensemble: mean over seeds x views, or None."""
    need = sorted({0} | set(views or []))
    per, ens = {}, []
    x = x.to(dev)
    vs = dihedral(x)
    for s, (fnet, hnet, _) in nets.items():
        pf = {i: torch.softmax(fnet(vs[i]), 1).cpu().numpy() for i in need}
        ph = {i: torch.softmax(hnet(vs[i]), 1).cpu().numpy() for i in need}
        per[s] = (pf[0][:, 1], ph[0])
        if views:
            ens.append((np.mean([pf[i] for i in views], 0)[:, 1], np.mean([ph[i] for i in views], 0)))
    return per, ((np.mean([e[0] for e in ens], 0), np.mean([e[1] for e in ens], 0)) if views else None)


def block(per_seed: dict[int, pd.DataFrame], ens: pd.DataFrame | None) -> dict:
    """scores per seed, their mean (+ bootstrap), and the ensemble (+ bootstrap) of one set of rows."""
    sc = {s: scores(df) for s, df in per_seed.items()}
    mf = [v["macro_f1"] for v in sc.values()]
    out = dict(per_seed={str(s): v for s, v in sc.items()},
               mean=dict(macro_f1=round(float(np.mean(mf)), 4), macro_f1_sd=round(float(np.std(mf, ddof=1)), 4) if len(mf) > 1 else None,
                         e2e_mean_recall_health=round(float(np.mean([np.nanmean([v["recall_end_to_end"][c] for c in HEALTH])
                                                                     for v in sc.values()])), 4)),
               ci95=boot(per_seed), n_reference=len(next(iter(per_seed.values()))), n_scored=sc[min(sc)]["n_matched"])
    if ens is not None:
        es = scores(ens)
        out["ensemble"] = dict(scores=es, ci95=boot({"ens": ens}))
    return out


def checks(cfg: dict, cfg_path: Path) -> None:
    """Everything the config pins must still be what it was (review V2-0139: detector and label file added)."""
    if sha(PREREG) != cfg["preregistration_stage2_sha256"]:
        sys.exit("preregistration_stage2.json changed after the freeze")
    for s in cfg["seeds"]:
        for k in ("filter", "health"):
            if sha(V2 / s[f"{k}_weights"]) != s[f"{k}_weights_sha256"]:
                sys.exit(f"{s[k + '_weights']}: sha256 differs from {cfg_path.name}")
    if sha(FINAL_DET) != cfg["final_detector_sha256"]:
        sys.exit("final_detector.json differs from the one in the Stage 2 config")
    d0 = next(x for x in json.loads(FINAL_DET.read_text(encoding="utf-8"))["seeds"] if x["seed"] == 0)
    if d0["weights_sha256"] != cfg["detector"]["weights_sha256"] or d0["det_val_threshold"] != cfg["detector"]["threshold"]:
        sys.exit("detector weights or threshold differ between final_detector.json and the Stage 2 config")
    if sha(V2 / cfg["labels"]["train"]) != cfg["labels"]["labels_sha256"]:
        sys.exit(f"{cfg['labels']['train']}: sha256 differs from {cfg_path.name}")


def read_pred(p: Path) -> pd.DataFrame:
    d = pd.read_csv(p, dtype={"image": str, "label": str, "pred": str, "part": str}, keep_default_na=False)   # '' = missed box
    d["long_side"] = pd.to_numeric(d.long_side, errors="coerce")
    return d


def evaluate(work: Path, seeds: list[int], ens: bool, rehearse: bool) -> dict:
    """All metrics from the saved prediction files (so a crash in the metrics never costs the single test: --rescore)."""
    P = {s: read_pred(work / f"predictions_seed{s}.csv") for s in seeds}
    eP = read_pred(work / "predictions_ensemble.csv") if ens else None
    A, B = {s: d[d.part == "A"] for s, d in P.items()}, {s: d[d.part == "B"] for s, d in P.items()}
    res = dict(part_a=block(A, eP[eP.part == "A"] if ens else None), part_b=block(B, eP[eP.part == "B"] if ens else None))
    res.update(per_seed=res["part_a"]["per_seed"], mean=res["part_a"]["mean"], ci95=res["part_a"]["ci95"],   # the pre-V2-0138 keys
               n_reference=res["part_a"]["n_reference"], n_matched=res["part_a"]["n_scored"])
    if rehearse:
        if ens:
            res["headline_macro_f1"] = round(res["part_a"]["ensemble"]["scores"]["macro_f1"], 4)
        return res
    big = (lambda df: df[df.long_side >= MIN_SIDE])                     # matched Part A (missed boxes have no crop) + Part B
    res["pooled"] = block(P, eP)
    res["pooled_ge224"] = block({s: big(d) for s, d in P.items()}, big(eP) if ens else None)
    res["n_lt224"] = int((P[min(P)].long_side < MIN_SIDE).sum())
    head = res["pooled"]["ensemble"]["scores"]["macro_f1"] if ens else res["pooled"]["mean"]["macro_f1"]
    res["headline_macro_f1"] = round(head, 4)
    res["a10_verdict"] = "PASS" if head >= REF else "FAIL"              # preregistration_stage2.json A10 (A5 rule on Part A + B, point estimate)
    return res


def runner_sha() -> str:
    return sha(Path(__file__).resolve())


def save_json(p: Path, obj) -> None:
    """Temp file, flushed to disk, then renamed over p: a shutdown leaves the old file or the new one, never half of one (V2-0142)."""
    tmp = p.with_name(p.name + ".tmp")
    with open(tmp, "w", encoding="utf-8") as f:
        f.write(json.dumps(obj, indent=1, default=float))
        f.flush()
        os.fsync(f.fileno())
    os.replace(tmp, p)


def save_csv(p: Path, df: pd.DataFrame) -> None:
    tmp = p.with_name(p.name + ".tmp")
    with open(tmp, "w", encoding="utf-8", newline="") as f:
        df.to_csv(f, index=False)
        f.flush()
        os.fsync(f.fileno())
    os.replace(tmp, p)


def load_json(p: Path):
    """None when the file is missing or unreadable (a unit cut off by a shutdown is simply computed again)."""
    try:
        return json.loads(p.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return None


def start_state(test: bool, resume: bool, out: Path, work: Path) -> str:
    """'fresh' or 'resume'; refuses what would run the single test twice or mix two runs (V2-0142)."""
    if test and out.exists():
        sys.exit(f"{out} exists: the Stage 2 test has already been run once")
    if resume and not (work / "run_info.json").exists():
        sys.exit(f"{work}: no stopped run to resume (run_info.json missing; on Colab a disconnect can cut off a Drive upload: tell Rai)")
    if test and work.exists() and not (work / "run_info.json").exists() and not any((work / "units").glob("*.json")):
        return "fresh"                                                  # stopped before anything was computed (review V2-0143)
    if test and work.exists() and not resume:
        sys.exit(f"{work} exists: a test run stopped before the end (no score was computed). Continue it with --resume and the same phrase: "
                 "finished photos and crop batches are kept, the rest is computed.")
    return "resume" if resume else "fresh"


def label(pf: np.ndarray, ph: np.ndarray, j: int, thr: float) -> str:
    return "OTHERS" if pf[j] >= thr else HEALTH[ph[j].argmax()]


def cascade(nets: dict, per: dict, en, ens_thr, ens_on: bool, js: list, meta: list[dict]) -> dict:
    """Rows (pred '' = missed box) and probabilities [p_OTHERS, p_LC, p_PB, p_DC, p_DCA] per seed and for the ensemble; js[k] = the row
    of the classified batch for meta[k], None when that reference box was missed."""
    def one(p, thr):
        if p is None:
            return [dict(m) for m in meta], [None] * len(meta)
        return ([dict(m, pred=label(*p, j, thr) if j is not None else "") for m, j in zip(meta, js)],
                [None if j is None else [float(p[0][j]), *(float(v) for v in p[1][j])] for j in js])
    out = dict(rows={}, probs={})
    for s, (_, _, thr) in nets.items():
        out["rows"][str(s)], out["probs"][str(s)] = one(per.get(s), thr)
    if ens_on:
        out["ens_rows"], out["ens_probs"] = one(en, ens_thr)
    return out


def unit_a(name: str, gref: pd.DataFrame, path_of, detect, nets: dict, views, ens_thr, dev, rehearse: bool) -> dict:
    """Part A, one photo: detector -> matching -> crop -> cascade (the loop body before V2-0142)."""
    p = path_of(name)
    db, dc = detect(p)
    im = Image.open(p).convert("RGB")
    mt = match(db, dc, gref[["x1", "y1", "x2", "y2"]].to_numpy(float))
    gis = list(mt)                                                  # row j of x <-> reference index gis[j]
    side = {gi: long_side(db[mt[gi]], *im.size) for gi in gis}
    per, en = classify(nets, views, torch.stack([crop_tensor(im, db[mt[gi]]) for gi in gis]), dev) if gis else ({}, None)
    row = {gi: j for j, gi in enumerate(gis)}
    meta = [dict(image=name, label=r.label, pred="", part="A", long_side=float(side[gi]) if gi in side else float("nan"))
            for gi, r in enumerate(gref.itertuples())]
    u = dict(kind="A", key=name, n_ref=len(gref), n_det=len(db), n_matched=len(mt),
             **cascade(nets, per, en, ens_thr, views is not None, [row.get(gi) for gi in range(len(gref))], meta))
    if rehearse and en is not None:
        u["parity"] = {str(gref.iloc[gi].crop_id): [float(en[0][j]), [float(v) for v in en[1][j]]] for j, gi in enumerate(gis)}
    return u


def unit_b(g: pd.DataFrame, nets: dict, views, ens_thr, dev, rehearse: bool) -> dict:
    """Part B, one batch of stored crops, classified as they are."""
    tf = ts.transforms(False, 224)
    per, en = classify(nets, views, torch.stack([tf(Image.open(q)) for q in g.crop_path]), dev)
    meta = [dict(image=r.image, label=r.label, pred="", part="B", long_side=float(r.crop_long_side)) for r in g.itertuples()]
    u = dict(kind="B", key=[str(c) for c in g.crop_id], **cascade(nets, per, en, ens_thr, views is not None, list(range(len(g))), meta))
    if rehearse and en is not None:
        u["parity"] = {str(r.crop_id): [float(en[0][j]), [float(v) for v in en[1][j]]] for j, r in enumerate(g.itertuples())}
    return u


def same_unit(u: dict, v: dict, tol: float = 1e-5) -> tuple[bool, float]:
    """(same predictions, max |probability difference|) of two computations of one unit."""
    preds = lambda x: {k: [r["pred"] for r in rs] for k, rs in x["rows"].items()} | {"ens": [r["pred"] for r in x.get("ens_rows", [])]}
    flat = lambda x: [q for ps in [*x["probs"].values(), x.get("ens_probs", [])] for p in ps if p is not None for q in p]
    a, b = flat(u), flat(v)
    if len(a) != len(b):
        return False, float("inf")
    d = float(np.max(np.abs(np.subtract(a, b)))) if a else 0.0
    return preds(u) == preds(v) and d <= tol, d


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--approval")
    g.add_argument("--rehearse", action="store_true")
    g.add_argument("--preflight", action="store_true", help="check the test inputs (files, checksums, label codes); prints counts only")
    ap.add_argument("--rescore", action="store_true", help="test only: metrics from the saved predictions of a run that stopped early")
    ap.add_argument("--resume", action="store_true", help="continue a stopped run from its saved photos / crop batches (V2-0142)")
    ap.add_argument("--limit-images", type=int, help="rehearsal only: the first N val photos (a quick code check)")
    ap.add_argument("--device", default="cpu", help="classifiers: 'cpu' or a CUDA index such as 0 (the detector always runs on the CPU)")
    a = ap.parse_args()
    if a.device != "cpu" and not a.device.isdigit():
        sys.exit("--device: 'cpu' or a bare CUDA index such as 0")
    if a.limit_images and not a.rehearse:
        sys.exit("--limit-images is for the rehearsal only")
    test = a.approval is not None
    if a.rescore and not test:
        sys.exit("--rescore is for the test only")
    if a.rescore and a.resume:
        sys.exit("--rescore or --resume, not both")
    cfg_path = FINAL if FINAL.exists() else PROPOSED
    if test:
        if not FINAL.exists():
            sys.exit("the Stage 2 test is locked: ops/configs/final_stage2.json does not exist (G7 freeze first)")
        if a.approval != f"APPROVE V2 TEST {config_hash()}":
            sys.exit(f"the Stage 2 test is locked (G1): Rai must type exactly  APPROVE V2 TEST {config_hash()}")
    cfg = json.loads(cfg_path.read_text(encoding="utf-8"))
    checks(cfg, cfg_path)
    seeds, ens = [s["seed"] for s in cfg["seeds"]], cfg.get("ensemble")
    if a.preflight:                                                     # no labels printed, no model run
        pb = part_b(cfg)
        ref, path_of = reference(False, cfg["labels"]["train"])
        missing = [n for n in ref.image.unique() if not path_of(n).exists()]
        print(json.dumps(dict(config=cfg_path.name, part_a_boxes=len(ref), part_a_photos=int(ref.image.nunique()),
                              part_a_photos_missing=missing, part_b_crops=len(pb), part_b_files="all present, sha256 as recorded",
                              part_b_lt224=int((pb.crop_long_side < MIN_SIDE).sum()), views=ens.get("views", "hflip") if ens else None,
                              checks="preregistration, classifier weights, detector, label file: OK"), indent=1))
        if missing:
            sys.exit("Part A photos missing")
        return
    out = ec.RESULTS / ("stage2_test" if test else "stage2_rehearsal_val")
    work = out.with_name(out.name + ".partial") if test else out        # the test becomes 'stage2_test' only when complete
    if a.rescore:
        if out.exists():
            sys.exit(f"{out} exists: the Stage 2 test has already been run once")
        if not all((work / f).exists() for f in ["run_info.json"] + [f"predictions_seed{s}.csv" for s in seeds]):
            sys.exit(f"{work}: no complete prediction files to rescore (a run that stopped earlier continues with --resume)")
        res = dict(json.loads((work / "run_info.json").read_text(encoding="utf-8")), rescored_at=datetime.now().isoformat(timespec="seconds"))
        res.update(evaluate(work, seeds, bool(ens), False))
        save_json(work / "result.json", res)
        work.rename(out)
        print(json.dumps({k: res[k] for k in ("split", "views", "headline_macro_f1", "a10_verdict", "n_lt224")}, indent=1, default=float))
        return
    state = start_state(test, a.resume, out, work)
    pb = part_b(cfg) if test else None                                  # Part B checked BEFORE the detector runs (review V2-0139)
    ref, path_of = reference(not test, cfg["labels"]["train"])
    if a.limit_images:
        ref = ref[ref.image.isin(sorted(ref.image.unique())[: a.limit_images])]
    if test and (missing := [n for n in ref.image.unique() if not path_of(n).exists()]):
        sys.exit(f"Part A photos missing: {missing[:3]}")
    if not test:
        pb = ref.drop_duplicates("crop_id")                             # rehearsal Part B: the stored crops of the same photos
    dev = torch.device("cpu" if a.device == "cpu" else f"cuda:{a.device}")
    views = VIEWS[ens.get("views", "hflip")] if ens else None
    ens_thr = ens["filter_threshold_p_others"] if ens else None
    units = work / "units"                                              # one file per finished photo / crop batch (V2-0142)
    now = datetime.now().isoformat(timespec="seconds")
    ident = dict(rehearsal=not test, config=cfg_path.name, config_hash=config_hash(), views=ens.get("views", "hflip") if ens else None,
                 classifier_device=str(dev), detector_device="cpu", runner_sha256=runner_sha(), unit_b=UNIT_B,
                 limit_images=a.limit_images, torch=torch.__version__,
                 device_name=torch.cuda.get_device_name(dev) if dev.type == "cuda" else "cpu",
                 answer_keys_sha256=[sha(V2 / cfg["test_labels"]), sha(V2 / cfg["part_b"]["labels"]),     # hashed, never shown
                                     sha(V2 / cfg["part_b"]["crops_csv"])] if test else None)
    if state == "resume":
        info = load_json(work / "run_info.json")
        if info is None:
            sys.exit(f"{work}/run_info.json is unreadable (on Colab a disconnect can cut off a Drive upload): not resumed, tell Rai")
        if any(info.get(k) != v for k, v in ident.items()):
            sys.exit(f"{work}: the stopped run used another configuration, runner version, device or photo limit; not resumed "
                     f"(stopped run: {json.dumps({k: (info or {}).get(k) for k in ident})})")
        info["resumed_at"] = info.get("resumed_at", []) + [now]
    else:
        if not test and units.exists():                                 # an old rehearsal's units (generated files, never test data)
            for f in units.iterdir():
                f.unlink()
        info = dict(split="stage2_val (rehearsal)" if not test else "Stage 2 test: Part A det_test (20 images) + Part B (A10)",
                    started_at=now, resumed_at=[], cpu=platform.processor() or platform.machine(), **ident)
    units.mkdir(parents=True, exist_ok=True)
    save_json(work / "run_info.json", info)
    _, detect = detector(0, "cpu")                                      # the det_val threshold was set on CPU (final_detector.json why_cpu)
    nets = {s["seed"]: (load_net(V2 / s["filter_weights"], 2).to(dev), load_net(V2 / s["health_weights"], 4).to(dev),
                        s["filter_threshold_p_others"]) for s in cfg["seeds"]}
    plan = ([("A", i, name, gr) for i, (name, gr) in enumerate(ref.groupby("image"))] +
            [("B", i, None, pb.iloc[k:k + UNIT_B]) for i, k in enumerate(range(0, len(pb), UNIT_B))])
    key = lambda kind, name, gr: name if kind == "A" else [str(c) for c in gr.crop_id]
    path = lambda kind, i: units / f"{kind}_{i:03d}.json"

    def compute(kind, name, gr):
        return (unit_a(name, gr, path_of, detect, nets, views, ens_thr, dev, not test) if kind == "A"
                else unit_b(gr, nets, views, ens_thr, dev, not test))

    done = {}
    with torch.no_grad():
        if state == "resume":
            for kind, i, name, gr in plan:
                u = load_json(path(kind, i))
                if u is not None and u.get("key") == key(kind, name, gr):
                    done[(kind, i)] = u
            for k in "AB":                                              # this machine must give the same answer before mixing:
                last = [p for p in plan if p[0] == k and (p[0], p[1]) in done][-1:]     # the last saved photo and crop batch
                for kind, i, name, gr in last:
                    ok, d = same_unit(done[(kind, i)], compute(kind, name, gr))
                    if not ok:
                        sys.exit(f"resume refused: {path(kind, i).name} recomputed differently (max prob diff {d:.2e}); nothing changed, "
                                 "tell Rai")
                    print(f"resume: {path(kind, i).name} recomputed: same predictions (max prob diff {d:.1e})", flush=True)
            print(f"resume: {len(done)}/{len(plan)} units kept", flush=True)
        t0, n_new, left = time.time(), 0, sum(len(gr) for kind, i, _, gr in plan if (kind, i) not in done)
        for kind, i, name, gr in plan:
            if (kind, i) in done:
                continue
            u = compute(kind, name, gr)
            save_json(path(kind, i), u)
            done[(kind, i)] = u
            n_new, left = n_new + len(gr), left - len(gr)
            el = time.time() - t0
            what = (f"{name}: {u['n_ref']} reference boxes, {u['n_det']} detections, {u['n_matched']} matched" if kind == "A"
                    else f"Part B crops {i * UNIT_B + 1}-{i * UNIT_B + len(gr)} of {len(pb)}")
            print(f"[{len(done)}/{len(plan)}] {what} | {el / 60:.1f} min, ~{el / n_new * left / 60:.0f} min left (+ scoring)", flush=True)
    ordered = [done[(kind, i)] for kind, i, _, _ in plan]
    for s in nets:
        save_csv(work / f"predictions_seed{s}.csv", pd.DataFrame([r for u in ordered for r in u["rows"][str(s)]]))
    if ens:
        save_csv(work / "predictions_ensemble.csv", pd.DataFrame([r for u in ordered for r in u["ens_rows"]]))
    print("predictions saved; scoring (bootstrap) ...", flush=True)
    res = dict(info, finished_at=datetime.now().isoformat(timespec="seconds"),
               n_unmatched_detections=sum(u["n_det"] - u["n_matched"] for u in ordered if u["kind"] == "A"))
    res.update(evaluate(work, seeds, bool(ens), not test))
    keys = ["split", "views", "n_reference", "n_matched", "headline_macro_f1"]
    if not test:
        via = {k: {c: (v[0], np.array(v[1])) for u in ordered if u["kind"] == k for c, v in u.get("parity", {}).items()} for k in "AB"}
        via_photo, via_store = via["A"], via["B"]
        common = sorted(set(via_photo) & set(via_store))
        dpf = [abs(float(via_photo[c][0]) - float(via_store[c][0])) for c in common]
        dph = [float(np.abs(via_photo[c][1] - via_store[c][1]).max()) for c in common]
        same = [label(np.array([via_photo[c][0]]), via_photo[c][1][None], 0, ens_thr) ==
                label(np.array([via_store[c][0]]), via_store[c][1][None], 0, ens_thr) for c in common]
        res["parity"] = dict(n_boxes=len(common), max_abs_diff_p_others=round(max(dpf, default=0.0), 6),
                             max_abs_diff_health=round(max(dph, default=0.0), 6),
                             same_prediction_share=round(float(np.mean(same)), 4) if same else None,
                             note="ensemble probabilities of the same labelled boxes via the photo (detector, re-crop) and via the stored crop")
        keys.append("parity")
    else:
        keys += ["a10_verdict", "n_lt224"]
    save_json(work / "result.json", res)
    if test:
        work.rename(out)
    print(json.dumps({k: res.get(k) for k in keys}, indent=1, default=float))


if __name__ == "__main__":
    main()
