"""
colab_sync.py -- move Pipeline-V2 to Google Colab through Google Drive for desktop, and bring the results back (V2-D018).

  & $env:THESIS_PY ops/tools/colab_sync.py pack --drive "G:\\My Drive\\Thesis"     laptop -> Drive (before a Colab session)
  & $env:THESIS_PY ops/tools/colab_sync.py pull --drive "G:\\My Drive\\Thesis"     Drive -> laptop (after a Colab session)
  & $env:THESIS_PY ops/tools/colab_sync.py status --drive "G:\\My Drive\\Thesis"   what is on Drive

pack writes <drive>/V2-Colab/:
  bundle/v2_code.zip   ops/ (code, configs, tests, machine profiles, docs) + models/pretrained/yolov8s.pt and yolov8m.pt
  bundle/v2_data.zip   data/detector, data/detector-tint, data/detector-armC, the 10 det_val images + det_val_gt.json
  bundle/MANIFEST.json sha256 of each zip (the notebook refuses a zip that does not match, e.g. while Drive is still syncing)
  V2_Colab.ipynb       the notebook (copy of ops/colab/V2_Colab.ipynb)
  out/                 where Colab writes: out/runs/detector/<run_id>/ (checkpoints every epoch) and out/results/
Never packed: .env or any credential, data/raw, the CoralNet library, det_test images or labels, the labels/ folder, the test cohort.
The one exception is pack-test (V2-0143; Rai, 2026-10-26: "We'll use Colab instead, to make it quick"), only after the G7 freeze:
  & $env:THESIS_PY ops/tools/colab_sync.py pack-test --drive "G:\\My Drive\\Thesis"
  bundle/v2_code.zip + bundle/v2_test.zip (the single Stage 2 test's inputs, copied as files, never opened) and a MANIFEST listing
  only those two, so the notebook unpacks no training data. Remove v2_test.zip from Drive after the test.
pull copies out/results -> ops/results and out/runs/detector -> runs/detector (new or changed files only; weights included).
"""
from __future__ import annotations

import argparse
import hashlib
import json
import shutil
import sys
import zipfile
from datetime import datetime
from pathlib import Path

V2 = Path(__file__).resolve().parents[2]
SKIP_DIRS = {"results", "logs", "work", "reports", "docs", "__pycache__", ".ipynb_checkpoints"}   # docs: signatures stay off Drive
SKIP_FILES = {"machine.json", "env.ps1", ".env"}


def sha256(p: Path) -> str:
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for c in iter(lambda: f.read(1 << 20), b""):
            h.update(c)
    return h.hexdigest()


def code_files() -> list[Path]:
    out = []
    for p in (V2 / "ops").rglob("*"):
        rel = p.relative_to(V2 / "ops").parts
        if p.is_file() and not SKIP_DIRS.intersection(rel) and p.name not in SKIP_FILES:
            out.append(p)
    ws = [V2 / "models" / "pretrained" / n for n in ("yolov8s.pt", "yolov8m.pt",      # yolov8m: amendment A4
                                                     "resnet50-11ad3fa6.pth")]       # Stage 2 (V2-0069)
    for w in ws:
        if not w.exists():
            sys.exit(f"{w} missing: download it first (Claude: YOLO('{w.name}') inside models/pretrained)")
    return out + ws


