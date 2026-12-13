"""
stage2_combined_check.py -- V2-0226: the frozen Stage 2 (final_stage2.json) on the boxes of E3x combined (final_detector_e3x_combined.json),
on the Stage 2 validation photos (val + holdout of the frozen label file). Validation only: no test photo or label is read.

  & $env:THESIS_PY ops/tools/stage2_combined_check.py detect          laptop CPU, resumable: E3x combined on each photo, match its boxes
                                                                       to the labelled boxes (IoU >= 0.5), save the matched crops (JPEG q95)
  & $env:THESIS_PY ops/tools/stage2_combined_check.py pack --drive DIR  zip code + config + crops + table into a NEW Drive folder
  python stage2_combined_check.py classify --root R --weights W --out O --device cuda     (Colab) frozen Stage 2 on new and old crops
  & $env:THESIS_PY ops/tools/stage2_combined_check.py score --probs P  parity with the stored outputs, metrics, paired bootstrap

NEW = crops of the E3x combined boxes; OLD = the stored crops of the same patches (cut from the D3x seed-0 boxes). Rule in ops/LOG.md
V2-0226: primary = ensemble health macro-F1 on the patches E3x combined matched, NEW vs OLD; within 0.02 or higher -> no retraining
indicated; more than 0.02 lower -> retraining indicated.
"""
from __future__ import annotations

import argparse
import hashlib
import io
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
LABELS = "data/stage2-crops/b16/labels_consensus.csv"
SPLITS = ("val", "holdout")
WORK = V2 / "ops" / "work" / "stage2_combined_check"
OUT = V2 / "ops" / "results" / "stage2_combined_check"
STORED_PROBS = V2 / "ops" / "results" / "stage2_a12_a14_probs.npz"
MARGIN = 0.02
HEALTH = ["LC", "PB", "DC", "DCA"]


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


def reference() -> pd.DataFrame:
    """The labelled val + holdout patches in label-file order, with their source boxes (crops.csv of each batch)."""
    lab = pd.read_csv(V2 / LABELS)
    d = lab[(lab.status == "used") & lab.split.isin(SPLITS)].copy()
    batches = sorted({Path(c).parent.name for c in d.crop_dir})
    crops = pd.concat([pd.read_csv(V2 / "data" / "stage2-crops" / b / "crops.csv") for b in batches]).drop_duplicates("crop_id")
    d = d.merge(crops[["crop_id", "x1", "y1", "x2", "y2", "cx1", "cy1", "cx2", "cy2"]], on="crop_id", how="left", validate="one_to_one")
    assert d[["x1", "y1", "x2", "y2"]].notna().all().all(), "a labelled patch has no box in crops.csv"
    d["old_crop"] = [str(V2 / c / f"{i}.jpg") for c, i in zip(d.crop_dir, d.crop_id)]
    d["old_long_side"] = np.maximum(d.cx2 - d.cx1, d.cy2 - d.cy1)
    return d.reset_index(drop=True)


# ------------------------------------------------------------------------------------------------------------- 1. detect (laptop)
def detect() -> None:
    sys.path.insert(0, str(HERE))
    from PIL import Image
    import combined_detector as cd
    from make_stage2_crops import LIB, crop_box
    from run_stage2_test import long_side, match

    ref = reference()
    (WORK / "units").mkdir(parents=True, exist_ok=True); (WORK / "new_crops").mkdir(parents=True, exist_ok=True)
    det = cd.CombinedDetector()
    photos = sorted(ref.image.unique()); t0 = time.time()
    for k, name in enumerate(photos, 1):
        unit = WORK / "units" / (name.replace("/", "__") + ".json")
        g = ref[ref.image == name]
        if unit.exists():
            u = json.loads(unit.read_text(encoding="utf-8"))
            assert u["crop_ids"] == g.crop_id.tolist(), f"{name}: saved unit belongs to other patches"
            continue
        r = det.photo(LIB / name)
        db, dc = np.asarray(r["boxes"], float).reshape(-1, 4), np.asarray(r["conf"], float)
        mt = match(db, dc, g[["x1", "y1", "x2", "y2"]].to_numpy(float))       # reference index -> detection index
        im = Image.open(LIB / name).convert("RGB")
        rows = []
        for gi, rr in enumerate(g.itertuples()):
            if gi in mt:
                b = db[mt[gi]]
                buf = io.BytesIO()
                im.crop(crop_box(b, *im.size, 0.10)).save(buf, format="JPEG", quality=95)     # = run_stage2_test.crop_tensor
                (WORK / "new_crops" / f"{rr.crop_id}.jpg").write_bytes(buf.getvalue())
                rows.append(dict(crop_id=rr.crop_id, matched=True, box=[float(v) for v in b], score=float(dc[mt[gi]]),
                                 new_long_side=int(long_side(b, *im.size))))
            else:
                rows.append(dict(crop_id=rr.crop_id, matched=False))
        write_atomic(unit, json.dumps({"image": name, "crop_ids": g.crop_id.tolist(), "n_det": len(db), "rows": rows}))
        print(f"[{k}/{len(photos)}] {name}: {len(g)} patches, {len(mt)} matched, {len(db)} boxes, {(time.time() - t0) / 60:.1f} min", flush=True)
    table()


