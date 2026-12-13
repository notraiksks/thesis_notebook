"""e2e_gray_test.py -- V2-0499: the complete pipeline (E3x combined + Gray b20) ONCE on the 188 Stage 2 test images. Rules: ops/LOG.md V2-0499.
  --check N    parity and speed on N validation images against ops/results/e2e_gray_val/l4_new/table.csv (no test data)
  --approval "APPROVE V2 TEST 42f4825b65" --infer     laptop CPU, one file per image, resumable; reads no label
  --approval "APPROVE V2 TEST 42f4825b65" --score     once; refuses if a result exists"""
from __future__ import annotations
import argparse, json, sys, time
from datetime import datetime
from pathlib import Path
import numpy as np
import pandas as pd
from PIL import Image

V2 = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(V2 / "ops" / "tools"), str(V2 / "ops")]
import e2e_gray_val as e  # noqa: E402

CFG, DET = V2 / "ops/configs/final_stage2_gray_b20.json", V2 / "ops/configs/final_detector_e3x_combined.json"
PHRASE = "APPROVE V2 TEST 42f4825b65"
HYB = V2 / "ops/work/stage2_three_ensemble_test_hybrid"
BOXES = V2 / "ops/work/stage2_test_leakage_audit/stage2-crops/test/audit_metadata/boxes.csv"
WORK, OUT = V2 / "ops/work/e2e_gray_test", V2 / "ops/results/e2e_gray_test"
XY = ["x1", "y1", "x2", "y2"]
H = e.HEALTH


def gate(phrase):
    assert phrase == PHRASE, "the exact approval phrase is required"
    assert e.sha256_file(CFG)[:10] == PHRASE[-10:] and e.sha256_file(DET)[:10] == "a2b8b365bf", "a config has changed"


def reference() -> pd.DataFrame:
    k = pd.read_csv(HYB / "local_key.csv", usecols=["crop_id", "image", "part"])
    b = pd.read_csv(BOXES, usecols=["crop_id", "image", *XY])
    t = k.merge(b.rename(columns={"image": "box_image"}), on="crop_id", how="left", validate="one_to_one")
    assert len(t) == 1025 and t[XY].notna().all().all() and t.image.nunique() == 188
    assert (t.image.str.split("/").str[-1].str.split(".").str[0] == t.box_image.str.split("/").str[-1].str.split(".").str[0].str.split("_").str[-1]).all()
    for im, g in t.groupby("image"):
        w, h = Image.open(V2 / "data/Coralnet" / im).size
        assert (g.x1 > -2).all() and (g.y1 > -2).all() and (g.x2 < w + 2).all() and (g.y2 < h + 2).all(), im
    return t


def run_image(det, s2, path, g) -> dict:
    r = det.photo(path)
    db, dc = np.asarray(r["boxes"], float).reshape(-1, 4), np.asarray(r["conf"], float)
    m = e.match(db, dc, g[XY].to_numpy(float)); idx = sorted(m)
    with Image.open(path) as im:
        res = s2.classify(im.convert("RGB"), [list(map(float, db[m[i]])) for i in idx])
    ids = g.crop_id.tolist()
    return {"n_det": len(db), "crop_ids": ids, "matched": {ids[i]: dict(x, score=float(dc[m[i]])) for i, x in zip(idx, res)}}


def models(device="cpu"):
    import combined_detector as cd
    import eval_coralnet as ec
    from stage2_a20 import GrayStage2
    det = cd.CombinedDetector(DET)
    if device == "cuda":                                                     # as e2e_gray_val.colab_run: same weights on the GPU
        det.fns = [ec.ultralytics_predict_fn(str(V2 / d["weights"]), "0") for d in det.cfg["detectors"]]
    return det, GrayStage2(CFG, device, V2)


