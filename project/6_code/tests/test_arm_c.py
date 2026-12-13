"""Unit test for the COCO -> YOLO conversion of ops/tools/build_arm_c.py (synthetic boxes only).
Run: & $env:THESIS_PY Pipeline-V2\\ops\\tests\\test_arm_c.py"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
import build_arm_c as bc  # noqa: E402


def test_coco_to_yolo():
    assert bc.coco_to_yolo([[100, 50, 200, 100]], 1000, 500) == ["0 0.200000 0.200000 0.200000 0.200000"]
    assert bc.coco_to_yolo([[-10, -10, 20, 20]], 100, 100) == ["0 0.050000 0.050000 0.100000 0.100000"], "clipped to the image"
    assert bc.coco_to_yolo([[150, 0, 10, 10]], 100, 100) == [], "box outside the image dropped"
    assert bc.coco_to_yolo([], 100, 100) == [], "background image: no lines"


if __name__ == "__main__":
    test_coco_to_yolo()
    print("ok   test_coco_to_yolo\n1 tests passed")
