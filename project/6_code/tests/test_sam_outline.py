"""Tests for stage2_a20.clean_outline (V2-0339); no SAM model needed."""
import sys
from pathlib import Path

import numpy as np

sys.path[:0] = [str(Path(__file__).resolve().parents[2] / "ops" / "tools")]
import stage2_a20 as s  # noqa: E402

BOX = [0, 0, 100, 100]


def test_largest_piece_kept():
    m = np.zeros((100, 100), bool)
    m[10:60, 10:60] = True          # big
    m[80:85, 80:85] = True          # speck
    out = s.clean_outline(m, BOX, dict(largest_piece=True))
    assert out[30, 30] and not out[82, 82]


def test_holes_filled():
    m = np.zeros((100, 100), bool)
    m[10:60, 10:60] = True
    m[30:40, 30:40] = False         # hole inside
    out = s.clean_outline(m, BOX, dict(fill_holes=True))
    assert out[35, 35] and not out[80, 80]


def test_widened_by_fraction():
    m = np.zeros((100, 100), bool)
    m[40:60, 40:60] = True
    out = s.clean_outline(m, BOX, dict(dilate_fraction=0.02))   # 2 px for a 100 px box
    assert out[38, 50] and not out[36, 50] and out.sum() > m.sum()


def test_gentle_keeps_big_pieces_and_branch_gaps():
    m = np.zeros((100, 100), bool)
    m[10:50, 10:40] = True          # piece 1 (1,200 px)
    m[10:50, 60:90] = True          # piece 2 (1,200 px): the same colony split by SAM, kept
    m[95, 95] = True                # speck (1 px, < 2% of the outline): dropped
    m[12:14, 12:14] = False         # small hole (4 px, < 1% of the box): filled
    m[25:45, 15:35] = False         # large gap (400 px, > 1% of the box): stays gray
    out = s.clean_outline(m, BOX, dict(drop_pieces_below=0.02, fill_holes_below=0.01))
    assert out[30, 75] and not out[95, 95] and out[13, 13] and not out[35, 25]


def test_none_and_empty():
    m = np.zeros((50, 50), bool)
    assert not s.clean_outline(m, BOX, dict(largest_piece=True, fill_holes=True, dilate_fraction=0.02)).any()
    full, frac, fb = s.effective_mask(m, BOX)
    assert fb and full.all()


if __name__ == "__main__":
    tests = [v for k, v in dict(globals()).items() if k.startswith("test_")]
    for t in tests:
        t()
        print("ok  ", t.__name__)
    print(f"{len(tests)} tests passed")
