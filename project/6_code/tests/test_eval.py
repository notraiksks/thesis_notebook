"""Unit tests for the CoralNet detector scoring (ops/tools/eval_coralnet.py): synthetic boxes only, no project labels.
Run: & $env:THESIS_PY Pipeline-V2\\ops\\tests\\test_eval.py"""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
import eval_coralnet as ev  # noqa: E402


def gt_of(boxes, boxers=("A",), w=1000):
    return {"split": "det_val", "images": {"im1.JPG": {"width": w, "height": w, "assigned": "+".join(boxers),
                                                       "boxes": {b: boxes for b in boxers}}}}


def test_iou():
    m = ev.iou_matrix([[0, 0, 10, 10]], [[0, 0, 10, 10], [5, 0, 15, 10], [20, 20, 30, 30]])
    assert np.allclose(m, [[1.0, 50 / 150, 0.0]])


def test_match_one_to_one_by_confidence():
    gt = np.array([[0, 0, 10, 10]])
    tp = ev.match([[0, 0, 10, 10], [0, 0, 10, 9]], [0.5, 0.9], gt)
    assert tp.tolist() == [False, True], "the higher-confidence box takes the GT; the duplicate is a false positive"
    assert ev.match([[0, 0, 10, 10]], [0.9], np.zeros((0, 4))).tolist() == [False]
    assert ev.match([[0, 0, 10, 4]], [0.9], gt).tolist() == [False], "IoU 0.4 < 0.5"


def test_perfect_predictions():
    boxes = [[0, 0, 100, 100], [200, 200, 300, 300]]
    s = ev.score({"mode": "whole", "images": {"im1.JPG": {"boxes": boxes, "conf": [0.9, 0.8]}}}, gt_of(boxes))
    assert s["recall"] == 1 and s["precision"] == 1 and s["ap50"] == 1


def test_threshold_maximises_f1():
    gt = [[0, 0, 100, 100], [200, 200, 300, 300]]
    preds = {"images": {"im1.JPG": {"boxes": gt + [[500, 500, 600, 600]], "conf": [0.9, 0.8, 0.3]}}}
    s = ev.score(preds, gt_of(gt))
    assert s["conf"] == 0.8 and s["recall"] == 1 and s["precision"] == 1, s
    fixed = ev.score(preds, gt_of(gt), conf=0.1)
    assert fixed["precision"] == round(2 / 3, 4) and fixed["recall"] == 1


def test_ap50_half():
    gt = [[0, 0, 100, 100], [200, 200, 300, 300]]
    s = ev.score({"images": {"im1.JPG": {"boxes": [[0, 0, 100, 100]], "conf": [0.9]}}}, gt_of(gt))
    assert s["recall"] == 0.5 and abs(s["ap50"] - 0.5) < 1e-9


def test_double_boxed_image_averages_boxers():
    g = gt_of([[0, 0, 100, 100]], boxers=("A", "B"))
    g["images"]["im1.JPG"]["boxes"]["B"] = [[0, 0, 100, 100], [200, 200, 300, 300]]
    s = ev.score({"images": {"im1.JPG": {"boxes": [[0, 0, 100, 100]], "conf": [0.9]}}}, g, conf=0.5)
    assert s["recall"] == round((1 + 1) / (1 + 2), 4), "weights 1/2 each: TP 1, GT 1.5"
    assert s["n_gt"] == 1.5


def test_protocol_drops_narrow_boxes():
    gt = [[0, 0, 100, 100], [500, 500, 505, 600]]                 # second GT is 5 px wide < 1% of 1000
    s = ev.score({"images": {"im1.JPG": {"boxes": [[0, 0, 100, 100], [700, 700, 703, 800]], "conf": [0.9, 0.95]}}}, gt_of(gt),
                 conf=0.5, protocol=True)
    assert s["recall"] == 1 and s["precision"] == 1, s


def test_tiles_cover_image_and_offsets():
    assert ev.tile_origins(2642, 640, 0.2) == [0, 512, 1024, 1536, 2002]
    assert ev.tile_origins(500, 640, 0.2) == [0]
    img = np.zeros((1300, 1300, 3), np.uint8)

    def fake(imgs, imgsz):                                       # one box at the centre of every input
        return [([[im.shape[1] / 2 - 5, im.shape[0] / 2 - 5, im.shape[1] / 2 + 5, im.shape[0] / 2 + 5]], [0.5]) for im in imgs]
    b, c = ev.predict_image(fake, img, "tiled", 640)
    centres = {((x1 + x2) / 2, (y1 + y2) / 2) for x1, y1, x2, y2 in b}
    assert (650, 650) in centres and (320, 320) in centres and (660 + 320, 660 + 320) in centres, centres
    bw, _ = ev.predict_image(fake, img, "whole", 640)
    assert len(bw) == 1


def test_nms_keeps_best():
    k = ev.nms(np.array([[0, 0, 10, 10], [0, 0, 10, 9.5], [50, 50, 60, 60]], float), np.array([0.3, 0.9, 0.5]))
    assert k.tolist() == [1, 2]


def test_bootstrap_deterministic():
    gt = [[0, 0, 100, 100], [200, 200, 300, 300]]
    p = {"images": {"im1.JPG": {"boxes": [[0, 0, 100, 100]], "conf": [0.9]}}}
    assert ev.score(p, gt_of(gt))["ci95"] == ev.score(p, gt_of(gt))["ci95"]


def test_result_names_round_trip():
    assert ev.result_name("abc", "whole", 1280, 1280, False) == "abc_whole", "default setting keeps the plain name"
    for infer, tta in ((1280, False), (1600, False), (1920, True), (1280, True)):
        name = ev.result_name("abc", "whole", infer, 1280, tta)
        assert ev.parse_result_name(name, 1280) == ("whole", infer, tta), name
    assert ev.parse_result_name("abc_tiled", 640) == ("tiled", 640, False)


def test_det_test_locked_without_phrase():
    try:
        ev.require_test_approval("APPROVE V2 TEST wrong")
    except SystemExit as e:
        assert "locked" in str(e)
    else:
        raise AssertionError("det_test must be locked")


if __name__ == "__main__":
    fns = [v for k, v in sorted(globals().items()) if k.startswith("test_")]
    for f in fns:
        f()
        print("ok  ", f.__name__)
    print(f"{len(fns)} tests passed")
