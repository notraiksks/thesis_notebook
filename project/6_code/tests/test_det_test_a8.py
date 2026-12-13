r"""Unit tests for ops/tools/run_det_test_a8.py: the approval lock, Matthew's test-export reader (fake export, fake photos; no project
labels are read) and the half-weight scoring of double-boxed photos. Run: & $env:THESIS_PY Pipeline-V2\ops\tests\test_det_test_a8.py"""
import hashlib
import json
import sys
import tempfile
from pathlib import Path

import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
import run_det_test_a8 as rt  # noqa: E402


def exits(fn, *a):
    try:
        fn(*a)
    except SystemExit as e:
        return str(e)
    raise AssertionError("expected SystemExit")


def test_approval_lock():
    with tempfile.TemporaryDirectory() as t:
        f = Path(t) / "final_detector_a8.json"
        assert "does not exist" in exits(rt.require_approval, "APPROVE V2 TEST x", f)
        f.write_text('{"a": 1}', encoding="utf-8")
        h = hashlib.sha256(f.read_bytes()).hexdigest()[:10]
        assert h in exits(rt.require_approval, "APPROVE V2 TEST 0000000000", f)
        assert h in exits(rt.require_approval, f"approve v2 test {h}", f), "the phrase is exact"
        rt.require_approval(f"APPROVE V2 TEST {h}", f)
        f.write_text('{"a": 2}', encoding="utf-8")
        assert exits(rt.require_approval, f"APPROVE V2 TEST {h}", f), "a changed file needs a new phrase"


def fake_fb(t: Path, names, boxed):
    rows = []
    for n in names:
        sub = "Boxer-A-extra" if n.startswith("FB074") else "Boxer-A"
        (t / sub).mkdir(exist_ok=True)
        (t / sub / n).write_bytes(n.encode())
        rows.append(dict(image=n, split="test", width=100, height=80, sha256=hashlib.sha256(n.encode()).hexdigest()))
    rows.append(dict(image="FB001_X.JPG", split="train", width=100, height=80, sha256="-"))
    coco = {"categories": [{"id": 1, "name": "coral"}],
            "images": [{"id": i, "file_name": n.lower(), "width": 100, "height": 80} for i, n in enumerate(boxed)],
            "annotations": [{"image_id": 0, "bbox": [10, 10, 20, 30]}, {"image_id": 0, "bbox": [50, 5, 5, 5]}]}
    (t / "export.json").write_text(json.dumps(coco), encoding="utf-8")
    return pd.DataFrame(rows)


def test_fb_test_gt():
    with tempfile.TemporaryDirectory() as t:
        t = Path(t)
        names = ["FB071_A.JPG", "FB074_B.JPG"]
        sel = fake_fb(t, names, names)
        gt = rt.fb_test_gt(t / "export.json", sel, t)
        assert sorted(gt) == names and gt["FB071_A.JPG"]["boxes"] == {"A": [[10, 10, 30, 40], [50, 5, 55, 10]]}
        assert gt["FB074_B.JPG"]["boxes"] == {"A": []} and gt["FB074_B.JPG"]["file"].endswith("Boxer-A-extra/FB074_B.JPG")
        sel = fake_fb(t, names, names[:1])
        assert "no boxes exported" in exits(rt.fb_test_gt, t / "export.json", sel, t)
        sel = fake_fb(t, names, names)
        (t / "Boxer-A" / "FB071_A.JPG").write_bytes(b"other photo")
        assert "not the copy" in exits(rt.fb_test_gt, t / "export.json", sel, t)


def test_half_weight_and_parts():
    gt = {"split": "x", "iou_match": 0.5, "parts": {"old": ["a"], "new": ["b"]},
          "images": {"a": {"width": 100, "height": 100, "assigned": "A+B", "boxes": {"A": [[0, 0, 10, 10]], "B": [[50, 50, 60, 60]]}},
                     "b": {"width": 100, "height": 100, "assigned": "A", "boxes": {"A": [[0, 0, 10, 10], [20, 20, 30, 30]]}}}}
    preds = {"images": {"a": {"boxes": [[0, 0, 10, 10]], "conf": [0.9]}, "b": {"boxes": [[0, 0, 10, 10]], "conf": [0.9]}}}
    r = rt.scores({"r1": preds}, {"r1": 0.5}, gt)
    s = r["per_seed"][0]
    assert s["old"]["recall"] == 0.5, "photo a: found A's box, missed B's -> 0.5 + 0.5 half weights -> 0.5"
    assert s["new"]["recall"] == 0.5 and s["all"]["recall"] == round(1.5 / 3, 4), "weighted GT: 1 (a) + 2 (b) = 3, TP 0.5 + 1"
    assert r["mean"]["all"]["recall"]["mean"] == round(1.5 / 3, 4) and r["mean"]["all"]["n_seeds"] == 1
    assert np.isclose(r["mean"]["old"]["ap50_mean"], s["old"]["ap50"])


if __name__ == "__main__":
    tests = [v for k, v in dict(globals()).items() if k.startswith("test_")]
    for fn in tests:
        fn()
        print(f"ok   {fn.__name__}")
    print(f"{len(tests)} tests passed")
