"""
make_box_training.py -- copy the 50 det_train images (batches 3-5) the researchers box for amendment A2 (arm C: training with CoralNet
boxes) into data/Detector-Boxing/Box-Training/Boxer-A/ and Boxer-B/ (one boxer per image, as assigned in selection.csv). Copies are
sha256-checked against data/Detector-Boxing/images; the main package is not changed. Refuses to overwrite.

  & $env:THESIS_PY ops/tools/make_box_training.py
"""
import hashlib
import shutil
import sys
from pathlib import Path

import pandas as pd

V2 = Path(__file__).resolve().parents[2]
PKG = V2 / "data" / "Detector-Boxing"
OUT = PKG / "Box-Training"


def main() -> None:
    if OUT.exists():
        sys.exit(f"{OUT} exists; refusing to overwrite")
    sel = pd.read_csv(PKG / "selection.csv")
    train = sel[sel["det_split"] == "det_train"]
    assert len(train) == 50 and set(train["boxer"]) <= {"A", "B"}, "expected 50 det_train images, one boxer each"
    rows = []
    for r in train.itertuples(index=False):
        name = f"{r.db_id}_{r.basename}"
        src, dst = PKG / "images" / name, OUT / f"Boxer-{r.boxer}" / name
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(src, dst)
        if hashlib.sha256(dst.read_bytes()).digest() != hashlib.sha256(src.read_bytes()).digest():
            sys.exit(f"copy mismatch: {dst}")
        rows.append(dict(boxer_folder=f"Boxer-{r.boxer}", image=name, batch=r.batch, role="training (arm C)", site=r.site,
                         boxed_by="", date_boxed="", comment=""))
    sheet = pd.DataFrame(rows).sort_values(["boxer_folder", "batch", "image"])
    sheet.to_csv(OUT / "box_training_sheet.csv", index=False)
    print(sheet.groupby(["boxer_folder", "batch"]).size().to_string())
    print(f"files written: {len(rows)}")


if __name__ == "__main__":
    main()
