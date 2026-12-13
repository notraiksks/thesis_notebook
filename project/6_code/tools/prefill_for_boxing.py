"""
prefill_for_boxing.py -- pre-filled boxes for data/For_Boxing (Rai, 2026-10-28, V2-0184): the frozen detector's boxes on the 80 images,
as COCO files the biologists import into CVAT and then correct (add missed colonies, delete or fix wrong boxes).
Rai chose all 80 images (train, val and test), knowing that val/test boxes that start from the detector favour the detector.

Detector: final_detector.json seed 0 (run 1a74128a7c, the seed the pipeline uses), its frozen det_val threshold, whole image, 1280 px,
CPU, exactly as the frozen inference settings; weights sha256-checked.

Output data/For_Boxing/prefill/: Boxer-A/ and Boxer-B/ (instances_default.json = COCO, category 'coral', the images of that boxer's
folder; annotations_coco.zip = the same file as annotations/instances_default.json, the layout CVAT's "COCO 1.0" import expects),
predictions.json (every box with its confidence). Refuses to overwrite.

  & $env:THESIS_PY ops/tools/prefill_for_boxing.py
"""
from __future__ import annotations

import json
import sys
import zipfile
from pathlib import Path

import cv2
import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import v2common as vc  # noqa: E402
from eval_coralnet import predict_image, ultralytics_predict_fn  # noqa: E402

V2 = vc.V2
PKG = V2 / "data" / "For_Boxing"
OUT = PKG / "prefill"
FINAL = V2 / "ops" / "configs" / "final_detector.json"


def main() -> None:
    if OUT.exists():
        sys.exit(f"{OUT} exists; refusing to overwrite")
    fin = json.loads(FINAL.read_text(encoding="utf-8"))
    s0 = next(s for s in fin["seeds"] if s["seed"] == 0)
    w = V2 / s0["weights"]
    if vc.sha256_file(w) != s0["weights_sha256"]:
        sys.exit(f"{w} does not match final_detector.json")
    inf, thr = fin["inference"], s0["det_val_threshold"]
    fn = ultralytics_predict_fn(str(w), inf["device"])
    preds = {"run_id": s0["run_id"], "weights_sha256": s0["weights_sha256"], "mode": inf["mode"], "imgsz": inf["imgsz"],
             "device": inf["device"], "threshold": thr, "images": {}}
    names = sorted({p.name for b in ("A", "B") for p in (PKG / f"Boxer-{b}").glob("FB*")})
    for i, name in enumerate(names, 1):
        src = next(p for b in ("A", "B") if (p := PKG / f"Boxer-{b}" / name).exists())
        img = cv2.imread(str(src))
        if img is None:
            sys.exit(f"cannot read {src}")
        b, c = predict_image(fn, img, inf["mode"], inf["imgsz"])
        keep = c >= thr
        preds["images"][name] = {"width": img.shape[1], "height": img.shape[0], "boxes": np.round(b[keep], 2).tolist(),
                                 "conf": np.round(c[keep], 5).tolist()}
        print(f"{i:2d}/{len(names)} {name}: {int(keep.sum())} boxes", flush=True)
    OUT.mkdir(parents=True)
    (OUT / "predictions.json").write_text(json.dumps(preds, indent=1), encoding="utf-8")
    for boxer in ("A", "B"):
        imgs, anns = [], []
        for name in sorted(p.name for p in (PKG / f"Boxer-{boxer}").glob("FB*")):
            p = preds["images"][name]
            imgs.append(dict(id=len(imgs) + 1, width=p["width"], height=p["height"], file_name=name, license=0, flickr_url="",
                             coco_url="", date_captured=0))
            for (x1, y1, x2, y2) in p["boxes"]:
                anns.append(dict(id=len(anns) + 1, image_id=len(imgs), category_id=1, segmentation=[],
                                 area=round((x2 - x1) * (y2 - y1), 2), bbox=[x1, y1, round(x2 - x1, 2), round(y2 - y1, 2)], iscrowd=0,
                                 attributes=dict(occluded=False, rotation=0.0)))
        coco = dict(licenses=[dict(name="", id=0, url="")], info=dict(contributor="", date_created="", description="", url="",
                    version="", year=""), categories=[dict(id=1, name="coral", supercategory="")], images=imgs, annotations=anns)
        d = OUT / f"Boxer-{boxer}"
        d.mkdir()
        txt = json.dumps(coco)
        (d / "instances_default.json").write_text(txt, encoding="utf-8")
        with zipfile.ZipFile(d / "annotations_coco.zip", "w", zipfile.ZIP_DEFLATED) as z:
            z.writestr("annotations/instances_default.json", txt)
        print(f"Boxer-{boxer}: {len(imgs)} images, {len(anns)} boxes")
    (OUT / "README.md").write_text(README, encoding="utf-8")


README = """# prefill: the detector's boxes, to import into CVAT and correct

These boxes come from the project's trained detector, not from a biologist. They are a starting point only.

How to use (one CVAT task per boxer, with the images of `../Boxer-A/` or `../Boxer-B/`):
1. Create the task with the label `coral` and upload the images.
2. In the task: Actions -> Upload annotations -> format **COCO 1.0** -> choose `Boxer-A/annotations_coco.zip` (or `Boxer-B/...`).
   If CVAT refuses the zip, choose `instances_default.json` from the same folder instead.
3. Check **every** image as if it were empty: add every hard coral colony the detector missed, delete boxes on things that are not
   hard coral, and fix boxes that are too loose or too tight. The same boxing rules apply (`../README.md`).
4. Export as COCO to `../labels/A/` or `../labels/B/` as usual.

The detector finds about two out of three colonies on images like these, so expect to add many boxes.
`predictions.json` lists every box with the detector's confidence (only boxes at or above the detector's fixed threshold are included).
"""

if __name__ == "__main__":
    main()
