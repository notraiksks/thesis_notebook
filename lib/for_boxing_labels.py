"""
for_boxing_labels.py -- the researchers' boxes of data/For_Boxing in their places (Rai, 2026-10-31, V2-0189/V2-0190).

  extra      the hand-over folder for the two test photos Hestia did not box (FB074, FB078; Rai: Raiken boxes them):
             data/For_Boxing/Boxer-A-extra/ (copies, sha256-checked, boxing_sheet_extra.csv, README.md) and the empty folder
             data/For_Boxing/labels/A-extra/ for Raiken's CVAT COCO export.
  place      copies of the CVAT COCO exports (For_Boxing/labels/A, B and, once present, A-extra), split by role, next to the earlier
             exports in data/Detector-Boxing/labels/: A_train3, B_train3 (training), A_val2, B_val2 (det_val), A_test2 (test; Raiken
             only, Rai: "Ground truth will be Raiken regardless"). The exports in For_Boxing/labels are never changed;
             labels/for_boxing_placement.json records their sha256 and what went where. Run again (e.g. when A-extra arrives), it
             rewrites only folders it made itself, after a backup in ops/work/backups.
  det-val30  data/Detector-Boxing/eval/det_val30_gt.json: the 10 det_val photos (eval/det_val_gt.json, unchanged) + the 20 For_Boxing
             val photos (labels/A_val2, B_val2), in the layout of eval_coralnet.build_gt, plus each photo's file ("file", relative to
             Pipeline-V2) because the photos sit in two folders.

Checks before anything is written: one category 'coral' (the same in every export), no rotated boxes, every exported image is a
For_Boxing photo (names compared in lower case: CVAT writes .jpg), each training/validation photo is exported exactly once, by its
assigned boxer, each test photo exactly once in Raiken's exports (A, A-extra; Hestia's test boxes, if any, are not used), the
export's width/height equal the photo's, the photo equals the copy recorded in selection.csv (sha256). Photos without a box stay in.

  & $env:THESIS_PY ops/tools/for_boxing_labels.py extra|place|det-val30            dry run
  & $env:THESIS_PY ops/tools/for_boxing_labels.py extra|place|det-val30 --apply
"""
from __future__ import annotations

import argparse
import hashlib
import json
import shutil
import sys
import time
from pathlib import Path

import pandas as pd
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))
import v2common as vc  # noqa: E402

V2 = vc.V2
FB = V2 / "data" / "For_Boxing"
PKG = V2 / "data" / "Detector-Boxing"
BACKUPS = V2 / "ops" / "work" / "backups"
EXTRA = ("FB074", "FB078")                     # assigned to Hestia, not boxed; Raiken boxes them (Rai, 2026-10-31)
SOURCES = ("A", "B", "A-extra")
TARGET = {("train", "A"): "A_train3", ("train", "B"): "B_train3", ("val", "A"): "A_val2", ("val", "B"): "B_val2",
          ("test", "A"): "A_test2"}
RECORD = "for_boxing_placement.json"


def selection() -> pd.DataFrame:
    sel = pd.read_csv(FB / "selection.csv")
    sel["key"] = sel["image"].str.lower()
    assert len(sel) == 80 and sel.key.is_unique and sel.quadrat_key.is_unique, "expected 80 For_Boxing photos, one per quadrat"
    return sel


def load_export(src: str) -> tuple[dict, dict] | None:
    """(COCO dict, {file name in lower case: (image entry, [annotations])}) of For_Boxing/labels/<src>; None without an export."""
    p = FB / "labels" / src / "instances_default.json"
    if not p.exists():
        return None
    d = json.loads(p.read_text(encoding="utf-8"))
    names = {c["name"] for c in d["categories"]}
    if names != {"coral"}:
        sys.exit(f"labels/{src}: categories {names}, expected only 'coral'")
    anns = {i["id"]: [] for i in d["images"]}
    for a in d["annotations"]:
        if a.get("attributes", {}).get("rotation", 0):
            sys.exit(f"labels/{src}: rotated box on image id {a['image_id']}: not supported")
        anns[a["image_id"]].append(a)
    out = {}
    for i in d["images"]:
        k = Path(i["file_name"]).name.lower()
        if k in out:
            sys.exit(f"labels/{src}: {k} exported twice")
        out[k] = (i, anns[i["id"]])
    return d, out


