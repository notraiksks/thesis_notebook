"""
make_for_boxing.py -- a new set of 80 CoralNet images for the researchers' detector boxes (Rai, 2026-10-28, V2-0182):
50 training, 20 validation, 10 test. Nothing in the frozen workflow uses it.

Eligible: square-cropped images in data/Coralnet that are NOT on the excluded-photo list, NOT in a quadrat already boxed (the 130
images of Detector-Boxing: det_train, Box-Training-2, det_val, det_test; any month) and NOT in a quadrat holding a Stage 2 test photo
(a10_test_photos.csv; any month). One image per quadrat, so no quadrat is in two splits.
Strategy:
- training images come from Stage 2 *train* quadrats, validation and test images from Stage 2 *val* quadrats, so a detector trained on
  the new images never sees a Stage 2 validation quadrat, and the new validation/test images can also score the full pipeline
  (detector + Stage 2) on quadrats no model was trained on;
- every split is stratified over the six site x depth groups (each group gets 13 or 14 of the 80) and alternates the two months;
- boxers alternate (A = Raiken, B = Hestia); 5 of the 10 test images are boxed by both (agreement between boxers), as before.
Random with a fixed seed.

Output data/For_Boxing/: Boxer-A/, Boxer-B/ (FB###_<photo>, sha256-checked copies, EXIF kept), selection.csv, boxing_sheet.csv,
README.md. Refuses to overwrite.

  & $env:THESIS_PY ops/tools/make_for_boxing.py            dry run
  & $env:THESIS_PY ops/tools/make_for_boxing.py --apply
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
S2 = V2 / "data" / "stage2-crops"
OUT = V2 / "data" / "For_Boxing"
SEED = 20261028
# per site x depth group, in the order of GROUPS: training 50, validation 20, test 10 (group totals 13 or 14)
GROUPS = [("Coral-Garden", "Deep"), ("Coral-Garden", "Shallow"), ("Giant-Clam", "Shallow"), ("Harka-Piloto", "Deep"),
          ("Harka-Piloto", "Shallow"), ("Sapangan", "Deep")]
QUOTA = {"train": [9, 9, 8, 8, 8, 8], "val": [3, 3, 4, 4, 3, 3], "test": [1, 1, 2, 2, 2, 2]}
FROM_S2 = {"train": "train", "val": "val", "test": "val"}
ROLE = {"train": "training", "val": "validation (for choices)", "test": "test (evaluated once)"}
N_DOUBLE_TEST = 5


def norm(s: str) -> str:
    return s.replace("\\", "/").lower()


def select() -> pd.DataFrame:
    pm = pd.read_csv(LIB / "path_map.csv")
    pm["quadrat_key"] = pm.station + "|" + pm.transect + "|" + pm.quadrat.astype(str)
    excluded = set(pd.read_csv(vc.EXCLUDED_PHOTOS)["processed_relpath"].map(norm))
    boxed = set(pd.read_csv(PKG / "selection.csv").quadrat_key) | set(pd.read_csv(PKG / "Box-Training-2" / "selection2.csv").quadrat_key)
    test_photos = set(pd.read_csv(S2 / "a10_test_photos.csv").image)
    if not test_photos <= set(pm.new_relpath) or not boxed <= set(pm.quadrat_key):
        sys.exit("a10_test_photos.csv or the boxing selections do not match path_map.csv")
    test_q = set(pm[pm.new_relpath.isin(test_photos)].quadrat_key)
    qs = pd.read_csv(S2 / "quadrat_splits.csv").set_index("quadrat_key").split
    pool = pm[~pm.source_relpath.map(norm).isin(excluded) & ~pm.quadrat_key.isin(boxed | test_q)].copy()
    pool["s2_split"] = pool.quadrat_key.map(qs)
    pool = pool.sample(frac=1, random_state=SEED)
    picks, used = [], set()
    for split in ("train", "val", "test"):
        for g, n in zip(GROUPS, QUOTA[split]):
            sub = pool[(pool.site == g[0]) & (pool.depth == g[1]) & (pool.s2_split == FROM_S2[split]) & ~pool.quadrat_key.isin(used)]
            quads = list(dict.fromkeys(sub.quadrat_key))[:n]
            if len(quads) < n:
                sys.exit(f"not enough quadrats for {split} {g}")
            months = sorted(pool.month.unique())
            for q in quads:                                       # alternate the months; fall back to the other month
                cand = sub[sub.quadrat_key == q]
                want = months[len(picks) % len(months)]
                r = (cand[cand.month == want] if (cand.month == want).any() else cand).iloc[0].to_dict()
                r["split"] = split
                picks.append(r)
                used.add(q)
    out = pd.DataFrame(picks)
    out["order"] = out.split.map({"train": 0, "val": 1, "test": 2})
    out = out.sort_values(["order", "site", "depth", "month", "photo"]).drop(columns="order").reset_index(drop=True)
    out.insert(0, "fb_id", [f"FB{i + 1:03d}" for i in range(len(out))])
    boxer = []
    for split, d in out.groupby("split", sort=False):
        for i, _ in enumerate(d.itertuples()):
            boxer.append("A+B" if split == "test" and i % 2 == 0 and i // 2 < N_DOUBLE_TEST else None)
    out["boxer"] = boxer
    single = out.boxer.isna()
    out.loc[single, "boxer"] = ["A" if i % 2 == 0 else "B" for i in range(int(single.sum()))]
    assert len(out) == 80 and out.quadrat_key.is_unique and out.split.value_counts().to_dict() == {"train": 50, "val": 20, "test": 10}
    return out


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--apply", action="store_true")
    a = ap.parse_args()
    s = select()
    print(pd.crosstab([s.site, s.depth], s.split)[["train", "val", "test"]].to_string())
    print("months:", s.groupby("split").month.value_counts().unstack().to_dict("index"))
    print("boxers:", s.groupby("split").boxer.value_counts().unstack(fill_value=0).to_dict("index"))
    print("Stage 2 quadrat split:", s.groupby("split").s2_split.value_counts().unstack(fill_value=0).to_dict("index"))
    if not a.apply:
        print("dry run: add --apply")
        return
    if OUT.exists():
        sys.exit(f"{OUT} exists; refusing to overwrite")
    rows, sheet = [], []
    for r in s.itertuples(index=False):
        src = LIB / r.new_relpath
        name = f"{r.fb_id}_{r.photo}"
        for b in r.boxer.split("+"):
            dst = OUT / f"Boxer-{b}" / name
            dst.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(src, dst)
            if vc.sha256_file(dst) != vc.sha256_file(src):
                sys.exit(f"copy mismatch: {dst}")
            sheet.append(dict(boxer_folder=f"Boxer-{b}", image=name, role=ROLE[r.split], double_boxed=r.boxer == "A+B", site=r.site,
                              depth=r.depth, boxed_by="", date_boxed="", comment=""))
        im = Image.open(src)
        rows.append(dict(fb_id=r.fb_id, image=name, split=r.split, boxer=r.boxer, new_relpath=r.new_relpath,
                         source_relpath=r.source_relpath, site=r.site, depth=r.depth, month=r.month, quadrat_key=r.quadrat_key,
                         stage2_quadrat_split=r.s2_split, width=im.size[0], height=im.size[1],
                         exif_orientation=im.getexif().get(274), sha256=vc.sha256_file(src)))
    pd.DataFrame(rows).to_csv(OUT / "selection.csv", index=False)
    pd.DataFrame(sheet).sort_values(["boxer_folder", "image"]).to_csv(OUT / "boxing_sheet.csv", index=False)
    (OUT / "README.md").write_text(README, encoding="utf-8")
    print(f"written: {OUT} ({len(rows)} images, {len(sheet)} copies)")


README = """# For_Boxing: 80 new CoralNet images for the detector boxes

