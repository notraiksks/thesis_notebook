"""
coraldac_demo_archive.py -- V2-0357: real final-pipeline output for the 42 example photos of the CoralDAC web app.

Replaces the earlier demo archive (boxes of detector 5f0dbadf73, simulated Stage 2 classes) with the output of the FINAL setup:
E3x combined detector (ops/configs/final_detector_e3x_combined.json) -> Gray Stage 2 b20 (ops/configs/final_stage2_gray_b20.json).
Same code path as an upload: coraldac_api.Pipeline.classify(photo bytes) (the photos in data/Coralnet are already square, so they
are used as they are). Not an evaluation: no labels are read.

  & $env:THESIS_PY ops/tools/coraldac_demo_archive.py --run [--device cpu]   # resumable: one JSON per photo in ops/results/coraldac_demo/
  & $env:THESIS_PY ops/tools/coraldac_demo_archive.py --write                 # rebuild webapp/CoralDAC/lib/data/demo-archive.json

Integrity: every photo is checked against the Stage 2 test photos (crop ids of the test inputs: photo name + month, no labels) and the
detector validation/test photos of both boxing packages (Detector-Boxing det_val/det_test, For_Boxing val/test) before it is processed.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import shutil
import sys
import time
from datetime import datetime
from pathlib import Path

HERE = Path(__file__).resolve().parent
V2 = HERE.parents[1]
sys.path[:0] = [str(HERE), str(V2 / "ops")]
APP = V2 / "webapp" / "CoralDAC"
ARCHIVE = APP / "lib" / "data" / "demo-archive.json"
CORALNET = V2 / "data" / "Coralnet"
OUT = V2 / "ops" / "results" / "coraldac_demo"
TEST_INPUTS = V2 / "ops/work/stage2_three_ensemble_test_hybrid/workspace/inputs.csv"
SELECTION = V2 / "data" / "Detector-Boxing" / "selection.csv"
FB_SELECTION = V2 / "data" / "For_Boxing" / "selection.csv"
HEALTH = ["LC", "PB", "DC", "DCA"]


def read(p: Path) -> list[dict]:
    with p.open(newline="", encoding="utf-8-sig") as f:
        return list(csv.DictReader(f))


def held_out() -> tuple[set[tuple[str, str]], set[str]]:
    """(photo stem, month) of the Stage 2 test crops; relpaths of the detector val/test photos (both boxing packages)."""
    test = {tuple(r["crop_id"].upper().split("_")[:2]) for r in read(TEST_INPUTS)}
    rel = {r["v2_relpath"] for r in read(SELECTION) if r["det_split"] != "det_train"}
    rel |= {r["new_relpath"] for r in read(FB_SELECTION) if r["split"] != "train"}
    return test, rel


def photos() -> list[dict]:
    imgs = json.loads(ARCHIVE.read_text(encoding="utf-8"))["images"]
    test, rel = held_out()
    hit = [i["id"] for i in imgs if (Path(i["file"]).stem.upper(), i["month"]) in test or i["relpath"] in rel]
    assert not hit, f"held-out photos in the demo archive: {hit}"
    return imgs


def run(device: str) -> None:
    from coraldac_api import Pipeline
    imgs = photos()
    OUT.mkdir(parents=True, exist_ok=True)
    todo = [i for i in imgs if not (OUT / f"{i['id']}.json").exists()]
    print(f"{len(imgs)} photos, {len(imgs) - len(todo)} done, {len(todo)} to run on {device}", flush=True)
    if not todo:
        return
    pipe = Pipeline(device)
    for n, img in enumerate(todo, 1):
        t = time.time()
        data = (CORALNET / img["relpath"]).read_bytes()
        res = pipe.classify(data)
        res.update(photo=img["relpath"], photo_sha256=hashlib.sha256(data).hexdigest(), device=device,
                   finished=datetime.now().isoformat(timespec="seconds"))
        tmp = OUT / f"{img['id']}.json.tmp"
        tmp.write_text(json.dumps(res), encoding="utf-8")
        tmp.replace(OUT / f"{img['id']}.json")
        print(f"[{n}/{len(todo)}] {img['id']}: {len(res['detections'])} detections, {time.time() - t:.0f} s", flush=True)
    print("ALL DONE", flush=True)


def detections(res: dict) -> list[dict]:
    """Same mapping as lib/classify.ts parseDetections (pixels of the photo -> 0..1)."""
    W, H = res["image"]["width"], res["image"]["height"]
    out = []
    for i, d in enumerate(res["detections"]):
        x, y, w, h = d["box"]
        e = {"id": f"D{i + 1:02d}", "box": [round(x / W, 5), round(y / H, 5), round(w / W, 5), round(h / H, 5)],
             "detConf": round(d["det_conf"], 3), "filter": d["filter"], "filterConf": round(d["filter_conf"], 3)}
        if d["filter"] == "CORAL":
            e.update(health=d["health"], healthConf=round(d["health_conf"], 3))
        e.update(pOthers=round(d["p_others"], 4), p={c: round(d[f"p_{c}"], 4) for c in HEALTH},
                 maskFallback=bool(d["mask_fallback"]))
        if d.get("mask"):
            e["mask"] = [[round(px / W, 4), round(py / H, 4)] for px, py in d["mask"]]
        out.append(e)
    return out


def write() -> None:
    arc = json.loads(ARCHIVE.read_text(encoding="utf-8"))
    imgs = photos()
    missing = [i["id"] for i in imgs if not (OUT / f"{i['id']}.json").exists()]
    assert not missing, f"not run yet: {missing}"
    models = None
    for img in arc["images"]:
        res = json.loads((OUT / f"{img['id']}.json").read_text(encoding="utf-8"))
        assert res["photo"] == img["relpath"]
        assert (res["image"]["width"], res["image"]["height"]) == (img["width"], img["height"]), img["id"]
        img["detections"] = detections(res)
        models = models or res["models"]
        assert res["models"] == models
    sha = lambda p: hashlib.sha256((V2 / p).read_bytes()).hexdigest()[:10]
    arc.update(source="Pipeline-V2 data/Coralnet; final pipeline: ops/configs/final_detector_e3x_combined.json (sha "
                      f"{sha('ops/configs/final_detector_e3x_combined.json')}) -> ops/configs/final_stage2_gray_b20.json (sha "
                      f"{sha('ops/configs/final_stage2_gray_b20.json')}); ops/tools/coraldac_demo_archive.py (V2-0357)",
               mock=False, mockNote="Boxes, CORAL/OTHERS decisions and LC/PB/DC/DCA classes are output of the final pipeline.",
               models=models)
    bak = V2 / "ops/work/backups" / f"demo-archive.json.{datetime.now():%Y%m%d_%H%M%S}"
    shutil.copy2(ARCHIVE, bak)
    ARCHIVE.write_text(json.dumps(arc, indent=1), encoding="utf-8")
    n = sum(len(i["detections"]) for i in arc["images"])
    k = sum(d["filter"] == "CORAL" for i in arc["images"] for d in i["detections"])
    print(f"{len(arc['images'])} photos, {n} detections ({k} CORAL, {n - k} OTHERS) -> {ARCHIVE} (backup {bak.name})")


def swap(old: str, new_rel: str) -> None:
    """Replace one archive photo (e.g. a detector validation photo) by another photo of the same station/month/transect."""
    from PIL import Image
    arc = json.loads(ARCHIVE.read_text(encoding="utf-8"))
    i = next(k for k, x in enumerate(arc["images"]) if x["id"] == old)
    o = arc["images"][i]
    with (CORALNET / "path_map.csv").open(newline="", encoding="utf-8-sig") as f:
        m = next(r for r in csv.DictReader(f) if r["new_relpath"] == new_rel)
    assert (m["station"], m["month"], m["transect"]) == (o["station"], o["month"], o["transect"]), (m, o)
    stem, pub = Path(new_rel).stem, APP / "public" / "demo"
    with Image.open(CORALNET / new_rel) as im:
        im = im.convert("RGB")
        W, H = im.size
        for px, sub, q in ((1280, "full", 80), (360, "thumb", 72)):     # as scripts/build_demo_assets.py
            c = im.copy()
            c.thumbnail((px, px), Image.LANCZOS)
            c.save(pub / sub / f"{stem}.webp", "WEBP", quality=q, method=6)
    for sub in ("full", "thumb"):
        (pub / sub / f"{old}.webp").unlink()
    arc["images"][i] = dict(o, id=stem, file=Path(new_rel).name, relpath=new_rel, date=m["date"], quadrat=int(m["quadrat"]),
                            width=W, height=H, detections=[])
    bak = V2 / "ops/work/backups" / f"demo-archive.json.{datetime.now():%Y%m%d_%H%M%S}"
    shutil.copy2(ARCHIVE, bak)
    ARCHIVE.write_text(json.dumps(arc, indent=1), encoding="utf-8")
    print(f"{old} -> {stem} ({new_rel}), backup {bak.name}")
    photos()


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--run", action="store_true")
    ap.add_argument("--write", action="store_true")
    ap.add_argument("--device", default="cpu")
    ap.add_argument("--swap", nargs=2, metavar=("OLD_ID", "NEW_RELPATH"))
    a = ap.parse_args()
    if a.swap:
        return swap(*a.swap)
    if a.run:
        run(a.device)
    if a.write:
        write()
    if not (a.run or a.write):
        print(f"{len(photos())} photos pass the held-out check")


if __name__ == "__main__":
    main()
