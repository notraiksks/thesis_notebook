"""Unit tests for ops/tools/run_stage2_test.py and ops/tools/stage2_select.py (synthetic data only).
Run: & $env:THESIS_PY Pipeline-V2\\ops\\tests\\test_stage2_e2e.py"""
import sys
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
import run_stage2_test as rs  # noqa: E402
import stage2_select as ss  # noqa: E402


def test_match_greedy_by_confidence():
    ref = np.array([[0, 0, 10, 10], [20, 20, 30, 30]], float)
    det = np.array([[0, 0, 10, 11], [1, 0, 10, 10], [50, 50, 60, 60]], float)
    m = rs.match(det, np.array([0.5, 0.9, 0.8]), ref)
    assert m == {0: 1}, m                                   # the more confident of the two overlapping detections wins; ref 1 missed


def test_scores_counts_missed_as_errors():
    rows = pd.DataFrame(dict(image=["a"] * 5, label=["LC", "LC", "PB", "OTHERS", "DC"], pred=["LC", "", "DC", "OTHERS", "DC"]))
    s = rs.scores(rows)
    assert s["n_matched"] == 4 and s["recall_end_to_end"]["LC"] == 0.5 and s["recall_matched"]["LC"] == 1.0
    assert s["others_rejected"] == 1.0 and s["coral_rejected"] == 0.0
    # F1: LC 1, PB 0 (missed), DC 2/3 (1 tp, 1 fp), DCA absent -> nan, macro over present = (1 + 0 + 2/3) / 3
    assert abs(s["macro_f1"] - (1 + 0 + 2 / 3) / 3) < 1e-9


def test_filter_threshold_keeps_95_percent():
    p = np.linspace(0, 1, 100)
    vp = pd.DataFrame(dict(y=[0] * 100 + [1] * 5, p_OTHERS=list(p) + [0.99] * 5))
    t = ss.filter_threshold(vp)
    kept = (vp[vp.y == 0].p_OTHERS < t).mean()
    assert kept >= 0.95 and (vp[vp.y == 0].p_OTHERS < np.nextafter(t, 0) - 1e-9).mean() < 0.96


if __name__ == "__main__":
    tests = [test_match_greedy_by_confidence, test_scores_counts_missed_as_errors, test_filter_threshold_keeps_95_percent]
    for t in tests:
        t()
        print("ok  ", t.__name__)
    print(f"{len(tests)} tests passed")