def plan() -> dict:
    sel = selection()
    ex = {s: load_export(s) for s in SOURCES}
    if ex["A"] is None or ex["B"] is None:
        sys.exit("For_Boxing/labels/A and labels/B must both hold instances_default.json")
    cats = {s: e[0]["categories"] for s, e in ex.items() if e}
    if len({json.dumps(c, sort_keys=True) for c in cats.values()}) != 1:
        sys.exit(f"the exports' categories differ: {cats}")
    for s, e in ex.items():
        if e and (unknown := sorted(set(e[1]) - set(sel.key))):
            sys.exit(f"labels/{s}: images that are not For_Boxing photos: {unknown[:3]}")
    extra_keys = set(sel[sel.fb_id.isin(EXTRA)].key)
    if ex["A-extra"] and (other := sorted(set(ex["A-extra"][1]) - extra_keys)):
        sys.exit(f"labels/A-extra may only hold {EXTRA}; found {other}")
    placed, missing, not_used = {}, [], []
    for r in sel.itertuples(index=False):
        if r.split == "test":
            hits, ref = [s for s in ("A", "A-extra") if ex[s] and r.key in ex[s][1]], "A"
            if r.key in ex["B"][1]:
                not_used.append(f"{r.image} (Hestia's test boxes; the test reference is Raiken)")
        else:
            hits, ref = [s for s in SOURCES if ex[s] and r.key in ex[s][1]], r.boxer
            if hits and hits != [r.boxer]:
                sys.exit(f"{r.image}: exported in {hits}, assigned to boxer {r.boxer}")
        if not hits:
            if r.split == "test" and r.fb_id in EXTRA:
                missing.append(r.image)
                continue
            sys.exit(f"{r.image} ({r.split}): no boxes exported")
        if len(hits) > 1:
            sys.exit(f"{r.image}: exported in {hits}")
        im, anns = ex[hits[0]][1][r.key]
        photo = FB / f"Boxer-{r.boxer[0]}" / r.image
        if vc.sha256_file(photo) != r.sha256:
            sys.exit(f"{photo}: differs from selection.csv")
        with Image.open(photo) as pim:
            if pim.size != (im["width"], im["height"]):
                sys.exit(f"{r.image}: COCO size {(im['width'], im['height'])} != photo size {pim.size}")
        placed.setdefault(TARGET[(r.split, ref)], []).append(dict(image=r.image, fb_id=r.fb_id, source=hits[0], im=im, anns=anns))
    return dict(ex=ex, categories=next(iter(cats.values())), placed=placed, missing=missing, not_used=not_used)


def coco_subset(rows: list[dict], categories: list) -> dict:
    """The exported image entries and boxes of these photos, in FB order; image and box ids renumbered from 1 (the record keeps the
    source of each photo)."""
    images, anns = [], []
    for n, r in enumerate(sorted(rows, key=lambda r: r["fb_id"]), 1):
        images.append({**r["im"], "id": n})
        anns += [{**a, "id": len(anns) + k + 1, "image_id": n} for k, a in enumerate(r["anns"])]
    return {"licenses": [], "info": {}, "categories": categories, "images": images, "annotations": anns}


def backup(p: Path) -> Path:
    BACKUPS.mkdir(parents=True, exist_ok=True)
    dst = BACKUPS / f"{p.parent.name}_{p.name}.{time.strftime('%Y%m%d-%H%M%S')}"
    shutil.copy2(p, dst)
    return dst


