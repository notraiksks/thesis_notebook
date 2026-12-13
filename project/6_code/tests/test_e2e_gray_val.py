"""Tests for ops/tools/e2e_gray_val.py (V2-0320): matching = run_stage2_test.match, the reference boxes cut the stored patches exactly,
test photos and test paths are refused, and the OLD path (ready patch) equals GrayStage2.classify (photo) on 2 boxes of 1 validation
photo (CPU; set E2E_SKIP_MODELS=1 to skip the model check). Validation data only.
Run: & $env:THESIS_PY -B ops/tests/test_e2e_gray_val.py"""
import os
import sys
from pathlib import Path

import numpy as np
import pandas as pd
from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "ops" / "tools"), str(ROOT / "ops")]
import e2e_gray_val as e  # noqa: E402

REF = e.reference()
PHOTO = REF.groupby("image").size().sort_values(kind="stable").index[-1]      # the photo with most labelled patches


def test_match_equals_run_stage2_test():
    import run_stage2_test as rt
    prev = pd.read_csv(e.PREV)
    g = prev[prev.image == PHOTO]
    ref_b = g[["x1", "y1", "x2", "y2"]].to_numpy(float)
    det = g[g.matched]
    det_b, det_c = det[["bx1", "by1", "bx2", "by2"]].to_numpy(float), det.det_score.to_numpy(float)
    assert e.match(det_b, det_c, ref_b) == rt.match(det_b, det_c, ref_b)
    assert sorted(e.match(det_b, det_c, ref_b)) == [i for i, m in enumerate(g.matched) if m]
    rng = np.random.default_rng(1)
    for _ in range(20):
        a = rng.uniform(0, 500, (6, 2)); b = a + rng.uniform(20, 120, (6, 2)); r = np.hstack([a, b])
        d = r[:4] + rng.normal(0, 15, (4, 4)); c = rng.uniform(0.5, 1, 4)
        assert e.match(d, c, r) == rt.match(d, c, r)
    assert e.match(np.zeros((0, 4)), [], ref_b) == {}


def test_reference_cuts_stored_patches():
    from stage2_a20 import colony_crop
    g = REF[REF.image == PHOTO].head(3)
    with Image.open(ROOT / g.photo.iloc[0]) as im:
        photo = im.convert("RGB")
    for r in g.itertuples():
        crop, inner = colony_crop(photo, [r.x1, r.y1, r.x2, r.y2])
        assert np.array_equal(np.asarray(crop), np.asarray(Image.open(ROOT / r.old_crop).convert("RGB"))), r.crop_id
        assert np.allclose(inner, [r.ix1, r.iy1, r.ix2, r.iy2], atol=1e-9)


def test_refuses_test_material():
    assert e.is_test_path("data/stage2-crops/test/part_b/crops/x.jpg") and e.is_test_path("data/Detector-Boxing/labels/A_test2/a.txt")
    assert not e.is_test_path(REF.photo.iloc[0]) and not e.is_test_path(REF.old_crop.iloc[0])
    sel = pd.read_csv(ROOT / "data/Detector-Boxing/selection.csv")
    bad = REF.head(2).copy()
    bad.loc[bad.index[0], "photo"] = "data/Coralnet/" + sel.loc[sel.det_split == "det_test", "v2_relpath"].iloc[0]
    try:
        e.bundle_files(bad)
    except SystemExit as x:
        assert "refusing" in str(x)
    else:
        raise AssertionError("a det_test photo was accepted")
    assert not (set(REF.image) & e.test_photos())
    assert REF.image.isin(e.a8_test_photos()).sum() > 0             # flagged, allowed (Stage 2 validation quadrats)


def test_old_path_equals_classify():
    if os.environ.get("E2E_SKIP_MODELS") == "1":
        print("skipped (E2E_SKIP_MODELS=1)")
        return
    from stage2_a20 import GrayStage2, colony_crop
    s2 = GrayStage2(ROOT / e.CFG_S2, "cpu", ROOT)
    g = REF[REF.image == PHOTO].head(2)
    with Image.open(ROOT / g.photo.iloc[0]) as im:
        photo = im.convert("RGB")
    boxes = g[["x1", "y1", "x2", "y2"]].to_numpy(float).tolist()
    a = s2.classify(photo, boxes)
    crops = [colony_crop(photo, b) for b in boxes]
    b = e.classify_crops(s2, [c for c, _ in crops], [i for _, i in crops])
    for x, y in zip(a, b):
        for k in ["p_others"] + [f"p_{c}" for c in e.HEALTH]:
            assert abs(x[k] - y[k]) < 1e-6, (k, x[k], y[k])


def test_setups_v2_0350():
    """V2-0350: both Stage 2 setups resolve; the new setup's saved validation outputs cover every table patch."""
    import json as _json
    tab = pd.read_csv(e.WORK / "table.csv")
    for name in e.SETUPS:
        cfg = _json.loads((ROOT / e.SETUPS[name]).read_text(encoding="utf-8"))
        assert len(cfg["seeds"]) == 3 and 0 < cfg["filter_threshold_p_others"] < 1
        for paths in e.parity_sources(name).values():
            assert len(paths) == 3
            for p in paths:
                z = np.load(p)
                assert set(tab.crop_id) <= set(z["crop_ids"].tolist()), p
    files = [r for _, r in e.bundle_files(e.reference().head(2), ("frozen", "new"))]
    assert e.CFG_S2 in files and e.CFG_NEW in files and len(files) == len(set(files))


if __name__ == "__main__":
    tests = [v for k, v in dict(globals()).items() if k.startswith("test_")]
    for t in tests:
        t()
        print("ok  ", t.__name__)
    print(f"{len(tests)} tests passed")