def table() -> pd.DataFrame:
    ref = reference(); m = {}
    for p in sorted((WORK / "units").glob("*.json")):
        for r in json.loads(p.read_text(encoding="utf-8"))["rows"]:
            m[r["crop_id"]] = r
    assert set(m) == set(ref.crop_id), "detect is not finished"
    ref["matched"] = [m[c]["matched"] for c in ref.crop_id]
    ref["det_score"] = [m[c].get("score", np.nan) for c in ref.crop_id]
    ref["new_long_side"] = [m[c].get("new_long_side", np.nan) for c in ref.crop_id]
    for i, k in enumerate(("bx1", "by1", "bx2", "by2")):
        ref[k] = [m[c]["box"][i] if m[c]["matched"] else np.nan for c in ref.crop_id]
    OUT.mkdir(parents=True, exist_ok=True)
    ref.drop(columns=["old_crop"]).to_csv(OUT / "table.csv", index=False)
    print(f"table: {len(ref)} patches on {ref.image.nunique()} photos, {int(ref.matched.sum())} matched -> {OUT / 'table.csv'}")
    return ref


# ------------------------------------------------------------------------------------------------------------- 2. pack (laptop)
def pack(drive: Path) -> None:
    ref = table()
    if drive.exists() and any(drive.iterdir()):
        sys.exit(f"{drive} is not empty: a new folder is required")
    drive.mkdir(parents=True, exist_ok=True)
    z = WORK / "bundle.zip"
    with zipfile.ZipFile(z, "w", zipfile.ZIP_STORED) as zf:
        zf.write(V2 / "ops" / "train_stage2.py", "ops/train_stage2.py")
        zf.write(HERE / "stage2_combined_check.py", "ops/tools/stage2_combined_check.py")
        zf.write(V2 / "ops" / "configs" / "final_stage2.json", "ops/configs/final_stage2.json")
        zf.write(OUT / "table.csv", "table.csv")
        for r in ref.itertuples():
            zf.write(r.old_crop, f"old_crops/{r.crop_id}.jpg")
            if r.matched:
                zf.write(WORK / "new_crops" / f"{r.crop_id}.jpg", f"new_crops/{r.crop_id}.jpg")
    man = {"made_at": datetime.now().isoformat(timespec="seconds"), "zip": "bundle.zip", "zip_sha256": sha256_file(z),
           "n_old": len(ref), "n_new": int(ref.matched.sum()), "entry": "V2-0226"}
    import shutil
    shutil.copy2(z, drive / "bundle.zip")
    (drive / "MANIFEST.json").write_text(json.dumps(man, indent=1), encoding="utf-8")
    assert sha256_file(drive / "bundle.zip") == man["zip_sha256"]
    print(json.dumps(man, indent=1))


