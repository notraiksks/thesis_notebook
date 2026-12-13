"""
build_arm_c.py -- training set of amendment A2 (arm C): data/detector-tint + the 50 det_train CoralNet images of data/Detector-Boxing
with the researchers' boxes (batches 3-5, one boxer per image; CVAT COCO exports in labels/A_train and labels/B_train).

Checks before writing: every det_train image is present exactly once, in the export of its assigned boxer; one category 'coral';
COCO width/height equal the real image size; no det_val/det_test image or quadrat and no photo on the exclusion list. Images with no
box are kept as background images (empty label file; Rai confirmed 2026-10-17 that the two such images contain no coral colony).

Output data/detector-armC/:
  images/train/<db_id>_<basename>, labels/train/<same stem>.txt (YOLO: 0 cx cy w h, normalised; boxes clipped to the image)
  data.yaml     train = [../detector/images/train, ../detector-tint/images/train, images/train]; val/test = ../detector/images/{val,test}
  manifest.csv  sha256 of every file added here + of the inputs it builds on (gives arm C its own data identity in the run_id)
  boxes_log.csv one row per image: boxer, n_boxes

  & $env:THESIS_PY ops/tools/build_arm_c.py            dry run (checks and counts)
  & $env:THESIS_PY ops/tools/build_arm_c.py --apply    writes data/detector-armC (refuses to overwrite)
"""
from __future__ import annotations

import argparse
import json
import shutil
import sys
from pathlib import Path

import pandas as pd
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))
import v2common as vc  # noqa: E402

V2 = vc.V2
PKG = V2 / "data" / "Detector-Boxing"
OUT = V2 / "data" / "detector-armC"
EXCLUDED = vc.EXCLUDED_PHOTOS


def coco_to_yolo(boxes: list[list[float]], w: int, h: int) -> list[str]:
    """COCO [x, y, bw, bh] in pixels -> YOLO lines 'class cx cy w h' (normalised), clipped to the image; empty boxes dropped."""
    lines = []
    for x, y, bw, bh in boxes:
        x1, y1, x2, y2 = max(0.0, x), max(0.0, y), min(float(w), x + bw), min(float(h), y + bh)
        if x2 - x1 <= 0 or y2 - y1 <= 0:
            continue
        lines.append(f"0 {(x1 + x2) / 2 / w:.6f} {(y1 + y2) / 2 / h:.6f} {(x2 - x1) / w:.6f} {(y2 - y1) / h:.6f}")
    return lines


def load_exports() -> dict[str, tuple[str, int, int, list]]:
    """file name (lower case) -> (boxer, width, height, boxes) from labels/A_train and labels/B_train."""
    out = {}
    for b in ("A", "B"):
        d = json.loads((PKG / "labels" / f"{b}_train" / "instances_default.json").read_text(encoding="utf-8"))
        names = {c["name"] for c in d["categories"]}
        if names != {"coral"}:
            sys.exit(f"{b}_train: categories {names}, expected only 'coral'")
        boxes = {i["id"]: [] for i in d["images"]}
        for a in d["annotations"]:
            boxes[a["image_id"]].append(a["bbox"])
        for i in d["images"]:
            key = Path(i["file_name"]).name.lower()
            if key in out:
                sys.exit(f"{key} appears in more than one export")
            out[key] = (b, i["width"], i["height"], boxes[i["id"]])
    return out


def plan() -> list[dict]:
    sel = pd.read_csv(PKG / "selection.csv")
    train = sel[sel["det_split"] == "det_train"]
    held = sel[sel["det_split"].isin(["det_val", "det_test"])]
    assert len(train) == 50, f"expected 50 det_train images, found {len(train)}"
    if set(train["quadrat_key"]) & set(held["quadrat_key"]):
        sys.exit("a det_train quadrat is also a det_val/det_test quadrat")
    excluded = {p.replace("\\", "/").lower() for p in pd.read_csv(EXCLUDED)["processed_relpath"]}
    if hits := [s for s in train["src"] if s.replace("\\", "/").lower() in excluded]:
        sys.exit(f"excluded photos in det_train: {hits}")
    exports = load_exports()
    rows = []
    for r in train.itertuples(index=False):
        name = f"{r.db_id}_{r.basename}"
        if name.lower() not in exports:
            sys.exit(f"{name}: no boxes in labels/{r.boxer}_train")
        boxer, w, h, boxes = exports.pop(name.lower())
        if boxer != r.boxer:
            sys.exit(f"{name}: boxed in {boxer}_train but assigned to boxer {r.boxer}")
        src = PKG / "images" / name
        if Image.open(src).size != (w, h):
            sys.exit(f"{name}: COCO size {(w, h)} != image size {Image.open(src).size}")
        rows.append(dict(image=name, src=src, boxer=boxer, lines=coco_to_yolo(boxes, w, h), n_coco=len(boxes)))
    if exports:
        sys.exit(f"images in the exports that are not det_train: {sorted(exports)}")
    return rows


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--apply", action="store_true")
    a = ap.parse_args()
    rows = plan()
    log = pd.DataFrame([dict(image=r["image"], boxer=r["boxer"], n_boxes=len(r["lines"]), n_coco=r["n_coco"]) for r in rows])
    print(log.groupby("boxer")[["n_boxes"]].agg(["count", "sum"]).to_string())
    print(f"images: {len(log)}, boxes: {log.n_boxes.sum()}, background images (no box): {(log.n_boxes == 0).sum()}, "
          f"dropped while clipping: {(log.n_coco - log.n_boxes).sum()}")
    if not a.apply:
        print("dry run: add --apply to write data/detector-armC")
        return
    if OUT.exists():
        sys.exit(f"{OUT} exists; refusing to overwrite")
    (OUT / "images" / "train").mkdir(parents=True)
    (OUT / "labels" / "train").mkdir(parents=True)
    man = []
    for r in rows:
        img, lab = OUT / "images" / "train" / r["image"], OUT / "labels" / "train" / f"{Path(r['image']).stem}.txt"
        shutil.copy2(r["src"], img)
        lab.write_text("".join(f"{line}\n" for line in r["lines"]), encoding="utf-8")
        man += [dict(path=p.relative_to(OUT).as_posix(), sha256=vc.sha256_file(p)) for p in (img, lab)]
    for p in (V2 / "data" / "detector" / "manifest.csv", V2 / "data" / "detector-tint" / "data.yaml",
              V2 / "data" / "detector-tint" / "tint_log.csv"):
        man.append(dict(path=f"../{p.relative_to(V2 / 'data').as_posix()}", sha256=vc.sha256_file(p)))
    pd.DataFrame(man).to_csv(OUT / "manifest.csv", index=False)
    log.to_csv(OUT / "boxes_log.csv", index=False)
    (OUT / "data.yaml").write_text(
        "train:\n  - ../detector/images/train\n  - ../detector-tint/images/train\n  - images/train\n"
        "val: ../detector/images/val\ntest: ../detector/images/test\nnc: 1\nnames:\n  0: coral\n", encoding="utf-8")
    print(f"written: {OUT}")


if __name__ == "__main__":
    main()
