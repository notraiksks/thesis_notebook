"""Tests for ops/tools/stage2_a20.py (V2-0315): the label steps give the project's files byte for byte; masks, gray composite and
patch cutting behave as in A20; the frozen Gray outputs give the frozen threshold and score. Reads data/ and ops/results; no GPU,
no test data. Run: & $env:THESIS_PY -B ops/tests/test_stage2_a20.py"""
import json
import sys
import tempfile
from pathlib import Path

import numpy as np
import pandas as pd
from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(ROOT / "ops" / "tools"), str(ROOT / "ops")]
import stage2_a20 as a  # noqa: E402


def test_label_chain_byte_identical():
    with tempfile.TemporaryDirectory() as tmp:
        files = a.label_chain(Path(tmp))
        assert len(files) == 7                              # six earlier label files + b20 (V2-0338)
        for rel, p in files.items():
            assert a.sha(p) == a.sha(a.S2 / rel), rel


def test_effective_mask_fallback_and_composite():
    raw = np.zeros((10, 10), bool)
    raw[4:6, 4:5] = True                                   # 2 px of a 100 px box -> < 5% -> whole patch
    m, frac, fb = a.effective_mask(raw, [0, 0, 10, 10])
    assert fb and m.all() and abs(frac - 0.02) < 1e-9
    raw[2:8, 2:8] = True
    m, _, fb = a.effective_mask(raw, [0, 0, 10, 10])
    assert not fb and (m == raw).all()
    im = Image.fromarray(np.dstack([np.full((10, 10), 200, np.uint8), np.zeros((10, 10), np.uint8), np.zeros((10, 10), np.uint8)]))
    out = np.asarray(a.composite(im, m))
    assert (out[3, 3] == [200, 0, 0]).all() and out[0, 0, 0] == out[0, 0, 1] == out[0, 0, 2]   # colony kept, background gray


def test_colony_crop_equals_stored_patch():
    import make_stage2_crops as mc
    lab = pd.read_csv(a.S2 / "validation_review20261107" / "labels.csv")
    r = lab[lab.status == "used"].iloc[0]
    c = pd.read_csv(ROOT / r.crop_dir / ".." / "crops.csv").set_index("crop_id").loc[r.crop_id]
    crop, inner = a.colony_crop(Image.open(mc.LIB / r.image).convert("RGB"), [c.x1, c.y1, c.x2, c.y2])
    assert np.array_equal(np.asarray(crop), np.asarray(Image.open(ROOT / r.crop_dir / f"{r.crop_id}.jpg").convert("RGB")))
    assert abs(inner[0] - (c.x1 - c.cx1)) < 1e-9


def test_frozen_outputs_give_frozen_threshold():
    import stage2_a12_a14 as s
    fin = json.loads((ROOT / "ops/configs/final_stage2_gray.json").read_text(encoding="utf-8"))
    val = pd.read_csv(a.S2 / "validation_review20261107" / "labels.csv")
    val = val[val.status == "used"].reset_index(drop=True)
    runs = ROOT / "ops/results/a20_run_review/runs"
    mean = lambda m: np.mean([np.load(runs / f"{m}_s{k}" / "predictions.npz")["probabilities"].mean(1) for k in range(3)], 0)
    sc, t = s.cascade(mean("filter"), mean("gray"), val)
    assert abs(t - fin["filter_threshold_p_others"]) < 1e-9
    assert abs(sc["macro_f1"] - fin["selection_evidence"]["validation"]["macro_f1"]["Gray"]) < 1e-9


if __name__ == "__main__":
    tests = [v for k, v in dict(globals()).items() if k.startswith("test_")]
    for t in tests:
        t()
        print("ok  ", t.__name__)
    print(f"{len(tests)} tests passed")
