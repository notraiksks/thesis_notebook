"""
e2e_gray_val.py -- V2-0320: the FINAL setup end to end on the Stage 2 validation photos: E3x combined detector
(ops/configs/final_detector_e3x_combined.json) -> Gray Stage 2 (ops/configs/final_stage2_gray.json, 95643e7e62: RGB filter, SAM 2.1
outline, background-gray health model, D8 x 3 seeds, threshold 0.7107). Validation only: no test photo, box or label is read or packed.

Design = ops/tools/stage2_combined_check.py (V2-0226/0227) with the final Stage 2 and the reviewed validation key:
  reference = data/stage2-crops/validation_review20261107/labels.csv, 1,245 used patches on 278 photos (labels after the reference
              biologist's MODEL-ASSISTED review of 474 patches: say so wherever a number from here is reported), with their labelled
              boxes (the first frozen detector's boxes, crops.csv of each batch);
  NEW = E3x combined on the photo, its boxes matched to the labelled boxes (IoU >= 0.5, high confidence first), each matched box cut
        and classified by GrayStage2.classify (photo -> label, the deployed path);
  OLD = the stored patches of the same labelled boxes, classified by the same models (parity/robustness);
  end-to-end recall per class: a labelled patch that no detection matches counts as an error ("missed = error").

  & $env:THESIS_PY ops/tools/e2e_gray_val.py --prep                       laptop: reference table (ops/work/e2e_gray_val/table.csv)
  & $env:THESIS_PY ops/tools/e2e_gray_val.py --pack --drive "G:\\My Drive\\Thesis" [--apply]
                                                                          dry run / write V2-Colab/v2_t4_a21/e2e/{bundle.zip,MANIFEST.json}
  python ops/tools/e2e_gray_val.py --colab-run --bundle /content/e2e --out <Drive>/out --device cuda      (Colab T4; resumable)
  & $env:THESIS_PY ops/tools/e2e_gray_val.py --score --colab-out <copy of out>                             laptop scoring

V2-0350: --setup frozen|new picks the Stage 2 config (frozen = final_stage2_gray.json 95643e7e62; new = notebook 13's
final_stage2_gray_new.json, the b20 + outline-D retrain). --pack --setups frozen,new --drive-sub <folder> puts both in one bundle;
--colab-run --setup X writes to its own --out; --score --setup X --tag T writes ops/results/e2e_gray_val/T/. Defaults = V2-0320.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import sys
import time
import zipfile
from datetime import datetime
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
V2 = HERE.parents[1]
KEY = "data/stage2-crops/validation_review20261107/labels.csv"
CFG_DET = "ops/configs/final_detector_e3x_combined.json"
CFG_S2 = "ops/configs/final_stage2_gray.json"
CFG_NEW = "reproduction/final_workflow/13_stage2_final_setup/final_stage2_gray_new.json"   # V2-0350: b20 + outline-D retrain
SETUPS = {"frozen": CFG_S2, "new": CFG_NEW}
WORK = V2 / "ops" / "work" / "e2e_gray_val"
OUT = V2 / "ops" / "results" / "e2e_gray_val"
PREV = V2 / "ops" / "results" / "stage2_combined_check" / "table.csv"     # V2-0226: E3x combined boxes on the laptop CPU
A20_RUNS = V2 / "ops" / "results" / "a20_run_review" / "runs"             # frozen Gray models' outputs on the stored validation patches
DRIVE_SUB = Path("V2-Colab") / "v2_t4_a21" / "e2e"
HEALTH = ["LC", "PB", "DC", "DCA"]
CLS5 = HEALTH + ["OTHERS"]
CODE = ["ops/tools/e2e_gray_val.py", "ops/tools/stage2_a20.py", "ops/tools/v2common.py", "ops/tools/combined_detector.py",
        "ops/tools/eval_coralnet.py", "ops/train_stage2.py", "data/external/external_inputs.json", CFG_DET]
TEST_TOKENS = ("det_test", "a_test2", "part_b", "stage2_test", "/test/", "test_gt", "det_test_gt")


def sha256_file(p: Path) -> str:
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def write_atomic(p: Path, text: str) -> None:
    tmp = p.with_suffix(p.suffix + ".tmp")
    with open(tmp, "w", encoding="utf-8") as f:
        f.write(text); f.flush(); os.fsync(f.fileno())
    os.replace(tmp, p)


# ------------------------------------------------------------------------------------------------------------- reference (laptop)
def test_photos() -> set[str]:
    """Photos that must never be read or packed (data/Coralnet relative paths): det_test (20) and the Stage 2 Part B photos."""
    sel = pd.read_csv(V2 / "data" / "Detector-Boxing" / "selection.csv")
    return set(sel.loc[sel.det_split == "det_test", "v2_relpath"]) | set(pd.read_csv(V2 / "data" / "stage2-crops" / "a10_test_photos.csv").image)


def a8_test_photos() -> set[str]:
    """The 10 A8 detector-test photos (For_Boxing FB071-FB080). They lie in Stage 2 VALIDATION quadrats by design, so the validation key
    labels patches on them. Allowed here (only their Stage 2 validation labels are used; the A8 test boxes, labels/A_test2, are never
    read), flagged, and the score is also reported without them."""
    fb = pd.read_csv(V2 / "data" / "For_Boxing" / "selection.csv")
    return set(fb.loc[fb.split == "test", "new_relpath"])


def is_test_path(rel: str) -> bool:
    r = "/" + str(rel).replace("\\", "/").lower()
    return any(t in r for t in TEST_TOKENS)


def reference() -> pd.DataFrame:
    """The 1,245 used validation patches (key order) with their labelled boxes (x1..y2, photo pixels) and the box inside the stored
    patch (ix1..iy2 = SAM prompt for the OLD path, as stage2_a20.boxes_table)."""
    key = pd.read_csv(V2 / KEY)
    d = key[key.status == "used"].copy()
    assert (d.split == "val").all()
    batches = sorted({Path(c).parent.name for c in d.crop_dir})
    crops = pd.concat([pd.read_csv(V2 / "data" / "stage2-crops" / b / "crops.csv") for b in batches]).drop_duplicates("crop_id")
    d = d.merge(crops[["crop_id", "x1", "y1", "x2", "y2", "cx1", "cy1", "cx2", "cy2"]], on="crop_id", how="left", validate="one_to_one")
    assert d[["x1", "y1", "x2", "y2", "cx1", "cy1"]].notna().all().all(), "a labelled patch has no box in crops.csv"
    for a, b, c in (("ix1", "x1", "cx1"), ("iy1", "y1", "cy1"), ("ix2", "x2", "cx1"), ("iy2", "y2", "cy1")):
        d[a] = d[b] - d[c]
    d["old_crop"] = [f"{c}/{i}.jpg" for c, i in zip(d.crop_dir, d.crop_id)]
    d["photo"] = ["data/Coralnet/" + i for i in d.image]
    return d.reset_index(drop=True)


def prep() -> pd.DataFrame:
    ref = reference()
    ref["a8_det_test_photo"] = ref.image.isin(a8_test_photos())
    n_a8 = int(ref.a8_det_test_photo.sum())
    ref = ref[~ref.a8_det_test_photo].reset_index(drop=True)   # V2-0318 (tier B): A8 detector-test photos left out entirely (G1)
    print(f"left out: {n_a8} patches on the 10 A8 detector-test photos (the detector is never run on test photos)")
    bad = set(ref.image) & test_photos()
    if bad:
        sys.exit(f"refusing: {len(bad)} validation photos are test photos, e.g. {sorted(bad)[:3]}")
    WORK.mkdir(parents=True, exist_ok=True)
    cols = ["crop_id", "label", "image", "photo", "split", "batch", "crop_dir", "old_crop", "x1", "y1", "x2", "y2",
            "cx1", "cy1", "cx2", "cy2", "ix1", "iy1", "ix2", "iy2", "a8_det_test_photo"]
    ref[cols].to_csv(WORK / "table.csv", index=False)
    print(f"reference: {len(ref)} patches on {ref.image.nunique()} photos ({int(ref.a8_det_test_photo.sum())} patches on "
          f"{ref.loc[ref.a8_det_test_photo, 'image'].nunique()} A8 detector-test photos, flagged) -> {WORK / 'table.csv'}")
    return ref


# ------------------------------------------------------------------------------------------------------------- pack (laptop)
def bundle_files(ref: pd.DataFrame, setups: tuple[str, ...] = ("frozen",)) -> list[tuple[Path, str]]:
    det = json.loads((V2 / CFG_DET).read_text(encoding="utf-8"))
    rel = list(CODE)
    rel += [d["weights"] for d in det["detectors"]]
    sam = set()
    for name in setups:
        rel.append(SETUPS[name])
        s2 = json.loads((V2 / SETUPS[name]).read_text(encoding="utf-8"))
        for s in s2["seeds"]:
            for t in ("filter", "health"):
                rel += [s[f"{t}_weights"], str(Path(s[f"{t}_weights"]).parent / "run.json").replace("\\", "/")]
        sam.add(s2["sam"]["weights"])
    rel += sorted(sam)
    rel += sorted(set(ref.photo)) + ref.old_crop.tolist()
    tests = test_photos()
    out = []
    for r in rel:
        if is_test_path(r) or r.removeprefix("data/Coralnet/") in tests or "Stage2-Labelling" in r:
            sys.exit(f"refusing to pack {r}: test material or a label sheet")
        p = V2 / r
        if not p.is_file():
            sys.exit(f"missing {r}")
        out.append((p, r))
    return out


def pack(drive: Path, apply: bool = False, setups: tuple[str, ...] = ("frozen",), drive_sub: Path = DRIVE_SUB) -> dict:
    ref = prep()
    files = bundle_files(ref, setups)
    size = sum(p.stat().st_size for p, _ in files)
    groups = {}
    for p, r in files:
        g = "photos" if r.startswith("data/Coralnet/") else "stored patches" if "/crops/" in r else "weights" if r.endswith(".pt") else "code/config"
        n, s = groups.get(g, (0, 0)); groups[g] = (n + 1, s + p.stat().st_size)
    for g, (n, s) in groups.items():
        print(f"{g:16s} {n:5d} files {s / 1e6:9.1f} MB")
    print(f"total {len(files) + 1} files (+ table.csv), {size / 1e9:.2f} GB")
    if not apply:
        print("dry run: add --apply")
        return {}
    dst = drive / drive_sub
    if dst.exists() and any(p.name != "out" for p in dst.iterdir()):
        sys.exit(f"{dst} is not empty: remove it or choose another folder")
    dst.mkdir(parents=True, exist_ok=True)
    z = WORK / "bundle.zip"
    with zipfile.ZipFile(z, "w", zipfile.ZIP_STORED) as zf:
        for p, r in files:
            zf.write(p, r)
        zf.write(WORK / "table.csv", "table.csv")
    man = {"made_at": datetime.now().isoformat(timespec="seconds"), "entry": "V2-0320", "zip": "bundle.zip", "zip_sha256": sha256_file(z),
           "files": len(files) + 1, "n_patches": len(ref), "n_photos": int(ref.image.nunique()),
           "table_sha256": sha256_file(WORK / "table.csv"), "key_sha256": sha256_file(V2 / KEY),
           "final_stage2_gray_sha256": sha256_file(V2 / CFG_S2), "final_detector_sha256": sha256_file(V2 / CFG_DET),
           "setups": {n: {"config": SETUPS[n], "sha256": sha256_file(V2 / SETUPS[n])} for n in setups}}
    import shutil
    shutil.copyfile(z, dst / "bundle.zip")                                   # Drive for desktop: plain copy, then check
    (dst / "MANIFEST.json").write_text(json.dumps(man, indent=1), encoding="utf-8")
    assert sha256_file(dst / "bundle.zip") == man["zip_sha256"]
    print(json.dumps(man, indent=1))
    return man


# ------------------------------------------------------------------------------------------------------------- matching
def iou_matrix(a: np.ndarray, b: np.ndarray) -> np.ndarray:
    a, b = np.asarray(a, float).reshape(-1, 4), np.asarray(b, float).reshape(-1, 4)
    x1 = np.maximum(a[:, None, 0], b[None, :, 0]); y1 = np.maximum(a[:, None, 1], b[None, :, 1])
    x2 = np.minimum(a[:, None, 2], b[None, :, 2]); y2 = np.minimum(a[:, None, 3], b[None, :, 3])
    inter = np.clip(x2 - x1, 0, None) * np.clip(y2 - y1, 0, None)
    area = lambda r: (r[:, 2] - r[:, 0]) * (r[:, 3] - r[:, 1])  # noqa: E731
    return inter / np.maximum(area(a)[:, None] + area(b)[None, :] - inter, 1e-12)


def match(det_b, det_c, ref_b, thr: float = 0.5) -> dict[int, int]:
    """reference index -> detection index; detections in descending confidence take their best unmatched reference at IoU >= 0.5
    (= run_stage2_test.match)."""
    det_b, ref_b = np.asarray(det_b, float).reshape(-1, 4), np.asarray(ref_b, float).reshape(-1, 4)
    if len(det_b) == 0 or len(ref_b) == 0:
        return {}
    iou = iou_matrix(det_b, ref_b)
    out, used = {}, set()
    for d in np.argsort(-np.asarray(det_c, float), kind="stable"):
        cand = [(iou[d, g], g) for g in range(len(ref_b)) if g not in used and iou[d, g] >= thr]
        if cand:
            g = max(cand)[1]
            used.add(g); out[g] = int(d)
    return out


# ------------------------------------------------------------------------------------------------------------- classify
def classify_crops(s2, crops: list, inners: list) -> list[dict]:
    """GrayStage2 on ready patches (OLD path): the same steps as GrayStage2.classify after colony_crop."""
    import torch
    import train_stage2 as ts
    from stage2_a20 import composite, d8_mean, letterbox
    tf, rgb, gray, info = ts.transforms(False, 224), [], [], []
    for crop, inner in zip(crops, inners):
        m, fallback = s2.mask(crop, inner)
        rgb.append(tf(letterbox(crop))); gray.append(tf(letterbox(composite(crop, m))))
        info.append(dict(mask_fraction_of_crop=float(m.mean()), mask_fallback=fallback))
    if not crops:
        return []
    pf, ph = d8_mean(s2.filters, torch.stack(rgb), s2.device), d8_mean(s2.healths, torch.stack(gray), s2.device)
    return [dict(p_others=float(pf[j, 1]), **{f"p_{c}": float(ph[j, i]) for i, c in enumerate(HEALTH)}, **info[j])
            for j in range(len(crops))]


def colab_run(bundle: Path, out: Path, device: str = "cuda", setup: str = "frozen") -> None:
    import torch
    from PIL import Image
    sys.path[:0] = [str(bundle / "ops" / "tools"), str(bundle / "ops")]
    import combined_detector as cd
    import eval_coralnet as ec
    from stage2_a20 import GrayStage2
    assert Path(cd.V2).resolve() == bundle.resolve(), f"code root {cd.V2} is not the bundle {bundle}"
    tab = pd.read_csv(bundle / "table.csv")
    out.mkdir(parents=True, exist_ok=True); (out / "units").mkdir(exist_ok=True)
    t_load = time.time()
    s2 = GrayStage2(bundle / SETUPS[setup], device, bundle)
    det = cd.CombinedDetector(bundle / CFG_DET)
    if device.startswith("cuda"):                                            # the config says cpu (laptop); same weights on the GPU
        det.fns = [ec.ultralytics_predict_fn(str(bundle / d["weights"]), "0") for d in det.cfg["detectors"]]
    t_load = time.time() - t_load
    photos = sorted(tab.photo.unique()); t0 = time.time(); n_new = n_old = 0
    for k, ph in enumerate(photos, 1):
        unit = out / "units" / (ph.replace("/", "__") + ".json")
        g = tab[tab.photo == ph]
        if unit.exists():
            u = json.loads(unit.read_text(encoding="utf-8"))
            assert u["crop_ids"] == g.crop_id.tolist(), f"{ph}: saved unit belongs to other patches"
            continue
        t1 = time.time()
        r = det.photo(bundle / ph)
        db, dc = np.asarray(r["boxes"], float).reshape(-1, 4), np.asarray(r["conf"], float)
        mt = match(db, dc, g[["x1", "y1", "x2", "y2"]].to_numpy(float))
        with Image.open(bundle / ph) as im:
            photo = im.convert("RGB")
        idx = sorted(mt)
        new = s2.classify(photo, [list(map(float, db[mt[i]])) for i in idx])
        old_crops = [Image.open(bundle / c).convert("RGB") for c in g.old_crop]
        old = classify_crops(s2, old_crops, g[["ix1", "iy1", "ix2", "iy2"]].to_numpy(float).tolist())
        rows = []
        for gi, rr in enumerate(g.itertuples()):
            row = dict(crop_id=rr.crop_id, matched=gi in mt, old=old[gi])
            if gi in mt:
                j = idx.index(gi)
                row.update(box=[float(v) for v in db[mt[gi]]], score=float(dc[mt[gi]]), new=new[j])
            rows.append(row)
        n_new += len(idx); n_old += len(g)
        write_atomic(unit, json.dumps({"photo": ph, "crop_ids": g.crop_id.tolist(), "n_det": int(len(db)),
                                       "seconds": round(time.time() - t1, 2), "rows": rows}))
        print(f"[{k}/{len(photos)}] {Path(ph).name}: {len(g)} labelled, {len(idx)} matched, {len(db)} boxes, "
              f"{(time.time() - t0) / 60:.1f} min", flush=True)
    info = {"made_at": datetime.now().isoformat(timespec="seconds"), "entry": "V2-0320", "device": device, "torch": torch.__version__,
            "gpu": torch.cuda.get_device_name(0) if torch.cuda.is_available() else None, "load_seconds": round(t_load, 1),
            "run_seconds_this_session": round(time.time() - t0, 1), "photos": len(photos), "setup": setup,
            "stage2_config": SETUPS[setup],
            "new_this_session": n_new, "old_this_session": n_old}
    try:
        import ultralytics
        info["ultralytics"] = ultralytics.__version__
    except Exception:  # noqa: BLE001
        pass
    (out / "run_info.json").write_text(json.dumps(info, indent=1), encoding="utf-8")
    (out / "DONE.json").write_text(json.dumps({"units": len(list((out / "units").glob("*.json"))), "photos": len(photos)}), encoding="utf-8")
    print(json.dumps(info, indent=1))


# ------------------------------------------------------------------------------------------------------------- score (laptop)
def load_units(colab_out: Path, tab: pd.DataFrame) -> pd.DataFrame:
    m = {}
    for p in sorted((colab_out / "units").glob("*.json")):
        for r in json.loads(p.read_text(encoding="utf-8"))["rows"]:
            m[r["crop_id"]] = r
    assert set(m) == set(tab.crop_id), f"units cover {len(set(m) & set(tab.crop_id))} of {len(tab)} patches: the Colab run is not finished"
    t = tab.copy()
    t["matched"] = [m[c]["matched"] for c in t.crop_id]
    t["det_score"] = [m[c].get("score", np.nan) for c in t.crop_id]
    for i, k in enumerate(("bx1", "by1", "bx2", "by2")):
        t[k] = [m[c]["box"][i] if m[c]["matched"] else np.nan for c in t.crop_id]
    for kind in ("new", "old"):
        for f in ["p_others"] + [f"p_{c}" for c in HEALTH] + ["mask_fallback"]:
            t[f"{kind}_{f}"] = [m[c][kind][f] if kind in m[c] else np.nan for c in t.crop_id]
    return t


def predict(t: pd.DataFrame, kind: str, thr: float) -> np.ndarray:
    ph = t[[f"{kind}_p_{c}" for c in HEALTH]].to_numpy(float)
    pred = np.where(t[f"{kind}_p_others"].to_numpy(float) >= thr, "OTHERS", np.array(HEALTH)[np.nan_to_num(ph, nan=-1).argmax(1)])
    return np.where(t[f"{kind}_p_others"].isna(), "", pred)


def parity_sources(setup: str) -> dict[str, list[Path]]:
    """Saved validation outputs of the setup's own models on the stored patches: frozen = the A20 run review (V2-0320);
    new = val_outputs.npz next to each retrained best.pt (notebook 12; same crop_ids / probabilities layout)."""
    if setup == "frozen":
        return {"filter": [A20_RUNS / f"filter_s{k}" / "predictions.npz" for k in range(3)],
                "health": [A20_RUNS / f"gray_s{k}" / "predictions.npz" for k in range(3)]}
    cfg = json.loads((V2 / SETUPS[setup]).read_text(encoding="utf-8"))
    return {t: [V2 / Path(s[f"{t}_weights"]).parent / "val_outputs.npz" for s in cfg["seeds"]] for t in ("filter", "health")}


def score(colab_out: Path, setup: str = "frozen", tag: str = "") -> dict:
    sys.path.insert(0, str(HERE))
    from run_stage2_test import scores

    cfg_rel = SETUPS[setup]
    cfg = json.loads((V2 / cfg_rel).read_text(encoding="utf-8"))
    thr = cfg["filter_threshold_p_others"]
    tab = pd.read_csv(WORK / "table.csv")
    t = load_units(colab_out, tab)
    t["new_pred"], t["old_pred"] = predict(t, "new", thr), predict(t, "old", thr)
    m = t.matched.to_numpy()
    rows_new = pd.DataFrame({"image": t.image, "label": t.label, "pred": t.new_pred})
    rows_old = pd.DataFrame({"image": t.image, "label": t.label, "pred": t.old_pred})
    s_new, s_old_m, s_old_all = scores(rows_new), scores(rows_old[m]), scores(rows_old)

    # parity: OLD path (SAM outline recomputed here) vs the frozen models' saved outputs on the same stored patches (A20, cached inputs)
    srcs = parity_sources(setup)

    def ens(name):
        zs = [np.load(p) for p in srcs[name]]
        out = []
        for z in zs:                      # the saved outputs cover all 1,245 validation patches: take this table's patches by ID
            pos = {c: i for i, c in enumerate(z["crop_ids"].tolist())}
            assert set(t.crop_id) <= set(pos), "a table patch has no saved A20 output"
            out.append(z["probabilities"].mean(1)[[pos[c] for c in t.crop_id]])
        return np.mean(out, 0)
    pf, pg = ens("filter"), ens("health")
    par = {"filter_p_others_max_abs": float(np.abs(pf[:, 1] - t.old_p_others).max()),
           "health_probs_max_abs": float(np.abs(pg - t[[f"old_p_{c}" for c in HEALTH]].to_numpy(float)).max()),
           "health_probs_p99_abs": float(np.percentile(np.abs(pg - t[[f"old_p_{c}" for c in HEALTH]].to_numpy(float)), 99)),
           "labels_differ_from_saved_outputs": int((t.old_pred != np.where(pf[:, 1] >= thr, "OTHERS", np.array(HEALTH)[pg.argmax(1)])).sum())}

    # detection: GPU boxes vs the V2-0226 laptop-CPU boxes of the same frozen detector
    prev = pd.read_csv(PREV).set_index("crop_id").loc[t.crop_id]
    both = m & prev.matched.to_numpy()
    detp = {"matched_same_flag": float((prev.matched.to_numpy() == m).mean()), "matched_here": int(m.sum()),
            "matched_v2_0226": int(prev.matched.sum()),
            "box_max_abs_px_where_both": float(np.abs(t.loc[both, ["bx1", "by1", "bx2", "by2"]].to_numpy() -
                                                      prev.loc[both, ["bx1", "by1", "bx2", "by2"]].to_numpy()).max()) if both.any() else None}

    imgs = sorted(t.image.unique())
    by_new = {i: g for i, g in rows_new[m].groupby("image")}; by_old = {i: g for i, g in rows_old[m].groupby("image")}
    by_e2e = {i: g for i, g in rows_new.groupby("image")}
    rng = np.random.default_rng(0); d, a, b, e = [], [], [], []
    for _ in range(2000):
        pick = [imgs[k] for k in rng.integers(0, len(imgs), len(imgs))]
        gn = pd.concat([by_new[i] for i in pick if i in by_new]); go = pd.concat([by_old[i] for i in pick if i in by_old])
        fn_, fo = scores(gn)["macro_f1"], scores(go)["macro_f1"]
        se = scores(pd.concat([by_e2e[i] for i in pick]))
        d.append(fn_ - fo); a.append(fn_); b.append(fo); e.append(np.nanmean([se["recall_end_to_end"][c] for c in HEALTH]))
    q = lambda v: [round(float(np.nanpercentile(v, 2.5)), 4), round(float(np.nanpercentile(v, 97.5)), 4)]  # noqa: E731
    keep = ("macro_f1", "f1", "recall_matched", "coral_rejected", "others_rejected", "n_matched")
    na8 = ~t.a8_det_test_photo.to_numpy(bool)
    s_new_na8 = scores(rows_new[na8])
    info = json.loads((colab_out / "run_info.json").read_text(encoding="utf-8")) if (colab_out / "run_info.json").exists() else {}
    secs = [json.loads(p.read_text(encoding="utf-8")).get("seconds", np.nan) for p in (colab_out / "units").glob("*.json")]
    res = {"entry": "V2-0320", "made_at": datetime.now().isoformat(timespec="seconds"),
           "split": "Stage 2 validation photos (validation only; no test data)", "key": KEY,
           "key_note": "labels after the reference biologist's model-assisted review of 474 patches (171 changed, 13 UNSURE dropped)",
           "setup": {"name": setup, "detector": CFG_DET, "stage2": cfg_rel, "stage2_config_hash": sha256_file(V2 / cfg_rel)[:10],
                     "filter_threshold": thr},
           "n_patches": len(t), "n_photos": len(imgs), "n_matched": int(m.sum()), "coverage_all": round(float(m.mean()), 4),
           "coverage_per_label": {c: round(float(t[t.label == c].matched.mean()), 4) for c in CLS5},
           "coverage_note": "share of labelled boxes (first frozen detector's boxes) that an E3x combined box reproduces at IoU >= 0.5; "
                            "agreement with the old detector, not detector recall",
           "NEW_matched": {k: s_new[k] for k in keep}, "NEW_macro_f1_ci95": q(a),
           "NEW_end_to_end_recall": s_new["recall_end_to_end"],
           "NEW_end_to_end_mean_health_recall": round(float(np.nanmean([s_new["recall_end_to_end"][c] for c in HEALTH])), 4),
           "NEW_end_to_end_mean_health_recall_ci95": q(e),
           "without_A8_detector_test_photos": {"n_patches": int(na8.sum()), "n_photos": int(t[na8].image.nunique()),
                                               "NEW_matched_macro_f1": s_new_na8["macro_f1"],
                                               "NEW_end_to_end_recall": s_new_na8["recall_end_to_end"]},
           "OLD_same_patches": {k: s_old_m[k] for k in keep}, "OLD_same_patches_macro_f1_ci95": q(b),
           "OLD_all_patches": {k: s_old_all[k] for k in keep},
           "NEW_minus_OLD_macro_f1": round(float(s_new["macro_f1"] - s_old_m["macro_f1"]), 4), "NEW_minus_OLD_ci95": q(d),
           "parity_old_path_vs_saved_A20_outputs": par,
           "parity_sources": [p.relative_to(V2).as_posix() for v in srcs.values() for p in v], "detection_vs_V2_0226_cpu": detp,
           "mask_fallback_share": {"new": float(np.nanmean(t.new_mask_fallback.astype(float))),
                                   "old": float(np.nanmean(t.old_mask_fallback.astype(float)))},
           "timing": {**info, "median_seconds_per_photo": float(np.nanmedian(secs)) if secs else None,
                      "sum_seconds_photos": float(np.nansum(secs)) if secs else None},
           "confusion_NEW": s_new["confusion"], "confusion_OLD_same_patches": s_old_m["confusion"], "confusion_order": CLS5,
           "bootstrap": "2,000 photo resamples, numpy default_rng(0)"}
    out_dir = OUT / tag if tag else OUT
    out_dir.mkdir(parents=True, exist_ok=True)
    (out_dir / "result.json").write_text(json.dumps(res, indent=1, default=lambda o: o.item()), encoding="utf-8")
    t.to_csv(out_dir / "table.csv", index=False)
    print(json.dumps({k: res[k] for k in ("n_matched", "coverage_all", "NEW_matched", "NEW_end_to_end_recall", "NEW_minus_OLD_macro_f1",
                                          "NEW_minus_OLD_ci95", "parity_old_path_vs_saved_A20_outputs")}, indent=1, default=lambda o: o.item()))
    return res


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    g = ap.add_mutually_exclusive_group(required=True)
    g.add_argument("--prep", action="store_true"); g.add_argument("--pack", action="store_true")
    g.add_argument("--colab-run", action="store_true"); g.add_argument("--score", action="store_true")
    ap.add_argument("--drive", type=Path, help='the Thesis folder on Google Drive, e.g. "G:\\My Drive\\Thesis"')
    ap.add_argument("--apply", action="store_true")
    ap.add_argument("--bundle", type=Path); ap.add_argument("--out", type=Path); ap.add_argument("--device", default="cuda")
    ap.add_argument("--colab-out", type=Path)
    ap.add_argument("--setup", choices=sorted(SETUPS), default="frozen", help="--colab-run / --score: which Stage 2 config")
    ap.add_argument("--setups", default="frozen", help="--pack: comma list of setups to put in the bundle")
    ap.add_argument("--drive-sub", type=Path, default=DRIVE_SUB, help="--pack: folder under --drive")
    ap.add_argument("--tag", default="", help="--score: results go to ops/results/e2e_gray_val/<tag>/")
    a = ap.parse_args()
    if a.prep:
        prep()
    elif a.pack:
        assert a.drive, "--drive is needed"
        setups = tuple(x.strip() for x in a.setups.split(",") if x.strip())
        assert setups and all(x in SETUPS for x in setups), f"--setups must be from {sorted(SETUPS)}"
        pack(a.drive, a.apply, setups, a.drive_sub)
    elif a.colab_run:
        assert a.bundle and a.out, "--bundle and --out are needed"
        colab_run(a.bundle, a.out, a.device, a.setup)
    else:
        assert a.colab_out, "--colab-out is needed"
        score(a.colab_out, a.setup, a.tag)


if __name__ == "__main__":
    main()
