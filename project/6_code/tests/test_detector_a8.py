"""Unit tests for ops/tools/detector_a8.py: the A8 choice rule and the per-folder prediction joiner (eval_coralnet.predict replaced by a
fake; no model, no project labels). Run: & $env:THESIS_PY Pipeline-V2\\ops\\tests\\test_detector_a8.py"""
import json
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
import detector_a8 as da  # noqa: E402


def test_a8_choice():
    assert da.a8_choice([0.70, 0.70, 0.70], [0.66, 0.66, 0.66], [0.6] * 3, [0.7] * 3)["selected"] == "E3x", "+0.04 wins"
    c = da.a8_choice([0.68, 0.68, 0.68], [0.66, 0.66, 0.66], [0.6] * 3, [0.7] * 3)
    assert c["selected"] == "D3x" and c["recall_difference"] == 0.02, "+0.02 exactly is a tie; lower mAP50 -> D3x stays"
    assert da.a8_choice([0.67] * 3, [0.66] * 3, [0.71] * 3, [0.70] * 3)["selected"] == "E3x", "tie broken by higher mAP50"
    assert da.a8_choice([0.67] * 3, [0.66] * 3, [0.70] * 3, [0.70] * 3)["selected"] == "D3x", "still tied -> D3x"
    assert da.a8_choice([0.60] * 3, [0.66] * 3, [0.9] * 3, [0.7] * 3)["selected"] == "D3x", "-0.06: D3x better, mAP50 not used"
    assert da.a8_choice([0.6801, 0.68, 0.68], [0.66] * 3, [0.6] * 3, [0.7] * 3)["recall_mean"]["E3x"] == 0.68, "means rounded first"


def test_a8_tie_band_both_directions():
    """Rai, V2-0192: 'Within 0.02 either way = tie' (preregistration_v2.json A8 selection)."""
    c = da.a8_choice([0.6424] * 3, [0.6601] * 3, [0.6825] * 3, [0.6771] * 3)
    assert c["recall_difference"] == -0.0177 and c["selected"] == "E3x", "E3x 0.0177 lower = tie; higher mAP50 -> E3x"
    assert da.a8_choice([0.6424] * 3, [0.6601] * 3, [0.6700] * 3, [0.6771] * 3)["selected"] == "D3x", "same tie, lower mAP50 -> D3x"
    c = da.a8_choice([0.64] * 3, [0.66] * 3, [0.9] * 3, [0.7] * 3)
    assert c["recall_difference"] == -0.02 and c["selected"] == "E3x", "-0.02 exactly is within the band: mAP50 decides"
    c = da.a8_choice([0.6399] * 3, [0.66] * 3, [0.9] * 3, [0.7] * 3)
    assert c["recall_difference"] == -0.0201 and c["selected"] == "D3x", "lower by more than 0.02: D3x, mAP50 not used"
    c = da.a8_choice([0.6801] * 3, [0.66] * 3, [0.1] * 3, [0.7] * 3)
    assert c["recall_difference"] == 0.0201 and c["selected"] == "E3x", "more than 0.02 higher wins outright"


def test_predict_files_one_call_per_folder():
    calls = []

    def fake_predict(weights, gt, mode, imgsz, device, out, images_dir=None):
        calls.append((Path(images_dir).as_posix(), sorted(gt["images"])))
        p = {"weights": weights, "mode": mode, "split": gt["split"], "images": {n: {"boxes": [], "conf": []} for n in gt["images"]}}
        Path(out).write_text(json.dumps(p), encoding="utf-8")
        return p

    real = da.ec.predict
    da.ec.predict = fake_predict
    try:
        gt = {"split": "det_val", "images": {"B.JPG": {"file": "data/x/B.JPG"}, "A.JPG": {"file": "data/y/A.JPG"},
                                             "C.JPG": {"file": "data/x/C.JPG"}}}
        with tempfile.TemporaryDirectory() as t:
            out = Path(t) / "p.json"
            p = da.predict_files("w.pt", gt, "whole", 1280, "cpu", out)
            assert list(p["images"]) == ["A.JPG", "B.JPG", "C.JPG"] and json.loads(out.read_text(encoding="utf-8")) == p
            assert not (Path(t) / "p.json.part").exists()
        assert [(Path(d).relative_to(da.V2).as_posix(), n) for d, n in calls] == [("data/x", ["B.JPG", "C.JPG"]), ("data/y", ["A.JPG"])]
        try:
            da.predict_files("w.pt", {"split": "det_val", "images": {"A.JPG": {"file": "data/y/Z.JPG"}}}, "whole", 1280, "cpu", out)
            raise AssertionError("a file with another name must stop")
        except SystemExit:
            pass
    finally:
        da.ec.predict = real


if __name__ == "__main__":
    tests = [v for k, v in dict(globals()).items() if k.startswith("test_")]
    for fn in tests:
        fn()
        print(f"ok   {fn.__name__}")
    print(f"{len(tests)} tests passed")
