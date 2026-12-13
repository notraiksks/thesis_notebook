"""Unit tests for ops/tools/run_det_test.py and ops/tools/seed_mean_ci.py (synthetic boxes only; no det_test data is read).
Run: & $env:THESIS_PY Pipeline-V2\\ops\\tests\\test_det_test.py"""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
import eval_coralnet as ec  # noqa: E402
import run_det_test as rt  # noqa: E402
from seed_mean_ci import seed_mean_ci  # noqa: E402


def test_inter_boxer():
    gt = {"images": {
        "x.jpg": {"boxes": {"A": [[0, 0, 10, 10], [20, 20, 30, 30]], "B": [[0, 0, 10, 10]]}},        # double-boxed: B finds 1 of A's 2
        "y.jpg": {"boxes": {"A": [[0, 0, 10, 10]]}}}}                                                 # single boxer: ignored
    r = rt.inter_boxer(gt)
    assert r["B_vs_A"] == 0.5 and r["A_vs_B"] == 1.0 and r["mean"] == 0.75 and r["n_images"] == 1, r


def test_inter_boxer_none():
    assert rt.inter_boxer({"images": {"y.jpg": {"boxes": {"A": [[0, 0, 1, 1]]}}}})["mean"] is None


def test_seed_mean_ci_point_is_mean_of_seeds():
    gt = {"split": "det_val", "images": {f"{i}.jpg": {"width": 100, "boxes": {"A": [[0, 0, 50, 50], [60, 60, 90, 90]]}} for i in range(4)}}
    hit = {"boxes": [[0, 0, 50, 50]], "conf": [0.9]}
    both = {"boxes": [[0, 0, 50, 50], [60, 60, 90, 90]], "conf": [0.9, 0.8]}
    p1 = {"images": {k: hit for k in gt["images"]}}                                                # recall 0.5
    p2 = {"images": {k: both for k in gt["images"]}}                                               # recall 1.0
    recs = {"s1": ec.per_image_records(p1, gt, False), "s2": ec.per_image_records(p2, gt, False)}
    r = seed_mean_ci(recs, {"s1": 0.5, "s2": 0.5}, n=200)
    assert r["recall"]["mean"] == 0.75 and r["recall"]["ci95"] == [0.75, 0.75], r                  # identical images -> no spread
    assert np.isclose(r["precision"]["mean"], 1.0)


if __name__ == "__main__":
    tests = [test_inter_boxer, test_inter_boxer_none, test_seed_mean_ci_point_is_mean_of_seeds]
    for t in tests:
        t()
        print("ok  ", t.__name__)
    print(f"{len(tests)} tests passed")
