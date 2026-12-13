"""
stage2_dca_gap.py -- V2-0228: why does E3x combined reproduce fewer of the labelled DCA patches (0.63 vs 0.82-0.84 for LC/PB/DC, V2-0227)?
Validation photos only (the same 1,267 Stage 2 val + holdout patches). For every patch E3x combined did NOT match, one reason, checked in
this order (first that applies):
  boxed differently   a kept E3x combined box overlaps the patch box with 0.3 <= IoU < 0.5
  low score           a group found by all 3 detectors overlaps it at IoU >= 0.5 but scores below the threshold 0.51432
  1-2 detectors only  a group found by only 1 or 2 detectors overlaps it at IoU >= 0.5 (dropped by "all 3 must agree")
  weak trace          some detector box or group overlaps it at 0.3 <= IoU < 0.5
  not detected        nothing overlaps it at IoU >= 0.3
Also: the old (D3x seed-0) box confidence and the patch size, matched vs unmatched, per label; a picture sheet of missed and found DCA.
  & $env:THESIS_PY ops/tools/stage2_dca_gap.py            (laptop CPU, resumable)
"""
from __future__ import annotations

import json
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import combined_detector as cd  # noqa: E402
import eval_coralnet as ec  # noqa: E402
from make_stage2_crops import LIB  # noqa: E402
from stage2_combined_check import OUT as CHECK, reference  # noqa: E402

V2 = HERE.parents[1]
OUT = V2 / "ops" / "results" / "stage2_dca_gap"
SHEET = V2 / "ops" / "reports" / "dca_gap_20261104"
ORDER = ["one box for two patches", "boxed differently", "low score", "1-2 detectors only", "weak trace", "not detected"]


def best(boxes, conf, ref):
    b = np.asarray(boxes, float).reshape(-1, 4)
    if not len(b):
        return 0.0, None
    iou = ec.iou_matrix(b, np.asarray(ref, float)[None])[:, 0]
    j = int(iou.argmax())
    return float(iou[j]), (float(conf[j]) if conf is not None else None)


def reason(raw, ref, thr):
    g3 = cd.combine(raw, 0.50, 3); g1 = cd.combine(raw, 0.50, 1)
    keep = [(b, c) for b, c in zip(g3["boxes"], g3["conf"]) if c >= thr]
    ik, _ = best([b for b, _ in keep], None, ref)
    i3, s3 = best(g3["boxes"], g3["conf"], ref)
    i1, s1 = best(g1["boxes"], g1["conf"], ref)
    ir = max([best(r["boxes"], r["conf"], ref)[0] for r in raw] + [0.0])
    info = dict(iou_kept=round(ik, 3), iou_all3=round(i3, 3), score_all3=s3, iou_any=round(i1, 3), score_any=s1, iou_raw=round(ir, 3))
    if ik >= 0.5:                                                        # a kept box overlaps it, but the one-to-one match gave
        return "one box for two patches", info                           # that box to a neighbouring patch (V2-0228 check)
    if 0.3 <= ik < 0.5:
        return "boxed differently", info
    if i3 >= 0.5:
        return "low score", info
    if i1 >= 0.5:
        return "1-2 detectors only", info
    if max(ik, i3, i1, ir) >= 0.3:
        return "weak trace", info
    return "not detected", info


