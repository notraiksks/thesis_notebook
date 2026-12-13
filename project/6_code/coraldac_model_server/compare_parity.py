"""
compare_parity.py -- V2-0372: Modal GPU output vs laptop CPU output of the same pipeline on the same validation photos.
Rule (V2-0360 plan, P1): same number of boxes, every box matched with IoU >= 0.99, |delta p| <= 1e-3 for p_others and p_LC..p_DCA,
same final label. Writes <out>/parity.json and prints one line per photo.
  & $env:THESIS_PY webapp/serving/compare_parity.py ops/results/coraldac_modal_parity
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

P = ["p_others", "p_LC", "p_PB", "p_DC", "p_DCA"]


def iou(a, b) -> float:
    ax2, ay2, bx2, by2 = a[0] + a[2], a[1] + a[3], b[0] + b[2], b[1] + b[3]
    iw, ih = max(0, min(ax2, bx2) - max(a[0], b[0])), max(0, min(ay2, by2) - max(a[1], b[1]))
    inter = iw * ih
    return inter / (a[2] * a[3] + b[2] * b[3] - inter) if inter else 0.0


def label(d) -> str:
    return d.get("health") or "OTHERS"


def main() -> None:
    root = Path(sys.argv[1])
    rows, ok_all = [], True
    for f in sorted((root / "laptop").glob("*.json")):
        g = root / "modal" / f.name
        if not g.exists():
            print(f"{f.stem}: no Modal output"); ok_all = False; continue
        a, b = json.loads(f.read_text()), json.loads(g.read_text())
        da, db, used = a["detections"], b["detections"], set()
        min_iou, max_dp, label_diff = 1.0, 0.0, 0
        for d in da:
            j, best = max(((j, iou(d["box"], e["box"])) for j, e in enumerate(db) if j not in used), key=lambda t: t[1],
                          default=(None, 0.0))
            if j is None:
                min_iou = 0.0; continue
            used.add(j)
            min_iou = min(min_iou, best)
            max_dp = max(max_dp, *(abs(d[k] - db[j][k]) for k in P))
            label_diff += label(d) != label(db[j])
        ok = len(da) == len(db) and min_iou >= 0.99 and max_dp <= 1e-3 and label_diff == 0
        ok_all &= ok
        r = dict(photo=f.stem, n_laptop=len(da), n_modal=len(db), min_iou=round(min_iou, 5), max_abs_dp=round(max_dp, 6),
                 label_differences=label_diff, laptop_s=a["seconds"], modal_s=b["seconds"], modal_wall_s=b.get("wall_seconds"),
                 bundle=b.get("bundle"), passed=ok)
        rows.append(r)
        print(r)
    (root / "parity.json").write_text(json.dumps({"rule": __doc__.split("Rule")[1].split("Writes")[0].strip(), "rows": rows,
                                                  "passed": ok_all and bool(rows)}, indent=1), encoding="utf-8")
    print("PASS" if ok_all and rows else "FAIL")


if __name__ == "__main__":
    main()