# ------------------------------------------------------------------------------------------------------------- 3. classify (Colab)
def classify(root: Path, weights: Path, out: Path, device: str) -> None:
    import torch
    from PIL import Image
    from torch import nn
    from torchvision.models import resnet50
    sys.path.insert(0, str(root / "ops"))
    import train_stage2 as ts

    cfg = json.loads((root / "ops" / "configs" / "final_stage2.json").read_text(encoding="utf-8"))
    dev = torch.device(device)

    def load_net(p: Path, k: int, want: str):
        assert sha256_file(p) == want, f"{p}: sha256 differs from final_stage2.json"
        m = resnet50(); m.fc = nn.Linear(m.fc.in_features, k)
        m.load_state_dict(torch.load(p, map_location="cpu"))
        return m.eval().to(dev)

    def dihedral(x):                                                     # = run_stage2_test.dihedral
        f = torch.flip(x, dims=[3])
        return [torch.rot90(x, k, dims=[2, 3]) for k in range(4)] + [torch.rot90(f, k, dims=[2, 3]) for k in range(4)]

    nets = [(s["seed"], load_net(weights / s["filter_run"] / "best.pt", 2, s["filter_weights_sha256"]),
             load_net(weights / s["health_run"] / "best.pt", 4, s["health_weights_sha256"])) for s in cfg["seeds"]]
    tab = pd.read_csv(root / "table.csv")
    tf = ts.transforms(False, 224)
    res = {"seeds": [s for s, _, _ in nets], "runs": [[s["filter_run"], s["health_run"]] for s in cfg["seeds"]]}
    for kind, ids in (("old", tab.crop_id.tolist()), ("new", tab[tab.matched].crop_id.tolist())):
        F, H = [], []
        for i in range(0, len(ids), 64):
            x = torch.stack([tf(Image.open(root / f"{kind}_crops" / f"{c}.jpg")) for c in ids[i:i + 64]]).to(dev)
            with torch.no_grad():
                vs = dihedral(x)
                F.append(np.stack([np.stack([torch.softmax(fn(v), 1).cpu().numpy() for v in vs], 1) for _, fn, _ in nets], 1))
                H.append(np.stack([np.stack([torch.softmax(hn(v), 1).cpu().numpy() for v in vs], 1) for _, _, hn in nets], 1))
        res[f"{kind}_ids"] = np.array(ids); res[f"{kind}_filter"] = np.concatenate(F); res[f"{kind}_health"] = np.concatenate(H)
        print(f"{kind}: {len(ids)} crops, filter {res[kind + '_filter'].shape}, health {res[kind + '_health'].shape}", flush=True)
    out.mkdir(parents=True, exist_ok=True)
    np.savez_compressed(out / "probs.npz", **{k: np.asarray(v) for k, v in res.items()})
    info = {"made_at": datetime.now().isoformat(timespec="seconds"), "device": device, "torch": torch.__version__,
            "cuda": torch.cuda.get_device_name(0) if device.startswith("cuda") else None, "probs_sha256": sha256_file(out / "probs.npz")}
    (out / "classify_info.json").write_text(json.dumps(info, indent=1), encoding="utf-8")
    print(json.dumps(info, indent=1))