def place(apply: bool) -> dict:
    p = plan()
    record = {"made_by": "ops/tools/for_boxing_labels.py place (V2-0190)",
              "rule": "For_Boxing exports split by role: train -> <boxer>_train3, val -> <boxer>_val2, test -> A_test2 (Raiken only)",
              "sources": {s: {"path": f"data/For_Boxing/labels/{s}/instances_default.json",
                              "sha256": vc.sha256_file(FB / "labels" / s / "instances_default.json")} for s, e in p["ex"].items() if e},
              "outputs": {}, "test_photos_not_yet_boxed": p["missing"], "not_used": p["not_used"]}
    data = {}
    for folder, rows in sorted(p["placed"].items()):
        coco = coco_subset(rows, p["categories"])
        data[folder] = json.dumps(coco, ensure_ascii=False).encode("utf-8")
        record["outputs"][folder] = {"photos": len(rows), "boxes": len(coco["annotations"]),
                                     "photos_without_box": [r["image"] for r in rows if not r["anns"]],
                                     "from": sorted({r["source"] for r in rows}), "sha256": hashlib.sha256(data[folder]).hexdigest()}
        print(f"{folder:9s} {len(rows):3d} photos {len(coco['annotations']):5d} boxes  from {record['outputs'][folder]['from']}"
              f"  no box: {record['outputs'][folder]['photos_without_box']}")
    print(f"test photos not yet boxed: {p['missing']}; not used: {p['not_used']}")
    if not apply:
        print("dry run: add --apply")
        return record
    rec_path = PKG / "labels" / RECORD
    made_before = json.loads(rec_path.read_text(encoding="utf-8"))["outputs"] if rec_path.exists() else {}
    for folder, b in data.items():
        dst = PKG / "labels" / folder / "instances_default.json"
        if dst.exists():
            if dst.read_bytes() == b:
                continue
            if folder not in made_before:
                sys.exit(f"{dst} exists and was not made by this tool; refusing to overwrite")
            print(f"backup: {backup(dst)}")
        dst.parent.mkdir(parents=True, exist_ok=True)
        dst.write_bytes(b)
    if rec_path.exists() and rec_path.read_text(encoding="utf-8") != json.dumps(record, indent=1):
        print(f"backup: {backup(rec_path)}")
    rec_path.write_text(json.dumps(record, indent=1), encoding="utf-8")
    print(f"written: {', '.join(data)} in {PKG / 'labels'}; {rec_path.name}")
    return record


EXTRA_README = """# Boxer-A-extra: two more photos for Raiken (Boxer A)

These two photos were in Hestia's folder and were not boxed (Rai, 2026-10-31: Raiken boxes them).

- **Same rules as before** (`../README.md`): every hard coral colony, alive or dead (LC, PB, DC, DCA); one tight box per colony;
  colony cut by the edge = box the visible part; skip colonies narrower than ~1% of the image width (~26 px); never box soft coral,
  sponges, algae-only patches, rubble, sand, the PVC frame or the tape. A photo with no hard coral gets no box (note it in the sheet).
- No pre-filled boxes: box them from scratch.
- Tool: cvat.ai, a new task. Export **COCO** (`instances_default.json`) to `../labels/A-extra/`. Keep the image file names. Fill in
  `boxing_sheet_extra.csv` (`boxed_by`, `date_boxed`, `comment`).
"""

LABELS_README = """# labels/A-extra

Put Raiken's CVAT COCO export for the two photos in `../../Boxer-A-extra/` here, as `instances_default.json`.
Then Claude runs `ops/tools/for_boxing_labels.py place --apply`, which adds them to `data/Detector-Boxing/labels/A_test2`.
"""


