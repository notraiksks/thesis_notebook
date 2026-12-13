"""Unit tests for ops/tools/combined_detector.py (E3x combined; synthetic boxes only, no photos or test data are read).
Run: & $env:THESIS_PY ops/tests/test_combined_detector.py"""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
import combined_detector as cd  # noqa: E402
import eval_coralnet as ec  # noqa: E402


def det(boxes, conf):
    return {"boxes": boxes, "conf": conf}


def test_all_three_agree_one_group_highest_confidence():
    g = cd.combine([det([[0, 0, 10, 10]], [0.9]), det([[1, 0, 11, 10]], [0.6]), det([[0, 1, 10, 11]], [0.3])])
    assert len(g["boxes"]) == 1 and np.isclose(g["conf"][0], 0.9)                    # 0.9 x 3/3
    w = np.array([0.9, 0.6, 0.3])
    expect = (np.array([[0, 0, 10, 10], [1, 0, 11, 10], [0, 1, 10, 11]]) * w[:, None]).sum(0) / w.sum()
    assert np.allclose(g["boxes"][0], expect)


def test_found_by_two_dropped_unless_two_allowed():
    p = [det([[0, 0, 10, 10]], [0.9]), det([[0, 0, 10, 10]], [0.8]), det([], [])]
    assert cd.combine(p)["boxes"] == []
    g = cd.combine(p, min_detectors=2)
    assert len(g["conf"]) == 1 and np.isclose(g["conf"][0], 0.9 * 2 / 3)


def test_two_boxes_of_one_detector_count_once():
    p = [det([[0, 0, 10, 10], [0, 0, 10, 9]], [0.9, 0.8]), det([], []), det([], [])]
    g = cd.combine(p, min_detectors=1)
    assert len(g["conf"]) == 1 and np.isclose(g["conf"][0], 0.9 / 3)                 # one detector found it


def test_separate_boxes_stay_separate():
    p = [det([[0, 0, 10, 10], [50, 50, 60, 60]], [0.9, 0.7])] * 3
    g = cd.combine(p)
    assert len(g["boxes"]) == 2 and sorted(np.round(g["conf"], 6)) == [0.7, 0.9]


def test_pick_is_highest_recall_at_precision_floor():
    rng = np.random.default_rng(0)
    gt = {"split": "det_val", "images": {}}
    preds = {"mode": "whole", "images": {}}
    for i in range(6):
        g = [[x, 0, x + 10, 10] for x in range(0, 100, 20)]
        gt["images"][f"{i}.jpg"] = {"width": 200, "boxes": {"A": g}}
        hits = [b for b in g if rng.random() < 0.7]
        miss = [[x, 50, x + 10, 60] for x in range(0, 60, 20)]
        preds["images"][f"{i}.jpg"] = {"boxes": hits + miss, "conf": list(np.round(rng.random(len(hits) + len(miss)), 3))}
    t = cd.Counts(preds, gt)
    recs = ec.per_image_records(preds, gt, False)
    for floor in (0.5, 0.6, 0.7):
        best = max((ec.prf(*ec.counts_at(recs, c))[0], c) for c in t.c if ec.prf(*ec.counts_at(recs, c))[1] >= floor)
        ties = [c for c in t.c if ec.prf(*ec.counts_at(recs, c))[1] >= floor and np.isclose(ec.prf(*ec.counts_at(recs, c))[0], best[0])]
        assert np.isclose(t.pick(np.arange(6), floor), max(ties)), floor
        thr = t.pick(np.arange(6), floor)
        assert np.allclose(np.array([t.at(i, thr) for i in range(6)]).sum(0), ec.counts_at(recs, thr))


if __name__ == "__main__":
    tests = [v for k, v in dict(globals()).items() if k.startswith("test_")]
    for fn in tests:
        fn()
        print(f"ok   {fn.__name__}")
    print(f"{len(tests)} tests passed")
