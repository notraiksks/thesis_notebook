"""
make_box_training2.py -- second batch of CoralNet training images for the researchers (Rai, 2026-10-17, after A5/A6 showed that more
CoralNet training data raises det_val recall; V2-0036/V2-0037). 50 new images, one boxer each (25 A, 25 B).

Eligible: square-cropped images in data/Coralnet that are NOT in the CoralNet test cohort, NOT in any det_val/det_test quadrat (any
month), NOT already in Detector-Boxing, and NOT in a quadrat already used by det_train (more variety). One image per quadrat.
Stratified: 9/9/8/8/8/8 images over the six site x depth groups (the two largest groups get 9), months mixed as drawn; random with a
fixed seed; boxers alternate inside each group.

Output data/Detector-Boxing/Box-Training-2/: Boxer-A/, Boxer-B/ (BT###_<photo>, sha256-checked copies), selection2.csv,
box_training2_sheet.csv, README.md. Refuses to overwrite.

  & $env:THESIS_PY ops/tools/make_box_training2.py            dry run
  & $env:THESIS_PY ops/tools/make_box_training2.py --apply
"""
from __future__ import annotations

import argparse
import shutil
import sys
from pathlib import Path

import pandas as pd
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))
import v2common as vc  # noqa: E402

V2 = vc.V2
LIB = V2 / "data" / "Coralnet"
PKG = V2 / "data" / "Detector-Boxing"
OUT = PKG / "Box-Training-2"
EXCLUDED = vc.EXCLUDED_PHOTOS
SEED = 20261017


def norm(s: str) -> str:
    return s.replace("\\", "/").lower()


def select() -> pd.DataFrame:
    pm = pd.read_csv(LIB / "path_map.csv")
    sel = pd.read_csv(PKG / "selection.csv")
    excluded = set(pd.read_csv(EXCLUDED)["processed_relpath"].map(norm))
    pm["quadrat_key"] = pm.station + "|" + pm.transect + "|" + pm.quadrat.astype(str)
    if not set(sel.quadrat_key) <= set(pm.quadrat_key):
        sys.exit("quadrat keys of selection.csv do not match path_map.csv")
    pool = pm[~pm.source_relpath.map(norm).isin(excluded)
              & ~pm.quadrat_key.isin(set(sel.quadrat_key))                 # det_val, det_test and det_train quadrats, any month
              & ~pm.source_relpath.map(norm).isin(set(sel.src.map(norm)))]
    pool = pool.sample(frac=1, random_state=SEED).drop_duplicates("quadrat_key")   # one random image per quadrat
    groups = pool.groupby(["site", "depth"]).size().sort_values(ascending=False)
    quota = {g: (9 if i < 2 else 8) for i, g in enumerate(groups.index)}
    picks = []
    for g, n in quota.items():
        sub = pool[(pool.site == g[0]) & (pool.depth == g[1])].head(n).copy()
        sub["boxer"] = ["A" if i % 2 == 0 else "B" for i in range(len(sub))] if len(picks) % 2 == 0 else \
                       ["B" if i % 2 == 0 else "A" for i in range(len(sub))]
        picks.append(sub)
    out = pd.concat(picks).sort_values(["site", "depth", "month", "photo"]).reset_index(drop=True)
    out.insert(0, "bt_id", [f"BT{i + 1:03d}" for i in range(len(out))])
    assert len(out) == 50 and out.quadrat_key.is_unique
    return out


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--apply", action="store_true")
    a = ap.parse_args()
    s = select()
    print(s.groupby(["site", "depth", "boxer"]).size().unstack(fill_value=0).to_string())
    print("months:", s.month.value_counts().to_dict(), "| boxers:", s.boxer.value_counts().to_dict())
    if not a.apply:
        print("dry run: add --apply")
        return
    if OUT.exists():
        sys.exit(f"{OUT} exists; refusing to overwrite")
    rows = []
    for r in s.itertuples(index=False):
        src = LIB / r.new_relpath
        name = f"{r.bt_id}_{r.photo}"
        dst = OUT / f"Boxer-{r.boxer}" / name
        dst.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(src, dst)
        if vc.sha256_file(dst) != vc.sha256_file(src):
            sys.exit(f"copy mismatch: {dst}")
        im = Image.open(dst)
        rows.append(dict(bt_id=r.bt_id, image=name, boxer=r.boxer, new_relpath=r.new_relpath, source_relpath=r.source_relpath,
                         site=r.site, depth=r.depth, month=r.month, quadrat_key=r.quadrat_key, width=im.size[0], height=im.size[1],
                         exif_orientation=im.getexif().get(274), sha256=vc.sha256_file(dst)))
    pd.DataFrame(rows).to_csv(OUT / "selection2.csv", index=False)
    pd.DataFrame([dict(boxer_folder=f"Boxer-{r['boxer']}", image=r["image"], role="training (batch 6)", site=r["site"],
                       boxed_by="", date_boxed="", comment="") for r in rows]).sort_values(["boxer_folder", "image"]) \
        .to_csv(OUT / "box_training2_sheet.csv", index=False)
    (OUT / "README.md").write_text(README, encoding="utf-8")
    print(f"written: {OUT} ({len(rows)} images)")


README = """# Box-Training-2: 50 more training images (batch 6)

The first 50 training images raised the detector's recall on the validation images, and tests showed that more CoralNet
training images should raise it further. These 50 are new pictures from new quadrats (never test or validation quadrats).
Each image is boxed by **one** researcher only.

| Folder | Images |
|---|---|
| `Boxer-A/` | 25 |
| `Boxer-B/` | 25 |

- **Same rules as before** (`../README.md`): every hard coral colony, alive or dead (LC, PB, DC, DCA); one tight box per colony;
  colony cut by the edge = box the visible part; skip colonies narrower than ~1% of the image width (~26 px); never box soft coral,
  sponges, algae-only patches, rubble, sand, the PVC frame or the tape; work blind to any detector output.
  An image with no hard coral gets no box (that is fine; note it in the sheet).
- Tool: cvat.ai, **a new task per boxer**. Export **COCO** to NEW folders:
  `Detector-Boxing/labels/A_train2/instances_default.json` and `Detector-Boxing/labels/B_train2/instances_default.json`.
  **Do not overwrite `labels/A`, `labels/B`, `labels/A_train` or `labels/B_train`.**
- Keep the image file names. Fill in `box_training2_sheet.csv` (`boxed_by`, `date_boxed`, `comment`).

These are copies of images in `data/Coralnet` (identical files; `selection2.csv` lists their origin).
"""

if __name__ == "__main__":
    main()