80 new pictures from quadrats that were never boxed before and hold no Stage 2 test photo. The file name starts with `FB###`;
`selection.csv` says which split each image belongs to. **The researchers do not need to know the split; box every image the same way.**

| Split | Images | Boxed by |
|---|---|---|
| Training | 50 (FB001-FB050) | one researcher each (25 A, 25 B) |
| Validation | 20 (FB051-FB070) | one researcher each (10 A, 10 B) |
| Test | 10 (FB071-FB080) | 5 by both (to measure agreement), 5 by one (3 A, 2 B) |

| Folder | Images |
|---|---|
| `Boxer-A/` (Raiken) | 43 |
| `Boxer-B/` (Hestia) | 42 |

- **Same rules as before** (`../Detector-Boxing/README.md`): every hard coral colony, alive or dead (LC, PB, DC, DCA); one tight box
  per colony; colony cut by the edge = box the visible part; skip colonies narrower than ~1% of the image width (~26 px); never box
  soft coral, sponges, algae-only patches, rubble, sand, the PVC frame or the tape. An image
  with no hard coral gets no box (note it in the sheet).
- **Starting boxes:** `prefill/` holds the detector's boxes for every image (Rai's choice). Import them into CVAT (steps in
  `prefill/README.md`), then check every image fully: add missed colonies, delete or fix wrong boxes.
- Tool: cvat.ai, **a new task per boxer**. Export **COCO** (`instances_default.json`) to `labels/A/` and `labels/B/` in this folder.
  Keep the image file names. Fill in `boxing_sheet.csv` (`boxed_by`, `date_boxed`, `comment`).

How the images were chosen (`ops/tools/make_for_boxing.py`, `ops/LOG.md` V2-0182): one image per quadrat, so no quadrat is in two
splits; each split spread over the six site x depth groups and both months; training images from Stage 2 training quadrats,
validation and test images from Stage 2 validation quadrats (so they can also check the full pipeline on unseen quadrats). These are
copies of images in `data/Coralnet` (identical files, original colours, EXIF kept); `selection.csv` lists their origin.
"""

if __name__ == "__main__":
    main()