def extra(apply: bool) -> None:
    sel = selection()
    rows = sel[sel.fb_id.isin(EXTRA)]
    assert len(rows) == len(EXTRA) and set(rows.split) == {"test"} and set(rows.boxer) == {"B"}, "FB074/FB078: expected B-only test photos"
    out, lab = FB / "Boxer-A-extra", FB / "labels" / "A-extra"
    print(f"{out}: {rows.image.tolist()}; export folder {lab}")
    if not apply:
        print("dry run: add --apply")
        return
    if out.exists() or lab.exists():
        sys.exit(f"{out} or {lab} exists; refusing to overwrite")
    out.mkdir()
    lab.mkdir(parents=True)
    for r in rows.itertuples(index=False):
        dst = out / r.image
        shutil.copy2(FB / f"Boxer-{r.boxer}" / r.image, dst)
        if vc.sha256_file(dst) != r.sha256:
            sys.exit(f"copy mismatch: {dst}")
    sheet = pd.read_csv(FB / "boxing_sheet.csv")
    sheet = sheet[sheet.image.isin(rows.image)].assign(boxer_folder="Boxer-A-extra", boxed_by="", date_boxed="", comment="")
    sheet.to_csv(out / "boxing_sheet_extra.csv", index=False)
    (out / "README.md").write_text(EXTRA_README, encoding="utf-8")
    (lab / "README.md").write_text(LABELS_README, encoding="utf-8")
    print(f"written: {out} ({len(rows)} photos, sheet, README.md), {lab} (README.md)")


def build_det_val30(base: Path, out: Path) -> Path:
    """det_val_gt.json (10 photos, from eval_coralnet.build_gt) + the 20 For_Boxing val photos -> det_val30_gt.json."""
    gt = json.loads(Path(base).read_text(encoding="utf-8"))
    if gt["split"] != "det_val" or len(gt["images"]) != 10:
        sys.exit(f"{base}: expected the 10-photo det_val file")
    sel = selection()
    val = sel[sel.split == "val"].set_index("key")
    assert len(val) == 20 and set(val.boxer) == {"A", "B"}
    images = {name: {**e, "file": f"data/Detector-Boxing/images/{name}"} for name, e in gt["images"].items()}
    for b in ("A", "B"):
        d = json.loads((PKG / "labels" / f"{b}_val2" / "instances_default.json").read_text(encoding="utf-8"))
        boxes = {i["id"]: [] for i in d["images"]}
        for a in d["annotations"]:
            x, y, w, h = a["bbox"]
            boxes[a["image_id"]].append([x, y, x + w, y + h])
        for i in d["images"]:
            r = val.loc[Path(i["file_name"]).name.lower()]
            if r.boxer != b or r.image in images:
                sys.exit(f"{r.image}: in labels/{b}_val2, assigned to {r.boxer}, or exported twice")
            images[r.image] = {"width": i["width"], "height": i["height"], "assigned": b, "boxes": {b: boxes[i["id"]]},
                               "file": f"data/For_Boxing/Boxer-{b}/{r.image}"}
    if missing := sorted(set(val.image) - set(images)):
        sys.exit(f"no boxes for {missing}")
    res = {"split": "det_val", "iou_match": gt["iou_match"],
           "parts": {"Detector-Boxing det_val": sorted(gt["images"]), "For_Boxing val": sorted(val.image)},
           "images": dict(sorted(images.items()))}
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(res, indent=1), encoding="utf-8")
    n = sum(len(x) for e in images.values() for x in e["boxes"].values())
    print(f"{out}: {len(images)} photos, {n} boxes")
    return out


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("step", choices=["extra", "place", "det-val30"])
    ap.add_argument("--apply", action="store_true")
    a = ap.parse_args()
    if a.step == "extra":
        extra(a.apply)
    elif a.step == "place":
        place(a.apply)
    elif a.apply:
        build_det_val30(PKG / "eval" / "det_val_gt.json", PKG / "eval" / "det_val30_gt.json")
    else:
        print("dry run: add --apply (writes data/Detector-Boxing/eval/det_val30_gt.json)")


if __name__ == "__main__":
    main()
