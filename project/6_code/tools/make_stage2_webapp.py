"""Copy the Stage 2 labelling views into the annotation web app and add the full CoralNet photo of every box.

  webapp/simpleAnnotation/src/assets/stage2/<task>/<labeller>/<label_id>.jpg   copy of data/Stage2-Labelling/<pkg>/Labeller-<X>/<label_id>.jpg
  webapp/simpleAnnotation/src/assets/stage2/full/<fid>.jpg                     source photo, long side <= FULL_SIDE px, original colours
  webapp/simpleAnnotation/src/stage2_manifest.json                             task -> labeller -> label_id -> {f: fid, b: box in full-image px}

  webapp/simpleAnnotation/sheets/<task>/labels_<X>.csv                         copy of data/Stage2-Labelling/<pkg>/labels_<X>.csv

Only the one box of a label_id is ever drawn (by the app); other detector or biologist boxes are not shown. File names stay opaque:
fid = sha256(source relpath)[:12]; no photo names, crop_ids, sites or months go into the app. The app travels as a zip to the
biologists and writes its own sheets/; a sheet that already holds labels is never overwritten by a rebuild.

  $THESIS_PY ops/tools/make_stage2_webapp.py                                   build (re-run after a package is rebuilt)
  $THESIS_PY ops/tools/make_stage2_webapp.py --collect <returned app folder> --labeller A
        copy that labeller's returned sheets (both tasks) into data/Stage2-Labelling/<pkg>/labels_A.csv after checks; the package
        sheet is backed up to ops/work/backups first. Only the given labeller's sheets are taken from that folder.
        Review tasks (review4-6, V2-0251) go to data/Stage2-Labelling/Batch-N/labels_A_review.csv instead; labels_A.csv stays as it is.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import shutil
import sys
from datetime import datetime
from pathlib import Path

import pandas as pd
from PIL import Image

V2 = Path(__file__).resolve().parents[2]
APP = V2 / "webapp" / "simpleAnnotation"
OUT = APP / "src" / "assets" / "stage2"
MANIFEST = APP / "src" / "stage2_manifest.json"
SHEETS = APP / "sheets"
PKGS = {"batch1": "Batch-1", "batch2": "Batch-2", "batch3": "Batch-3", "batch7": "Batch-7", "test": "Test",
        "review4": "Batch-4", "review5": "Batch-5", "review6": "Batch-6", "review7": "Batch-7", "batch8": "Batch-8", "batch8u": "Batch-8U",
        "reviewmodels": "Review-Model-Disagreements"}
# V2-0251 (Rai): Matthew reconfirms his batch 4-6 labels with his earlier label shown. A review task has its own sheet: 'label' starts
# empty and 'label_before' holds the earlier label (pre-selected in the app), so progress counts the patches he has checked. Returned
# labels go to data/Stage2-Labelling/Batch-N/labels_A_review.csv; the package sheet labels_A.csv (read by b16) is never written.
# V2-0256/V2-0257 (Rai, option 3): + review7 = ALL 1,484 batch 7 patches (848 A11 training + 636 Part B test), mixed as in the
# original batch 7 package, so training and test patches look alike. The sheet holds test labels (earlier labels): the app stays on
# the project laptop and is never uploaded (A16 revision_2026_11_06b).
# V2-0269 (A17): the reviews of batches 4-7 are collected (V2-0259); the app now holds Batch 8 only: a blind task for labeller A
# (new patches + unclear training patches, mixed; no earlier label shown).
# A17 revision 2026-11-07 (V2-0270): the unclear patches are a task of their own (batch8u), not mixed into batch8.
APP_TASKS = ["reviewmodels"]
REVIEW = {"review4": "batch4", "review5": "batch5", "review6": "batch6", "review7": "batch7"}
TASK_LABELLERS = {"batch7": ("A",), "batch8": ("A",), "batch8u": ("A",), "reviewmodels": ("A",), **{t: ("A",) for t in REVIEW}}   # one-labeller tasks
FULL_SIDE = 2048
LABELLERS = ("A", "B")
CODES = {"LC", "PB", "DC", "DCA", "OTHERS", "UNSURE"}


def labellers(task: str) -> tuple[str, ...]:
    return TASK_LABELLERS.get(task, LABELLERS)


def package_sheet(task: str, x: str) -> Path:
    return V2 / "data" / "Stage2-Labelling" / PKGS[task] / f"labels_{x}.csv"


def review_sheet(task: str, x: str) -> Path:
    """Where the returned labels of a review task are stored (never the package sheet itself)."""
    return V2 / "data" / "Stage2-Labelling" / PKGS[task] / f"labels_{x}_review.csv"


def n_labelled(p: Path) -> int:
    return int((pd.read_csv(p, dtype=str).fillna("").label.str.strip() != "").sum())


def review_rows(task: str, x: str) -> pd.DataFrame:
    """The patches under review with their earlier label/comment: the package sheet (review7: all of Batch-7, training + Part B)."""
    pkg = pd.read_csv(package_sheet(task, x), dtype=str).fillna("")
    return pd.DataFrame({"label_id": pkg.label_id, "label_before": pkg.label.str.strip().str.upper(), "comment_before": pkg.comment})


def blank_review(task: str, x: str) -> pd.DataFrame:
    """Review sheet: the patches under review with 'label' empty and the earlier label/comment kept beside it."""
    r = review_rows(task, x)
    return pd.DataFrame({"label_id": r.label_id, "label": "", "comment": "", "label_before": r.label_before,
                         "comment_before": r.comment_before})


def copy_sheets() -> None:
    if APP_TASKS == ["reviewmodels"]:
        from make_gray_dispute_review import prepare_sheets
        prepare_sheets()
        return
    for task in APP_TASKS:
        for x in labellers(task):
            dst = SHEETS / task / f"labels_{x}.csv"
            if dst.exists() and n_labelled(dst):
                print(f"kept {dst.relative_to(APP)} ({n_labelled(dst)} labels already in it)")
                continue
            dst.parent.mkdir(parents=True, exist_ok=True)
            if task in REVIEW:
                blank_review(task, x).to_csv(dst, index=False, lineterminator="\n")
            else:
                shutil.copyfile(package_sheet(task, x), dst)
            dst.with_name(f"labels_{x}.untouched.csv").unlink(missing_ok=True)


def check_review(task: str, x: str, got: pd.DataFrame) -> None:
    """A returned review sheet must still carry the earlier labels unchanged, row for row."""
    if "label_before" not in got.columns:
        sys.exit(f"{task}/{x}: no label_before column; not a review sheet; nothing copied")
    want = blank_review(task, x).set_index("label_id")
    g = got.set_index("label_id")
    if not (g.label_before.str.strip().str.upper() == want.label_before.reindex(g.index)).all():
        sys.exit(f"{task}/{x}: label_before differs from the package sheet; nothing copied")


def collect(folder: Path, x: str) -> None:
    """Copy labeller x's returned sheets into the packages after checks (ids, codes, UNSURE comments).
    Review tasks go to labels_<x>_review.csv; the package sheet labels_<x>.csv is left as it is."""
    if APP_TASKS == ["reviewmodels"]:
        from make_gray_dispute_review import collect as collect_model_review
        collect_model_review(folder, x)
        return
    ts = datetime.now().strftime("%Y%m%d-%H%M%S")
    backups = V2 / "ops" / "work" / "backups"
    todo = []                                    # every sheet is checked before anything is copied
    for task in APP_TASKS:
        src = folder / "sheets" / task / f"labels_{x}.csv"
        if not src.exists():
            print(f"{task}: no {src}; skipped")
            continue
        got = pd.read_csv(src, dtype=str).fillna("")
        want = review_rows(task, x) if task in REVIEW else pd.read_csv(package_sheet(task, x), dtype=str).fillna("")
        if got.label_id.duplicated().any() or set(got.label_id) != set(want.label_id):
            sys.exit(f"{task}/{x}: label_ids differ from the patches of this task; nothing copied")
        lab = got.label.str.strip().str.upper()
        if bad := sorted(set(lab[lab != ""]) - CODES):
            sys.exit(f"{task}/{x}: unknown codes {bad}; nothing copied")
        if n := ((lab == "UNSURE") & (got.comment.str.strip() == "")).sum():
            print(f"{task}/{x}: WARNING {n} UNSURE rows without a comment")
        dst = review_sheet(task, x) if task in REVIEW else package_sheet(task, x)
        if task in REVIEW:
            check_review(task, x, got)
        if dst.exists() and n_labelled(dst) > (lab != "").sum():
            sys.exit(f"{task}/{x}: {dst.name} has more labels than the returned one; nothing copied")
        todo.append((task, src, got, lab, dst))
    backups.mkdir(parents=True, exist_ok=True)
    for task, src, got, lab, dst in todo:
        bk = None
        if dst.exists():
            bk = backups / f"{PKGS[task]}_{dst.name}.{ts}"
            shutil.copyfile(dst, bk)
        shutil.copyfile(src, dst)
        done = lab != ""
        if task in REVIEW:
            changed = done & (lab != got.label_before.str.strip().str.upper())
            print(f"{task}/{x}: {int(done.sum())}/{len(got)} reviewed, {int(changed.sum())} changed -> {dst} "
                  f"(package sheet {package_sheet(task, x).name} unchanged)")
        else:
            print(f"{task}/{x}: {int(done.sum())}/{len(got)} labelled -> {dst} (backup {bk.name if bk else '-'})")


def fid(rel: str) -> str:
    return hashlib.sha256(rel.encode()).hexdigest()[:12]


def tasks() -> dict[str, dict]:
    """task -> {pkg, boxes: DataFrame(label_id, labeller, src, x1, y1, x2, y2)}"""
    c = V2 / "data" / "stage2-crops"
    key = pd.read_csv(c / "batch1" / "batch1_key.csv")
    crops = pd.read_csv(c / "batch1" / "crops.csv")
    b1 = key.merge(crops[["crop_id", "image", "x1", "y1", "x2", "y2"]], on="crop_id", how="left", validate="many_to_one")
    assert b1.image.notna().all(), "batch1 key rows without a crop"
    b1["src"] = "data/Coralnet/" + b1.image
    bx = {}
    for b in ("batch2", "batch3"):                                 # A4, A7
        k = pd.read_csv(c / b / f"{b}_key.csv")
        cr = pd.read_csv(c / b / "crops.csv")
        bx[b] = k.merge(cr[["crop_id", "image", "x1", "y1", "x2", "y2"]], on="crop_id", how="left", validate="many_to_one")
        assert bx[b].image.notna().all(), f"{b} key rows without a crop"
        bx[b]["src"] = "data/Coralnet/" + bx[b].image
    k7 = pd.read_csv(c / "test" / "part_b" / "batch7_key_full.csv")    # A10 + A11 (V2-0120): boxes only, never labels
    cr7 = pd.concat([pd.read_csv(c / "test" / "part_b" / "crops.csv"), pd.read_csv(c / "batch7" / "crops.csv")])
    b7 = k7.merge(cr7[["crop_id", "image", "x1", "y1", "x2", "y2"]], on="crop_id", how="left", validate="one_to_one").assign(labeller="A")
    assert b7.image.notna().all(), "batch7 key rows without a crop"
    b7["src"] = "data/Coralnet/" + b7.image
    gt = pd.read_csv(c / "test" / "gt_boxes.csv")
    te = pd.concat([gt.assign(labeller=x) for x in LABELLERS])  # both labellers label every test box
    te["src"] = "data/Detector-Boxing/images/" + te.image
    cols = ["label_id", "labeller", "src", "x1", "y1", "x2", "y2"]
    out = {"batch1": dict(pkg="Batch-1", title="Batch 1 (training)", boxes=b1[cols]),
           "batch2": dict(pkg="Batch-2", title="Batch 2 (training)", boxes=bx["batch2"][cols]),
           "batch3": dict(pkg="Batch-3", title="Batch 3 (training)", boxes=bx["batch3"][cols]),
           "batch7": dict(pkg="Batch-7", title="Batch 7", boxes=b7[cols]),
           "test": dict(pkg="Test", title="Test set", boxes=te[cols])}
    k8 = c / "batch8" / "batch8_key.csv"                           # A17: new patches (batch8/crops.csv) + unclear ones (earlier batches)
    if k8.exists():
        allc = pd.concat([pd.read_csv(c / f"batch{n}" / "crops.csv") for n in range(1, 9)]).drop_duplicates("crop_id")
        r = pd.read_csv(k8).merge(allc[["crop_id", "image", "x1", "y1", "x2", "y2"]], on="crop_id", how="left", validate="one_to_one")
        assert r.image.notna().all(), "batch8 key rows without a box"
        r["src"] = "data/Coralnet/" + r.image
        out["batch8"] = dict(pkg="Batch-8", title="Batch 8", boxes=r.loc[r.kind == "new", cols])
        out["batch8u"] = dict(pkg="Batch-8U", title="Batch 8 unclear", boxes=r.loc[r.kind == "unclear", cols])
    for task, b in REVIEW.items():                                 # V2-0251: Matthew (A) only, as labelled
        if b == "batch7":                                          # V2-0257: the whole original batch 7 package (A11 + Part B)
            out[task] = dict(pkg=PKGS[task], title="Batch 7 review", boxes=b7[cols])
            continue
        k = pd.read_csv(c / b / f"{b}_key.csv")
        cr = pd.read_csv(c / b / "crops.csv")
        r = k.merge(cr[["crop_id", "image", "x1", "y1", "x2", "y2"]], on="crop_id", how="left", validate="one_to_one").assign(labeller="A")
        assert r.image.notna().all(), f"{b} key rows without a crop"
        r["src"] = "data/Coralnet/" + r.image
        out[task] = dict(pkg=PKGS[task], title=f"Batch {b[-1]} review", boxes=r[cols])
    return out


def main() -> None:
    if APP_TASKS == ["reviewmodels"]:
        from make_gray_dispute_review import build
        build()
        return
    T = {k: v for k, v in tasks().items() if k in APP_TASKS}
    # Every view in the package must have a box and vice versa, before anything is written.
    for name, t in T.items():
        for x in labellers(name):
            views = {p.stem for p in (V2 / "data" / "Stage2-Labelling" / t["pkg"] / f"Labeller-{x}").glob("*.jpg")}
            ids = set(t["boxes"].loc[t["boxes"].labeller == x, "label_id"])
            if name in REVIEW:                                          # a review may cover part of a package (review7)
                sheet = set(review_rows(name, x).label_id)
                if not (ids == sheet and ids <= views):
                    sys.exit(f"{name}/{x}: key ({len(ids)}) and patches under review ({len(sheet)}) differ, or views are missing")
                continue
            sheet = set(pd.read_csv(V2 / "data" / "Stage2-Labelling" / t["pkg"] / f"labels_{x}.csv", dtype=str).label_id)
            if not views == ids == sheet:
                sys.exit(f"{name}/{x}: views ({len(views)}), key ({len(ids)}) and sheet ({len(sheet)}) differ")
    if OUT.exists():  # moved, not deleted: copies from another device may be inside (V2-0120)
        shutil.move(str(OUT), str(V2 / "ops" / "work" / "backups" / f"app_assets_stage2.{datetime.now():%Y%m%d-%H%M%S}"))
    (OUT / "full").mkdir(parents=True)

    sizes: dict[str, tuple[int, int, float]] = {}  # fid -> (w, h, scale)
    for src in sorted({s for t in T.values() for s in t["boxes"].src}):
        f = fid(src)
        im = Image.open(V2 / src).convert("RGB")  # stored pixel order, exactly as the views and crops were cut
        s = min(1.0, FULL_SIDE / max(im.size))
        if s < 1:
            im = im.resize((round(im.width * s), round(im.height * s)), Image.LANCZOS)
        im.save(OUT / "full" / f"{f}.jpg", quality=90)
        sizes[f] = (im.width, im.height, s)

    man: dict = {"tasks": {}, "full": {f: dict(w=w, h=h) for f, (w, h, _) in sizes.items()}}
    for name, t in T.items():
        entry = dict(title=t["title"], labellers={})
        for x in labellers(name):
            d = OUT / name / x
            d.mkdir(parents=True)
            rows = {}
            for r in t["boxes"][t["boxes"].labeller == x].sort_values("label_id").itertuples():
                shutil.copyfile(V2 / "data" / "Stage2-Labelling" / t["pkg"] / f"Labeller-{x}" / f"{r.label_id}.jpg", d / f"{r.label_id}.jpg")
                f = fid(r.src)
                s = sizes[f][2]
                rows[r.label_id] = dict(f=f, b=[round(v * s, 1) for v in (r.x1, r.y1, r.x2, r.y2)])
            entry["labellers"][x] = rows
        man["tasks"][name] = entry
    MANIFEST.write_text(json.dumps(man, separators=(",", ":")))
    marker = APP / "TEST_LABELS_INSIDE_DO_NOT_SHARE.txt"           # code review V2-0258: review7 sheets hold Part B test labels
    if "review7" in T:
        marker.write_text("This copy of the labelling app holds Stage 2 TEST labels (batch 7 review includes the 636 Part B test "
                          "patches; their earlier labels are in sheets/review7/labels_A.csv).\nKeep it on the project laptop. Do not "
                          "zip, upload or share this folder (ops/configs/preregistration_stage2.json, A16 revision_2026_11_06b; "
                          "ops/LOG.md V2-0257).\n", encoding="utf-8")
    else:
        marker.unlink(missing_ok=True)
    copy_sheets()
    for name, e in man["tasks"].items():
        print(name, {x: len(v) for x, v in e["labellers"].items()})
    print(f"full photos: {len(sizes)} -> {OUT / 'full'}; manifest {MANIFEST}; sheets {SHEETS}")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--collect", type=Path, help="returned app folder (contains sheets/)")
    ap.add_argument("--labeller", choices=LABELLERS)
    ap.add_argument("--sheets-only", action="store_true", help="only copy the package sheets into the app")
    a = ap.parse_args()
    if a.collect:
        if not a.labeller:
            sys.exit("--collect needs --labeller A or B")
        collect(a.collect, a.labeller)
    elif a.sheets_only:
        copy_sheets()
    else:
        main()