def data_files(stage2_only: bool = False) -> list[Path]:
    """stage2_only (V2-0133): only the Stage 2 crops and label files (0.84 of 1.93 GB): less upload and less paid L4 time unpacking."""
    import pandas as pd
    out = [] if stage2_only else [p for d in ("detector", "detector-tint", "detector-armC", "detector-armC25", "detector-armC3x",
                                                "detector-armD", "detector-armD3x")
                                  for p in (V2 / "data" / d).rglob("*")
                                  if p.is_file() and p.suffix != ".cache"]
    s2 = V2 / "data" / "stage2-crops"                                   # Stage 2 training data only; never stage2-crops/test (V2-0069)
    out += [s2 / "quadrat_splits.csv"] + [s2 / "batch1" / n for n in ("labels.csv", "crops.csv", "splits.csv")]
    out += sorted((s2 / "batch1" / "crops").glob("*.jpg"))
    out += [s2 / "batch1" / "labels_refA.csv"] + [s2 / "batch2" / n for n in ("labels.csv", "labels_refA.csv", "splits.csv")]   # A4/A5
    out += sorted((s2 / "batch2" / "crops").glob("*.jpg")) + [s2 / "batch2" / "labels_refB.csv", s2 / "b12" / "labels_consensus.csv"]
    out += [s2 / "batch1" / "labels_refA_a8.csv", s2 / "batch2" / "labels_refB_a8.csv"]                                      # A8
    for b in ("batch3", "batch4", "batch5", "batch6"):
        out += [s2 / b / n for n in ("labels.csv", "splits.csv", "crops.csv")] + sorted((s2 / b / "crops").glob("*.jpg"))
    out += sorted((s2 / "b16").glob("*.csv")) + sorted((s2 / "lc").glob("*.csv"))                               # A8, A13
    out += [s2 / "batch2" / "labels_refA_a8.csv"] + sorted((s2 / "b16a11").glob("*.csv"))                     # A9, A12
    out += [s2 / "batch7" / n for n in ("labels.csv", "splits.csv", "crops.csv")] + sorted((s2 / "batch7" / "crops").glob("*.jpg"))  # A11
    out += [s2 / d / "labels_consensus.csv" for d in ("b16_s224", "b16a11_s224")]                                # A15
    if any("test" in p.relative_to(s2).parts for p in out if s2 in p.parents):
        sys.exit("refusing to pack Stage 2 test data")
    if stage2_only:
        return out
    gt = V2 / "data" / "Detector-Boxing" / "eval" / "det_val_gt.json"
    if not gt.exists():
        sys.exit(f"{gt} missing: & $env:THESIS_PY ops/tools/eval_coralnet.py gt --split det_val")
    if json.loads(gt.read_text(encoding="utf-8"))["split"] != "det_val":
        sys.exit("det_val_gt.json is not det_val")
    sel = pd.read_csv(V2 / "data" / "Detector-Boxing" / "selection.csv")
    val = sel[sel["det_split"] == "det_val"]
    imgs = [V2 / "data" / "Detector-Boxing" / "images" / f"{r.db_id}_{r.basename}" for r in val.itertuples()]
    assert len(imgs) == 10 and all(p.exists() for p in imgs), "expected the 10 det_val images"
    return out + [gt] + imgs


def test_files() -> list[Path]:
    """V2-0143: what run_stage2_test.py --approval reads besides the code and the weights (on Drive already): the Part A answer key and its
    20 det_test photos, Part B (labels, crops.csv, crops) and the training label file whose sha256 the frozen config pins."""
    import pandas as pd
    cfg = json.loads((V2 / "ops" / "configs" / "final_stage2.json").read_text(encoding="utf-8"))
    key = V2 / cfg["test_labels"]
    names = sorted(set(pd.read_csv(key, usecols=["image"]).image))          # the image column only
    imgs = [V2 / "data" / "Detector-Boxing" / "images" / n for n in names]
    pb = cfg["part_b"]
    crops = sorted((V2 / pb["crops_dir"]).glob("*.jpg"))
    out = [key, V2 / pb["labels"], V2 / pb["crops_csv"], V2 / cfg["labels"]["train"]] + imgs + crops
    missing = [p for p in out if not p.exists()]
    if missing or len(imgs) != 20:
        sys.exit(f"test inputs: {len(imgs)} photos (expected 20), missing {missing[:3]}")
    return out


def write_zip(files: list[Path], dest: Path) -> str:
    for f in files:
        if f.name in SKIP_FILES or "raw" in f.relative_to(V2).parts[:2] or "labels" == f.parent.name and "Detector-Boxing" in f.parts:
            sys.exit(f"refusing to pack {f}")
    tmp = dest.with_suffix(".partial")
    with zipfile.ZipFile(tmp, "w", zipfile.ZIP_STORED) as z:           # JPEGs do not compress; STORED is fast
        for f in sorted(files):
            z.write(f, f.relative_to(V2).as_posix())
    tmp.replace(dest)
    return sha256(dest)


