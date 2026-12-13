"""run_stage2_test_b20.py -- V2-0353: the ONE approved Stage 2 test of the new Gray (b20 + outline D,
reproduction/final_workflow/13_stage2_final_setup/final_stage2_gray_new.json, sha256 48a7588fbd...).

Same 1,025 eligible stored crops as V2-0310 (ops/work/stage2_three_ensemble_test_hybrid/workspace/inputs.csv + crops/), each classified
by the OLD (ready-patch) path of e2e_gray_val.classify_crops = GrayStage2 with the approved config (SAM 2.1 outline on the crop-local box,
RGB filter + background-gray health, 3 seeds x D8); cascade with the config's threshold; scored locally with run_stage2_test.scores against
local_key.csv (never uploaded), pooled and per Part A/B, photo bootstrap 2,000 draws (rng 20261108, as V2-0310).

  & $env:THESIS_PY ops/tools/run_stage2_test_b20.py --approval "APPROVE V2 TEST 48a7588fbd" --infer     (CPU, resumable per 25 crops)
  & $env:THESIS_PY ops/tools/run_stage2_test_b20.py --approval "APPROVE V2 TEST 48a7588fbd" --score     (once; refuses if scored)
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
import pandas as pd

HERE = Path(__file__).resolve().parent
V2 = HERE.parents[1]
sys.path[:0] = [str(HERE), str(V2 / "ops")]
CFG = V2 / "reproduction/final_workflow/13_stage2_final_setup/final_stage2_gray_new.json"
CFG_SHA = "48a7588fbd628aafbf76cd4142ef61ba72431cd087cae61744a8a294d5463c40"
PHRASE = "APPROVE V2 TEST " + CFG_SHA[:10]
SRC = V2 / "ops/work/stage2_three_ensemble_test_hybrid"
WORK = V2 / "ops/work/stage2_test_b20"
OUT = V2 / "ops/results/stage2_test_b20"
HEALTH = ["LC", "PB", "DC", "DCA"]
CODES = HEALTH + ["OTHERS"]
CHUNK = 25


def sha(p: Path) -> str:
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 22), b""):
            h.update(b)
    return h.hexdigest()


def gate(phrase: str) -> None:
    assert phrase == PHRASE, "the exact approval phrase is required"
    assert sha(CFG) == CFG_SHA, "the approved config has changed"


def inputs() -> pd.DataFrame:
    t = pd.read_csv(SRC / "workspace" / "inputs.csv")
    assert len(t) == 1025 and t.crop_id.is_unique
    return t


BUNDLE_CODE = ["ops/tools/run_stage2_test_b20.py", "ops/tools/e2e_gray_val.py", "ops/tools/stage2_a20.py", "ops/tools/v2common.py",
               "ops/tools/eval_coralnet.py", "ops/tools/combined_detector.py", "ops/train_stage2.py", "data/external/external_inputs.json"]


def pack(drive_dir: Path, apply: bool) -> None:
    """Colab bundle: code, the approved config, its 6 weights + run.json, SAM, inputs.csv and the 1,025 crop images. NO test key."""
    import zipfile
    cfg = json.loads(CFG.read_text(encoding="utf-8"))
    rel = list(BUNDLE_CODE) + [CFG.relative_to(V2).as_posix(), cfg["sam"]["weights"]]
    for s in cfg["seeds"]:
        for k in ("filter", "health"):
            rel += [s[f"{k}_weights"], (Path(s[f"{k}_weights"]).parent / "run.json").as_posix()]
    t = inputs()
    ws = (SRC / "workspace").relative_to(V2).as_posix()
    rel += [f"{ws}/inputs.csv"] + [f"{ws}/crops/{c}.jpg" for c in t.crop_id]
    assert not any("key" in r.lower() or "label" in r.lower() for r in rel), "refusing: a key/label file in the bundle"
    size = sum((V2 / r).stat().st_size for r in rel)
    print(f"{len(rel)} files, {size / 1e9:.2f} GB (no test key)")
    if not apply:
        print("dry run: add --apply")
        return
    WORK.mkdir(parents=True, exist_ok=True)
    z = WORK / "bundle.zip"
    with zipfile.ZipFile(z, "w", zipfile.ZIP_STORED) as zf:
        for r in rel:
            zf.write(V2 / r, r)
    drive_dir.mkdir(parents=True, exist_ok=True)
    import shutil
    shutil.copyfile(z, drive_dir / "bundle.zip")
    man = {"entry": "V2-0353", "made_at": datetime.now().isoformat(timespec="seconds"), "zip": "bundle.zip", "zip_sha256": sha(z),
           "files": len(rel), "config_sha256": CFG_SHA, "contains_test_key": False}
    (drive_dir / "MANIFEST.json").write_text(json.dumps(man, indent=1), encoding="utf-8")
    assert sha(drive_dir / "bundle.zip") == man["zip_sha256"]
    print(json.dumps(man, indent=1))


def infer(device: str = "cpu", out: Path | None = None) -> None:
    import e2e_gray_val as e
    from PIL import Image
    from stage2_a20 import GrayStage2
    global WORK
    WORK = out or WORK
    t = inputs()
    WORK.mkdir(parents=True, exist_ok=True)
    (WORK / "chunks").mkdir(exist_ok=True)
    s2 = GrayStage2(CFG, device, V2)
    assert abs(s2.threshold - 0.6625891923904419) < 1e-12
    t0 = time.time()
    for k in range(0, len(t), CHUNK):
        out = WORK / "chunks" / f"{k:05d}.json"
        g = t.iloc[k:k + CHUNK]
        if out.exists():
            assert json.loads(out.read_text())["crop_ids"] == g.crop_id.tolist()
            continue
        crops = []
        for c, s in zip(g.crop_id, g.source_sha256):
            p = SRC / "workspace" / "crops" / f"{c}.jpg"
            assert sha(p) == s, c
            crops.append(Image.open(p).convert("RGB"))
        rows = e.classify_crops(s2, crops, g[["bx1", "by1", "bx2", "by2"]].to_numpy(float).tolist())
        e.write_atomic(out, json.dumps({"crop_ids": g.crop_id.tolist(), "rows": rows}))
        print(f"{min(k + CHUNK, len(t))}/{len(t)} crops, {(time.time() - t0) / 60:.1f} min", flush=True)
    import torch
    (WORK / "DONE.json").write_text(json.dumps({"made_at": datetime.now().isoformat(timespec="seconds"), "n": len(t), "device": device,
                                                "gpu": torch.cuda.get_device_name(0) if torch.cuda.is_available() else None,
                                                "torch": torch.__version__, "config_sha256": CFG_SHA,
                                                "run_seconds_last_session": round(time.time() - t0, 1)}, indent=1))


def score(out: Path | None = None) -> dict:
    from run_stage2_test import scores
    global WORK
    WORK = out or WORK
    assert (WORK / "DONE.json").exists(), "inference not finished"
    assert not (OUT / "result.json").exists(), "already scored: the test is scored once"
    t = inputs()
    m = {}
    for p in sorted((WORK / "chunks").glob("*.json")):
        d = json.loads(p.read_text())
        m.update(zip(d["crop_ids"], d["rows"]))
    assert set(m) == set(t.crop_id)
    local = json.loads((SRC / "LOCAL_SCORING.json").read_text())
    assert sha(SRC / "local_key.csv") == local["local_key_sha256"], "test key changed"
    key = pd.read_csv(SRC / "local_key.csv")
    assert len(key) == 1025 and set(key.crop_id) == set(t.crop_id)
    cfg = json.loads(CFG.read_text(encoding="utf-8"))
    thr = cfg["filter_threshold_p_others"]
    po = np.array([m[c]["p_others"] for c in key.crop_id])
    ph = np.array([[m[c][f"p_{h}"] for h in HEALTH] for c in key.crop_id])
    rows = key[["crop_id", "image", "label", "part"]].copy()
    rows["pred"] = np.where(po >= thr, "OTHERS", np.array(HEALTH)[ph.argmax(1)])
    rows["p_others"] = po
    for i, h in enumerate(HEALTH):
        rows[f"p_{h}"] = ph[:, i]
    point = scores(rows[["image", "label", "pred"]])
    parts = {p: scores(rows[rows.part == p][["image", "label", "pred"]]) for p in ("A", "B")}
    # photo bootstrap of macro-F1 (pooled), as V2-0310 (rng 20261108, skip draws with an empty health class)
    y = rows.label.map({c: i for i, c in enumerate(CODES)}).to_numpy()
    pr = rows.pred.map({c: i for i, c in enumerate(CODES)}).to_numpy()
    imgs = sorted(rows.image.unique())
    cms = []
    for im in imgs:
        ix = np.flatnonzero(rows.image.to_numpy() == im)
        cm = np.zeros((5, 5), int)
        np.add.at(cm, (y[ix], pr[ix]), 1)
        cms.append(cm)
    cms = np.asarray(cms)
    rng = np.random.default_rng(20261108)
    vals = []
    for _ in range(2000):
        cm = cms[rng.integers(0, len(cms), len(cms))].sum(0)
        if (cm.sum(1)[:4] == 0).any():
            continue
        tp = np.diag(cm)
        den = cm.sum(0) + cm.sum(1)
        vals.append(float(np.mean([2 * tp[i] / den[i] if den[i] else 0.0 for i in range(4)])))
    res = {"entry": "V2-0353", "made_at": datetime.now().isoformat(timespec="seconds"), "approval": PHRASE,
           "config": CFG.relative_to(V2).as_posix(), "config_sha256": CFG_SHA, "filter_threshold": thr,
           "reporting": "Rai: confirmatory. Limits: Stage 2 test run once (V2-0147) and re-used once (V2-0310); Gray recipe chosen after "
                        "its re-used test score was seen; Part B key reviewed (A16); the 370 b20 labels may have been judged on test images "
                        "(V2-0336/0340). Training images of this setup contain no test image (V2-0352).",
           "n": len(rows), "photos": len(imgs), "pooled": point, "parts": parts,
           "macro_f1_ci95": [float(np.percentile(vals, 2.5)), float(np.percentile(vals, 97.5))],
           "bootstrap": {"draws": 2000, "valid": len(vals), "seed": 20261108, "unit": "photo"},
           "mask_fallback_share": float(np.mean([m[c]["mask_fallback"] for c in key.crop_id])),
           "inference": json.loads((WORK / "DONE.json").read_text())}
    OUT.mkdir(parents=True, exist_ok=True)
    rows.to_csv(OUT / "predictions.csv", index=False)
    (OUT / "result.json").write_text(json.dumps(res, indent=1, default=lambda o: o.item()), encoding="utf-8")
    print(json.dumps({"macro_f1": point["macro_f1"], "ci95": res["macro_f1_ci95"], "f1": point["f1"],
                      "part_A": parts["A"]["macro_f1"], "part_B": parts["B"]["macro_f1"],
                      "coral_rejected": point.get("coral_rejected"), "others_rejected": point.get("others_rejected")},
                     indent=1, default=lambda o: o.item()))
    return res


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--approval", required=True)
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--infer", action="store_true")
    g.add_argument("--score", action="store_true")
    g.add_argument("--pack", action="store_true")
    ap.add_argument("--device", default="cpu")
    ap.add_argument("--out", type=Path, help="--infer: chunk folder (Colab: on Drive); --score: the copied-back folder")
    ap.add_argument("--drive-dir", type=Path, default=Path("G:/My Drive/Thesis/V2-Colab/v2_l4_test_b20"))
    ap.add_argument("--apply", action="store_true")
    a = ap.parse_args()
    gate(a.approval)
    if a.pack:
        pack(a.drive_dir, a.apply)
    elif a.infer:
        infer(a.device, a.out)
    else:
        score(a.out)


if __name__ == "__main__":
    main()
