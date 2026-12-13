"""
build_boxing_v2.py -- the V2 boxing package: the same 80 images, detector splits, batches and boxers as
<Thesis>/Improvement/Detector-Boxing (selected 2026-10-16, V1 log L-0070), but cut from the SQUARE-CROPPED CoralNet images of
Pipeline-V2/data/Coralnet (crop rule B, V2-D011), so the researchers box exactly the frames the V2 pipeline processes.

  & $env:THESIS_PY ops/tools/build_boxing_v2.py                     writes Pipeline-V2/data/Detector-Boxing/ (refuses to overwrite)
  & $env:THESIS_PY ops/tools/build_boxing_v2.py --refresh-from-cc   replaces the 80 images with the colour-normalised versions

Every copy is checked against crop_log.csv (sha256 after cropping). selection.csv gains the crop offsets (x0, y0, side) so a box in
the cropped frame maps to the original photo by x + x0, y + y0.
"""
from __future__ import annotations

import csv
import hashlib
import shutil
import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import v2common as vc  # noqa: E402

V2 = Path(__file__).resolve().parents[2]
THESIS = V2.parent
SRC_PKG = vc.BOXING_SOURCE
CROPPED = V2 / "data" / "Coralnet"
OUT = V2 / "data" / "Detector-Boxing"


def refresh_from_cc() -> None:
    """Replace the 80 package images with their colour-normalised versions (data/Coralnet-CC), same names; boxes are not affected
    (geometry only). selection.csv keeps the raw hash (sha256_16) and gains cc_sha256 / cc_gains; a backup is made first."""
    import datetime as dt
    cc_dir = V2 / "data" / "Coralnet-CC"
    cc = pd.read_csv(cc_dir / "cc_log.csv").set_index("file")
    sel_p = OUT / "selection.csv"
    sel = pd.read_csv(sel_p)
    missing = [p for p in sel["v2_relpath"] if p not in cc.index]
    if missing:
        raise SystemExit(f"{len(missing)} package images are not normalised yet (e.g. {missing[:2]})")
    ts = dt.datetime.now().strftime("%Y%m%d-%H%M%S")
    bk = V2 / "ops" / "work" / "backups"
    bk.mkdir(parents=True, exist_ok=True)
    shutil.copy2(sel_p, bk / f"Detector-Boxing_selection.csv.{ts}")
    shas, gains = [], []
    for r in sel.itertuples(index=False):
        src, dst = cc_dir / r.v2_relpath, OUT / "images" / f"{r.db_id}_{r.basename}"
        shutil.copy2(src, dst)
        h = hashlib.sha256(dst.read_bytes()).hexdigest()
        if h != cc.loc[r.v2_relpath, "sha256_cc"]:
            raise SystemExit(f"{dst.name}: copy does not match cc_log.csv")
        shas.append(h[:16])
        c = cc.loc[r.v2_relpath]
        gains.append(f"R{c['gain_r']} G{c['gain_g']} B{c['gain_b']}")
    sel["cc_sha256_16"], sel["cc_gains"], sel["image_version"] = shas, gains, "colour-normalised (data/Coralnet-CC)"
    sel.to_csv(sel_p, index=False)
    print(f"refreshed {len(sel)} images from {cc_dir} (backup selection.csv.{ts})")


def main() -> None:
    if "--refresh-from-cc" in sys.argv:
        return refresh_from_cc()
    if OUT.exists():
        raise SystemExit(f"{OUT} exists; refusing to overwrite")
    sel = pd.read_csv(SRC_PKG / "selection.csv")
    log = pd.read_csv(CROPPED / "crop_log.csv")
    # after organize_coralnet.py, crop_log 'file' is the new path and 'source_relpath' the original one (= selection 'src')
    log = log.set_index("source_relpath" if "source_relpath" in log.columns else "file", drop=False)
    missing = [s for s in sel["src"] if s not in log.index]
    if missing:
        raise SystemExit(f"{len(missing)} selected images are not cropped yet (e.g. {missing[:2]}); finish crop_coralnet.py --apply first")
    (OUT / "images").mkdir(parents=True)
    rows = []
    for r in sel.itertuples(index=False):
        src = CROPPED / log.loc[r.src, "file"]
        dst = OUT / "images" / f"{r.db_id}_{r.basename}"
        shutil.copy2(src, dst)
        h = hashlib.sha256(dst.read_bytes()).hexdigest()
        c = log.loc[r.src]
        if h != c["sha256_after"]:
            raise SystemExit(f"{dst.name}: copy does not match the cropped image recorded in crop_log.csv")
        rows.append(dict(r._asdict(), crop_x0=int(c["x0"]), crop_y0=int(c["y0"]), crop_side=int(c["side"]),
                         orig_width=int(c["orig_width"]), orig_height=int(c["orig_height"]), sha256_16=h[:16]))
    out = pd.DataFrame(rows)
    out.to_csv(OUT / "selection.csv", index=False)
    sheet = out[["db_id", "basename", "det_split", "batch", "boxer", "site"]].copy()
    sheet["boxed_by"] = ""
    sheet["date_boxed"] = ""
    sheet["comment"] = ""
    sheet.to_csv(OUT / "boxer_sheet.csv", index=False)
    print(f"wrote {OUT}: {len(out)} cropped images; splits {out.det_split.value_counts().to_dict()}; boxers {out.boxer.value_counts().to_dict()}")


if __name__ == "__main__":
    main()