# ------------------------------------------------------------------------------------------------------------- 4. score (laptop)
def score(probs: Path) -> dict:
    sys.path.insert(0, str(HERE))
    from run_stage2_test import scores

    cfg = json.loads((V2 / "ops" / "configs" / "final_stage2.json").read_text(encoding="utf-8"))
    thr = cfg["ensemble"]["filter_threshold_p_others"]
    tab = pd.read_csv(OUT / "table.csv")
    z = np.load(probs, allow_pickle=False)
    assert list(z["old_ids"]) == tab.crop_id.tolist() and list(z["new_ids"]) == tab[tab.matched].crop_id.tolist()

    # parity: the old crops' outputs vs the stored outputs of the same six models on the same crops (A12/A14 session)
    st = np.load(STORED_PROBS)
    tag = hashlib.sha256("|".join(tab.crop_id).encode()).hexdigest()[:10]
    par = {}
    for si, (fr, hr) in enumerate(z["runs"]):
        for kind, run, arr in (("filter", fr, z["old_filter"][:, si]), ("health", hr, z["old_health"][:, si])):
            ref = st[f"all_val|{run}|{tag}"]
            par[f"{kind} {run}"] = float(np.abs(ref - arr).max())

    def preds(F, H):
        pf, ph = F.mean((1, 2))[:, 1], H.mean((1, 2))                  # mean over 3 seeds x 8 views
        return np.where(pf >= thr, "OTHERS", np.array(HEALTH)[ph.argmax(1)])

    old_pred = preds(z["old_filter"], z["old_health"])
    new_pred = dict(zip(z["new_ids"], preds(z["new_filter"], z["new_health"])))
    rows_old = pd.DataFrame({"image": tab.image, "label": tab.label, "pred": old_pred})
    rows_new = pd.DataFrame({"image": tab.image, "label": tab.label, "pred": [new_pred.get(c, "") for c in tab.crop_id]})
    m = tab.matched.to_numpy()
    s_new, s_old_m, s_old_all = scores(rows_new), scores(rows_old[m]), scores(rows_old)

    imgs = sorted(tab.image.unique()); by_new = {i: g for i, g in rows_new[m].groupby("image")}
    by_old = {i: g for i, g in rows_old[m].groupby("image")}
    rng = np.random.default_rng(0); d, a, b = [], [], []
    for _ in range(2000):
        pick = [imgs[k] for k in rng.integers(0, len(imgs), len(imgs))]
        gn = pd.concat([by_new[i] for i in pick if i in by_new]); go = pd.concat([by_old[i] for i in pick if i in by_old])
        fn_, fo = scores(gn)["macro_f1"], scores(go)["macro_f1"]
        d.append(fn_ - fo); a.append(fn_); b.append(fo)
    q = lambda v: [round(float(np.nanpercentile(v, 2.5)), 4), round(float(np.nanpercentile(v, 97.5)), 4)]  # noqa: E731
    diff = s_new["macro_f1"] - s_old_m["macro_f1"]
    cov = {c: round(float(tab[tab.label == c].matched.mean()), 4) for c in HEALTH + ["OTHERS"]}
    res = {"entry": "V2-0226", "made_at": datetime.now().isoformat(timespec="seconds"), "split": "Stage 2 val + holdout (validation)",
           "n_patches": len(tab), "n_photos": int(tab.image.nunique()), "n_matched": int(m.sum()),
           "coverage_all": round(float(m.mean()), 4), "coverage_per_label": cov,
           "parity_old_crops_vs_stored_max_abs": par,
           "NEW_matched": {k: s_new[k] for k in ("macro_f1", "f1", "recall_matched", "coral_rejected", "others_rejected", "n_matched")},
           "NEW_end_to_end_recall": s_new["recall_end_to_end"],
           "NEW_end_to_end_mean_health_recall": round(float(np.nanmean([s_new["recall_end_to_end"][c] for c in HEALTH])), 4),
           "OLD_same_patches": {k: s_old_m[k] for k in ("macro_f1", "f1", "recall_matched", "coral_rejected", "others_rejected", "n_matched")},
           "OLD_all_1267": {k: s_old_all[k] for k in ("macro_f1", "f1", "coral_rejected", "others_rejected", "n_matched")},
           "NEW_minus_OLD_macro_f1": round(float(diff), 4), "NEW_minus_OLD_ci95": q(d),
           "NEW_macro_f1_ci95": q(a), "OLD_same_patches_macro_f1_ci95": q(b),
           "rule": f"NEW within {MARGIN} of OLD or higher -> no retraining indicated; more than {MARGIN} lower -> retraining indicated",
           "verdict": "no retraining indicated" if diff >= -MARGIN else "retraining indicated",
           "confusion_NEW": s_new["confusion"], "confusion_OLD_same_patches": s_old_m["confusion"]}
    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "result.json").write_text(json.dumps(res, indent=1, default=lambda o: o.item()), encoding="utf-8")
    print(json.dumps(res, indent=1, default=lambda o: o.item()))
    return res


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sp = ap.add_subparsers(dest="cmd", required=True)
    sp.add_parser("detect")
    p = sp.add_parser("pack"); p.add_argument("--drive", type=Path, required=True)
    c = sp.add_parser("classify"); c.add_argument("--root", type=Path, required=True); c.add_argument("--weights", type=Path, required=True)
    c.add_argument("--out", type=Path, required=True); c.add_argument("--device", default="cuda")
    s = sp.add_parser("score"); s.add_argument("--probs", type=Path, required=True)
    a = ap.parse_args()
    if a.cmd == "detect":
        detect()
    elif a.cmd == "pack":
        pack(a.drive)
    elif a.cmd == "classify":
        classify(a.root, a.weights, a.out, a.device)
    else:
        score(a.probs)


if __name__ == "__main__":
    main()
