"""
make_box_today.py -- copy the images the researchers must box FIRST (batch 1 = det_test 20, batch 2 = det_val 10) into
data/Detector-Boxing/Box-Today/Boxer-A/ and Boxer-B/ (the 10 double-boxed test images go into both). Copies are sha256-checked
against data/Detector-Boxing/images; the main package is not changed. Refuses to overwrite.

  & $env:THESIS_PY ops/tools/make_box_today.py
"""
import hashlib
import shutil
import sys
from pathlib import Path

import pandas as pd

V2 = Path(__file__).resolve().parents[2]
PKG = V2 / "data" / "Detector-Boxing"
OUT = PKG / "Box-Today"


def main() -> None:
    if OUT.exists():
        sys.exit(f"{OUT} exists; refusing to overwrite")
    sel = pd.read_csv(PKG / "selection.csv")
    first = sel[sel["batch"].isin([1, 2])].copy()
    rows = []
    for r in first.itertuples(index=False):
        name = f"{r.db_id}_{r.basename}"
        src = PKG / "images" / name
        for boxer in ("A", "B"):
            if boxer in r.boxer:                                      # 'A', 'B' or 'A+B'
                dst = OUT / f"Boxer-{boxer}" / name
                dst.parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(src, dst)
                if hashlib.sha256(dst.read_bytes()).digest() != hashlib.sha256(src.read_bytes()).digest():
                    sys.exit(f"copy mismatch: {dst}")
                rows.append(dict(boxer_folder=f"Boxer-{boxer}", image=name, batch=r.batch,
                                 role="test (evaluated once)" if r.det_split == "det_test" else "validation (for choices)",
                                 double_boxed=(r.boxer == "A+B"), site=r.site, boxed_by="", date_boxed="", comment=""))
    sheet = pd.DataFrame(rows).sort_values(["boxer_folder", "batch", "image"])
    sheet.to_csv(OUT / "box_today_sheet.csv", index=False)
    print(sheet.groupby(["boxer_folder", "role"]).size().to_string())
    print(f"unique images: {first.shape[0]}; files written: {len(rows)}")


if __name__ == "__main__":
    main()
