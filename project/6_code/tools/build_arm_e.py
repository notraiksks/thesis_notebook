"""
build_arm_e.py -- training sets of amendment A8 (arm E3x; Rai, 2026-11-01, V2-0192): arm D3x + the 50 For_Boxing training photos
(set E: FB001-FB050 in data/For_Boxing, boxes in data/Detector-Boxing/labels/A_train3 and B_train3, placed by for_boxing_labels.py),
so the 150 CoralNet training photos (det_train, batch 6, set E) are each listed three times (the A6/A7 weighting).

Checks on set E before writing: every For_Boxing training photo is present exactly once, in the export of its assigned boxer; one
category 'coral'; COCO width/height equal the real photo size; the photo is identical to the copy recorded in For_Boxing/selection.csv
(sha256); its quadrat is not a det_val/det_test/det_train, batch-6 or For_Boxing val/test quadrat (any month), nor a quadrat of a
Stage 2 test photo; it is not on the exclusion list. Photos with no box are kept as background images (empty label file).

Output:
  data/detector-armE/    images/train/FB###_<photo>, labels/train/<same stem>.txt (YOLO, via build_arm_c.coco_to_yolo), manifest.csv,
                         boxes_log.csv. No data.yaml: set E alone is not a pre-registered arm.
  data/detector-armE3x/  data.yaml = detector + detector-tint + (detector-armC + detector-armD + detector-armE) x3; manifest.csv.

  & $env:THESIS_PY ops/tools/build_arm_e.py            dry run (checks and counts)
  & $env:THESIS_PY ops/tools/build_arm_e.py --apply    (refuses to overwrite)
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
from build_arm_d import YAML_TAIL, norm  # noqa: E402

V2 = vc.V2
DATA = V2 / "data"
PKG = DATA / "Detector-Boxing"
BT2 = PKG / "Box-Training-2"
FB = DATA / "For_Boxing"
S2_TEST = DATA / "stage2-crops" / "a10_test_photos.csv"
PATH_MAP = DATA / "Coralnet" / "path_map.csv"
ARMC, ARMD = DATA / "detector-armC", DATA / "detector-armD"
OUT_E, OUT_3X = DATA / "detector-armE", DATA / "detector-armE3x"
EXCLUDED = vc.EXCLUDED_PHOTOS


def load_exports() -> dict[str, tuple[str, int, int, list]]:
    """file name (lower case) -> (boxer, width, height, boxes) from labels/A_train3 and labels/B_train3."""
    out = {}
    for b in ("A", "B"):
        d = json.loads((PKG / "labels" / f"{b}_train3" / "instances_default.json").read_text(encoding="utf-8"))
        names = {c["name"] for c in d["categories"]}
        if names != {"coral"}:
            sys.exit(f"{b}_train3: categories {names}, expected only 'coral'")
        boxes = {i["id"]: [] for i in d["images"]}
        for a in d["annotations"]:
            boxes[a["image_id"]].append(a["bbox"])
        for i in d["images"]:
            key = Path(i["file_name"]).name.lower()
            if key in out:
                sys.exit(f"{key} appears more than once in the set-E exports")
            out[key] = (b, i["width"], i["height"], boxes[i["id"]])
    return out


def plan() -> list[dict]:
    fb = pd.read_csv(FB / "selection.csv")
    e = fb[fb.split == "train"]
    assert len(e) == 50 and e.quadrat_key.is_unique and set(e.boxer) == {"A", "B"}, "expected 50 training photos, one per quadrat"
    pm = pd.read_csv(PATH_MAP)
    pm["quadrat_key"] = pm.station + "|" + pm.transect + "|" + pm.quadrat.astype(str)
    s2_test_q = set(pm[pm.new_relpath.isin(set(pd.read_csv(S2_TEST).image))].quadrat_key)
    held = {"det_val/det_test/det_train": set(pd.read_csv(PKG / "selection.csv").quadrat_key),
            "batch 6": set(pd.read_csv(BT2 / "selection2.csv").quadrat_key),
            "For_Boxing val/test": set(fb[fb.split != "train"].quadrat_key), "Stage 2 test photos": s2_test_q}
    for what, qs in held.items():
        if hits := set(e.quadrat_key) & qs:
            sys.exit(f"set-E quadrats already used by {what}: {sorted(hits)}")
    excluded = set(pd.read_csv(EXCLUDED)["processed_relpath"].map(norm))
    if hits := [p for p in e.source_relpath if norm(p) in excluded]:
        sys.exit(f"excluded photos in set E: {hits}")
    exports = load_exports()
    rows = []
    for r in e.itertuples(index=False):
        if r.image.lower() not in exports:
            sys.exit(f"{r.image}: no entry in labels/{r.boxer}_train3")
        boxer, w, h, boxes = exports.pop(r.image.lower())
        if boxer != r.boxer:
            sys.exit(f"{r.image}: boxed in {boxer}_train3 but assigned to boxer {r.boxer}")
        src = FB / f"Boxer-{r.boxer}" / r.image
        if vc.sha256_file(src) != r.sha256:
            sys.exit(f"{r.image}: file differs from For_Boxing/selection.csv")
        if Image.open(src).size != (w, h):
            sys.exit(f"{r.image}: COCO size {(w, h)} != image size {Image.open(src).size}")
        rows.append(dict(image=r.image, src=src, boxer=boxer, lines=coco_to_yolo(boxes, w, h), n_coco=len(boxes)))
    if exports:
        sys.exit(f"images in the exports that are not set-E photos: {sorted(exports)}")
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
    for o in (OUT_E, OUT_3X):
        if o.exists():
            sys.exit(f"{o} exists; refusing to overwrite")
    (OUT_E / "images" / "train").mkdir(parents=True)
    (OUT_E / "labels" / "train").mkdir(parents=True)
    man = []
    for r in rows:
        img, lab = OUT_E / "images" / "train" / r["image"], OUT_E / "labels" / "train" / f"{Path(r['image']).stem}.txt"
        shutil.copy2(r["src"], img)
        lab.write_text("".join(f"{line}\n" for line in r["lines"]), encoding="utf-8")
        man += [dict(path=p.relative_to(OUT_E).as_posix(), sha256=vc.sha256_file(p)) for p in (img, lab)]
    for p in (FB / "selection.csv", PKG / "labels" / "A_train3" / "instances_default.json",
              PKG / "labels" / "B_train3" / "instances_default.json"):
        man.append(dict(path=f"../{p.relative_to(DATA).as_posix()}", sha256=vc.sha256_file(p)))
    pd.DataFrame(man).to_csv(OUT_E / "manifest.csv", index=False)
    log.to_csv(OUT_E / "boxes_log.csv", index=False)

    OUT_3X.mkdir()
    (OUT_3X / "data.yaml").write_text("train:\n  - ../detector/images/train\n  - ../detector-tint/images/train\n"
                                      + ("  - ../detector-armC/images/train\n  - ../detector-armD/images/train\n"
                                         "  - ../detector-armE/images/train\n") * 3 + YAML_TAIL, encoding="utf-8")
    base = [dict(path=f"../{p.relative_to(DATA).as_posix()}", sha256=vc.sha256_file(p))
            for p in (ARMC / "manifest.csv", ARMC / "data.yaml", ARMD / "manifest.csv", OUT_E / "manifest.csv")]
    pd.DataFrame(base + [dict(path="repeat", sha256="detector-armC/images/train + detector-armD/images/train + "
                                                     "detector-armE/images/train x3")]).to_csv(OUT_3X / "manifest.csv", index=False)
    print(f"written: {OUT_E}, {OUT_3X}")


if __name__ == "__main__":
    main()