def check(n):
    t = pd.read_csv(V2 / "ops/results/e2e_gray_val/l4_new/table.csv")
    det, s2 = models(); t0 = time.time(); bad = flag = k = 0; dif = 0.0
    for im in sorted(t.image.unique())[::max(1, t.image.nunique() // n)][:n]:
        g = t[t.image == im].reset_index(drop=True); u = run_image(det, s2, V2 / "data/Coralnet" / im, g)
        for r in g.itertuples():
            flag += (r.crop_id in u["matched"]) != bool(r.matched)
            if r.crop_id in u["matched"] and r.matched:
                x = u["matched"][r.crop_id]; k += 1; bad += x["label"] != r.new_pred; dif = max(dif, abs(x["p_others"] - r.new_p_others))
    print(f"validation parity: {k} matched patches, {flag} different match flags, {bad} different labels, p_others max diff {dif:.2e}, "
          f"{(time.time() - t0) / n:.0f} s per image")


def infer(table=None, out=None, device="cpu"):
    """table: crop_id, image, part, box (no label), written by --pack for Colab."""
    global WORK
    WORK = out or WORK
    t = pd.read_csv(table) if table else reference()
    assert "label" not in t.columns and len(t) == 1025 and t.image.nunique() == 188
    (WORK / "units").mkdir(parents=True, exist_ok=True); det, s2 = models(device); t0 = time.time()
    ims = sorted(t.image.unique())
    for i, im in enumerate(ims, 1):
        f = WORK / "units" / (im.replace("/", "__") + ".json")
        if f.exists():
            continue
        e.write_atomic(f, json.dumps(run_image(det, s2, V2 / "data/Coralnet" / im, t[t.image == im].reset_index(drop=True))))
        if i % 10 == 0:
            print(f"{i}/{len(ims)} images, {(time.time() - t0) / 60:.0f} min", flush=True)
    e.write_atomic(WORK / "DONE.json", json.dumps({"images": len(ims), "made_at": datetime.now().isoformat(timespec="seconds"), "device": device}))
    print("DONE", flush=True)


def pack(drive):
    import shutil, zipfile
    t = reference()[["crop_id", "image", "part", *XY]]
    c, d = json.loads(CFG.read_text(encoding="utf-8")), json.loads(DET.read_text(encoding="utf-8"))
    rel = ["ops/tools/e2e_gray_test.py", *[x for x in e.CODE if not x.endswith("final_stage2_gray.json")], CFG.relative_to(V2).as_posix(),
           c["sam"]["weights"], *[x["weights"] for x in d["detectors"]]]
    for q in c["seeds"]:
        for k in ("filter", "health"):
            rel += [q[f"{k}_weights"], (Path(q[f"{k}_weights"]).parent / "run.json").as_posix()]
    rel = list(dict.fromkeys(rel + ["data/Coralnet/" + i for i in sorted(t.image.unique())]))
    assert not any(w in r.lower() for r in rel for w in ("label", "local_key", "predictions"))
    WORK.mkdir(parents=True, exist_ok=True); z = WORK / "bundle.zip"
    with zipfile.ZipFile(z, "w", zipfile.ZIP_STORED) as f:
        for r in rel:
            f.write(V2 / r, r)
        f.writestr("table.csv", t.to_csv(index=False))
    drive.mkdir(parents=True, exist_ok=False); shutil.copyfile(z, drive / "bundle.zip")
    man = {"entry": "V2-0499", "zip": "bundle.zip", "zip_sha256": e.sha256_file(z), "files": len(rel) + 1, "contains_test_key": False}
    assert e.sha256_file(drive / "bundle.zip") == man["zip_sha256"]
    (drive / "MANIFEST.json").write_text(json.dumps(man, indent=1)); print(man, round(z.stat().st_size / 1e9, 2), "GB")


def score(out=None):
    global WORK
    WORK = out or WORK
    from run_stage2_test import scores
    assert (WORK / "DONE.json").exists(), "not finished"
    assert not (OUT / "result.json").exists(), "already scored: once only"
    t = reference(); key = pd.read_csv(HYB / "local_key.csv").set_index("crop_id").label
    assert e.sha256_file(HYB / "local_key.csv") == json.loads((HYB / "LOCAL_SCORING.json").read_text())["local_key_sha256"]
    m, seen, nd = {}, set(), 0
    for p in (WORK / "units").glob("*.json"):
        u = json.loads(p.read_text()); seen |= set(u["crop_ids"]); nd += u["n_det"]; m.update(u["matched"])
    assert seen == set(t.crop_id)
    st = pd.read_csv(V2 / "ops/results/stage2_test_b20/predictions.csv").set_index("crop_id").pred
    r = pd.DataFrame(dict(crop_id=t.crop_id, image=t.image, part=t.part, label=key.loc[t.crop_id].values,
                          pred=[m[c]["label"] if c in m else "" for c in t.crop_id], stored=st.loc[t.crop_id].values))

    def three(x):
        s = scores(x[["image", "label", "pred"]]); y = x[x.pred != ""]
        return [float((x.pred != "").mean()), s["macro_f1"], float(np.nanmean([s["recall_end_to_end"][c] for c in H])),
                scores(y.assign(pred=y.stored)[["image", "label", "pred"]])["macro_f1"]]

    def block(x):
        by = [g for _, g in x.groupby("image")]; rng = np.random.default_rng(0)
        B = np.array([three(pd.concat([by[i] for i in rng.integers(0, len(by), len(by))])) for _ in range(2000)]); v = three(x)
        return {"images": len(by), "patches": len(x), "found": int((x.pred != "").sum()), **{n: {"value": round(v[i], 4),
                "ci95": [round(float(q), 4) for q in np.nanpercentile(B[:, i], [2.5, 97.5])]} for i, n in enumerate(
                ("share_found", "macro_f1_found", "mean_health_found_and_correct", "macro_f1_stored_same_patches"))}}
    s = scores(r[["image", "label", "pred"]])
    res = {"entry": "V2-0499", "approval": PHRASE, "made_at": datetime.now().isoformat(timespec="seconds"), "detections": nd,
           "pooled": block(r), "part_A": block(r[r.part == "A"]), "part_B": block(r[r.part == "B"]),
           "accuracy_found_5_classes": round(float((r[r.pred != ""].pred == r[r.pred != ""].label).mean()), 4),
           "coral_rejected": round(s["coral_rejected"], 4), "others_rejected": round(s["others_rejected"], 4)}
    OUT.mkdir(parents=True, exist_ok=True); r.to_csv(OUT / "predictions.csv", index=False)
    (OUT / "result.json").write_text(json.dumps(res, indent=1), encoding="utf-8"); print(json.dumps(res, indent=1))


if __name__ == "__main__":
    a = argparse.ArgumentParser(); a.add_argument("--approval"); a.add_argument("--check", type=int); a.add_argument("--infer", action="store_true"); a.add_argument("--score", action="store_true"); a.add_argument("--pack", type=Path); a.add_argument("--table", type=Path); a.add_argument("--out", type=Path); a.add_argument("--device", default="cpu")
    a = a.parse_args()
    if a.check:
        check(a.check)
    else:
        gate(a.approval); pack(a.pack) if a.pack else infer(a.table, a.out, a.device) if a.infer else score(a.out) if a.score else None