def sheet(rows: pd.DataFrame, path: Path, title: str, n: int = 24, cols: int = 6, side: int = 150) -> None:
    from PIL import Image, ImageDraw
    rows = rows.sample(min(n, len(rows)), random_state=0) if len(rows) else rows
    k = len(rows); r = max(1, -(-k // cols))
    im = Image.new("RGB", (cols * side, r * (side + 14) + 22), (255, 255, 255))
    d = ImageDraw.Draw(im); d.text((4, 4), title, fill=(0, 0, 0))
    for i, x in enumerate(rows.itertuples()):
        c = Image.open(x.old_crop).convert("RGB"); c.thumbnail((side - 4, side - 4))
        ox, oy = (i % cols) * side, 22 + (i // cols) * (side + 14)
        w = x.why if isinstance(getattr(x, "why", None), str) else "found"
        im.paste(c, (ox + 2, oy + 2)); d.text((ox + 2, oy + side - 2), w[:24], fill=(160, 0, 0))
    path.parent.mkdir(parents=True, exist_ok=True); im.save(path, quality=90)


def main() -> None:
    cfg = json.loads(cd.CFG.read_text(encoding="utf-8")); thr = cfg["threshold"]
    tab = pd.read_csv(CHECK / "table.csv")
    ref = reference().set_index("crop_id")
    crops = pd.concat([pd.read_csv(V2 / "data" / "stage2-crops" / b / "crops.csv") for b in sorted({Path(c).parent.name for c in ref.crop_dir})])
    old_conf = crops.drop_duplicates("crop_id").set_index("crop_id")["conf"]
    tab["old_conf"] = tab.crop_id.map(old_conf); tab["old_crop"] = tab.crop_id.map(ref.old_crop)
    miss = tab[~tab.matched]
    (OUT / "units").mkdir(parents=True, exist_ok=True)
    det = cd.CombinedDetector(); t0 = time.time(); rows = []
    photos = sorted(miss.image.unique())
    for k, name in enumerate(photos, 1):
        u = OUT / "units" / (name.replace("/", "__") + ".json")
        if u.exists():
            rows += json.loads(u.read_text(encoding="utf-8")); continue
        raw = det.photo(LIB / name)["raw"]
        out = []
        for x in miss[miss.image == name].itertuples():
            why, info = reason(raw, [x.x1, x.y1, x.x2, x.y2], thr)
            out.append(dict(crop_id=x.crop_id, why=why, **info))
        u.write_text(json.dumps(out), encoding="utf-8"); rows += out
        print(f"[{k}/{len(photos)}] {name}: {len(out)} missed patches, {(time.time() - t0) / 60:.1f} min", flush=True)
    for r in rows:                                                       # units written before the extra reason existed
        if r["why"] == "low score" and r["iou_kept"] >= 0.5:
            r["why"] = "one box for two patches"
    why = pd.DataFrame(rows).set_index("crop_id")
    tab = tab.join(why, on="crop_id")
    tab["side"] = tab.old_long_side
    labels = ["LC", "PB", "DC", "DCA", "OTHERS"]
    res = {"entry": "V2-0228", "threshold": thr, "split": "Stage 2 val + holdout (validation)",
           "missed_by_reason": {lab: {w: int(((tab.label == lab) & (tab.why == w)).sum()) for w in ORDER} for lab in labels},
           "n": {lab: int((tab.label == lab).sum()) for lab in labels},
           "n_missed": {lab: int(((tab.label == lab) & ~tab.matched).sum()) for lab in labels},
           "old_conf_median": {lab: {"matched": round(float(tab[(tab.label == lab) & tab.matched].old_conf.median()), 3),
                                     "missed": round(float(tab[(tab.label == lab) & ~tab.matched].old_conf.median()), 3)} for lab in labels},
           "patch_long_side_median": {lab: {"matched": float(tab[(tab.label == lab) & tab.matched].side.median()),
                                            "missed": float(tab[(tab.label == lab) & ~tab.matched].side.median())} for lab in labels}}
    OUT.mkdir(parents=True, exist_ok=True)
    tab.drop(columns=["old_crop"]).to_csv(OUT / "patches.csv", index=False)
    (OUT / "result.json").write_text(json.dumps(res, indent=1), encoding="utf-8")
    dca = tab[tab.label == "DCA"]
    sheet(dca[~dca.matched], SHEET / "dca_missed.jpg", "DCA patches E3x combined did not box (reason under each)")
    sheet(dca[dca.matched], SHEET / "dca_found.jpg", "DCA patches E3x combined did box")
    print(json.dumps(res, indent=1))


if __name__ == "__main__":
    main()