def pack(drive: Path, stage2_only: bool = False) -> None:
    base = drive / "V2-Colab"
    (base / "bundle").mkdir(parents=True, exist_ok=True)
    for sub in ("runs", "results"):
        (base / "out" / sub).mkdir(parents=True, exist_ok=True)
    man = {"created": datetime.now().isoformat(timespec="seconds"), "zips": {}, "counts": {}, "stage2_only": stage2_only}
    for name, files in (("v2_code.zip", code_files()), ("v2_data.zip", data_files(stage2_only))):
        man["zips"][name] = write_zip(files, base / "bundle" / name)
        man["counts"][name] = len(files)
        print(f"{name}: {len(files)} files, {(base / 'bundle' / name).stat().st_size / 1e6:.0f} MB")
    man["preregistration_sha256"] = sha256(V2 / "ops" / "configs" / "preregistration_v2.json")
    (base / "bundle" / "MANIFEST.json").write_text(json.dumps(man, indent=1), encoding="utf-8")
    shutil.copy2(V2 / "ops" / "colab" / "V2_Colab.ipynb", base / "V2_Colab.ipynb")
    print(f"written to {base}\nWait until Google Drive for desktop shows the files as synced before starting Colab.")


def pack_test(drive: Path) -> None:
    final = V2 / "ops" / "configs" / "final_stage2.json"
    if not final.exists():
        sys.exit("pack-test is only for the single Stage 2 test, after the G7 freeze (ops/configs/final_stage2.json)")
    base = drive / "V2-Colab"
    (base / "bundle").mkdir(parents=True, exist_ok=True)
    for sub in ("runs", "results"):
        (base / "out" / sub).mkdir(parents=True, exist_ok=True)
    man = {"created": datetime.now().isoformat(timespec="seconds"), "zips": {}, "counts": {}, "stage2_test": True}
    for name, files in (("v2_code.zip", code_files()), ("v2_test.zip", test_files())):
        man["zips"][name] = write_zip(files, base / "bundle" / name)
        man["counts"][name] = len(files)
        print(f"{name}: {len(files)} files, {(base / 'bundle' / name).stat().st_size / 1e6:.0f} MB")
    man["final_stage2_sha256"] = sha256(final)
    (base / "bundle" / "MANIFEST.json").write_text(json.dumps(man, indent=1), encoding="utf-8")
    shutil.copy2(V2 / "ops" / "colab" / "V2_Colab.ipynb", base / "V2_Colab.ipynb")
    print(f"written to {base}\nWait until Google Drive for desktop shows the files as synced before starting Colab.")


def pull(drive: Path) -> None:
    base = drive / "V2-Colab" / "out"
    pairs = ((base / "results", V2 / "ops" / "results"), (base / "runs" / "detector", V2 / "runs" / "detector"),
             (base / "runs" / "stage2", V2 / "runs" / "stage2"))
    n = 0
    for src, dst in pairs:
        if not src.exists():
            continue
        for f in src.rglob("*"):
            if not f.is_file() or f.suffix == ".tmp":
                continue
            t = dst / f.relative_to(src)
            if t.exists() and t.stat().st_size == f.stat().st_size and sha256(t) == sha256(f):
                continue
            t.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(f, t)
            n += 1
    print(f"{n} new or changed file(s) copied into ops/results and runs/detector")
    runs = V2 / "ops" / "results" / "runs.csv"
    if runs.exists():
        print(runs.read_text(encoding="utf-8"))


def status(drive: Path) -> None:
    base = drive / "V2-Colab"
    for p in sorted(base.rglob("*")):
        if p.is_file() and "weights" not in p.parts:
            print(f"{p.stat().st_size / 1e6:9.1f} MB  {p.relative_to(base)}")


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("cmd", choices=["pack", "pack-test", "pull", "status"])
    ap.add_argument("--drive", type=Path, required=True, help=r'the synced Drive folder on this PC, e.g. "G:\My Drive\Thesis"')
    ap.add_argument("--stage2-only", action="store_true", help="pack: Stage 2 data only (no detector datasets)")
    a = ap.parse_args()
    if not a.drive.exists():
        sys.exit(f"{a.drive} not found: is Google Drive for desktop running and signed in?")
    if a.cmd == "pack":
        pack(a.drive, a.stage2_only)
    elif a.cmd == "pack-test":
        pack_test(a.drive)
    else:
        dict(pull=pull, status=status)[a.cmd](a.drive)


if __name__ == "__main__":
    main()
