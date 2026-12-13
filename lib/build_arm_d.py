"""
build_arm_d.py -- training sets of amendment A7 (arm D3x): data/detector-tint + the 100 CoralNet training images (det_train, already in
data/detector-armC, + batch 6 = data/Detector-Boxing/Box-Training-2), each listed three times (the A6 weighting).

Checks on batch 6 before writing: every Box-Training-2 image is present exactly once, in the CVAT COCO export of its assigned boxer
(labels/A_train2, labels/B_train2); one category 'coral'; COCO width/height equal the real image size; the file is identical to the
copy recorded in selection2.csv (sha256); its quadrat is not a det_val/det_test/det_train quadrat (any month); it is not a CoralNet
test-cohort image. Images with no box are kept as background images (empty label file).

Output:
  data/detector-armD/    images/train/BT###_<photo>, labels/train/<same stem>.txt (YOLO, via build_arm_c.coco_to_yolo), manifest.csv,
                         boxes_log.csv. No data.yaml: arm D alone is not a pre-registered arm.
  data/detector-armD3x/  data.yaml = detector + detector-tint + (detector-armC + detector-armD) x3; manifest.csv. No copies.

  & $env:THESIS_PY ops/tools/build_arm_d.py            dry run (checks and counts)
  & $env:THESIS_PY ops/tools/build_arm_d.py --apply    (refuses to overwrite)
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
from build_arm_c import coco_to_yolo  # noqa: E402

V2 = vc.V2
DATA = V2 / "data"
PKG = DATA / "Detector-Boxing"
BT2 = PKG / "Box-Training-2"
ARMC = DATA / "detector-armC"
OUT_D, OUT_3X = DATA / "detector-armD", DATA / "detector-armD3x"
EXCLUDED = vc.EXCLUDED_PHOTOS
YAML_TAIL = "val: ../detector/images/val\ntest: ../detector/images/test\nnc: 1\nnames:\n  0: coral\n"


def norm(s: str) -> str:
    return s.replace("\\", "/").lower()


def load_exports() -> dict[str, tuple[str, int, int, list]]:
    """file name (lower case) -> (boxer, width, height, boxes) from labels/A_train2 and labels/B_train2."""
    out = {}
    for b in ("A", "B"):
        d = json.loads((PKG / "labels" / f"{b}_train2" / "instances_default.json").read_text(encoding="utf-8"))
        names = {c["name"] for c in d["categories"]}
        if names != {"coral"}:
            sys.exit(f"{b}_train2: categories {names}, expected only 'coral'")
        boxes = {i["id"]: [] for i in d["images"]}
        for a in d["annotations"]:
            boxes[a["image_id"]].append(a["bbox"])
        for i in d["images"]:
            key = Path(i["file_name"]).name.lower()
            if key in out:
                sys.exit(f"{key} appears more than once in the batch-6 exports")
            out[key] = (b, i["width"], i["height"], boxes[i["id"]])
    return out


def plan() -> list[dict]:
    s2 = pd.read_csv(BT2 / "selection2.csv")
    sel = pd.read_csv(PKG / "selection.csv")
    assert len(s2) == 50 and s2.quadrat_key.is_unique, "expected 50 batch-6 images, one per quadrat"
    if hits := set(s2.quadrat_key) & set(sel.quadrat_key):
        sys.exit(f"batch-6 quadrats already used by det_val/det_test/det_train: {sorted(hits)}")
    excluded = set(pd.read_csv(EXCLUDED)["processed_relpath"].map(norm))
    if hits := [p for p in s2.source_relpath if norm(p) in excluded]:
        sys.exit(f"excluded photos in batch 6: {hits}")
    exports = load_exports()
    rows = []
    for r in s2.itertuples(index=False):
        if r.image.lower() not in exports:
            sys.exit(f"{r.image}: no entry in labels/{r.boxer}_train2")
        boxer, w, h, boxes = exports.pop(r.image.lower())
        if boxer != r.boxer:
            sys.exit(f"{r.image}: boxed in {boxer}_train2 but assigned to boxer {r.boxer}")
        src = BT2 / f"Boxer-{r.boxer}" / r.image
        if vc.sha256_file(src) != r.sha256:
            sys.exit(f"{r.image}: file differs from selection2.csv")
        if Image.open(src).size != (w, h):
            sys.exit(f"{r.image}: COCO size {(w, h)} != image size {Image.open(src).size}")
        rows.append(dict(image=r.image, src=src, boxer=boxer, lines=coco_to_yolo(boxes, w, h), n_coco=len(boxes)))
    if exports:
        sys.exit(f"images in the exports that are not batch 6: {sorted(exports)}")
    return rows


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--apply", action="store_true")
    a = ap.parse_args()
    rows = plan()
    log = pd.DataFrame([dict(image=r["image"], boxer=r["boxer"], n_boxes=len(r["lines"]), n_coco=r["n_coco"]) for r in rows])
    print(log.groupby("boxer")[["n_boxes"]].agg(["count", "sum", "median", "min", "max"]).to_string())
    print(f"images: {len(log)}, boxes: {log.n_boxes.sum()}, background images (no box): {(log.n_boxes == 0).sum()} "
          f"{log[log.n_boxes == 0].image.tolist()}, dropped while clipping: {(log.n_coco - log.n_boxes).sum()}")
    if not a.apply:
        print("dry run: add --apply")
        return
    for o in (OUT_D, OUT_3X):
        if o.exists():
            sys.exit(f"{o} exists; refusing to overwrite")
    (OUT_D / "images" / "train").mkdir(parents=True)
    (OUT_D / "labels" / "train").mkdir(parents=True)
    man = []
    for r in rows:
        img, lab = OUT_D / "images" / "train" / r["image"], OUT_D / "labels" / "train" / f"{Path(r['image']).stem}.txt"
        shutil.copy2(r["src"], img)
        lab.write_text("".join(f"{line}\n" for line in r["lines"]), encoding="utf-8")
        man += [dict(path=p.relative_to(OUT_D).as_posix(), sha256=vc.sha256_file(p)) for p in (img, lab)]
    for p in (BT2 / "selection2.csv", PKG / "labels" / "A_train2" / "instances_default.json",
              PKG / "labels" / "B_train2" / "instances_default.json"):
        man.append(dict(path=f"../{p.relative_to(DATA).as_posix()}", sha256=vc.sha256_file(p)))
    pd.DataFrame(man).to_csv(OUT_D / "manifest.csv", index=False)
    log.to_csv(OUT_D / "boxes_log.csv", index=False)

    OUT_3X.mkdir()
    (OUT_3X / "data.yaml").write_text("train:\n  - ../detector/images/train\n  - ../detector-tint/images/train\n"
                                      + ("  - ../detector-armC/images/train\n  - ../detector-armD/images/train\n") * 3 + YAML_TAIL,
                                      encoding="utf-8")
    base = [dict(path=f"../{p.relative_to(DATA).as_posix()}", sha256=vc.sha256_file(p))
            for p in (ARMC / "manifest.csv", ARMC / "data.yaml", OUT_D / "manifest.csv")]
    pd.DataFrame(base + [dict(path="repeat", sha256="detector-armC/images/train + detector-armD/images/train x3")]) \
        .to_csv(OUT_3X / "manifest.csv", index=False)
    print(f"written: {OUT_D}, {OUT_3X}")


if __name__ == "__main__":
    main()
