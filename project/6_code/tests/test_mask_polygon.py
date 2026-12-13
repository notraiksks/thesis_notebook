"""Tests for stage2_a20.mask_polygon and GrayStage2.classify(return_masks=True) (V2-0342); no model weights needed."""
import sys
from pathlib import Path

import numpy as np
from PIL import Image

sys.path[:0] = [str(Path(__file__).resolve().parents[2] / "ops" / "tools"), str(Path(__file__).resolve().parents[2] / "ops")]
import stage2_a20 as s  # noqa: E402


def test_square_polygon_and_offset():
    m = np.zeros((50, 60), bool)
    m[10:30, 20:40] = True
    poly = s.mask_polygon(m, (100, 200))
    xs, ys = [p[0] for p in poly], [p[1] for p in poly]
    assert len(poly) == 4
    assert (min(xs), max(xs), min(ys), max(ys)) == (120, 139, 210, 229)


def test_largest_piece_only_and_empty():
    m = np.zeros((50, 50), bool)
    m[5:25, 5:25] = True
    m[40:43, 40:43] = True
    poly = s.mask_polygon(m)
    assert max(p[0] for p in poly) < 30
    assert s.mask_polygon(np.zeros((10, 10), bool)) == []


class _Fixed:
    """Stands in for a ResNet50: the same logits for every input."""

    def __init__(self, logits):
        import torch
        self.logits = torch.tensor(logits, dtype=torch.float32)

    def __call__(self, x):
        return self.logits.expand(x.shape[0], -1)


def _stub_stage2():
    g = s.GrayStage2.__new__(s.GrayStage2)
    g.device, g.threshold = "cpu", 0.5
    g.filters = [_Fixed([2.0, 0.0])]                 # CORAL
    g.healths = [_Fixed([0.0, 3.0, 0.0, 0.0])]       # PB
    g.mask = lambda crop, box: (np.pad(np.ones((crop.size[1] - 4, crop.size[0] - 4), bool), 2), False)
    return g


def test_return_masks_adds_outline_only():
    photo = Image.new("RGB", (300, 200), (40, 90, 120))
    boxes = [[50.0, 40.0, 150.0, 120.0]]
    g = _stub_stage2()
    plain = g.classify(photo, boxes)
    withm = g.classify(photo, boxes, return_masks=True)
    assert "mask_polygon" not in plain[0]
    poly = withm.pop(0).pop("mask_polygon")
    assert withm == [] and plain[0]["label"] == "PB"
    x1, y1, x2, y2 = s.crop_box(boxes[0], 300, 200, 0.10)
    xs, ys = [p[0] for p in poly], [p[1] for p in poly]
    assert min(xs) == x1 + 2 and min(ys) == y1 + 2 and max(xs) == x2 - 3 and max(ys) == y2 - 3
    again = g.classify(photo, boxes, return_masks=True)[0]
    again.pop("mask_polygon")
    assert again == plain[0]


if __name__ == "__main__":
    tests = [v for k, v in dict(globals()).items() if k.startswith("test_")]
    for t in tests:
        t()
        print("ok  ", t.__name__)
    print(f"{len(tests)} tests passed")
