"""process_texts.py -- the texts and the re-run / check cells of the process notebooks (used by build_process_notebooks.py; a working tool,
not evidence). Rai, 2026-10-26, V2-0157: notebooks/ holds only the adopted workflow, one notebook per step, re-runnable from
notebooks/ + data/ + runs/ + models/."""

FINAL_DETECTOR_RUNS = ["1a74128a7c", "e835929ef5", "d2bd330e83"]
FINAL_STAGE2_RUNS = ["266638b880", "8192cbfa2c", "00e56e4d5e", "4fb1e84a99", "4b35ec5398", "13de0a676f"]
# the final Gray Stage 2 (final_stage2_gray_b20.json, V2-0354): its six runs (validation outputs in runs/stage2/<run>/val_outputs.npz)
FINAL_GRAY_RUNS = ["ed0581e850", "e19aa5d68b", "4cb476b7f9", "38bd59ff8c", "f4972808ae", "1c793f1886"]

# (source in Pipeline-V2, destination in notebooks/records): the frozen settings and saved results the notebooks read
RECORD_FILES = [
    ("ops/configs/datasets.json", "configs/datasets.json"),
    ("ops/configs/detector/baseline_1280_m.json", "configs/detector/baseline_1280_m.json"),
    ("ops/configs/final_detector.json", "configs/final_detector.json"),
    ("ops/configs/final_detector_e3x_combined.json", "configs/final_detector_e3x_combined.json"),
    ("ops/configs/final_stage2.json", "configs/final_stage2.json"),
    ("ops/configs/final_stage2_gray_b20.json", "configs/final_stage2_gray_b20.json"),
    *[(f"ops/results/runs/{r}.json", f"results/runs/{r}.json") for r in FINAL_DETECTOR_RUNS],
    *[(f"ops/results/det_val_cpu/{r}_whole.preds.json", f"results/det_val_cpu/{r}_whole.preds.json") for r in FINAL_DETECTOR_RUNS],
    ("ops/results/det_test/result.json", "results/det_test/result.json"),
    *[(f"runs/detector/{r}/results.csv", f"results/detector_runs/{r}/results.csv") for r in FINAL_DETECTOR_RUNS],
    *[(f"runs/stage2/{r}/{f}", f"results/stage2_runs/{r}/{f}") for r in FINAL_STAGE2_RUNS for f in ("run.json", "history.csv")],
    *[(f"runs/stage2/{r}/{f}", f"results/stage2_runs/{r}/{f}") for r in FINAL_GRAY_RUNS for f in ("run.json", "history.csv")],
    *[(f"runs/stage2/{r}/val_outputs.npz", f"results/gray_runs/{r}/predictions.npz") for r in FINAL_GRAY_RUNS],
    *[(f"ops/results/stage2_test/{f}", f"results/stage2_test/{f}") for f in
      ("result.json", "run_info.json", "predictions_seed0.csv", "predictions_seed1.csv", "predictions_seed2.csv", "predictions_ensemble.csv")],
]

SETUP = r'''
import hashlib
import json
import os
import shutil
import sys
import warnings
import zipfile
from fnmatch import fnmatch
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from IPython.display import Image as IPyImage, display
from PIL import Image as PILImage

warnings.filterwarnings("ignore", message=".*cudaGetDeviceCount.*")
if not (Path.cwd().parent / "records").is_dir():
    raise SystemExit(f"Started from {Path.cwd()}: start this notebook from its own folder "
                     "(see notebooks/ENVIRONMENT.md, section 3)")
ROOT = Path.cwd().parents[1]
RECORDS = ROOT / "notebooks" / "records"
OUT_ROOT_LINE
REPRO = OUT_ROOT / "STEP"
os.environ.setdefault("YOLO_CONFIG_DIR", str(ROOT / "reproduction" / "_ultralytics_settings"))
pd.set_option("display.max_columns", 40, "display.width", 200, "display.max_colwidth", 120)
plt.rcParams.update({"figure.dpi": 110, "figure.facecolor": "#fcfcfb", "axes.facecolor": "#fcfcfb", "axes.edgecolor": "#8a8984",
                     "axes.labelcolor": "#52514e", "axes.titlesize": 11, "axes.spines.top": False, "axes.spines.right": False,
                     "axes.grid": True, "grid.color": "#e6e6e3", "grid.linewidth": 0.8, "xtick.color": "#52514e",
                     "ytick.color": "#52514e", "font.size": 9.5, "lines.linewidth": 2, "legend.frameon": False})
SERIES = ["#2a78d6", "#eb6834", "#1baf7a"]


def file_sha256(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def show_img(p, width=760):
    display(IPyImage(filename=str(p), width=width))


def fresh(path):
    path = Path(path).resolve()
    if not path.is_relative_to((ROOT / "reproduction").resolve()):
        raise SystemExit(f"refusing to write outside reproduction/: {path}")
    if path.exists():
        shutil.rmtree(path)
    path.mkdir(parents=True)
    return path


def copy_in(rel, dst_root):
    src, dst = ROOT / rel, Path(dst_root) / rel
    dst.parent.mkdir(parents=True, exist_ok=True)
    if src.is_dir():
        shutil.copytree(src, dst, dirs_exist_ok=True)
    else:
        shutil.copy2(src, dst)
    return dst


TEXT_FILES = {".csv", ".txt", ".json", ".yaml", ".yml", ".md"}


def text_content(p, slashes=False):
    b = Path(p).read_bytes()
    if Path(p).suffix.lower() in TEXT_FILES:
        b = b.replace(b"\r\n", b"\n")
        if slashes:
            b = b.replace(b"\\", b"/")
    return b


def windows_sha256(p):
    b = text_content(p)
    if Path(p).suffix.lower() in TEXT_FILES:
        b = b.replace(b"\n", b"\r\n")
    return hashlib.sha256(b).hexdigest()


def compare(new, old, skip=(), slashes=False):
    new, old = Path(new), Path(old)
    skip = ("*.cache", *skip)

    def files(root):
        if root.is_file():
            return {root.name: root}
        return {p.relative_to(root).as_posix(): p for p in root.rglob("*") if p.is_file() and not any(fnmatch(p.name, s) for s in skip)}

    a, b = files(new), files(old)
    both = sorted(set(a) & set(b))
    bytes_differ = [k for k in both if file_sha256(a[k]) != file_sha256(b[k])]
    diff = [k for k in bytes_differ if text_content(a[k], slashes) != text_content(b[k], slashes)]
    return pd.DataFrame([{"original": old.relative_to(ROOT).as_posix(), "files made again": len(a), "original files": len(b),
                          "identical": len(both) - len(bytes_differ), "same text, other line endings": len(bytes_differ) - len(diff),
                          "different": len(diff), "only made again": len(set(a) - set(b)), "only in the original": len(set(b) - set(a)),
                          "examples": ", ".join((diff + sorted(set(a) ^ set(b)))[:3])}])


def run_main(fn, *args):
    old = sys.argv
    sys.argv = ["notebook", *map(str, args)]
    try:
        return fn()
    finally:
        sys.argv = old
'''

READ = """
**How to read this notebook**
- Text cells explain each part in plain words. Code cells hold the project's **actual code**: only the parts this step uses, copied
  from the working files with comments removed. Notebook `00_index` checks that this code is identical to the copies in the
  notebooks folder and, where the project's `ops/` folder is present, to the working files.
- The notebook **does its step again**. It reads the original inputs (`data/`, `runs/`, `models/` and `notebooks/records/`; in the
  `final_workflow` set, also the models that the set's own earlier notebooks trained) and writes what it makes to
  `reproduction/<set>/<notebook>/` only, where `<set>` is the name of the notebook's folder (`old_workflow` or `final_workflow`);
  the original folders are never changed. The last cells compare the new files with the originals, byte for byte.
- The first code cell sets up the folders and small helpers: `fresh` empties a folder inside `reproduction/`, `copy_in` copies an
  original input there, `compare` compares two folders file by file (SHA-256 fingerprints), and `run_main` runs a script's main
  function as if it were typed on the command line. In the `final_workflow` set, `need` stops with a clear message when a file
  that an earlier notebook of the set makes is missing. `compare` leaves out the label caches (`*.cache`) that the detector software
  writes next to a dataset's labels when it trains on it; they are not part of the dataset.
- The original files were made on Windows, which ends the lines of text files (CSV, JSON, YAML, TXT) differently from Linux (for
  example Google Colab). On Linux, `compare` therefore counts such files as *same text, other line endings*; on Windows they are
  *identical*. Checks against fingerprints frozen on Windows use the file's Windows form (`windows_sha256`).
- Before the cells of a code file, one short line (`__file__ = ...`) tells the code where its copy sits in the notebooks folder, so its
  file paths work exactly as when the file runs on its own.
"""


OUT_ROOT = {
    "old_workflow": 'OUT_ROOT = ROOT / "reproduction" / "old_workflow"',
    "final_workflow": 'QUICK_CHECK = os.environ.get("V2_QUICK_CHECK") == "1"\n'
                        'OUT_ROOT = ROOT / "reproduction" / ("final_workflow_quick_check" if QUICK_CHECK else "final_workflow")',
}

NEED = '''


def need(path, step):
    path = Path(path)
    if not path.exists():
        raise SystemExit(f"{path.relative_to(ROOT).as_posix()} is missing: run notebook {step} of this set first")
    return path
'''


def head(title: str, what: str, again: str) -> tuple:
    return ("md", f"# {title}\n\n{what.strip()}\n\n**What this notebook does again**\n{again.strip()}\n\n{READ.strip()}")


def setup(step: str) -> tuple:
    """The first code cell; the builder fills in the set (old_workflow / final_workflow) with setup_code."""
    return ("setup", step)


def setup_code(step: str, set_name: str) -> str:
    code = SETUP.replace("OUT_ROOT_LINE", OUT_ROOT[set_name]).replace('"STEP"', f'"{step}"')
    return code.rstrip("\n") + (NEED if set_name == "final_workflow" else "\n")


# =====================================================================================================================================
NB00 = dict(file="00_index.ipynb", items=[
    ("md", """
# Coral colony detection and health classification: the process, step by step (Pipeline-V2)

This project finds hard-coral colonies in underwater quadrat photos and judges the health of each colony, in two stages:

1. **Stage 1 - detection.** A YOLOv8 object detector draws a box around every hard-coral colony in a photo (one class: *coral*).
2. **Stage 2 - health classification.** Each box is cut out as a small image (a *patch*). Two ResNet50 image classifiers work one
   after the other (a *cascade*): the **filter** decides whether the patch is a hard-coral colony that can be graded (CORAL) or something
   else (OTHERS); for CORAL patches, the **health model** chooses one of four classes: **LC** live coral, **PB** partially bleached,
   **DC** dead coral, **DCA** dead coral with algae.

The photos to analyse come from **CoralNet** (quadrat photos of four monitoring sites). The detector learned from two public Roboflow
datasets plus CoralNet photos boxed by marine biologists; the health labels were given by marine biologists.

## What this folder holds

The notebooks folder holds two sets of the same steps (01 to 14, plus an index):
- **`old_workflow/`** (this set) uses the **trained models** saved in `runs/`. Every step is done again from the original inputs and
  checked against the original files. No GPU is needed.
- **`final_workflow/`** **trains the models again from their starting weights** (notebooks 07 and 12, on a GPU), and every later
  step uses the new models. They are compared with the original models on validation data.

These notebooks hold **only the workflow that produced the final results**, one notebook per step, in the order the steps were done.
Options that were tried and not adopted are documented in the project log, not here.

Each notebook **does its step again** from the original inputs and checks that the result is the same as the original:
- **Inputs**: `data/` (photos, the researchers' boxes and labels, the prepared datasets), `runs/` (the trained models with their
  training records), `models/` (the pretrained starting weights) and `notebooks/records/` (the frozen settings and the saved results
  the steps need).
- **Outputs** go to `reproduction/old_workflow/<notebook>/`. Nothing in the original folders is changed.
- **To run them on another computer**, copy `notebooks/`, `data/`, `runs/` and `models/` into one folder, install Python 3.12 and the
  packages in `notebooks/requirements.txt`, open the notebooks from inside `notebooks/old_workflow/` and run them in order (each one
  can also run on its own); `notebooks/ENVIRONMENT.md` gives the details. No GPU is needed.

**Rules that protect the results.** Every rule, metric and threshold was written down before the results it decides
(pre-registration). Choices were made on validation data only. Each final test was run **once**, after the setup was frozen and after
the project owner typed an approval phrase. The notebooks never run a test again: notebook 08 shows the saved detector test result and
notebook 14 recomputes the Stage 2 test scores from the saved test predictions.
"""),
    ("md", """
## The steps

| Notebook | Step | Done again in the notebook | Checked against |
|---|---|---|---|
| `01_downloads` | Downloading the two Roboflow datasets | no: the download needs the owner's Roboflow key | the download records (file counts, zip fingerprints) |
| `02_detector_dataset` | Cleaning the labels, merging, removing copies, splitting 80/10/10 | yes | `data/detector` |
| `03_coralnet_photos` | Square crop and folder layout of the CoralNet photos | the layout; the crop rule is checked on every photo (the uncropped originals are not in the package) | the crop log and the folder map |
| `04_tinted_copies` | One CoralNet-coloured copy of every Roboflow training picture | yes | `data/detector-tint` |
| `05_researcher_boxes` | The photos given to the biologists, and their boxes for choosing settings (det_val) | yes | `data/Detector-Boxing` |
| `06_training_set` | The final detector training set *D3x* | yes | `data/detector-armC`, `-armD`, `-armD3x` |
| `07_detector_training` | Training YOLOv8m, 3 seeds | no: the saved models are checked (`final_workflow` trains them again) | run identities, model fingerprints |
| `08_detector_thresholds` | Confidence thresholds on det_val; the single detector test | thresholds yes (CPU); the test result is shown as saved | the frozen thresholds, the saved predictions |
| `09_stage2_pool_split` | Which photos Stage 2 may use; the train/validation split by quadrat | yes | `data/stage2-crops/quadrat_splits.csv` |
| `10_stage2_patches` | Cutting the patches the biologists labelled | yes: every patch is cut again | the patch files and their fingerprints |
| `11_stage2_labels` | From the researchers' label sheets to the training file | yes | `data/stage2-crops` label files |
| `12_stage2_training` | Training the filter and the health model, 3 seeds each | no: the saved models are checked (`final_workflow` trains them again) | run identities, model fingerprints |
| `13_stage2_final_setup` | The final setup: 3 seeds x 8 rotations/flips, and the filter threshold | yes, from the saved model outputs (optional: recompute them) | the frozen thresholds |
| `14_stage2_test` | The single Stage 2 test, and the whole pipeline on one photo | the scores, from the saved test predictions | the saved test result |

**Main results.** Detector: mean recall on the 20 test photos **0.558** [95% range 0.490-0.614] over 3 seeds; the target of 0.60
was not met. Stage 2: macro-F1 **0.724** [0.693-0.751] on the 853 test patches that were classified (the 217 of 391 test colonies
that the detector found, plus 636 Part B patches): **PASS** (target >= 0.60). Colonies the detector misses get no health label;
notebook 14 also shows the end-to-end recall, which counts them as errors.

The notebooks import a few shared code files. Copies of them are kept in the notebooks folder (`notebooks/lib/`, and the two training
scripts directly in `notebooks/`); `notebooks/README.md` describes each file and which notebook uses it.
"""),
    setup("00_index"),
    ("md", """
## Is the code in the notebooks the code that ran?

The cell below reads every step notebook of this set, collects the code cells copied from each working file, and compares them with that file:
with the copy in the notebooks folder, and with the working file in `ops/` when the project's `ops/` folder is present. The comparison
uses the Python *syntax tree*, so it ignores comments and explanation strings but catches any change to what the code does.
"""),
    ("code", r'''
import ast


def reference_body(text):
    tree = ast.parse(text)
    for node in ast.walk(tree):
        if isinstance(node, (ast.Module, ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            b = node.body
            if b and isinstance(b[0], ast.Expr) and isinstance(b[0].value, ast.Constant) and isinstance(b[0].value.value, str):
                node.body = b[1:] or [ast.Pass()]
    return [n for n in tree.body if not (isinstance(n, ast.If) and "__main__" in ast.unparse(n.test))]


def same_code(cell_code, path, nodes):
    if not path.exists():
        return None
    body = reference_body(path.read_text(encoding="utf-8"))
    return ast.dump(ast.parse(cell_code)) == ast.dump(ast.Module(body=[body[i] for i in nodes], type_ignores=[]))


rows = []
for nb in sorted(Path.cwd().glob("[01][0-9]_*.ipynb")):
    if nb.stem == "00_index":
        continue
    for cell in json.loads(nb.read_text(encoding="utf-8"))["cells"]:
        v = cell.get("metadata", {}).get("v2", {})
        if "nodes" in v:
            code = "".join(cell["source"])
            rows.append({"notebook": nb.stem, "working file": v["source"], "copy": v["copy"],
                         "same as the copy": same_code(code, ROOT / v["copy"], v["nodes"]),
                         "same as the working file": same_code(code, ROOT / v["source"], v["nodes"])})
cells = pd.DataFrame(rows)
summary = cells.groupby(["notebook", "working file", "copy"], sort=False).agg(
    code_cells=("same as the copy", "size"),
    same_as_copy=("same as the copy", lambda s: "yes" if s.all() else "NO"),
    same_as_working_file=("same as the working file", lambda s: "(no ops/ folder)" if s.isna().all() else ("yes" if s.all() else "NO")))
print(f"{len(cells)} code cells from {cells['working file'].nunique()} working files; identical to the copies: "
      f"{int(cells['same as the copy'].sum())} of {len(cells)}"
      + ("" if (ROOT / "ops").exists() else " (the working files in ops/ are not on this computer)"))
summary.reset_index()
'''),
    ("md", """
**The copies of the shared code files.** When the project's `ops/` folder is present, every `.py` file in the notebooks folder is
compared byte for byte (SHA-256) with the working file it was copied from.
"""),
    ("code", r'''
rows = []
for p in sorted([*(ROOT / "notebooks" / "lib").glob("*.py"), *(ROOT / "notebooks").glob("*.py")]):
    orig = ROOT / "ops" / ("tools" if p.parent.name == "lib" else "") / p.name
    rows.append({"copy in the notebooks folder": p.relative_to(ROOT).as_posix(), "working file": orig.relative_to(ROOT).as_posix(),
                 "identical": ("yes" if file_sha256(p) == file_sha256(orig) else "NO") if orig.exists() else "(no ops/ folder)"})
copies = pd.DataFrame(rows)
if (ROOT / "ops").exists():
    print(f"{(copies.identical == 'yes').sum()} of {len(copies)} copies identical to the working files")
else:
    print(f"The project's ops/ folder is not on this computer, so the {len(copies)} copies cannot be compared with the working files "
          "here; the code cells were compared with these copies above.")
copies
'''),
    ("md", """
## Software

Versions on the machine that ran these notebooks. The training runs and the Stage 2 test used Google Colab (NVIDIA L4); their versions
are recorded in each run's record (notebooks 07, 12 and 14). `notebooks/requirements.txt` lists the versions to install.
"""),
    ("code", r'''
import platform

import torch
import torchvision
import ultralytics

pd.Series({"Python": platform.python_version(), "torch": torch.__version__, "torchvision": torchvision.__version__,
           "ultralytics": ultralytics.__version__, "pandas": pd.__version__, "numpy": np.__version__,
           "GPU": torch.cuda.get_device_name(0) if torch.cuda.is_available() else "none (CPU)"}, name="version").to_frame()
'''),
])

# =====================================================================================================================================
NB01 = dict(file="01_downloads.ipynb", items=[
    head("01 · Downloading the two Roboflow datasets", """
The detector's main training pictures come from two public datasets on Roboflow Universe by LifeFormAnnotation, licence CC BY 4.0:
**Coral Quadrat 2** and **Coral Quadrat MD**. Both were copied (*forked*) into the project owner's Roboflow workspace and exported there
in YOLOv8 format with automatic orientation only: no resizing and **no augmentation** by Roboflow. (The detector software augments
pictures during training; Roboflow's extra copies would only add near-duplicates.)

The download script asks for the owner's Roboflow access key when it runs. The key is never saved, printed or written to a log. Every
download leaves a record (`download_info.json`) with the date, the version settings and a fingerprint of the zip file, and the zip is
unpacked safely (no file can land outside the target folder).
""", """
Nothing is downloaded again (that needs the owner's key). The notebook checks that the two downloads in `data/raw` are the ones
recorded: settings, number of files, and the zip fingerprint.
"""),
    setup("01_downloads"),
    ("slice", "ops/tools/download_roboflow.py", ["download"], """
## The download code

`download` asks Roboflow for the export of one dataset version, waits until Roboflow has prepared it, downloads the zip, unpacks it
safely and writes the record. `api_get` sends each request; its error messages leave out the web address, because that address
contains the key.
"""),
    ("md", """
## Check: the downloads on disk

`datasets.json` (in `notebooks/records/configs/`) names the download folder of each dataset. For each one, the table shows what was
recorded at download time and what is on disk now. (`data/raw` also keeps an earlier download of each public dataset, with Roboflow's
augmentation; it is not used.)
"""),
    ("code", r'''
cfg = json.loads((RECORDS / "configs" / "datasets.json").read_text(encoding="utf-8"))
rows = []
for ds in cfg["datasets"]:
    folder = vc.RAW / ds["name"] / ds["download"]
    info = json.loads((folder / "download_info.json").read_text(encoding="utf-8"))
    meta = info["version_meta"]
    on_disk = {p.relative_to(folder / "export").as_posix(): p for p in (folder / "export").rglob("*") if p.is_file()}
    row = {"dataset": ds["name"], "public source": ds["forked_from"], "downloaded": info["downloaded_at"].replace("T", " "),
           "pictures": meta["images"], "train / valid / test": " / ".join(str(meta["splits"][k]) for k in ("train", "valid", "test")),
           "preprocessing": ", ".join(meta["preprocessing"]) or "none", "augmentation": ", ".join(meta["augmentation"]) or "none",
           "licence": info["project_licence"], "zip entries unpacked (record)": info["files_extracted"], "files on disk now": len(on_disk)}
    zip_file = folder / "export.zip"
    if zip_file.exists():
        with zipfile.ZipFile(zip_file) as z:
            entries = [m for m in z.infolist() if not m.is_dir()]
            content = {m.filename: hashlib.sha256(z.read(m)).hexdigest() for m in entries}
        row.update({"zip unchanged (fingerprint)": "yes" if file_sha256(zip_file) == info["zip_sha256"] else "NO",
                    "zip entries / distinct files": f"{len(entries)} / {len(content)}",
                    "files on disk identical to the zip": sum(k in on_disk and file_sha256(on_disk[k]) == h for k, h in content.items())})
    rows.append(row)
pd.DataFrame(rows).set_index("dataset").T
'''),
    ("md", """
Roboflow's zip files list `data.yaml` three times (three identical copies), so each zip has two more entries than distinct files; the
record counts entries, the disk holds the distinct files.
"""),
])

# =====================================================================================================================================
NB02 = dict(file="02_detector_dataset.ipynb", items=[
    head("02 · One clean detector dataset: merging, cleaning, removing copies, splitting", """
The two downloads are turned into one dataset for the detector:
- **Labels by name.** Class numbers are matched by class *name*, never by position; an unexpected class name stops the script.
  Outlines (polygons) become boxes.
- **Boxes.** The *mushroom* class is dropped (out of scope). Boxes covering more than 85% of the width and the height are dropped: they
  mark a habitat, not a colony. Every remaining box becomes class 0, *coral* (the seven growth forms are merged).
- **Copies.** The same picture can appear twice: in both datasets, or as Roboflow copies. One copy is kept, preferably one Roboflow
  never augmented.
- **Groups and split.** Copies and near-duplicates (also flipped or rotated) form a group, and a group always goes to one part. The
  groups are split 80/10/10 into training, validation and test, with a fixed random seed.
- **Look-alike check.** Every picture is compared with CoralNet photos that must never leak into the detector data. Close matches are
  excluded unless a recorded check by eye (listed in `datasets.json`) showed a different scene.

Pictures are compared by a *difference hash*: a 64-bit summary of how a picture looks; two pictures whose hashes differ in only a
few bits look almost the same.
""", """
The whole dataset is built again from the downloads into `reproduction/<set>/02_detector_dataset/data/detector` and compared with
`data/detector`: every picture, every label file, the list of pictures (`manifest.csv`) and the settings file `data.yaml`.
"""),
    setup("02_detector_dataset"),
    ("slice", "ops/tools/prepare_detector_data.py", ["find_exports", "read_export"], """
## 1. Reading the downloads

The shared helpers (`v2common.py`, imported above) provide the file fingerprints, the class-name cleaning (`norm_class`), the original
file name behind Roboflow's renamed copies (`original_stem`) and the difference hashes.
"""),
    ("slice", "ops/tools/prepare_detector_data.py", ["clean_boxes"], "## 2. Cleaning the boxes"),
    ("slice", "ops/tools/prepare_detector_data.py", ["link_copies_and_groups", "choose_representatives", "assign_splits"], """
## 3. Copies, groups and the split

Copies: the same original file name within one dataset, the same name across datasets when the pictures also look alike, identical
bytes, or a difference-hash distance of at most 2. Groups: distance at most 6, under all flips and rotations. Each group is assigned
whole to test, validation or training, per source dataset.
"""),
    ("slice", "ops/tools/prepare_detector_data.py", ["coralnet_reference_images"], """
## 4. The CoralNet look-alike check

The reference photos are the CoralNet photos on a fixed exclusion list and all photos of the researchers' boxing package. Two of the
three reference folders lie outside the project folder (`data/external/external_inputs.json`); on a computer without them only the
boxing package is used. That does not change the dataset: no picture was ever excluded by this check (every close match was a
different scene, listed in `datasets.json`).
"""),
    ("slice", "ops/tools/prepare_detector_data.py", ["build"], """
## 5. Putting it together

`build` runs the steps above, then the integrity checks (`check`: no group or identical picture in two parts, one copy per picture,
no look-alike kept, every box inside the picture) and writes the report.
"""),
    ("slice", "ops/tools/prepare_detector_data.py", ["write"], """
## 6. Writing the dataset

Pictures are copied under new names (`<dataset>__<original name>__<fingerprint>`), labels are written in the detector's format
(class, centre x, centre y, width, height, all as fractions of the picture size), and `data.yaml` lists the three parts.
"""),
    ("md", "## Doing it again\n\nThe settings come from `notebooks/records/configs/datasets.json`; the downloads from `data/raw`."),
    ("code", r'''
cfg = json.loads((RECORDS / "configs" / "datasets.json").read_text(encoding="utf-8"))
print("CoralNet reference photos found for the look-alike check:", len(coralnet_reference_images()))
df, rep = build(cfg, vc.RAW)
fresh(REPRO)
write(df, rep, REPRO / "data" / "detector", cfg)
'''),
    ("md", """
## Comparison with the original dataset

Pictures, labels, `manifest.csv` and `data.yaml` must be identical. `manifest.csv` records where each picture came from as a path,
written with the system's separator (`\\` on Windows, `/` on Linux); the comparison treats the two as the same. The report files are
compared separately below, because they hold the date and time they were written.
"""),
    ("code", r'''
compare(REPRO / "data" / "detector", ROOT / "data" / "detector", skip=("report.json", "report.md"), slashes=True)
'''),
    ("code", r'''
new = json.loads((REPRO / "data/detector/report.json").read_text(encoding="utf-8"))
old = json.loads((ROOT / "data/detector/report.json").read_text(encoding="utf-8"))
TEXT = {"note", "why", "evidence", "_comment"}


def settings_only(o):
    if isinstance(o, dict):
        return {k: settings_only(v) for k, v in o.items() if k not in TEXT}
    if isinstance(o, list):
        return [settings_only(v) for v in o]
    return o


def lookalikes(r):
    return sorted((x["dataset"], x["file"], x["distance"], x["reviewed_not_coralnet"]) for x in r["coralnet_lookalikes"])


rows = [{"part of the report": k, "identical": "yes" if new[k] == old[k] else "NO"}
        for k in new if k not in ("created", "config", "coralnet_lookalikes")]
rows.append({"part of the report": "settings (explanation texts left out)",
             "identical": "yes" if settings_only(new["config"]) == settings_only(old["config"]) else "NO"})
nl, ol = lookalikes(new), lookalikes(old)
rows.append({"part of the report": "look-alike matches (picture, distance, decision)",
             "identical": "yes" if nl == ol else
             (f"{len(nl)} of the {len(ol)} matches found (fewer reference photos on this computer, see section 4); "
              f"none excluded either way" if set(nl) <= set(ol) and all(x[3] for x in ol) else "NO")})
pd.DataFrame(rows)
'''),
    ("md", "**The dataset in numbers** (from the report made again)."),
    ("code", r'''
display(pd.DataFrame([
    ["pictures read from both downloads", new["images_read"]],
    ["removed: copy of a picture already kept", new["excluded"].get("copy_of_kept_image", 0)],
    ["removed: looks like a CoralNet photo", new["excluded"].get("coralnet_lookalike", 0)],
    ["close matches checked by eye (different scenes, kept)", sum(r["reviewed_not_coralnet"] for r in new["coralnet_lookalikes"])],
    ["pictures kept", new["kept_images"]]], columns=["step", "pictures"]))
parts = pd.DataFrame({s: {"pictures": new["kept_by_split"][s], "colony boxes": new["boxes_by_split"][s]["n_boxes"],
                          "pictures without coral": new["empty_images_by_split"].get(s, 0)} for s in ("train", "val", "test")}).T
parts.loc["total"] = parts.sum()
parts
'''),
])

# =====================================================================================================================================
NB03 = dict(file="03_coralnet_photos.ipynb", items=[
    head("03 · The CoralNet photos: square crop and folder layout", """
The 1,796 CoralNet photos of the four sites are the photos the pipeline analyses. Each was cropped to a square: the top 10% of the
height is removed and the centred square of the remaining height is kept. This removes the blurriest edges and the measuring tape where it
lies near the sides. The photo's metadata (camera, date and time, GPS) is kept, with only the image size updated, and the picture is saved
again with the camera's own compression settings (almost no loss). Every crop is logged with its offsets, so any point in a cropped
photo maps back to the original.

The photos were then filed as `<Site>/<Depth>/<YYYY-MM>/<Transect>/<photo>` from the survey metadata (`metadata.csv`); photo file names
were never changed. `path_map.csv` records each photo's new and old path, site, depth, month, transect and quadrat.
""", """
The uncropped original photos are not part of this package, so the crop itself is not repeated. Instead the notebook checks every
photo: its crop rectangle follows the rule, it is the square recorded in the crop log, and its file is unchanged since it was cropped
(fingerprint). The folder layout is worked out again from `metadata.csv` and must put every photo exactly where it is.
"""),
    setup("03_coralnet_photos"),
    ("slice", "ops/tools/crop_coralnet.py", ["crop_box", "crop_bytes", "process"], """
## 1. The crop

`crop_box` is the rule. `crop_bytes` crops one photo, keeps every metadata tag (and checks that none was lost or changed), and
measures the quality loss (PSNR; about 40 dB means the difference cannot be seen). `process` writes the photo and returns its log row.
"""),
    ("slice", "ops/tools/organize_coralnet.py", ["plan"], """
## 2. The folder layout

Site and depth come from the monitoring station's name and the recorded depth (below 6 m: *Shallow*); a station name that disagrees with
the recorded depth stops the script. Month and transect come from the survey date and transect number.
"""),
    ("md", "## Check: every photo against the crop log"),
    ("code", r'''
cl = pd.read_csv(DIR / "crop_log.csv")
files = sorted(p for p in DIR.rglob("*") if p.is_file() and p.suffix.upper() == ".JPG")
on_disk = {p.relative_to(DIR).as_posix(): p for p in files}
rule = [crop_box(w, h) == (x0, y0, x1, y1)
        for w, h, x0, y0, x1, y1 in cl[["orig_width", "orig_height", "x0", "y0", "x1", "y1"]].itertuples(index=False)]
square = []
for f, side in zip(cl.file, cl.side):
    with PILImage.open(on_disk[f]) as im:
        square.append(im.size == (side, side))
unchanged = [file_sha256(on_disk[f]) == h for f, h in zip(cl.file, cl.sha256_after)]
display(pd.DataFrame([["photos in data/Coralnet", len(files)], ["photos in the crop log", len(cl)],
                      ["crop rectangle follows the rule", sum(rule)], ["photo is the square recorded in the log", sum(square)],
                      ["photo file unchanged since it was cropped", sum(unchanged)]], columns=["check", "photos"]))
print(f"quality of the crops (PSNR): median {cl.psnr_db.median():.1f} dB, lowest {cl.psnr_db.min():.1f} dB; "
      f"metadata tags kept per photo: {cl.exif_tags_kept.min()} to {cl.exif_tags_kept.max()}")
cl.groupby(["orig_width", "orig_height", "side"]).size().rename("photos").reset_index().rename(
    columns={"orig_width": "original width", "orig_height": "original height", "side": "square side after the crop"})
'''),
    ("md", "## Check: the folder layout worked out again from the survey metadata"),
    ("code", r'''
layout = plan(pd.read_csv(DIR / "metadata.csv"), files, DIR)
pm = pd.read_csv(DIR / "path_map.csv")
m = layout.merge(pm, on="new_relpath", suffixes=("", "_map"))
print("photos already where the rule puts them:", int((layout.old_relpath == layout.new_relpath).sum()), "of", len(layout))
print("site, depth, month and transect identical to path_map.csv for every photo:",
      len(m) == len(pm) and all((m[c].astype(str) == m[c + "_map"].astype(str)).all() for c in ("site", "depth", "month", "transect")))
pm.pivot_table(index=["site", "depth"], columns="month", values="photo", aggfunc="count", fill_value=0, margins=True, margins_name="total")
'''),
])

# =====================================================================================================================================
NB04 = dict(file="04_tinted_copies.ipynb", items=[
    head("04 · Closing the colour gap: tinted copies of the training pictures", """
CoralNet photos carry a strong blue-green water tint; the Roboflow pictures are almost neutral but often hazier. The CoralNet photos
are analysed in their original colours (the biologists also work on them). The gap is closed on the training side instead: every
Roboflow training picture gets **one extra copy with the water colour of a real CoralNet photo**.

How: the picture is converted to the LAB colour space, and its two colour channels (a\\*: green-red, b\\*: blue-yellow) get the
average and spread of a randomly drawn CoralNet photo. Brightness, shapes and haze stay as they are, and the boxes stay valid, so the
label file is copied unchanged. Validation and test pictures are not tinted. The colour donors are CoralNet photos that are neither on
the exclusion list nor det_val or det_test photos; only their average colour is used.
""", """
All tinted copies are made again into `reproduction/<set>/04_tinted_copies/data/detector-tint` (same random seed) and compared with
`data/detector-tint`.
"""),
    setup("04_tinted_copies"),
    ("slice", "ops/tools/build_tint_augmented.py", ["main"], """
## The code

`ab_stats` measures a photo's colour, `tint` transfers it, `excluded_photos` lists the photos that may never lend their colour,
`reference_pool` draws 300 possible donors, and `main` writes one tinted copy per training picture (saved with the picture's own
metadata and compression settings by the shared helper `jpeg_meta.py`), its label file, the logs and `data.yaml` (training =
original pictures + tinted copies; validation and test unchanged).
"""),
    ("md", "## Doing it again"),
    ("code", r'''
fresh(REPRO)
OUT = REPRO / "data" / "detector-tint"
run_main(main, "--apply")
'''),
    ("md", "## Comparison with the original"),
    ("code", r'''
display(compare(OUT, ROOT / "data" / "detector-tint"))
tl = pd.read_csv(OUT / "tint_log.csv")
refs = pd.read_csv(OUT / "references.csv")
print(f"tinted copies: {len(tl)} (one per training picture); CoralNet photos that lent their colour: {tl.reference.nunique()} "
      f"(drawn from a pool of {len(refs)})")
'''),
    ("md", "**One example**: a Roboflow training picture and its tinted copy."),
    ("code", r'''
r = tl.iloc[0]
fig, ax = plt.subplots(1, 2, figsize=(9, 4.6))
for a, p, title in ((ax[0], ROOT / "data/detector/images/train" / r["source"], "Roboflow training picture"),
                    (ax[1], OUT / "images/train" / r["copy"], "tinted copy (CoralNet water colour)")):
    a.imshow(PILImage.open(p))
    a.set_title(title)
    a.axis("off")
plt.tight_layout()
'''),
])

# =====================================================================================================================================
NB05 = dict(file="05_researcher_boxes.ipynb", items=[
    head("05 · The biologists' boxes on CoralNet photos", """
Two marine biologists (boxer A and boxer B) drew one box around every hard-coral colony on square-cropped CoralNet photos:
- **80 photos** in one package: **10 for choosing settings (det_val)**, **20 for the single final test (det_test)** and **50 for
  training (det_train)**. 10 of the test photos were boxed by both biologists, to measure how much two experts agree.
- **50 more training photos** (the second boxing set, folder `Box-Training-2`), chosen later: new quadrats only, never a quadrat of a det_val, det_test or det_train photo
  (in any month), one photo per quadrat, spread over the six site and depth groups, not on the exclusion list.

The photos were handed over in folders per boxer (first the test and validation photos, then the training photos); the biologists
worked in the annotation tool CVAT and returned their boxes in COCO format (`data/Detector-Boxing/labels/`). Their boxes are inputs:
this notebook reads them, it does not make them.
""", """
The 80-photo package, the hand-over folders and the second boxing set are made again into `reproduction/<set>/05_researcher_boxes/`, and
the det_val boxes are converted again into the file the scoring uses (`det_val_gt.json`). Everything is compared with
`data/Detector-Boxing`. The det_test boxes are never opened here.
"""),
    setup("05_researcher_boxes"),
    ("slice", "ops/tools/build_boxing_v2.py", ["main"], """
## 1. The 80-photo package

The photos, their roles (det_val, det_test, det_train) and boxers were chosen in a selection file (`data/external/boxing_selection/
selection.csv`, a copy of the original). `main` copies each chosen photo from the square-cropped CoralNet photos, checks it against
the crop log, and writes the package's `selection.csv` (with the crop offsets) and a sheet for the boxers. (The first line of `main`
belongs to an option of the script that is not part of this workflow.)
""", ("refresh_from_cc",)),
    ("code", r'''
fresh(REPRO)
OUT = REPRO / "data" / "Detector-Boxing"
run_main(main)
sel = pd.read_csv(OUT / "selection.csv")
pm = pd.read_csv(CROPPED / "path_map.csv")
sel["v2_relpath"] = sel["src"].map(dict(zip(pm.source_relpath, pm.new_relpath)))
sel.to_csv(OUT / "selection.csv", index=False)
'''),
    ("md", """
After the package was made, the CoralNet photos were filed by site, depth, month and transect (notebook 03), and each photo's new path
was added to `selection.csv` as the column `v2_relpath` (the same mapping is applied above). The biologists later filled in the columns
`boxed_by`, `date_boxed` and `comment` of the boxer sheet, so only the columns the script writes are compared.
"""),
    ("code", r'''
display(pd.concat([compare(OUT / "images", ROOT / "data/Detector-Boxing/images"),
                   compare(OUT / "selection.csv", ROOT / "data/Detector-Boxing/selection.csv")]))
new_sheet, old_sheet = pd.read_csv(OUT / "boxer_sheet.csv"), pd.read_csv(ROOT / "data/Detector-Boxing/boxer_sheet.csv")
cols = [c for c in new_sheet.columns if c not in ("boxed_by", "date_boxed", "comment")]
print("boxer sheet, columns written by the script, identical:", new_sheet[cols].equals(old_sheet[cols]))
pd.crosstab(sel.det_split.rename("role of the photo"), sel.boxer.rename("boxed by"), margins=True, margins_name="total")
'''),
    ("slice", "ops/tools/make_box_today.py", ["main"], """
## 2. The hand-over folders

First the det_test and det_val photos (one folder per boxer; the 10 double-boxed photos go to both), then the 50 det_train photos.
Every copy is checked by fingerprint. Here they are made from the package made again above.
"""),
    ("code", r'''
PKG = REPRO / "data" / "Detector-Boxing"
OUT = PKG / "Box-Today"
run_main(main)
'''),
    ("slice", "ops/tools/make_box_training.py", ["main"], ""),
    ("code", r'''
PKG = REPRO / "data" / "Detector-Boxing"
OUT = PKG / "Box-Training"
run_main(main)
pd.concat([compare(PKG / f, ROOT / "data/Detector-Boxing" / f, skip=("box_today_sheet.csv", "box_training_sheet.csv", "README.md"))
           for f in ("Box-Today", "Box-Training")])
'''),
    ("md", "The sheets in these folders were filled in by the biologists and the folders' README files were written by hand, so they "
           "are left out of the comparison."),
    ("slice", "ops/tools/make_box_training2.py", ["main"], """
## 3. The 50 extra training photos (the second boxing set)

`select` applies the rules listed at the top of this notebook, draws one random photo per quadrat with a fixed seed, takes 9, 9, 8, 8,
8 and 8 photos from the six site and depth groups (the two largest groups get 9), and alternates the boxers within each group.
"""),
    ("code", r'''
PKG = REPRO / "data" / "Detector-Boxing"
OUT = PKG / "Box-Training-2"
run_main(main, "--apply")
display(compare(OUT, ROOT / "data/Detector-Boxing/Box-Training-2", skip=("box_training2_sheet.csv",)))
s2 = pd.read_csv(OUT / "selection2.csv")
pd.crosstab([s2.site, s2.depth], s2.boxer.rename("boxed by"), margins=True, margins_name="total")
'''),
    ("slice", "ops/tools/eval_coralnet.py", ["build_gt"], """
## 4. The det_val boxes, ready for scoring

`build_gt` reads the two biologists' COCO exports and keeps the boxes of the 10 det_val photos, per photo and per boxer, checking that
each photo was boxed by exactly the biologist(s) it was assigned to. The det_test photos can only be read with the approval phrase
(`require_test_approval`); this notebook builds the det_val file only.
"""),
    ("code", r'''
PKG = ROOT / "data" / "Detector-Boxing"
EVAL = REPRO / "data" / "Detector-Boxing" / "eval"
FINAL = RECORDS / "configs" / "final_detector.json"
build_gt("det_val")
display(compare(EVAL / "det_val_gt.json", PKG / "eval" / "det_val_gt.json"))
gt = json.loads((EVAL / "det_val_gt.json").read_text(encoding="utf-8"))
pd.DataFrame([{"photo": k, "boxed by": "+".join(v["boxes"]), **{f"colonies boxed by {b}": len(x) for b, x in v["boxes"].items()}}
              for k, v in gt["images"].items()]).fillna("")
'''),
])

# =====================================================================================================================================
NB06 = dict(file="06_training_set.ipynb", items=[
    head("06 · The final detector training set (D3x)", """
The final training set, called **D3x**, combines:
- the 223 Roboflow training pictures (notebook 02) and their 223 tinted copies (notebook 04);
- the **100 CoralNet photos boxed by the biologists for training**: the 50 det_train photos (set *C*) and the 50 photos of the second
  boxing set (set *D*), each **listed three times**, so the detector sees each of them three times as often per round of training.

The biologists' boxes are converted from the annotation tool's format (COCO: corner, width and height in pixels) to the detector's
format (centre and size as fractions of the photo), clipped to the photo. Before anything is written, every photo is checked: present
exactly once in the export of its assigned boxer, one category *coral*, the size recorded in the export equals the real photo size,
never a det_val or det_test photo or quadrat, not on the exclusion list. Photos without any colony stay in as examples of "no coral".
""", """
Both sets and the D3x list are made again into `reproduction/<set>/06_training_set/data/` and compared with `data/detector-armC`,
`data/detector-armD` and `data/detector-armD3x`. The fingerprint of the D3x list (`manifest.csv`) is part of each detector run's
identity (notebook 07).
"""),
    setup("06_training_set"),
    ("slice", "ops/tools/build_arm_c.py", ["main"], """
## 1. The 50 det_train photos (set C)

`manifest.csv` records the fingerprint of every file written here and of the inputs it builds on (the Roboflow dataset list and the
tinted copies), so the set has its own identity.
"""),
    ("code", r'''
fresh(REPRO)
OUT = REPRO / "data" / "detector-armC"
run_main(main, "--apply")
'''),
    ("slice", "ops/tools/build_arm_d.py", ["main"], """
## 2. The 50 photos of the second boxing set (set D) and the D3x list

Set D is built like set C, from the second set's exports; it reuses set C's box converter (`coco_to_yolo`). The D3x list (`data.yaml`)
names the training folders: Roboflow pictures, tinted copies, then sets C and D three times. No pictures are copied for D3x.

The script expects all its inputs under one data folder. The inputs it reads are copied first (the package's `selection.csv`, the
second set's photos and its two exports), next to set C made again above.
"""),
    ("code", r'''
for rel in ("data/Detector-Boxing/selection.csv", "data/Detector-Boxing/labels/A_train2", "data/Detector-Boxing/labels/B_train2",
            "data/Detector-Boxing/Box-Training-2"):
    copy_in(rel, REPRO)
DATA = REPRO / "data"
PKG = DATA / "Detector-Boxing"
BT2 = PKG / "Box-Training-2"
ARMC = DATA / "detector-armC"
OUT_D, OUT_3X = DATA / "detector-armD", DATA / "detector-armD3x"
run_main(main, "--apply")
'''),
    ("md", """
## Comparison with the originals

Each set's `manifest.csv` stores the fingerprints of its files, label files included. Label files written on Linux end their lines
differently from the Windows originals, so on Linux these lists cannot be byte-identical. `same_list` therefore checks each list row
by row: the same files in the same order, and each fingerprint equal to the original one, or to the fingerprint of the file made here in
its Windows form (for a list inside a list: that list passes the same check). On Windows the lists are simply identical.
"""),
    ("code", r'''
def same_list(new_dir, old_dir):
    new, old = pd.read_csv(new_dir / "manifest.csv"), pd.read_csv(old_dir / "manifest.csv")
    if list(new.path) != list(old.path):
        return False
    for path, h_new, h_old in zip(new.path, new.sha256, old.sha256):
        f = (new_dir / path).resolve()
        if h_new == h_old or (f.name == "manifest.csv" and same_list(f.parent, (old_dir / path).resolve().parent)):
            continue
        if not (f.is_file() and windows_sha256(f) == h_old):
            return False
    return True


display(pd.concat([compare(DATA / f, ROOT / "data" / f) for f in ("detector-armC", "detector-armD", "detector-armD3x")]))
print("file lists equivalent to the originals:", {f: same_list(DATA / f, ROOT / "data" / f) for f in ("detector-armC", "detector-armD", "detector-armD3x")})
fin = json.loads((RECORDS / "configs" / "final_detector.json").read_text(encoding="utf-8"))
print("fingerprint of the D3x list (made here) equals the one in the frozen detector settings:",
      file_sha256(OUT_3X / "manifest.csv") == fin["training_data_manifest_sha256"])
print("fingerprint of the original D3x list equals the frozen one:",
      file_sha256(ROOT / "data/detector-armD3x/manifest.csv") == fin["training_data_manifest_sha256"])
rows = []
for name, what in (("detector-armC", "set C: 50 det_train photos"), ("detector-armD", "set D: 50 photos of the second boxing set")):
    b = pd.read_csv(DATA / name / "boxes_log.csv")
    for boxer, g in b.groupby("boxer"):
        rows.append({"photos": what, "boxed by": boxer, "photos boxed": len(g), "colony boxes": int(g.n_boxes.sum()),
                     "photos with no colony": int((g.n_boxes == 0).sum())})
display(pd.DataFrame(rows))
print((OUT_3X / "data.yaml").read_text(encoding="utf-8"))
'''),
])

# =====================================================================================================================================
NB07_WHAT = """
The detector is **YOLOv8m** (the medium YOLOv8 model, pretrained on the COCO photo collection), trained on D3x (notebook 06) at
1,280 pixels with the recipe `baseline_1280_m.json`: up to 100 rounds (*epochs*), stopping early when the score on the quadrat
validation pictures has not improved for 20 rounds, AdamW optimiser, Ultralytics' standard augmentation plus vertical flips. It was
trained **three times with different random seeds (0, 1, 2)** to show how much the result depends on chance. Training ran on Google
Colab (NVIDIA L4). The best round of each run (by Ultralytics' validation score on the quadrat validation pictures) is kept as
`best.pt`.

Each run has an **identity**: a fingerprint of the recipe, the training-set list, the starting weights and the seed. The same inputs
always give the same run identity, and a finished run with that identity is never trained again.
"""

NB07 = dict(file="07_detector_training.ipynb", items=[
    head("07 · Training the detector", NB07_WHAT, """
Nothing is trained here: the `final_workflow` set trains the three runs again from their starting weights (on a GPU). The notebook
works out each run's identity again from the recipe, the D3x list and the starting weights, checks the fingerprints of the three
trained models against the frozen detector settings, and shows the training curves.
"""),
    setup("07_detector_training"),
    ("slice", "ops/train_detector.py", ["train_one"], """
## The training code

`train_one` works out the run identity (`run_id_for`), skips a run that is already finished, resumes an interrupted one from its last
saved round, otherwise starts the training (Ultralytics), and writes the run record with the best round's scores and the model's
fingerprint. `keep_awake` stops Windows from sleeping during training.
"""),
    ("md", "## Check: the three trained models"),
    ("code", r'''
fin = json.loads((RECORDS / "configs" / "final_detector.json").read_text(encoding="utf-8"))
cfg = json.loads((RECORDS / "configs" / "detector" / "baseline_1280_m.json").read_text(encoding="utf-8"))
data_yaml = ROOT / "data" / "detector-armD3x" / "data.yaml"
start = ROOT / "models" / "pretrained" / "yolov8m.pt"
data_sha, start_sha = sha256(data_yaml.parent / "manifest.csv"), sha256(start)
rows = []
for s in fin["seeds"]:
    rec = json.loads((RECORDS / "results" / "runs" / f"{s['run_id']}.json").read_text(encoding="utf-8"))
    rows.append({"seed": s["seed"], "run": s["run_id"], "identity worked out again": run_id_for(cfg, data_sha, start_sha, s["seed"]),
                 "recipe as recorded": rec["config"] == cfg, "model fingerprint as frozen": sha256(ROOT / s["weights"]) == s["weights_sha256"],
                 "rounds run": rec["epochs_run"], "best round": rec["best_epoch"], "quadrat val precision": rec["val_precision"],
                 "quadrat val recall": rec["val_recall"], "quadrat val mAP50": rec["val_mAP50"],
                 "training minutes": round(rec["train_seconds"] / 60), "machine": rec["machine"], "resumed after a stop": s["resumed"]})
runs = pd.DataFrame(rows)
print(f"training time of the three runs (Ultralytics' record; it includes the part of seed 2 before its stop): "
      f"{runs['training minutes'].sum() / 60:.1f} hours")
runs
'''),
    ("md", "**Training curves**: the validation score (mAP50 on the quadrat validation pictures) after each round, per seed."),
    ("code", r'''
fig, ax = plt.subplots(figsize=(7.5, 3.6))
for (s, color) in zip(fin["seeds"], SERIES):
    r = pd.read_csv(ROOT / "runs" / "detector" / s["run_id"] / "results.csv")
    r.columns = [c.strip() for c in r.columns]
    ax.plot(r["epoch"], r["metrics/mAP50(B)"], color=color, label=f"seed {s['seed']} ({s['run_id']})")
ax.set_xlabel("round of training (epoch)")
ax.set_ylabel("mAP50, quadrat validation")
ax.legend()
plt.tight_layout()
'''),
])

# =====================================================================================================================================
NB08 = dict(file="08_detector_thresholds.ipynb", items=[
    head("08 · Detector thresholds on det_val, and the single detector test", """
The detector gives every box a confidence between 0 and 1. A box counts only if its confidence reaches a **threshold**, chosen per
seed on the 10 **det_val** photos: the confidence that gives the best F1 (the balance of recall and precision) against the
biologists' boxes. The detector looks at the whole photo at 1,280 pixels.

Scoring: each detector box is matched to at most one biologist box with an overlap (IoU) of at least 0.5. **Recall** = share of the
biologists' boxes found; **precision** = share of the detector's boxes that are real colonies; on photos boxed by both biologists each
biologist counts half. 95% ranges come from resampling the photos 2,000 times.

The thresholds were set on the processor (CPU), because the det_test photos never left the project laptop. Then, once, after the
settings were frozen and the project owner typed the approval phrase, the detector was scored on the 20 **det_test** photos.
""", """
The three models are run again on the det_val photos (CPU, a few minutes), and the thresholds are chosen again by the same rule. On
the laptop that made them, the predictions equal the saved ones exactly; on another processor the confidences may differ in the last
digits, so the table also shows the largest difference, and the thresholds and scores are compared with the frozen ones. The det_test
result is shown as saved: the test is never run again.
"""),
    setup("08_detector_thresholds"),
    ("slice", "ops/tools/eval_coralnet.py", ["load_gt"], """
## 1. The biologists' boxes

`load_gt` reads the box file made in notebook 05; any split other than det_val needs the approval phrase.
"""),
    ("slice", "ops/tools/eval_coralnet.py", ["predict"], """
## 2. Running the detector

Each photo is read as the detector software reads files, and the detector keeps every box with a confidence of at least 0.01 (the
threshold is applied when scoring).
"""),
    ("slice", "ops/tools/eval_coralnet.py", ["score"], """
## 3. Scoring and the threshold rule

`best_f1_threshold` tries every confidence from high to low and keeps the one with the best F1 (on a tie, the higher one).
"""),
    ("md", "## Doing it again: predictions and thresholds on det_val"),
    ("code", r'''
FINAL = RECORDS / "configs" / "final_detector.json"
fin = json.loads(FINAL.read_text(encoding="utf-8"))
gt = load_gt(PKG / "eval" / "det_val_gt.json")
fresh(REPRO)


def gap(a, b):
    if any(len(a[k]["conf"]) != len(b[k]["conf"]) for k in b):
        return "different number of boxes"
    d = [np.abs(np.asarray(a[k][f], float) - np.asarray(b[k][f], float)).max() for k in b for f in ("boxes", "conf") if len(b[k]["conf"])]
    return float(max(d, default=0.0))


rows = []
for s, recall in zip(fin["seeds"], fin["det_val_cpu"]["recall"]):
    assert file_sha256(ROOT / s["weights"]) == s["weights_sha256"]
    preds = predict(str(ROOT / s["weights"]), gt, fin["inference"]["mode"], fin["inference"]["imgsz"], "cpu",
                    REPRO / f"{s['run_id']}_whole.preds.json")
    saved = json.loads((RECORDS / "results" / "det_val_cpu" / f"{s['run_id']}_whole.preds.json").read_text(encoding="utf-8"))
    sc = score(preds, gt)
    rows.append({"seed": s["seed"], "run": s["run_id"], "predictions identical to the saved ones": preds["images"] == saved["images"],
                 "largest difference (pixels or confidence)": gap(preds["images"], saved["images"]),
                 "threshold now": sc["conf"], "frozen threshold": s["det_val_threshold"], "det_val recall": sc["recall"],
                 "recall when frozen": recall, "precision": sc["precision"], "F1": sc["f1"], "AP50": sc["ap50"],
                 "recall 95% range": sc["ci95"]["recall"]})
pd.DataFrame(rows)
'''),
    ("md", """
## The single detector test (saved result)

Run once on 2026-10-18 with the frozen settings (`final_detector.json`, fingerprint `5f0dbadf73`), each seed with its det_val
threshold. The headline is the recall averaged over the three seeds, with a 95% range from resampling the 20 photos (the same draws for
every seed). The *agreement ceiling* compares the two biologists with each other on the 10 photos they both boxed.
"""),
    ("code", r'''
t = json.loads((RECORDS / "results" / "det_test" / "result.json").read_text(encoding="utf-8"))
display(pd.DataFrame([{"seed": p["seed"], "run": p["run_id"], "threshold (from det_val)": p["score"]["conf"],
                       "recall": p["score"]["recall"], "recall 95% range": p["score"]["ci95"]["recall"],
                       "precision": p["score"]["precision"], "F1": p["score"]["f1"], "AP50": p["score"]["ap50"]} for p in t["per_seed"]]))
m = t["mean"]
print(f"mean over 3 seeds: recall {m['recall']['mean']} {m['recall']['ci95']}, precision {m['precision']['mean']}, F1 {m['f1']['mean']} "
      f"({m['n_images']} photos, {m['resamples']} resamples)")
print(f"agreement ceiling (one biologist scored against the other): {t['inter_boxer_ceiling']['mean']}")
print(f"target recall {t['success_target_recall']}: met = {t['target_met']}")
'''),
])

# =====================================================================================================================================
NB09 = dict(file="09_stage2_pool_split.ipynb", items=[
    head("09 · Stage 2: which photos may be used, and the train/validation split", """
Stage 2 learns from patches cut from CoralNet photos. The **pool** of usable photos leaves out every photo on the exclusion list and
every photo of a quadrat that holds such a photo or a det_val or det_test photo, in any survey month. (A *quadrat* is one fixed square
on a transect, photographed in each survey month.)

All patches of one quadrat go to the same part, in both survey months, so no validation patch comes from a quadrat that also gave
training patches. The split was drawn
**once** for every quadrat of the pool: 20% of the quadrats of each site and depth group go to validation, with a fixed seed. The
result is saved in `quadrat_splits.csv` and every labelling batch takes its split from there.
""", """
The pool and the split are worked out again and the split is compared with the saved file.
"""),
    setup("09_stage2_pool_split"),
    ("slice", "ops/tools/make_stage2_crops.py", ["pool_images", "quadrat_splits"], """
## The code

`pool_images` builds the pool from `data/Coralnet/path_map.csv`, the exclusion list (`data/external/excluded_photos.csv`) and the
boxing package's `selection.csv`. `quadrat_splits` draws the split once and saves it; afterwards it only reads the saved file.
"""),
    ("md", "## Doing it again\n\nThe split is drawn into `reproduction/` (so it is drawn, not read) and compared with the saved file."),
    ("code", r'''
fresh(REPRO)
QSPLIT = REPRO / "quadrat_splits.csv"
pool = pool_images()
q = quadrat_splits()
new_lines = QSPLIT.read_text(encoding="utf-8").splitlines()
old_lines = (ROOT / "data" / "stage2-crops" / "quadrat_splits.csv").read_text(encoding="utf-8").splitlines()
print(f"pool: {len(pool)} photos from {pool.quadrat_key.nunique()} quadrats")
print(f"split drawn again for {len(q)} quadrats; identical to the first {len(q)} quadrats of the saved file:",
      new_lines == old_lines[:len(new_lines)])
print(f"the saved file has {len(old_lines) - len(new_lines)} more quadrats (see below)")
pd.crosstab([q.site, q.depth], q.split, margins=True, margins_name="total")
'''),
    ("md", """
## Patches from outside the pool

Batches 1-3 come from this pool. Test Part B was drawn later from photos that no earlier step had used (notebook 10), so some of
its photos lie outside the pool; the cell counts them. Batches 4-6 were built on another computer and, by the project owner's decision
(recorded as amendment A8 of the pre-registration), are used whole. Their extra quadrats were added to the end of the saved split file,
and some of their patches come from photos outside the pool: photos on the exclusion list, other photos of quadrats that hold such a
photo (the pool leaves out the whole quadrat), and photos of det_val or det_test quadrats taken in the other survey month. The cell
counts them in the final training file (`b16`, notebook 11).
None of them is a det_val or det_test photo itself; a quadrat number does not mark the same patch of reef across months in this data
(7 of 7 quadrats checked showed different scenes in July and August).
"""),
    ("code", r'''
b16 = pd.read_csv(ROOT / "data" / "stage2-crops" / "b16" / "labels_consensus.csv")
pm = pd.read_csv(LIB / "path_map.csv")
pm["quadrat_key"] = pm.station + "|" + pm.transect + "|" + pm.quadrat.astype(str)
on_list = set(pm.loc[pm.source_relpath.map(norm).isin(set(pd.read_csv(EXCLUDED)["processed_relpath"].map(norm))), "new_relpath"])
sel = pd.read_csv(PKG / "selection.csv")
held_q = set(sel.loc[sel.det_split.isin(["det_val", "det_test"]), "quadrat_key"])
held_photos = set(sel.loc[sel.det_split.isin(["det_val", "det_test"]), "v2_relpath"])
extra = pd.Series(old_lines[len(new_lines):]).str.split(",").str[0]
b16["source"] = np.select([b16.image.isin(set(pool.new_relpath)), b16.image.isin(on_list), b16.quadrat_key.isin(held_q)],
                          ["pool", "photo on the exclusion list", "photo of a det_val or det_test quadrat, other month"],
                          "other photo of a quadrat that holds an exclusion-list photo")
display(pd.crosstab(b16.batch, b16.source, margins=True, margins_name="total"))
display(b16[b16.source != "pool"].groupby("source").agg(patches=("crop_id", "size"), photos=("image", "nunique")))
print("det_val or det_test photos among the training patches:", int(b16.image.isin(held_photos).sum()))
part_b = pd.read_csv(ROOT / "data" / "stage2-crops" / "a10_test_photos.csv").image
print(f"test Part B: {len(part_b)} photos, {int(part_b.isin(set(pool.new_relpath)).sum())} of them in the pool; "
      f"in the training file: {int(part_b.isin(set(b16.image)).sum())}")
photos_4_6 = pd.concat([pd.read_csv(ROOT / "data" / "stage2-crops" / f"batch{n}" / "images.csv") for n in (4, 5, 6)])
print(f"extra quadrats at the end of the saved split file: {len(extra)}; all are quadrats of batch 4-6 photos:",
      set(extra) <= set(photos_4_6.quadrat_key))
'''),
])

# =====================================================================================================================================
NB10_WHAT = """
The frozen detector (seed 0, whole photo at 1,280 pixels, on the processor, with its det_val threshold 0.44701) finds the colonies.
Each box is enlarged by **10% on each side**, clipped to the photo, and saved at the photo's own resolution as a JPEG (quality 95)
with the photo's metadata. This **patch** is what the Stage 2 models see. For each patch the biologist sees a **view**: a larger area
of the photo with the box drawn in red, under a random ID, with no model output and no photo name.

The labelling batches:
- **Batch 1**: 300 pool photos (25 per site x depth x month), up to 4 random boxes per photo; the photos alternate between labeller A
  and labeller B, and 50 of each labeller's patches also go to the other (100 patches labelled twice, to measure agreement).
- **Batches 2-6**: 252 new photos each (21 per site x depth x month; batches 2 and 3 from the pool, batches 4-6 partly outside it,
  notebook 09), 1,000 patches each: 500 drawn at random (the natural mix of classes) and 500 from boxes that the models trained on the
  labels available at the time predicted as one of the rarer classes (PB, DC, DCA, OTHERS), an equal quota per class, topped up at
  random where a class had too few; at most 8 per photo. The labellers never saw those predictions. Batch 2 went to both labellers
  (alternating by photo, 50 + 50 patches shared); batches 3-6 went to labeller A alone. Batches 4-6 were built with this design on
  another computer, which ran the detector on its GPU, where the det_val threshold is 0.44718.
- **Test Part B** (notebook 14): 173 photos that no earlier step had used, up to 4 random boxes per photo (seed 20261024), labelled
  blind, mixed with other patches.
"""

NB10 = dict(file="10_stage2_patches.ipynb", items=[
    head("10 · Stage 2: cutting the patches", NB10_WHAT, """
Every patch and view of batches 1-6 and of test Part B is cut again from the recorded boxes and crop rectangles
(`crops.csv`) into `reproduction/<set>/10_stage2_patches/patches/`, and compared with the original files and with the fingerprints in
`crops.csv`. The detector is run again on two photos per batch to show that it finds the same boxes. The selection of batch 1 can be
drawn again with `RESELECT_BATCH1 = True` (about 15 minutes on a laptop processor). The selections of batches 2-6 are recorded in
their `crops.csv` (stratum and the prediction that ranked each box) and are not drawn again here: they need the models of that time,
and batches 4-6 were drawn on another computer.
"""),
    setup("10_stage2_patches"),
    ("slice", "ops/tools/make_stage2_crops.py", ["detector", "crop_box"], """
## 1. The frozen detector and the crop rule

`detector` loads one seed of the frozen detector, checks its fingerprint, and runs it exactly as it was scored (notebook 08), keeping
the boxes at or above its det_val threshold. `crop_box` is the crop rule. The frozen settings are read from `notebooks/records/`.
"""),
    ("code", r'''
FINAL = RECORDS / "configs" / "final_detector.json"
make_stage2_crops.FINAL = FINAL
'''),
    ("slice", "ops/tools/make_stage2_batch.py", ["save_crop_and_view"], """
## 2. Saving a patch and its view

`save_crop_and_view` saves the patch (quality 95) and the labeller's view (quality 92), both with the photo's metadata
(`exif_crop.save_with_exif` keeps every tag and checks it; only the size tags change, and the patch's origin is noted in its
description tag).
"""),
    ("slice", "ops/tools/make_stage2_batch.py", ["main"], """
## 3. Batch 1

`main` draws the photos and the boxes, saves the patches and views, gives each patch a random label ID, and writes the two labellers'
folders and empty label sheets, plus the private key (label ID to patch), which is never given out.
"""),
    ("code", r'''
RESELECT_BATCH1 = False
if RESELECT_BATCH1:
    fresh(REPRO / "reselect")
    CROPS, PKG = REPRO / "reselect" / "batch1", REPRO / "reselect" / "Batch-1"
    run_main(main)
    display(pd.concat([compare(CROPS / f, ROOT / "data/stage2-crops/batch1" / f)
                       for f in ("crops", "_views", "crops.csv", "images.csv", "batch1_key.csv", "params.json")]))
    display(pd.concat([compare(PKG / f"Labeller-{x}", ROOT / f"data/Stage2-Labelling/Batch-1/Labeller-{x}") for x in "AB"]))
else:
    print("RESELECT_BATCH1 is False: batch 1's selection is not drawn again (its patches are cut again below).")
'''),
    ("slice", "ops/tools/make_stage2_batch2.py", ["main"], """
## 4. Batches 2-6 (design; not run here)

Same patches and views as batch 1. The models of that time scored every box (`p_others`, `pred` in `crops.csv`); 500 boxes were drawn
at random and 500 from the boxes predicted as a rarer class (equal quotas, topped up at random), at most 8 per photo. The script also
splits the patches between two labellers (used for batch 2); batches 3-6 went to labeller A alone. (Batches 4-6 used seeds 20261028-20261030 on the other computer; see their `params.json`.)
"""),
    ("md", """
## 5. Cutting every patch again

For every patch given to the biologists: the photo is opened once, and the patch and the view are saved from the recorded box and the
recorded crop rectangle.
"""),
    ("code", r'''
BATCHES = {**{f"batch{n}": ROOT / "data" / "stage2-crops" / f"batch{n}" for n in range(1, 7)},
           "test part B": ROOT / "data" / "stage2-crops" / "test" / "part_b"}
fresh(REPRO / "patches")
rows = []
for name, folder in BATCHES.items():
    c = pd.read_csv(folder / "crops.csv")
    c = c[c.selected.astype(str).str.lower() == "true"]
    out = REPRO / "patches" / folder.relative_to(ROOT / "data" / "stage2-crops")
    (out / "crops").mkdir(parents=True)
    (out / "_views").mkdir()
    for image, g in c.groupby("image"):
        src = PILImage.open(LIB / image)
        im = src.convert("RGB")
        for r in g.itertuples():
            save_crop_and_view(src, im, (r.x1, r.y1, r.x2, r.y2), out / "crops" / f"{r.crop_id}.jpg", out / "_views" / f"{r.crop_id}.jpg",
                               f"data/Coralnet/{image}", (r.cx1, r.cy1, r.cx2, r.cy2))
    rows.append({"batch": name, "photos": c.image.nunique(), "patches": len(c),
                 "fingerprint as in crops.csv": sum(file_sha256(out / "crops" / f"{cid}.jpg") == h for cid, h in zip(c.crop_id, c.sha256))})
    print(f"{name}: {len(c)} patches cut again", flush=True)
display(pd.DataFrame(rows))
pd.concat([compare(REPRO / "patches" / folder.relative_to(ROOT / "data" / "stage2-crops") / sub, folder / sub)
           for folder in BATCHES.values() for sub in ("crops", "_views")])
'''),
    ("md", """
## 6. The detector finds the same boxes

Two photos per batch, drawn at random. Boxes are compared with the boxes recorded in `crops.csv` (rounded to 0.1 pixel), at the
threshold the batch was made with.
"""),
    ("code", r'''
seed_record, detect = detector(0, "cpu")
rng = np.random.default_rng(0)
rows = []
for name, folder in BATCHES.items():
    prm = json.loads((folder / "params.json").read_text(encoding="utf-8"))
    c = pd.read_csv(folder / "crops.csv")
    for image in rng.choice(sorted(c.image.unique()), 2, replace=False):
        b, conf = detect(LIB / image)
        k = conf >= prm["conf"]
        rec = c[c.image == image]
        same_n = int(k.sum()) == len(rec)
        rows.append({"batch": name, "photo": image, "threshold of the batch": prm["conf"], "boxes recorded": len(rec),
                     "boxes found now": int(k.sum()),
                     "largest difference (pixels)": float(np.abs(np.round(b[k], 1) - rec[["x1", "y1", "x2", "y2"]].to_numpy()).max())
                     if same_n else None})
pd.DataFrame(rows)
'''),
    ("md", """
## 7. Photos used by both stages

Some batch photos were also among the 100 CoralNet photos the detector was trained on (notebook 06), so the detector's boxes on them
may be a little better than on unseen photos. No test photo (det_test or Part B) was used to train either stage.
"""),
    ("code", r'''
sel = pd.read_csv(ROOT / "data" / "Detector-Boxing" / "selection.csv")
det_train = set(sel.loc[sel.det_split == "det_train", "v2_relpath"])
second_set = set(pd.read_csv(ROOT / "data" / "Detector-Boxing" / "Box-Training-2" / "selection2.csv").new_relpath)
test_photos = set(sel.loc[sel.det_split == "det_test", "v2_relpath"]) | set(pd.read_csv(ROOT / "data" / "stage2-crops" / "a10_test_photos.csv").image)
batch_photos = pd.concat([pd.read_csv(ROOT / "data" / "stage2-crops" / f"batch{n}" / "images.csv").new_relpath for n in range(1, 7)])
print(f"batch 1-6 photos: {len(batch_photos)}; also det_train photos: {int(batch_photos.isin(det_train).sum())}; "
      f"also photos of the second boxing set: {int(batch_photos.isin(second_set).sum())}; test photos: {int(batch_photos.isin(test_photos).sum())}")
print("test photos among the detector's training photos:", len(test_photos & (det_train | second_set)))
'''),
])

# =====================================================================================================================================
NB11 = dict(file="11_stage2_labels.ipynb", items=[
    head("11 · Stage 2: from the researchers' label sheets to the training file", """
Marine biologists labelled every patch with one code: **LC** live coral, **PB** partially bleached, **DC** dead coral, **DCA** dead
coral with algae, **OTHERS** (not a single gradeable hard-coral colony) or **UNSURE**. They worked blind (notebook 10).
- **Batches 1 and 2**: two labellers (A and B), each about half of the patches; 100 patches per batch were labelled by both. Where the
  two differ, one labeller's label is the reference (a rule written beforehand): labeller A in batch 1, labeller B in batch 2.
- **Batches 3-6**: labeller A only. With batch 3, labeller A also labelled some earlier patches again; his newer label replaces his
  earlier one.
- **UNSURE** patches, and patches where the two labellers disagree without a reference label, are left out.
- The split comes from the quadrat split (notebook 09).

The final training file **b16** combines batches 1-6. It also has a **set-aside** part: half of the batch 3-6 validation quadrats
that hold no batch 1-2 patch (drawn with a fixed seed). No model is trained or stopped on it; it is used, with the validation part, to
choose the final setup and its filter threshold (notebook 13).
""", """
All label files are made again from the returned label sheets into `reproduction/<set>/11_stage2_labels/`, then b16, and every file is
compared with the original. The fingerprint of b16 is also checked against the frozen Stage 2 settings.
"""),
    setup("11_stage2_labels"),
    ("slice", "ops/tools/stage2_labels.py", ["batch", "single"], """
## 1. Reading the sheets

`read_sheet` refuses unknown codes, empty labels and repeated IDs. `status` gives each patch its final label or the reason it is left
out. `batch` handles the two-labeller batches (with the reference labeller and labeller A's newer labels), `single` the one-labeller
batches (and, for batch 3, the repeated patches, written to `repeats.csv`). `agreement` measures how often two labellers agree
(Cohen's kappa corrects for agreement by chance).
"""),
    ("md", """
## Doing it again

The script reads its inputs and writes its outputs inside one project folder. The inputs (the returned sheets, the private keys and
each batch's `crops.csv`) are copied into `reproduction/`, and the script is pointed there. The quadrat split is read from
`data/stage2-crops/quadrat_splits.csv`.
"""),
    ("code", r'''
fresh(REPRO)
for n in range(1, 7):
    for rel in (f"data/stage2-crops/batch{n}/crops.csv", f"data/stage2-crops/batch{n}/batch{n}_key.csv"):
        copy_in(rel, REPRO)
    for f in sorted((ROOT / "data" / "Stage2-Labelling" / f"Batch-{n}").glob("*.csv")):
        copy_in(f.relative_to(ROOT).as_posix(), REPRO)
V2 = REPRO
single("batch3", REPRO / "data/Stage2-Labelling/Batch-3/key_private.csv")
for n in (4, 5, 6):
    single(f"batch{n}")
updates = REPRO / "data/stage2-crops/batch3/repeats.csv"
batch("batch1", "A", updates, "_a8")
batch("batch2", "B", updates, "_a8")
'''),
    ("slice", "ops/tools/make_stage2_b16.py", ["main"], """
## 2. The training file b16

`combined` stacks the six label files, `holdout` draws the set-aside quadrats, and `check` refuses the file unless every patch appears
once, every patch file exists, every split matches the quadrat split, and no patch comes from a det_test photo. The `eval_natural_*`
files list the patches drawn at random (the natural mix), for scoring. (The first lines of `main` select two other options of the
script that are not part of this workflow; without an option it builds b16.)
""", ("a12", "s224")),
    ("code", r'''
S2 = REPRO / "data" / "stage2-crops"
OUT = S2 / "b16"
run_main(main)
'''),
    ("md", "## Comparison with the originals"),
    ("code", r'''
made = [f"batch{n}/{f}" for n in (3, 4, 5, 6) for f in ("labels.csv", "splits.csv")] + ["batch3/repeats.csv",
        "batch1/labels_refA_a8.csv", "batch2/labels_refB_a8.csv"] + [f"b16/{p.name}" for p in sorted(OUT.glob("*.csv"))]
display(pd.concat([compare(S2 / f, ROOT / "data" / "stage2-crops" / f) for f in made]).reset_index(drop=True))
fin = json.loads((RECORDS / "configs" / "final_stage2.json").read_text(encoding="utf-8"))
print("b16 fingerprint (Windows form) equals the one in the frozen Stage 2 settings:",
      windows_sha256(OUT / "labels_consensus.csv") == fin["labels"]["labels_sha256"])
'''),
    ("md", "**The training file in numbers** (patches used, by part and class), and the agreement of the two labellers in batches 1 "
           "and 2 (saved when their sheets were first read)."),
    ("code", r'''
b16 = pd.read_csv(OUT / "labels_consensus.csv")
used = b16[b16.status == "used"]
display(pd.crosstab(used.split, used.label, margins=True, margins_name="total")[["LC", "PB", "DC", "DCA", "OTHERS", "total"]])
display(pd.crosstab(b16.batch, b16.status, margins=True, margins_name="total"))
rows = []
for n in (1, 2):
    a = json.loads((ROOT / "data" / "stage2-crops" / f"batch{n}" / "agreement.json").read_text(encoding="utf-8"))
    rows.append({"batch": n, "patches labelled by both": a["n"], "same label": round(a["raw_agreement"], 3),
                 "kappa, 6 codes": round(a["kappa_6"], 3), "kappa, 4 health classes": round(a["kappa_health"], 3)})
pd.DataFrame(rows)
'''),
])

# =====================================================================================================================================
NB12_WHAT = """
Two ResNet50 image classifiers, both starting from weights pretrained on ImageNet, are trained on b16 (notebook 11):
- the **filter**: CORAL (LC, PB, DC or DCA) against OTHERS; it is judged on the validation patches by balanced accuracy;
- the **health model**: LC / PB / DC / DCA, on the CORAL patches only; judged by macro-F1 (the average F1 of the four classes).

Each patch is resized so that its longer side is 224 pixels and padded to a square. During training the patches are flipped, turned by
90 degrees, shifted and scaled a little, and their brightness and contrast are changed by up to 10%; their colours (hue, saturation)
are never changed, because health is seen in the colour. Rare classes weigh more in the loss. AdamW, learning rate 0.0001, batches of
32, at most 40 rounds, stopping when the validation score has not improved for 8 rounds; the best round is kept. Each model was trained
with **three seeds (0, 1, 2)** on Google Colab (NVIDIA L4). Like the detector runs, each run has an identity worked out from its inputs.
"""

NB12 = dict(file="12_stage2_training.ipynb", items=[
    head("12 · Stage 2: training the filter and the health model", NB12_WHAT, """
Nothing is trained here: the `final_workflow` set trains the six runs again from their starting weights (on a GPU). The notebook
works out each run's identity again from its inputs (the recipe, the b16 file, the starting weights and the seed), checks the
fingerprints of the six models against the frozen Stage 2 settings, and shows the training curves.
"""),
    setup("12_stage2_training"),
    ("slice", "ops/train_stage2.py", ["transforms", "Crops", "task_frame"], """
## 1. Preparing the patches

`letterbox` resizes and pads a patch; `transforms` adds the training changes (training only) and the ImageNet normalisation; `Crops`
reads the patches; `task_frame` keeps the used patches and gives each its class for the filter or the health model.
"""),
    ("slice", "ops/train_stage2.py", ["run_one"], """
## 2. Training one model

`run_one` refuses any test patch, works out the run identity, sets every random seed and the deterministic GPU settings, trains, keeps
the best round (`best.pt`, its validation predictions) and writes the run record (`run.json`) and the training history.
""", ("VARIANTS",)),
    ("md", "## Check: the six trained models"),
    ("code", r'''
fin = json.loads((RECORDS / "configs" / "final_stage2.json").read_text(encoding="utf-8"))
labels_sha, start_sha = file_sha256(ROOT / fin["labels"]["train"]), file_sha256(WEIGHTS)
rows = []
for s in fin["seeds"]:
    for task in ("filter", "health"):
        rec = json.loads((ROOT / "runs" / "stage2" / s[f"{task}_run"] / "run.json").read_text(encoding="utf-8"))
        cfg = {k: rec[k] for k in ("task", "recipe", "labels", "labels_sha256", "seed", "crops_csv_sha256", "start_weights_sha256")}
        rows.append({"model": task, "seed": s["seed"], "run": s[f"{task}_run"],
                     "identity worked out again": hashlib.sha256(json.dumps(cfg, sort_keys=True).encode()).hexdigest()[:10],
                     "recipe as above": rec["recipe"] == RECIPE, "b16 file as recorded": rec["labels_sha256"] == labels_sha,
                     "starting weights as recorded": rec["start_weights_sha256"] == start_sha,
                     "model fingerprint as frozen": file_sha256(ROOT / s[f"{task}_weights"]) == s[f"{task}_weights_sha256"],
                     "training / validation patches": f"{rec['n_train']} / {rec['n_val']}", "rounds run": rec["epochs_run"],
                     "best round": rec["best_epoch"], "validation score": f"{rec['val_metric']} {rec['val_selected_max']}",
                     "GPU": rec["gpu"], "minutes": round(rec["seconds"] / 60, 1)})
runs = pd.DataFrame(rows)
print(f"GPU time of the six runs: {runs.minutes.sum() / 60:.2f} hours")
runs
'''),
    ("md", """
The identity is the first 10 characters of the SHA-256 fingerprint of these inputs, worked out exactly as in `run_one`. The validation
score of the best round is optimistic (the same validation patches chose the round); the independent check is the test (notebook 14).

**Training curves** (validation score after each round).
"""),
    ("code", r'''
fig, axs = plt.subplots(1, 2, figsize=(10, 3.6))
for ax, task, metric in ((axs[0], "filter", "balanced_acc"), (axs[1], "health", "macro_f1")):
    for s, color in zip(fin["seeds"], SERIES):
        h = pd.read_csv(ROOT / "runs" / "stage2" / s[f"{task}_run"] / "history.csv")
        ax.plot(h.epoch, h[metric], color=color, label=f"seed {s['seed']}")
    ax.set(title=f"{task} model", xlabel="round of training (epoch)", ylabel=f"validation {metric.replace('_', ' ')}")
    ax.legend()
plt.tight_layout()
'''),
])

# =====================================================================================================================================
NB13_WHAT = """
The final Stage 2 setup averages the models: every patch is shown to the 3 filter models and the 3 health models in **8 versions**
(the 4 rotations by 90 degrees, each also mirrored), and the class probabilities are averaged over the 3 seeds x 8 versions, for the
filter and the health model separately. The **cascade** then decides: if the averaged probability of OTHERS reaches the **filter
threshold**, the patch is OTHERS; otherwise the health model's most likely class.

The filter threshold follows a rule written beforehand: the smallest threshold that keeps **at least 95% of the coral patches** (LC, PB,
DC, DCA) away from OTHERS, on all 1,267 validation and set-aside patches of b16. The same rule gives each single seed its own threshold
(original view only); those single-seed results are reported beside the average.

This setup was chosen on the set-aside patches (357), where it scored a macro-F1 of 0.732, and then frozen (`final_stage2.json`).
"""

NB13 = dict(file="13_stage2_final_setup.ipynb", items=[
    head("13 · Stage 2: the final setup and its filter threshold", NB13_WHAT, """
The averaging, the thresholds and the set-aside score are worked out again from the saved model outputs of the six models on these
patches (`notebooks/records/results/final_setup_probs.npz`) and compared with the frozen settings. With `RECOMPUTE = True` the model
outputs are first computed again from the saved models (about an hour on a laptop processor, a few minutes on a GPU) and compared with
the saved ones.
"""),
    setup("13_stage2_final_setup"),
    ("slice", "ops/tools/stage2_select.py", ["filter_threshold"], "## 1. The threshold rule (at least 95% of the coral patches kept)"),
    ("slice", "ops/tools/run_stage2_test.py", ["scores"], """
## 2. The score

Macro-F1 = the average of the F1 scores of LC, PB, DC and DCA (OTHERS counts as a wrong answer for a coral patch and is not averaged
itself). Also reported: how many coral patches the filter throws away, and how many OTHERS patches it catches.
"""),
    ("slice", "ops/tools/stage2_a12_a14.py", ["load_crops", "Cache", "cascade", "summary"], """
## 3. Patches, model outputs and the cascade

`load_crops` reads the used patches of the chosen parts and prepares them as in training (without the training changes). `probs`
gives one model's class probabilities for the 8 versions of each patch (`dihedral`), and `Cache` stores them, keyed by the part, the run
and a fingerprint of the patch list, so they are computed once. `cascade` applies the threshold rule on the given patches and scores
the result.
"""),
    ("md", "## Doing it again"),
    ("code", r'''
fin = json.loads((RECORDS / "configs" / "final_stage2.json").read_text(encoding="utf-8"))
LABELS = fin["labels"]["train"]
run = {s["seed"]: tuple(json.loads((ROOT / "runs" / "stage2" / s[f"{t}_run"] / "run.json").read_text(encoding="utf-8"))
                        for t in ("filter", "health")) for s in fin["seeds"]}
RECOMPUTE = False
fresh(REPRO)
PROBS = REPRO / ("model_outputs_recomputed.npz" if RECOMPUTE else "model_outputs.npz")
if not RECOMPUTE:
    shutil.copy2(RECORDS / "results" / "final_setup_probs.npz", PROBS)
cache = Cache()
dev = torch.device("cuda" if torch.cuda.is_available() else "cpu")
D8 = list(range(8))


def averaged(split, d, x):
    pf = np.mean([cache.get(split, run[s][0], d, x, dev)[:, D8].mean(1) for s in run], 0)
    ph = np.mean([cache.get(split, run[s][1], d, x, dev)[:, D8].mean(1) for s in run], 0)
    return pf, ph


dh, xh = load_crops(LABELS, ["holdout"])
da, xa = load_crops(LABELS, ["val", "holdout"])
print(f"set-aside patches: {len(dh)}; validation + set-aside patches: {len(da)}")
'''),
    ("md", """
**The final setup on the set-aside patches** (threshold set on these same patches by the rule, as when the setup was chosen), and
**the frozen thresholds** (set on all 1,267 validation and set-aside patches).
"""),
    ("code", r'''
sc_h, t_h = cascade(*averaged("holdout", dh, xh), dh)
print(f"set-aside macro-F1 of the final setup: {sc_h['macro_f1']:.4f}")
sc, t = cascade(*averaged("all_val", da, xa), da)
rows = [{"cascade": "3 seeds x 8 versions (final)", "threshold now": round(t, 6),
         "frozen threshold": fin["ensemble"]["filter_threshold_p_others"], **summary(sc, t)}]
for s in fin["seeds"]:
    sc_s, t_s = cascade(cache.get("all_val", run[s["seed"]][0], da, xa, dev)[:, 0], cache.get("all_val", run[s["seed"]][1], da, xa, dev)[:, 0], da)
    rows.append({"cascade": f"seed {s['seed']} alone (original view)", "threshold now": round(t_s, 6),
                 "frozen threshold": s["filter_threshold_p_others"], **summary(sc_s, t_s)})
table = pd.DataFrame(rows).drop(columns=["threshold", "f1"])
print("all thresholds identical to the frozen ones:", (table["threshold now"] == table["frozen threshold"]).all())
table
'''),
    ("md", "The scores in the last table are on the same patches that set the thresholds, so they run high; the test (notebook 14) is "
           "the independent check."),
    ("code", r'''
if RECOMPUTE:
    saved = np.load(RECORDS / "results" / "final_setup_probs.npz")
    now = np.load(PROBS)
    print("largest difference between recomputed and saved model outputs:", max(float(np.abs(now[k] - saved[k]).max()) for k in saved.files))
else:
    print("RECOMPUTE is False: the saved model outputs were used.")
'''),
])

# =====================================================================================================================================
NB14 = dict(file="14_stage2_test.ipynb", items=[
    head("14 · The single Stage 2 test, and the whole pipeline on one photo", """
The Stage 2 test was run **once**, on 2026-10-26, after the setup was frozen (`final_stage2.json`, fingerprint `ec3a352fb8`) and the
project owner typed the approval phrase. It has two parts, scored together:
- **Part A**: the 391 colonies the biologists boxed on the 20 det_test photos, with test labels. The frozen detector runs on each
  photo; a detector box that overlaps a labelled box (IoU >= 0.5) is cut exactly like the training patches and classified. Labelled
  boxes the detector misses cannot be classified.
- **Part B**: 636 patches from 168 photos never used before (173 were drawn; 5 had no colony), labelled blind (notebook 10).

Headline: macro-F1 over LC/PB/DC/DCA of the final setup on Parts A and B together, with a 95% range from resampling the photos 2,000
times. Pass if at least 0.60. It scores the patches that were classified: Part A colonies the detector missed have no answer and are
not part of it; the end-to-end recall below counts them as errors. Each seed alone is reported beside it, and so is the score on patches whose longer side is at least 224
pixels (the models' input size).
""", """
The test is never run again. The scores are recomputed from the saved test predictions (one row per test patch: true label and the
cascade's answer) with the test's own scoring code, and compared with the saved result. Then the whole pipeline runs on one photo
that is not a test photo, from the photo to a health label per colony.
"""),
    setup("14_stage2_test"),
    ("slice", "ops/tools/run_stage2_test.py", ["evaluate"], """
## 1. The scoring code of the test

`evaluate` reads the saved predictions and scores Part A, Part B, both together, and both together without the small patches; `block`
scores each seed, their mean, and the final setup, each with its resampled 95% range (`boot`: the same photo draws for every seed).
"""),
    ("md", "## Recomputing the scores from the saved predictions"),
    ("code", r'''
cfg_file = RECORDS / "configs" / "final_stage2.json"
info = json.loads((RECORDS / "results" / "stage2_test" / "run_info.json").read_text(encoding="utf-8"))
saved = json.loads((RECORDS / "results" / "stage2_test" / "result.json").read_text(encoding="utf-8"))
print("fingerprint of the frozen settings (first 10 characters):", file_sha256(cfg_file)[:10])
display(pd.Series(info, name="the test run").to_frame())
res = evaluate(RECORDS / "results" / "stage2_test", [0, 1, 2], True, False)


def same(a, b):
    return json.dumps(a, sort_keys=True, default=str) == json.dumps(b, sort_keys=True, default=str)


rows = []
for key, name in (("part_a", "Part A"), ("part_b", "Part B"), ("pooled", "Part A + B (headline)"), ("pooled_ge224", "Part A + B, >= 224 px")):
    e, m = res[key]["ensemble"], res[key]["mean"]
    rows.append({"set": name, "patches scored": e["scores"]["n_matched"], "final setup: macro-F1": round(e["scores"]["macro_f1"], 4),
                 "95% range": e["ci95"]["macro_f1"], "mean of the 3 seeds alone": m["macro_f1"],
                 "same as the saved result": same(res[key], saved[key])})
display(pd.DataFrame(rows))
print(f"headline {res['headline_macro_f1']} -> {res['a10_verdict']} (saved: {saved['headline_macro_f1']} -> {saved['a10_verdict']})")
'''),
    ("md", "**Per class** (final setup): F1 and recall on the scored patches of Parts A + B, and for Part A the end-to-end recall "
           "(share of all labelled test colonies of that class that got the right answer; missed colonies count as wrong)."),
    ("code", r'''
p = res["pooled"]["ensemble"]["scores"]
a = res["part_a"]["ensemble"]["scores"]
print(f"Part A: {a['n_matched']} of {a['n_ref']} labelled colonies found by the detector and classified")
display(pd.DataFrame({"F1 (A + B)": p["f1"], "recall on scored patches (A + B)": {c: p["recall_matched"][c] for c in HEALTH},
                      "end-to-end recall (Part A)": {c: a["recall_end_to_end"][c] for c in HEALTH}}).round(3).T)
print(f"coral patches the filter threw away: {p['coral_rejected']:.3f}; OTHERS patches it caught: {p['others_rejected']:.3f}")
pd.DataFrame(p["confusion"], index=pd.Index(CLS5, name="true label"), columns=pd.Index(CLS5, name="answer"))
'''),
    ("slice", "ops/tools/run_stage2_test.py", ["crop_tensor", "load_net", "classify", "label"], """
## 2. The whole pipeline on one photo

The same functions the test used: `crop_tensor` cuts a patch exactly like the training patches (box + 10%, JPEG quality 95, then the
model's input preparation), `load_net` loads a trained model, `classify` gives each seed's answer (original view) and the average over
the seeds and the 8 versions, and `label` applies the cascade. The photo is a validation photo of batch 1 with about 15 colonies
(never a test photo); each box is drawn in the colour of the answer.
"""),
    ("code", r'''
make_stage2_crops.FINAL = RECORDS / "configs" / "final_detector.json"
c1 = pd.read_csv(ROOT / "data" / "stage2-crops" / "batch1" / "crops.csv")
qs = make_stage2_crops.quadrat_splits()
n_boxes = c1[c1.quadrat_key.isin(set(qs.loc[qs.split == "val", "quadrat_key"]))].groupby("image").size()
photo = (n_boxes - 15).abs().sort_values(kind="stable").index[0]
seed_record, detect = make_stage2_crops.detector(0, "cpu")
boxes, conf = detect(LIB / photo)
im = PILImage.open(LIB / photo).convert("RGB")
fin = json.loads(cfg_file.read_text(encoding="utf-8"))
dev = torch.device("cuda" if torch.cuda.is_available() else "cpu")
nets = {s["seed"]: (load_net(ROOT / s["filter_weights"], 2).to(dev), load_net(ROOT / s["health_weights"], 4).to(dev), None)
        for s in fin["seeds"]}
with torch.no_grad():
    per, (pf, ph) = classify(nets, list(range(8)), torch.stack([crop_tensor(im, b) for b in boxes]), dev)
answers = [label(pf, ph, j, fin["ensemble"]["filter_threshold_p_others"]) for j in range(len(boxes))]
colours = dict(zip(CLS5, ["#1baf7a", "#e3b505", "#8a8984", "#7a4fd6", "#2a78d6"]))
fig, ax = plt.subplots(figsize=(7, 7))
ax.imshow(im)
ax.axis("off")
for (x1, y1, x2, y2), a in zip(boxes, answers):
    ax.add_patch(plt.Rectangle((x1, y1), x2 - x1, y2 - y1, fill=False, edgecolor=colours[a], linewidth=1.8))
ax.legend(handles=[plt.Line2D([], [], color=colours[c], linewidth=3, label=c) for c in CLS5], loc="lower right", frameon=True)
ax.set_title(f"{photo}: {len(boxes)} colonies found")
plt.show()
pd.Series(answers).value_counts().rename("colonies").to_frame()
'''),
])

# =====================================================================================================================================
# The final_workflow set (Rai, 2026-10-27): the same steps, but the models are trained again from their starting weights and every
# later step uses the new models. Steps without a trained model (01-04, 09) are the same notebooks as in old_workflow; 11 adds
# amendment A16 (Rai, 2026-11-06, V2-0251/V2-0253: Stage 2 redone on b17, no set-aside part).
GPU_NEEDED = ("Training needs an NVIDIA GPU: about {hours} for the {n} runs on Colab's L4 (notebooks/ENVIRONMENT.md, section 5). "
              "On a processor, V2_QUICK_CHECK=1 runs a few-minute check of the cells instead (00_index of this set).")

U00 = dict(file="00_index.ipynb", items=[
    ("md", """
# Coral colony detection and health classification: the process from untrained models (Pipeline-V2)

This project finds hard-coral colonies in underwater quadrat photos and judges the health of each colony, in two stages. A YOLOv8
detector draws a box around every hard-coral colony (Stage 1). Two ResNet50 classifiers then judge each box (Stage 2): the **filter**
(CORAL or OTHERS), then the **health model** (**LC** live coral, **PB** partially bleached, **DC** dead coral, **DCA** dead coral with
algae). `old_workflow/00_index` describes the project and its results in full.

## What this set does

This set runs the same steps as `old_workflow/`, but it does not use the trained models saved in `runs/`. The models start again
from their **starting weights**, the same ones the original models started from: YOLOv8m pretrained on the COCO photo collection
(`models/pretrained/yolov8m.pt`) and ResNet50 pretrained on ImageNet (`models/pretrained/resnet50-11ad3fa6.pth`). They are trained with
the frozen recipes and the same seeds, and every later step uses the new models. One change is made, by amendment A8 of the
pre-registration (Rai, 2026-11-01): the detector also learns from **80 new CoralNet photos boxed by the biologists**
(`data/For_Boxing`): 50 more training photos (training list **E3x** instead of D3x), 20 more photos for choosing settings (det_val
grows from 10 to 30 photos, *det_val30*) and 10 more test photos. The new detector replaces the frozen one only if A8's rule says so
(notebook 08). A8 chose E3x, and its 3 seeds combined (*E3x combined*) are the adopted detector.

Stage 2 follows the adopted workflow up to the final **Gray** Stage 2 (Rai, 2026-11-11, `final_stage2_gray_b20.json`): the training
file is made again step by step (notebook 11: b16, A16's b17, S100, Batch 8 (A17), Batch 9 (A18) and labeller A's review of 474
validation patches (A19) and labeller A's corrections of 370 Batch 9 patches, ending in `b20` and the 1,245 reviewed validation
patches); the health model sees each patch
with its background in gray (SAM 2.1 outline of the colony, cleaned: small pieces dropped, small holes filled, slightly widened), the
filter sees it in colour (notebooks 12-13).

| Notebook | In this set | Where it runs |
|---|---|---|
| `01` - `04` | the data steps, the same notebooks as in `old_workflow` (no trained model is involved) | T480 |
| `05_researcher_boxes` | as in `old_workflow`, plus the 80 new photos: the package drawn again, the returned boxes put in their places, det_val30 | T480 |
| `06_training_set` | as in `old_workflow`, plus set E (the 50 new training photos) and the training list E3x | T480 |
| `07_detector_training` | **trains** the three detector runs (seeds 0, 1, 2) on E3x | GPU: Colab L4, about 2-2.5 hours |
| `08_detector_thresholds` | thresholds on det_val30 for the new and the frozen detector, by the same rule; A8's choice; writes `final_detector_new.json`; then E3x combined (the chosen detector's 3 seeds combined, adopted by Rai) on det_val30, writes `final_detector_e3x_combined_new.json` | T480 (processor, about 10 minutes) |
| `09_stage2_pool_split` | the same as in `old_workflow` | T480 |
| `10_stage2_patches` | the same labelled patches, cut again; the new detector is checked against their boxes | T480 |
| `11_stage2_labels` | as in `old_workflow` (b16 made again), plus A16 (b17), S100, A17 (b18), A18 (b19), A19 (the reviewed files) | T480 |
| `12_stage2_training` | SAM outlines of the 8,844 patches, then **trains** the six final runs (3 RGB filters, 3 background-gray health models, seeds 0, 1, 2) | GPU: Colab T4 High-RAM, about 4-6 hours (L4: about 2 hours) |
| `13_stage2_final_setup` | the final Gray setup with the new models: threshold on the 1,245 reviewed validation patches, beside the frozen one; writes `final_stage2_gray_new.json` | T480 (seconds) |
| `14_stage2_test` | the whole pipeline (E3x combined + the Gray Stage 2) on one photo, and the comparison with the frozen models | T480 (slow on a processor: about 20 s per colony) |

Run them in this order: each notebook uses what the earlier ones of this set made (in `reproduction/final_workflow/`). Training on a
GPU is not bit-for-bit repeatable, so the new models never equal the original ones exactly; they are compared by their scores.
`notebooks/ENVIRONMENT.md` (section 5) explains how to run 07, 12 and 13 on Colab and bring the results back.

## What stays the same, and why

- **The labelled patches.** Stage 2 learns from the patches the biologists labelled. They were cut from the boxes of the original
  detector, and batches 2-6 were partly chosen with the models of that time (notebook 10). A new detector draws somewhat different
  boxes, and nobody has labelled those, so the new Stage 2 models learn from the same labelled patches as the original ones (with
  the later batches and label changes of A16-A19 added).
- **No test is run in these notebooks.** The test results of the frozen models are in `old_workflow` notebooks 08 and 14. The new
  models are compared with the frozen ones on validation data only: the quadrat validation pictures, det_val30, and the Stage 2
  validation patches.

## A quick check on a processor

With the environment variable `V2_QUICK_CHECK=1`, notebooks 07 and 12 train for one round on a handful of pictures and patches, on the
processor, notebook 08 scores only 4 of the 30 det_val photos and notebook 13 uses only a few patches. Every cell of the set can so be
checked on a computer without a GPU, in minutes, before the real run. The numbers of a quick check mean nothing; it writes to
`reproduction/final_workflow_quick_check/`.
"""),
    setup("00_index"),
    *NB00["items"][3:7],
    ("md", """
## Software

Versions on the machine that ran this notebook. The new training runs record their own versions (notebooks 07 and 12 of this set).
`notebooks/requirements.txt` lists the versions to install on the T480; `notebooks/ENVIRONMENT.md` covers Colab.
"""),
    NB00["items"][8],
])

assert NB05["items"][1] == setup("05_researcher_boxes") and NB05["items"][-2][1] == "ops/tools/eval_coralnet.py"
U05 = dict(file="05_researcher_boxes.ipynb", items=[
    head("05 · The biologists' boxes on CoralNet photos", """
Two marine biologists (boxer A, Raiken, and boxer B, Hestia) drew one box around every hard-coral colony on square-cropped CoralNet
photos:
- **80 photos** in one package: **10 for choosing settings (det_val)**, **20 for the single final test (det_test)** and **50 for
  training (det_train)**. 10 of the test photos were boxed by both biologists, to measure how much two experts agree.
- **50 more training photos** (the second boxing set, folder `Box-Training-2`), chosen later: new quadrats only, never a quadrat of a det_val, det_test or det_train photo
  (in any month), one photo per quadrat, spread over the six site and depth groups, not on the exclusion list.
- **80 new photos** for amendment A8 (`data/For_Boxing`, chosen on 2026-10-28): **50 for training** (set E, notebook 06), **20 for
  choosing settings** (they join det_val, which so has 30 photos: *det_val30*) and **10 for the test**. One photo per quadrat, never a
  quadrat of an earlier boxed photo or of a Stage 2 test photo (in any month), not on the exclusion list; the training photos come from
  Stage 2 training quadrats, the validation and test photos from Stage 2 validation quadrats; each part is spread over the six site and
  depth groups and both months. To save the biologists work, the boxes of the frozen detector (seed 0) were loaded into the annotation
  tool first and corrected by them, so the new validation and test boxes lean somewhat towards that detector. Hestia did not box her
  two test photos (FB074, FB078); Raiken boxed them later (no pre-filled boxes were prepared for them). On the new test photos the
  reference is Raiken's boxes only (Rai, 2026-10-31).

The photos were handed over in folders per boxer (first the test and validation photos, then the training photos); the biologists
worked in the annotation tool CVAT and returned their boxes in COCO format (`data/Detector-Boxing/labels/`, and
`data/For_Boxing/labels/` for the new photos). Their boxes are inputs: this notebook reads them, it does not make them.
""", """
The 80-photo package, the hand-over folders and the second boxing set are made again into `reproduction/<set>/05_researcher_boxes/`, and
the det_val boxes are converted again into the file the scoring uses (`det_val_gt.json`). The new package (`For_Boxing`) is drawn
again; the boxes the biologists returned for it are copied again into their places next to the earlier exports, split by role, and
the 30 det_val photos are put together again (`det_val30_gt.json`). Everything is compared with `data/Detector-Boxing` and
`data/For_Boxing`. The det_test boxes are never opened here; the boxes of the new test photos are only copied, never scored.
"""),
    setup("05_researcher_boxes"),
    *NB05["items"][2:],
    ("slice", "ops/tools/make_for_boxing.py", ["main"], """
## 5. The 80 new photos (For_Boxing)

`select` applies the rules listed at the top of this notebook: it leaves out the excluded photos, every quadrat already boxed and every
quadrat holding a Stage 2 test photo, shuffles the rest with a fixed seed, and takes one photo per quadrat, group by group (the quotas
in `QUOTA`), alternating the months. The boxers alternate; 5 of the 10 test photos go to both. `main` copies each photo into the
boxer's folder (checked by fingerprint) and writes `selection.csv` and the boxing sheet. The selection reads the package and the second
boxing set made again above.
"""),
    ("code", r'''
PKG = REPRO / "data" / "Detector-Boxing"
S2 = ROOT / "data" / "stage2-crops"
OUT = REPRO / "data" / "For_Boxing"
run_main(main, "--apply")
display(pd.concat([compare(OUT / f, ROOT / "data/For_Boxing" / f) for f in ("Boxer-A", "Boxer-B", "selection.csv")]))
new_sheet, old_sheet = pd.read_csv(OUT / "boxing_sheet.csv"), pd.read_csv(ROOT / "data/For_Boxing/boxing_sheet.csv")
cols = [c for c in new_sheet.columns if c not in ("boxed_by", "date_boxed", "comment")]
print("boxing sheet, columns written by the script, identical:", new_sheet[cols].equals(old_sheet[cols]))
fb = pd.read_csv(OUT / "selection.csv")
pd.crosstab([fb.site, fb.depth], [fb.split.rename("role of the photo"), fb.boxer.rename("boxed by")], margins=True, margins_name="total")
'''),
    ("md", "The package's `README.md` was edited by hand after it was made, so it is left out of the comparison."),
    ("slice", "ops/tools/for_boxing_labels.py", ["extra"], """
## 6. The two photos Hestia did not box

`extra` copies FB074 and FB078 (checked by fingerprint) into a folder for Raiken, with a sheet and a note, and makes the folder for his
export (`labels/A-extra`). The note and the sheet were removed by hand afterwards, so only the photos are compared.
"""),
    ("code", r'''
FB = REPRO / "data" / "For_Boxing"
extra(True)
display(compare(FB / "Boxer-A-extra", ROOT / "data/For_Boxing/Boxer-A-extra", skip=("README.md", "boxing_sheet_extra.csv")))
'''),
    ("slice", "ops/tools/for_boxing_labels.py", ["place"], """
## 7. The returned boxes in their places

`place` reads the researchers' exports (`data/For_Boxing/labels/A`, `B` and `A-extra`), checks them (one category *coral*, no rotated
boxes, every photo exported exactly once by its assigned boxer, the size in the export equals the photo's, the photo equals the one in
`selection.csv`) and copies each photo's boxes, unchanged, next to the earlier exports in `data/Detector-Boxing/labels/`: training
photos to `A_train3` / `B_train3`, validation photos to `A_val2` / `B_val2`, test photos to `A_test2` (Raiken only). The exports
themselves are never changed; `for_boxing_placement.json` records their fingerprints and what went where.
"""),
    ("code", r'''
FB = ROOT / "data" / "For_Boxing"
PKG = REPRO / "data" / "Detector-Boxing"
BACKUPS = REPRO / "backups"
rec = place(True)
display(pd.concat([compare(PKG / "labels" / f, ROOT / "data/Detector-Boxing/labels" / f)
                   for f in ("A_train3", "B_train3", "A_val2", "B_val2", "A_test2", "for_boxing_placement.json")]))
role = {"train3": "training (set E)", "val2": "det_val30", "test2": "test"}
pd.DataFrame([{"folder": f"labels/{k}", "role": role[k.split("_")[1]], "photos": v["photos"], "colony boxes": v["boxes"],
               "photos with no colony": len(v["photos_without_box"]), "from the export(s)": ", ".join(v["from"])}
              for k, v in rec["outputs"].items()])
'''),
    ("slice", "ops/tools/for_boxing_labels.py", ["build_det_val30"], """
## 8. det_val30, ready for scoring

`build_det_val30` joins the 10 det_val photos (the file made again in part 4, unchanged) and the 20 new validation photos, in the same
layout, and adds each photo's file, because the photos now sit in two folders.
"""),
    ("code", r'''
build_det_val30(EVAL / "det_val_gt.json", EVAL / "det_val30_gt.json")
display(compare(EVAL / "det_val30_gt.json", ROOT / "data/Detector-Boxing/eval/det_val30_gt.json"))
g30 = json.loads((EVAL / "det_val30_gt.json").read_text(encoding="utf-8"))
pd.DataFrame([{"part": p, "photos": len(names), "colony boxes": sum(len(b) for n in names for b in g30["images"][n]["boxes"].values())}
              for p, names in g30["parts"].items()])
'''),
])

assert NB06["items"][1] == setup("06_training_set") and NB06["items"][5][0] == "code" and NB06["items"][6][0] == "md"
U06 = dict(file="06_training_set.ipynb", items=[
    head("06 · The detector training sets: D3x (the frozen detector's) and E3x (amendment A8)", """
The frozen detector's training set, called **D3x**, combines:
- the 223 Roboflow training pictures (notebook 02) and their 223 tinted copies (notebook 04);
- the **100 CoralNet photos boxed by the biologists for training**: the 50 det_train photos (set *C*) and the 50 photos of the second
  boxing set (set *D*), each **listed three times**, so the detector sees each of them three times as often per round of training.

Amendment A8 (Rai, 2026-11-01) adds **set *E***: the 50 new training photos of `For_Boxing` (notebook 05). The new list **E3x** is
D3x plus set E, again listed three times, so all **150 CoralNet training photos** count three times (896 entries instead of 746).
Notebook 07 of this set trains the detector on E3x; notebook 08 compares it with the frozen D3x detector.

The biologists' boxes are converted from the annotation tool's format (COCO: corner, width and height in pixels) to the detector's
format (centre and size as fractions of the photo), clipped to the photo. Before anything is written, every photo is checked: present
exactly once in the export of its assigned boxer, one category *coral*, the size recorded in the export equals the real photo size,
never a det_val or det_test photo or quadrat, not on the exclusion list (set E also: never a quadrat of a new validation or test photo
or of a Stage 2 test photo). Photos without any colony stay in as examples of "no coral".
""", """
Sets C, D and E and the lists D3x and E3x are made again into `reproduction/<set>/06_training_set/data/` and compared with
`data/detector-armC`, `data/detector-armD`, `data/detector-armD3x`, `data/detector-armE` and `data/detector-armE3x`. The fingerprint
of a list (`manifest.csv`) is part of each detector run's identity (notebook 07).
"""),
    setup("06_training_set"),
    *NB06["items"][2:6],
    ("slice", "ops/tools/build_arm_e.py", ["main"], """
## 3. The 50 new training photos (set E) and the E3x list

Set E is built like set D, from the boxes placed in notebook 05 (`labels/A_train3`, `labels/B_train3`); it reuses set C's box
converter (`coco_to_yolo`). The E3x list (`data.yaml`) names the training folders: Roboflow pictures, tinted copies, then sets C, D and
E three times. No pictures are copied for E3x. As for set D, the inputs the script reads are copied first, next to sets C and D made
again above.
"""),
    ("code", r'''
for rel in ("data/For_Boxing/selection.csv", "data/For_Boxing/Boxer-A", "data/For_Boxing/Boxer-B",
            "data/Detector-Boxing/labels/A_train3", "data/Detector-Boxing/labels/B_train3"):
    copy_in(rel, REPRO)
DATA = REPRO / "data"
PKG = DATA / "Detector-Boxing"
BT2 = PKG / "Box-Training-2"
FB = DATA / "For_Boxing"
ARMC, ARMD = DATA / "detector-armC", DATA / "detector-armD"
OUT_E, OUT_3X = DATA / "detector-armE", DATA / "detector-armE3x"
run_main(main, "--apply")
'''),
    ("md", """
## Comparison with the originals

Each set's `manifest.csv` stores the fingerprints of its files, label files included. Label files written on Linux end their lines
differently from the Windows originals, so on Linux these lists cannot be byte-identical. `same_list` therefore checks each list row
by row: the same files in the same order, and each fingerprint equal to the original one, or to the fingerprint of the file made here in
its Windows form (for a list inside a list: that list passes the same check). On Windows the lists are simply identical.
"""),
    ("code", r'''
def same_list(new_dir, old_dir):
    new, old = pd.read_csv(new_dir / "manifest.csv"), pd.read_csv(old_dir / "manifest.csv")
    if list(new.path) != list(old.path):
        return False
    for path, h_new, h_old in zip(new.path, new.sha256, old.sha256):
        f = (new_dir / path).resolve()
        if h_new == h_old or (f.name == "manifest.csv" and same_list(f.parent, (old_dir / path).resolve().parent)):
            continue
        if not (f.is_file() and windows_sha256(f) == h_old):
            return False
    return True


ARMS = ("detector-armC", "detector-armD", "detector-armD3x", "detector-armE", "detector-armE3x")
display(pd.concat([compare(DATA / f, ROOT / "data" / f) for f in ARMS]))
print("file lists equivalent to the originals:", {f: same_list(DATA / f, ROOT / "data" / f) for f in ARMS})
fin = json.loads((RECORDS / "configs" / "final_detector.json").read_text(encoding="utf-8"))
print("fingerprint of the D3x list (made here) equals the one in the frozen detector settings:",
      file_sha256(DATA / "detector-armD3x" / "manifest.csv") == fin["training_data_manifest_sha256"])
print("fingerprint of the original D3x list equals the frozen one:",
      file_sha256(ROOT / "data/detector-armD3x/manifest.csv") == fin["training_data_manifest_sha256"])
rows = []
for name, what in (("detector-armC", "set C: 50 det_train photos"), ("detector-armD", "set D: 50 photos of the second boxing set"),
                   ("detector-armE", "set E: 50 new training photos (A8)")):
    b = pd.read_csv(DATA / name / "boxes_log.csv")
    for boxer, g in b.groupby("boxer"):
        rows.append({"photos": what, "boxed by": boxer, "photos boxed": len(g), "colony boxes": int(g.n_boxes.sum()),
                     "photos with no colony": int((g.n_boxes == 0).sum())})
display(pd.DataFrame(rows))
print((OUT_3X / "data.yaml").read_text(encoding="utf-8"))
'''),
])

U07 = dict(file="07_detector_training.ipynb", items=[
    head("07 · Training the detector from its starting weights", NB07_WHAT, """
The three runs are **trained** from the COCO-pretrained starting weights (`models/pretrained/yolov8m.pt`), with the frozen recipe and
seeds, on the training list of amendment A8, `data/detector-armE3x`: the frozen detector's list D3x plus the 50 new training photos
(notebook 06; notebooks 02-06 show that the data folders are identical to what those steps make). The new models go to
`reproduction/final_workflow/07_detector_training/`, and every later notebook of this set uses the detector that A8 chooses
(notebook 08). This needs an NVIDIA GPU: about 2-2.5 hours for the three runs on Colab's L4 (`notebooks/ENVIRONMENT.md`, section 5).
Running the notebook again continues an interrupted run from its last saved round and skips finished runs. Each new run is shown
beside the frozen D3x run with the same seed, by their scores on the quadrat validation pictures.
"""),
    setup("07_detector_training"),
    ("slice", "ops/train_detector.py", ["train_one"], """
## The training code

`train_one` works out the run identity (`run_id_for`), skips a run that is already finished, resumes an interrupted one from its last
saved round, otherwise starts the training (Ultralytics), and writes the run record with the best round's scores and the model's
fingerprint. `keep_awake` stops Windows from sleeping during training.
"""),
    ("md", "## Training the three runs"),
    ("code", r'''
import torch

fin = json.loads((RECORDS / "configs" / "final_detector.json").read_text(encoding="utf-8"))
cfg = json.loads((RECORDS / "configs" / "detector" / "baseline_1280_m.json").read_text(encoding="utf-8"))
data_yaml = ROOT / "data" / "detector-armE3x" / "data.yaml"
start = ROOT / "models" / "pretrained" / "yolov8m.pt"
DEVICE = "0" if torch.cuda.is_available() else ("cpu" if QUICK_CHECK else None)
if DEVICE is None:
    raise SystemExit(GPU_NEEDED_TEXT)
if QUICK_CHECK:
    os.environ["THESIS_WORKERS"] = "0"
    cfg = {**cfg, "name": cfg["name"] + "_quick_check", "plots": False,
           "train": {**cfg["train"], "imgsz": 320, "epochs": 1, "batch": 4, "amp": False}}
    q = REPRO / "quick_data"
    for split, n in (("train", 12), ("val", 4)):
        for sub in ("images", "labels"):
            (q / sub / split).mkdir(parents=True, exist_ok=True)
        for p in sorted((ROOT / "data" / "detector" / "images" / split).glob("*.jpg"))[:n]:
            shutil.copy2(p, q / "images" / split / p.name)
            label_file = ROOT / "data" / "detector" / "labels" / split / f"{p.stem}.txt"
            if label_file.exists():
                shutil.copy2(label_file, q / "labels" / split / label_file.name)
    (q / "data.yaml").write_text("train: images/train\nval: images/val\nnc: 1\nnames:\n  0: coral\n", encoding="utf-8")
    data_yaml = q / "data.yaml"
    print("QUICK CHECK: one round at 320 pixels on 12 pictures, on the processor; the numbers below mean nothing")
print(f"device: {DEVICE}; training data: {data_yaml.relative_to(ROOT).as_posix()}; starting weights: {start.relative_to(ROOT).as_posix()}")
'''.replace("GPU_NEEDED_TEXT", repr(GPU_NEEDED.format(hours="2-2.5 hours", n="three")))),
    ("code", r'''
PRETRAINED = REPRO / "work"
new = [train_one(cfg, s["seed"], data_yaml, DEVICE, False, REPRO / "results", REPRO / "runs" / "detector", start) for s in fin["seeds"]]
'''),
    ("md", """
**The new runs beside the frozen D3x runs** (scores of the best round on the quadrat validation pictures). The run identity depends on
the inputs, the training list included, so a run on E3x has a new identity; the frozen run with the same seed is shown beside it.
"""),
    ("code", r'''
rows, comp = [], []
for n, s in zip(new, fin["seeds"]):
    o = json.loads((RECORDS / "results" / "runs" / f"{s['run_id']}.json").read_text(encoding="utf-8"))
    rows.append({"seed": n["seed"], "run (E3x)": n["run_id"], "frozen run (D3x)": s["run_id"],
                 "training list (E3x)": n["data_yaml"], "same list fingerprint as data/detector-armE3x":
                     n["data_manifest_sha256"] == file_sha256(ROOT / "data" / "detector-armE3x" / "manifest.csv"),
                 "rounds run (D3x)": f"{n['epochs_run']} ({o['epochs_run']})", "best round (D3x)": f"{n['best_epoch']} ({o['best_epoch']})",
                 "quadrat val recall": round(n["val_recall"], 4), "D3x recall": round(o["val_recall"], 4),
                 "quadrat val mAP50": round(n["val_mAP50"], 4), "D3x mAP50": round(o["val_mAP50"], 4),
                 "training minutes": round((n.get("train_seconds") or n["wall_seconds"]) / 60), "GPU": n["versions"].get("gpu", "none")})
    comp += [{"step": "07", "measure": f"detector seed {s['seed']}: quadrat val mAP50 (original = frozen D3x, new = E3x)", "original": round(o["val_mAP50"], 4), "new": round(n["val_mAP50"], 4)},
             {"step": "07", "measure": f"detector seed {s['seed']}: quadrat val recall (original = frozen D3x, new = E3x)", "original": round(o["val_recall"], 4), "new": round(n["val_recall"], 4)}]
(REPRO / "comparison.json").write_text(json.dumps(comp, indent=1), encoding="utf-8")
pd.DataFrame(rows)
'''),
    ("md", "**Training curves**: the validation score (mAP50 on the quadrat validation pictures) after each round, new runs on E3x (solid) "
           "and the frozen runs on D3x (dashed)."),
    ("code", r'''
fig, ax = plt.subplots(figsize=(7.5, 3.6))
for n, s, color in zip(new, fin["seeds"], SERIES):
    for path, style, who in ((REPRO / "runs" / "detector" / n["run_id"] / "results.csv", "-", "E3x (new)"),
                             (RECORDS / "results" / "detector_runs" / s["run_id"] / "results.csv", "--", "D3x (frozen)")):
        r = pd.read_csv(path)
        r.columns = [c.strip() for c in r.columns]
        ax.plot(r["epoch"], r["metrics/mAP50(B)"], style, color=color, marker="o" if who == "E3x (new)" else None, markersize=2,
                label=f"seed {s['seed']}, {who}")
ax.set_xlabel("round of training (epoch)")
ax.set_ylabel("mAP50, quadrat validation")
ax.legend(fontsize=7)
plt.tight_layout()
'''),
])

U08 = dict(file="08_detector_thresholds.ipynb", items=[
    head("08 · Detector thresholds on det_val30, and the choice of amendment A8", """
The detector gives every box a confidence between 0 and 1. A box counts only if its confidence reaches a **threshold**, chosen per
seed on the **det_val** photos: the confidence that gives the best F1 (the balance of recall and precision) against the researchers'
boxes. The detector looks at the whole photo at 1,280 pixels, on the processor (CPU), as for the original models. In this set det_val
has **30 photos** (*det_val30*: the 10 det_val photos and the 20 new validation photos, notebook 05).

Scoring: each detector box is matched to at most one biologist box with an overlap (IoU) of at least 0.5. **Recall** = share of the
biologists' boxes found; **precision** = share of the detector's boxes that are real colonies; on photos boxed by both biologists each
biologist counts half. 95% ranges come from resampling the photos 2,000 times.

**Amendment A8** (written and approved before any training, Rai, 2026-11-01) decides between the new detector (trained on E3x,
notebook 07) and the frozen one (trained on D3x): both get their thresholds on det_val30 by the same rule; the new detector replaces
the frozen one only if its mean det_val30 recall over the 3 seeds is more than 0.02 higher; a smaller difference is a tie, broken by
the higher mean quadrat val mAP50; if still tied, the frozen detector stays. The 20 new validation photos were boxed starting from the
frozen detector's boxes (notebook 05), which favours the frozen detector there; the table also shows the 10 old and the 20 new photos
separately.

No test is run here (`old_workflow/08` shows the saved result of the single detector test).
""", """
The three new models (notebook 07 of this set) and the three frozen models are run on the det_val30 photos on the processor (about 10
minutes on the T480), and each gets its threshold by the same rule. For the frozen models, the predictions on the 10 det_val photos
are compared with the saved ones. A8's rule is applied, and the chosen detector is written as `final_detector_new.json` (the layout of
the frozen `final_detector.json`); notebooks 10 and 14 of this set use it. Last, **E3x combined** (adopted by Rai on 2026-11-03 as the A8
detector claim, `final_detector_e3x_combined.json`) combines the chosen detector's 3 seeds into one detector and picks its threshold on det_val30
by its rule; it is written as `final_detector_e3x_combined_new.json` and compared with the adopted E3x combined on det_val30 only (no test here).
"""),
    setup("08_detector_thresholds"),
    *NB08["items"][2:5],
    ("slice", "ops/tools/detector_a8.py", ["predict_files", "a8_choice"], """
## 4. det_val30 and the A8 rule

The det_val30 photos sit in two folders, so `predict_files` runs `predict` once per folder and joins the results into one prediction
file. `a8_choice` is the A8 rule.
"""),
    ("md", "## The new and the frozen detector on det_val30"),
    ("code", r'''
fin = json.loads((RECORDS / "configs" / "final_detector.json").read_text(encoding="utf-8"))
recs = {r["seed"]: r for r in (json.loads(p.read_text(encoding="utf-8"))
                               for p in sorted(need(OUT_ROOT / "07_detector_training" / "results" / "runs", "07").glob("*.json")))
        if r.get("status") == "done"}
gt = load_gt(PKG / "eval" / "det_val30_gt.json")
if QUICK_CHECK:
    keep = [k for names in gt["parts"].values() for k in names[:2]]
    gt = {**gt, "parts": {p: names[:2] for p, names in gt["parts"].items()}, "images": {k: gt["images"][k] for k in keep}}
    print("QUICK CHECK: 4 of the 30 photos; the numbers below mean nothing")
fresh(REPRO)


def gap(a, b):
    if any(len(a[k]["conf"]) != len(b[k]["conf"]) for k in b):
        return "different number of boxes"
    d = [np.abs(np.asarray(a[k][f], float) - np.asarray(b[k][f], float)).max() for k in b for f in ("boxes", "conf") if len(b[k]["conf"])]
    return float(max(d, default=0.0))


rows = []
for s in fin["seeds"]:
    if s["seed"] not in recs:
        raise SystemExit(f"no finished run for seed {s['seed']}: run notebook 07 of this set first")
    assert file_sha256(ROOT / s["weights"]) == s["weights_sha256"]
    n = recs[s["seed"]]
    o = json.loads((RECORDS / "results" / "runs" / f"{s['run_id']}.json").read_text(encoding="utf-8"))
    saved = json.loads((RECORDS / "results" / "det_val_cpu" / f"{s['run_id']}_whole.preds.json").read_text(encoding="utf-8"))["images"]
    for arm, run_id, w, qmap in (("E3x (new)", n["run_id"], ROOT / n["best_weights"], n["val_mAP50"]),
                                 ("D3x (frozen)", s["run_id"], ROOT / s["weights"], o["val_mAP50"])):
        preds = predict_files(str(w), gt, fin["inference"]["mode"], fin["inference"]["imgsz"], "cpu", REPRO / f"{run_id}_whole.preds.json")
        sc = score(preds, gt)
        part = {p: score(preds, {**gt, "images": {k: gt["images"][k] for k in names}}, conf=sc["conf"]) for p, names in gt["parts"].items()}
        row = {"detector": arm, "seed": s["seed"], "run": run_id, "weights": w.relative_to(ROOT).as_posix(), "threshold": sc["conf"],
               "det_val30 recall": sc["recall"], "recall 95% range": sc["ci95"]["recall"], "precision": sc["precision"], "F1": sc["f1"],
               "AP50": sc["ap50"], "recall, 10 det_val photos": part["Detector-Boxing det_val"]["recall"],
               "recall, 20 new photos": part["For_Boxing val"]["recall"], "quadrat val mAP50": round(qmap, 4)}
        if arm.startswith("D3x"):
            old = {k: v for k, v in preds["images"].items() if k in saved}
            row["predictions on the det_val photos identical to the saved ones"] = old == {k: saved[k] for k in old}
            row["largest difference (pixels or confidence)"] = gap(old, {k: saved[k] for k in old})
        rows.append(row)
table = pd.DataFrame(rows)
table
'''),
    ("md", "## A8's choice"),
    ("code", r'''
E, D = table[table.detector == "E3x (new)"], table[table.detector == "D3x (frozen)"]
choice = a8_choice(E["det_val30 recall"].tolist(), D["det_val30 recall"].tolist(), E["quadrat val mAP50"].tolist(), D["quadrat val mAP50"].tolist())
cols = ["det_val30 recall", "precision", "F1", "AP50", "recall, 10 det_val photos", "recall, 20 new photos", "quadrat val mAP50"]
summary = table.groupby("detector", sort=False)[cols].mean().round(4)
if choice["selected"] == "E3x":
    seeds = [{"run_id": r["run"], "seed": int(r["seed"]), "weights": r["weights"], "weights_sha256": file_sha256(ROOT / r["weights"]),
              "det_val_threshold": float(r["threshold"])} for r in E.to_dict("records")]
    training = ("data/detector-armE3x/data.yaml = data/detector + data/detector-tint + (data/detector-armC + data/detector-armD + "
                "data/detector-armE) x3")
    manifest, rule = recs[0]["data_manifest_sha256"], "per seed, the confidence that maximises pooled F1 on det_val30 (CPU predictions)"
else:
    seeds = [{k: s[k] for k in ("run_id", "seed", "weights", "weights_sha256", "det_val_threshold")} for s in fin["seeds"]]
    training, manifest, rule = fin["training_data"], fin["training_data_manifest_sha256"], fin["threshold_rule"]
new_final = {"_status": "Made by notebook 08 of final_workflow: the detector chosen by amendment A8 (E3x, trained in notebook 07 of "
                        "this set, or the frozen D3x with its frozen thresholds). Not frozen; never scored on a test here.",
             "a8": choice, **{k: fin[k] for k in ("model", "recipe", "recipe_sha256", "train_imgsz", "inference")},
             "training_data": training, "training_data_manifest_sha256": manifest, "threshold_rule": rule, "seeds": seeds,
             "det_val30_cpu": {a: {"recall": [float(x) for x in g["det_val30 recall"]], "recall_mean": float(summary.loc[a, "det_val30 recall"]),
                                   "thresholds": [float(x) for x in g["threshold"]]} for a, g in table.groupby("detector", sort=False)}}
(REPRO / "final_detector_new.json").write_text(json.dumps(new_final, indent=1), encoding="utf-8")
comp = []
for s in fin["seeds"]:
    e, d = E[E.seed == s["seed"]].iloc[0], D[D.seed == s["seed"]].iloc[0]
    comp += [{"step": "08", "measure": f"detector seed {s['seed']}: det_val30 threshold (original = frozen D3x, new = E3x)",
              "original": float(d["threshold"]), "new": float(e["threshold"])},
             {"step": "08", "measure": f"detector seed {s['seed']}: det_val30 recall (original = frozen D3x, new = E3x)",
              "original": float(d["det_val30 recall"]), "new": float(e["det_val30 recall"])}]
comp += [{"step": "08", "measure": f"detector: {c}, mean of the 3 seeds (original = frozen D3x, new = E3x)",
          "original": float(summary.loc["D3x (frozen)", c]), "new": float(summary.loc["E3x (new)", c])} for c in cols]
comp.append({"step": "08", "measure": "detector chosen by A8", "original": "D3x (frozen)", "new": choice["selected"]})
(REPRO / "comparison.json").write_text(json.dumps(comp, indent=1), encoding="utf-8")
print(f"A8 chooses {choice['selected']}: {choice['reason']}")
summary
'''),
    ("slice", "ops/tools/combined_detector.py", ["combine_all", "threshold_and_loo"], """
## 5. E3x combined: the 3 detectors combined into one

Adopted by Rai on 2026-11-03 as the A8 detector claim (ops/LOG.md V2-0221; settings in `final_detector_e3x_combined.json`). Each photo goes
through the 3 seeds of the chosen detector. `combine` takes their boxes from high to low confidence; a box joins the first group whose
current box overlaps it with IoU >= 0.50 (the group box is the confidence-weighted mean of its members). A group's score is its highest
member confidence x (detectors that found it, at most 3) / 3, and a group is kept only if **all 3 detectors** found it. `Counts` holds,
per photo, the matched boxes, the detector boxes and the researchers' boxes at every possible threshold (the scoring above: IoU 0.5, half
weight per biologist on double-boxed photos); `threshold_and_loo` picks its threshold, the highest recall with precision >= 0.67 on the
det_val30 photos, and also scores each photo with a threshold chosen on the other 29 (leave-one-photo-out).

The adopted E3x combined was added after the single A8 test and scored on the same 30 test photos (recall 0.7388, precision 0.6839, saved in
`ops/results/detector_e3x_combined/branch/verify.json`); no test is run here.
"""),
    ("md", "## E3x combined on this set's detector (det_val30)"),
    ("code", r'''
adopted_combined = json.loads((RECORDS / "configs" / "final_detector_e3x_combined.json").read_text(encoding="utf-8"))
bc = adopted_combined["combine"]
chosen = E if choice["selected"] == "E3x" else D
preds_3 = [json.loads((REPRO / f"{run}_whole.preds.json").read_text(encoding="utf-8")) for run in chosen["run"]]
comb_val = threshold_and_loo(combine_all(preds_3, gt["images"], bc["box_iou"], bc["min_detectors"]), gt, adopted_combined["threshold_floor"])
comb_new = {"_status": "Made by notebook 08 of final_workflow: E3x combined (final_detector_e3x_combined.json) applied to the 3 seeds that A8 chose "
                    "in this set, threshold re-chosen on det_val30 by its rule. Not frozen; never scored on a test here.",
         "detector": choice["selected"], "detectors": [{"run_id": r["run"], "seed": int(r["seed"]), "weights": r["weights"],
                                                        "weights_sha256": file_sha256(ROOT / r["weights"])} for r in chosen.to_dict("records")],
         **{k: adopted_combined[k] for k in ("inference", "combine", "threshold_floor", "threshold_rule")},
         "threshold": comb_val["threshold"], "det_val30": comb_val}
(REPRO / "final_detector_e3x_combined_new.json").write_text(json.dumps(comb_new, indent=1), encoding="utf-8")
ev = adopted_combined["evidence"]["det_val30"]
names = ("recall", "precision", "F1")
comp += [{"step": "08", "measure": "E3x combined: det_val30 threshold (original = adopted E3x combined, new = E3x combined on this set's detector)",
          "original": adopted_combined["threshold"], "new": comb_val["threshold"]}]
comp += [{"step": "08", "measure": f"E3x combined: det_val30 {names[i]}, leave-one-photo-out (original = adopted E3x combined, new = this set)",
          "original": ev["leave_one_photo_out_RPF1"][i], "new": comb_val["leave_one_photo_out_RPF1"][i]} for i in range(3)]
comp += [{"step": "08", "measure": f"E3x combined: det_val30 {names[i]}, all 30 photos at its threshold (original = adopted E3x combined, new = this set)",
          "original": ev["pooled_RPF1"][i], "new": comb_val["pooled_RPF1"][i]} for i in range(3)]
(REPRO / "comparison.json").write_text(json.dumps(comp, indent=1), encoding="utf-8")
pd.DataFrame([c for c in comp if c["measure"].startswith("E3x combined")])
'''),
])

assert "RESELECT_BATCH1" in NB10["items"][6][1] and "BATCHES" in NB10["items"][9][1] and "finds the same boxes" in NB10["items"][10][1]
U10 = dict(file="10_stage2_patches.ipynb", items=[
    head("10 · Stage 2: cutting the patches", NB10_WHAT, """
The patches stay the ones the biologists labelled: every patch and view of batches 1-6 and of test Part B is cut again from the recorded
boxes and crop rectangles (`crops.csv`) into `reproduction/final_workflow/10_stage2_patches/patches/` and compared with the original
files and with the fingerprints in `crops.csv`, as in `old_workflow`. The selections are not drawn again: drawn from the new
detector's boxes, they would give patches that nobody has labelled. Instead, the new detector (notebooks 07-08 of this set) is run on
two photos per batch, to show how many of the original detector's boxes it finds.
"""),
    setup("10_stage2_patches"),
    ("slice", "ops/tools/make_stage2_crops.py", ["detector", "crop_box"], """
## 1. The detector and the crop rule

`detector` loads one seed of the detector described in a settings file, checks its fingerprint, and runs it exactly as it was scored
in notebook 08, keeping the boxes at or above its det_val threshold. In this set the settings file is the new detector's
(`final_detector_new.json`, notebook 08 of this set). `crop_box` is the crop rule.
"""),
    ("code", r'''
FINAL = need(OUT_ROOT / "08_detector_thresholds" / "final_detector_new.json", "08")
make_stage2_crops.FINAL = FINAL
'''),
    NB10["items"][4],
    NB10["items"][5],
    ("md", "Batch 1's selection is not drawn again in this set: it would be drawn from the new detector's boxes, and only the patches "
           "cut from the original detector's boxes were labelled."),
    *NB10["items"][7:10],
    ("md", """
## 6. How many of the original detector's boxes the new detector finds

The same two photos per batch as in `old_workflow/10` (batches 1-6; the test photos are left out). A box of the original detector
counts as found when a box of the new detector overlaps it with an IoU of at least 0.5.
"""),
    ("code", r'''
seed_record, detect = detector(0, "cpu")
rng = np.random.default_rng(0)
rows = []
for name, folder in BATCHES.items():
    if not name.startswith("batch"):
        continue
    c = pd.read_csv(folder / "crops.csv")
    for image in rng.choice(sorted(c.image.unique()), 2, replace=False):
        b, conf = detect(LIB / image)
        old = c.loc[c.image == image, ["x1", "y1", "x2", "y2"]].to_numpy(float)
        found = int((ec.iou_matrix(b, old) >= 0.5).any(0).sum()) if len(b) else 0
        rows.append({"batch": name, "photo": image, "boxes of the original detector": len(old), "boxes of the new detector": len(b),
                     "original boxes the new detector also finds": found})
table = pd.DataFrame(rows)
print(f"original boxes also found by the new detector: {table.iloc[:, -1].sum()} of {table['boxes of the original detector'].sum()}")
table
'''),
    *NB10["items"][12:14],
])

assert NB11["items"][2][1] == "ops/tools/stage2_labels.py" and NB11["items"][5][1] == "ops/tools/make_stage2_b16.py"
U11 = dict(file="11_stage2_labels.ipynb", items=[
    head("11 · Stage 2: from the researchers' label sheets to the training file (amendment A16)", """
Marine biologists labelled every patch with one code: **LC** live coral, **PB** partially bleached, **DC** dead coral, **DCA** dead
coral with algae, **OTHERS** (not a single gradeable hard-coral colony) or **UNSURE**. They worked blind (notebook 10).
- **Batches 1 and 2**: two labellers (A and B), each about half of the patches; 100 patches per batch were labelled by both.
- **Batches 3-6**: labeller A only. With batch 3, labeller A also labelled some earlier patches again; his newer label replaces his
  earlier one.
- **Batch 7**: 848 training patches from the 43 photos that only the detector had used (amendment A11), labeller A; they are training
  patches whatever their quadrat. (The same labelling round held the Part B test patches; their labels are never read here.)
- **UNSURE** patches are left out. The split comes from the quadrat split (notebook 09).

**This set follows amendment A16** (Rai, 2026-11-06; `ops/configs/preregistration_stage2.json`). The training file is made again as
**b17**:
- where the two labellers of batches 1 and 2 differ, labeller A's label is used in both batches (the original b16 took labeller B's
  label in batch 2, on 17 patches; amendment A9 moved future training to labeller A);
- batches 4-7 carry labeller A's **reviewed** labels: he went through his labels again in the labelling app, with his earlier label
  shown, and saved a new label where he changed it; a patch he did not change keeps its earlier label (a reconfirmation, not an
  independent second label). Batch 7 was reviewed whole (its training patches and the Part B test patches, mixed); the batch 7 review
  is turned into label files in the project (`stage2_labels.py review --batch batch7`), because it also holds test labels, and this
  notebook takes only its training part (`batch7/labels_a16.csv`);
- batch 7's 848 training patches are added;
- there is **no set-aside part**: the validation patches make every decision (when training stops, the filter threshold), so b16's
  357 set-aside patches are validation patches in b17.

b16, the training file of the original (frozen) models, is made again first and compared with the original, as in `old_workflow`.
""", """
All label files are made again from the returned label sheets into `reproduction/<set>/11_stage2_labels/`, then b16 and b17, and
every file is compared with the original. The reviewed label files and b17 exist in the project only once labeller A's review is
collected; until then the comparison says so. Without the review this notebook stops, except in a quick check, where labeller A's
first-round labels stand in for it (printed; that b17 is not the A16 training file).
"""),
    setup("11_stage2_labels"),
    NB11["items"][2],
    ("slice", "ops/tools/stage2_labels.py", ["review"], """
## 1b. The review of batches 4-6 (amendment A16)

`review` reads labeller A's returned review sheet of a batch (`labels_A_review.csv`: a saved label, or nothing, beside his earlier
one). It refuses the sheet unless it lists exactly the batch's patches and every earlier label is still the one of the first round;
a patch without a saved label keeps its earlier label. It writes the batch's `labels_a16.csv` (same columns as `labels.csv`, same
splits) and `review_a16.json` (labels saved, changed and kept). The first-round files stay as they are, because b16 is made from them.
Here it runs for batches 4-6; batch 7's part that holds test patches is never read in these notebooks.
"""),
    NB11["items"][3],
    ("code", r'''
fresh(REPRO)
for n in range(1, 7):
    for rel in (f"data/stage2-crops/batch{n}/crops.csv", f"data/stage2-crops/batch{n}/batch{n}_key.csv"):
        copy_in(rel, REPRO)
    for f in sorted((ROOT / "data" / "Stage2-Labelling" / f"Batch-{n}").glob("*.csv")):
        copy_in(f.relative_to(ROOT).as_posix(), REPRO)
copy_in("data/stage2-crops/batch7/labels.csv", REPRO)
V2 = REPRO
single("batch3", REPRO / "data/Stage2-Labelling/Batch-3/key_private.csv")
for n in (4, 5, 6):
    single(f"batch{n}")
updates = REPRO / "data/stage2-crops/batch3/repeats.csv"
batch("batch1", "A", updates, "_a8")
batch("batch2", "B", updates, "_a8")
batch("batch2", "A", updates, "_a8")
STAND_IN = []
for n in (4, 5, 6):
    sheet = REPRO / f"data/Stage2-Labelling/Batch-{n}/labels_A_review.csv"
    if not sheet.exists():
        if not QUICK_CHECK:
            raise SystemExit(f"Batch {n}: labeller A's review (data/Stage2-Labelling/Batch-{n}/labels_A_review.csv) is not collected "
                             "yet; Stage 2 of this set (amendment A16) waits for it")
        first = pd.read_csv(REPRO / f"data/Stage2-Labelling/Batch-{n}/labels_A.csv", dtype=str).fillna("")
        pd.DataFrame({"label_id": first.label_id, "label": first.label, "comment": first.comment, "label_before": first.label,
                      "comment_before": first.comment}).to_csv(sheet, index=False)
        STAND_IN.append(n)
    review(f"batch{n}")
b7 = ROOT / "data/stage2-crops/batch7"
if (b7 / "labels_a16.csv").exists():
    for f in ("labels_a16.csv", "review_a16.json"):
        copy_in(f"data/stage2-crops/batch7/{f}", REPRO)
elif QUICK_CHECK:
    shutil.copy2(REPRO / "data/stage2-crops/batch7/labels.csv", REPRO / "data/stage2-crops/batch7/labels_a16.csv")
    n7 = len(pd.read_csv(REPRO / "data/stage2-crops/batch7/labels.csv"))
    (REPRO / "data/stage2-crops/batch7/review_a16.json").write_text(json.dumps(
        {"batch": "batch7", "part": "train", "n": n7, "saved": 0, "changed": 0, "kept": n7, "stand_in": True}), encoding="utf-8")
    STAND_IN.append(7)
else:
    raise SystemExit("Batch 7: labeller A's review is not collected yet (data/stage2-crops/batch7/labels_a16.csv); Stage 2 of this "
                     "set (amendment A16) waits for it")
if STAND_IN:
    print(f"QUICK CHECK: no review collected for batches {STAND_IN}; labeller A's first-round labels stand in for it, so the b17 "
          "made below is NOT the A16 training file")
'''),
    NB11["items"][5],
    NB11["items"][6],
    ("slice", "ops/tools/make_stage2_b17.py", ["main"], """
## 3. The training file b17 (amendment A16)

`combined` stacks the seven label files of A16. `check` refuses the file unless every patch appears once and its file exists, every
b16 patch is in b17 with its b16 split (set-aside becomes validation) and the only new patches are batch 7's, batches 1-6 follow the
quadrat split and batch 7 is all training, batches 1 and 3 carry exactly b16's labels and batch 2 differs only where its two labellers
disagreed, no patch comes from a Stage 2 test photo, and no photo has patches on both sides. `changes_vs_b16.csv` lists every b16
patch whose label, status or split differs. (`--pre-review`, not used here, is a code check from the first-round labels.)
"""),
    ("code", r'''
S2 = REPRO / "data" / "stage2-crops"
OUT = S2 / "b17"
PRE_OUT = REPRO / "b17_pre_review"
for rel in ("data/stage2-crops/a10_test_photos.csv", "data/stage2-crops/a11_train_photos.csv", "data/stage2-crops/test/part_b/crops.csv"):
    copy_in(rel, REPRO)
run_main(main)
'''),
    NB11["items"][7],
    ("code", r'''
orig = ROOT / "data" / "stage2-crops"
made = [f"batch{n}/{f}" for n in (3, 4, 5, 6) for f in ("labels.csv", "splits.csv")] + ["batch3/repeats.csv",
        "batch1/labels_refA_a8.csv", "batch2/labels_refB_a8.csv", "batch2/labels_refA_a8.csv"] + [f"b16/{p.name}" for p in sorted((S2 / "b16").glob("*.csv"))]
a16 = [f"batch{n}/{f}" for n in (4, 5, 6, 7) for f in ("labels_a16.csv", "review_a16.json")] + [f"b17/{p.name}" for p in sorted(OUT.glob("*.csv"))]
display(pd.concat([compare(S2 / f, orig / f) for f in made + [f for f in a16 if (orig / f).exists()]]).reset_index(drop=True))
not_yet = [f for f in a16 if not (orig / f).exists()]
if not_yet:
    print("not in the project yet (made once labeller A's review is collected):", ", ".join(not_yet))
fin = json.loads((RECORDS / "configs" / "final_stage2.json").read_text(encoding="utf-8"))
print("b16 fingerprint (Windows form) equals the one in the frozen Stage 2 settings:",
      windows_sha256(S2 / "b16" / "labels_consensus.csv") == fin["labels"]["labels_sha256"])
'''),
    ("md", "**b17 in numbers** (patches used, by part and class; patches per batch), what changed from b16, labeller A's review of "
           "batches 4-6, and the agreement of the two labellers in batches 1 and 2 (saved when their sheets were first read)."),
    ("code", r'''
b17 = pd.read_csv(OUT / "labels_consensus.csv")
used = b17[b17.status == "used"]
display(pd.crosstab(used.split, used.label, margins=True, margins_name="total")[["LC", "PB", "DC", "DCA", "OTHERS", "total"]])
display(pd.crosstab(b17.batch, b17.status, margins=True, margins_name="total"))
ch = pd.read_csv(OUT / "changes_vs_b16.csv")
print(f"b16 -> b17: {int((ch.split_b16 == 'holdout').sum())} set-aside patches are validation patches now; changed labels by batch: "
      f"{ch[ch.label_changed].groupby('batch').size().to_dict()}")
rows = []
for n in (4, 5, 6, 7):
    r = json.loads((S2 / f"batch{n}" / "review_a16.json").read_text(encoding="utf-8"))
    rows.append({"batch": n if n < 7 else "7 (training part)", "patches": r["n"], "labels saved": r["saved"], "of them changed": r["changed"],
                 "kept (not saved)": r["kept"], "stand-in (quick check)": n in STAND_IN})
display(pd.DataFrame(rows))
rows = []
for n in (1, 2):
    a = json.loads((ROOT / "data" / "stage2-crops" / f"batch{n}" / "agreement.json").read_text(encoding="utf-8"))
    rows.append({"batch": n, "patches labelled by both": a["n"], "same label": round(a["raw_agreement"], 3),
                 "kappa, 6 codes": round(a["kappa_6"], 3), "kappa, 4 health classes": round(a["kappa_health"], 3)})
pd.DataFrame(rows)
'''),
    ("md", """
## 4. From b17 to the final training file (amendments A16 S100, A17, A18, A19)

After A16 the training file changed four more times, each step decided by Rai and written down before its result
(`ops/configs/preregistration_stage2.json`, `ops/DEVIATIONS.md`):
- **S100** (adopted base): a patch whose stored crop has a long side under 100 pixels is not used (37 patches: 28 training, 9
  validation); `b17s100`.
- **A17**: Batch 8, a new blind labelling task of labeller A: 2,000 new training patches enriched for PB / DC / DCA, of which the 1,268
  labelled PB, DC or DCA are added, and the 300 training patches the A16 models found least clear, labelled again (the new label
  replaces the old one); `b18`.
- **A18**: the 732 Batch 8 patches labelled LC or OTHERS (kept apart as Batch 9) are added as well; `b19`.
- **A19**: labeller A reviewed 474 validation patches where the models disagreed with his label, seeing the models' answers (a
  model-assisted review, not a blind label): 171 changed class, 13 became UNSURE and are left out. Training rows are unchanged. The
  results are `b19_review20261107` and `validation_review20261107` (the 1,245 validation patches that score every Stage 2 decision).
- **Batch 9 corrections** (Rai, 2026-11-10): labeller A corrected 370 Batch 9 training patches
  (`data/correction/label_correction.csv`; 350 change class). Validation rows are unchanged. The result is `b20`, the training file
  of the final models.

`stage2_a20.py` does these steps from the current files of the project (Batch 8 and Batch 9 are kept apart since 2026-11-08).
"""),
    ("slice", "ops/tools/stage2_a20.py", ["label_chain"], """
`s100` marks the small patches, `b18` applies Batch 8 and the relabelled unclear patches, `b19` adds Batch 9, `review_table` and
`reviewed` apply labeller A's review to the validation rows only (refusing it unless every earlier label is the one he saw), and
`batch9_corrections` applies labeller A's Batch 9 corrections to training rows only, and `validation_key` keeps the validation
patches of b17s100. `label_chain` writes all seven files.
"""),
    ("code", r'''
for n in range(7, 10):
    copy_in(f"data/stage2-crops/batch{n}/crops.csv", REPRO)
for rel in ("data/stage2-crops/batch8/batch8_key.csv", "data/stage2-crops/batch9/batch9_key.csv",
            "data/Stage2-Labelling/Batch-8/labels_A.csv", "data/Stage2-Labelling/Batch-8U/labels_A.csv",
            "data/Stage2-Labelling/Batch-8U/key.csv", "data/Stage2-Labelling/Batch-9/labels_A.csv",
            "data/Stage2-Labelling/Review-Model-Disagreements/key.csv",
            "data/Stage2-Labelling/Review-Model-Disagreements/labels_A_model_assisted_review.csv",
            "data/correction/label_correction.csv"):
    copy_in(rel, REPRO)
V2, S2, PKG = REPRO, REPRO / "data" / "stage2-crops", REPRO / "data" / "Stage2-Labelling"
made = label_chain(REPRO, REPRO)
display(pd.concat([compare(p, ROOT / "data" / "stage2-crops" / rel) for rel, p in made.items()]).reset_index(drop=True))
'''),
    ("md", "**The final training file in numbers** (patches used, by part and class), and labeller A's review of the validation patches."),
    ("code", r'''
final = pd.read_csv(S2 / "b20" / "labels_consensus.csv")
used = final[final.status == "used"]
display(pd.crosstab(used.split, used.label, margins=True, margins_name="total")[["LC", "PB", "DC", "DCA", "OTHERS", "total"]])
display(pd.crosstab(final.batch, final.status, margins=True, margins_name="total"))
rev = review_table()
print(f"review of {len(rev)} validation patches: {int((rev.label == rev.label_before).sum())} confirmed, "
      f"{int(((rev.label != rev.label_before) & (rev.label != 'UNSURE')).sum())} changed class, {int((rev.label == 'UNSURE').sum())} UNSURE")
pd.crosstab(rev.label_before, rev.label, margins=True, margins_name="total")
'''),
])

U12 = dict(file="12_stage2_training.ipynb", items=[
    head("12 · Stage 2: the background masks and the six final models, trained from their starting weights", NB12_WHAT + """

**The final Stage 2 is Gray** (frozen by Rai on 2026-11-11, `final_stage2_gray_b20.json`). The filter sees the patch in its colours.
The health model sees a **background-gray** patch: SAM 2.1 (a segmentation model, `models/pretrained/sam2.1_b.pt`) draws the colony's
outline from the detector's box, the outline is cleaned, and every pixel outside it is turned gray, so the health model judges the
colony and not what lies around it. When SAM's outline covers less than 5% of the box, the whole patch stays in colour.
""", """
The six final runs are **trained again** from the ImageNet starting weights (`models/pretrained/resnet50-11ad3fa6.pth`) with the frozen
recipe and seeds 0, 1, 2, on the final training file (`b20`, notebook 11 of this set): 7,599 training patches for the
filter (6,703 coral patches for the health model) and the 1,245 reviewed validation patches deciding when training stops. Before
training, SAM draws one outline per patch (8,844 patches), and each patch is stored once as its exact 224-pixel model input, in colour
and background-gray (`cache/rgb`, `cache/gray`); training reads these, with the same random changes as always. After each run, the
model's outputs on the validation patches in the 8 versions are saved for notebook 13.

On Colab, where `reproduction/` is a link to Google Drive, the patches, outlines and stored inputs live on the local disk; the outlines
(`masks.zip`) and each finished run are copied to `reproduction/` at once, so a dropped session loses only the run in progress, and
running the notebook again skips what is done. This needs an NVIDIA GPU: the frozen runs took about 2.7 hours of training on
Colab's T4 with High-RAM (2026-11-11), plus about 40 minutes for the outlines. The new runs are compared with the frozen ones on the
same 1,245 validation patches (for information; the validation score of the best round is optimistic).
"""),
    setup("12_stage2_training"),
    *NB12["items"][2:4],
    ("slice", "ops/tools/stage2_a20.py", ["boxes_table", "sam_masks", "make_caches", "cached_labels", "use_png_caches", "d8_outputs"],
     """
## 3. The background outline and the stored model inputs

`boxes_table` lists every used training and validation patch with the detector's box inside the patch (SAM's prompt) and the file's
fingerprint. `sam_masks` draws each outline with `sam_outline` (the same call the final setup uses on a photo): SAM from the box,
`clean_outline` (small pieces dropped, small holes filled, widened), then `effective_mask` (under 5% of the box -> the whole patch).
`composite` keeps the colony in
colour and turns the rest gray, `letterbox` and `make_caches` store the exact 224-pixel inputs, `use_png_caches` makes the training
code read them, and `d8_outputs` gives a model's outputs in the 8 versions.
"""),
    ("md", """## Outlines, stored inputs and the six runs

Training reads the two tables of the A20 schema (`data/a20/labels_source.csv`, `data/a20/boxes.csv`, as used in the A20 runs). The
cell checks that `boxes.csv` gives the same patches, fingerprints and boxes as `boxes_table` computes from the patches themselves,
draws one SAM 2.1 outline per patch and cleans it (`OUTLINE`: pieces under 2% of the outline dropped, holes under 1% of the box
filled, widened by 2% of the box's long side; saved as `outline.json`; a resumed session must reuse the outlines recorded in
`masks.csv`), stores the 224 px inputs,
checks that they give exactly the model input of the original patch, writes `data/a20/rgb|gray/labels.csv` and trains the six runs."""),
    ("code", r'''
fin = json.loads((RECORDS / "configs" / "final_stage2_gray_b20.json").read_text(encoding="utf-8"))
LABELS = "data/stage2-crops/b20/labels_consensus.csv"
DEVICE = "0" if torch.cuda.is_available() else ("cpu" if QUICK_CHECK else None)
if DEVICE is None:
    raise SystemExit(GPU_NEEDED_TEXT)
src = need(OUT_ROOT / "11_stage2_labels" / LABELS, "11")
import tempfile
import zipfile
LOCAL = (ROOT / "reproduction").is_symlink() or os.environ.get("V2_LOCAL_TRAIN") == "1"
TRAIN = Path(tempfile.gettempdir()) / "v2_untrained_12" if LOCAL else REPRO
REPRO.mkdir(parents=True, exist_ok=True)   # resumable: keep masks.zip and finished runs; never fresh()
A20 = ROOT / "data" / "a20"
lab = pd.read_csv(A20 / "labels_source.csv")
boxes = pd.read_csv(A20 / "boxes.csv")
if QUICK_CHECK:
    print("QUICK CHECK: 120 training and 60 validation patches, one round on the processor; the numbers below mean nothing")
    u = lab[lab.status == "used"]
    lab = pd.concat([u[u.split == "train"].head(120), u[u.split == "val"].head(60)])
for n in range(1, 10):
    copy_in(f"data/stage2-crops/batch{n}/crops.csv", TRAIN)
    if not (TRAIN / f"data/stage2-crops/batch{n}/crops").exists():
        copy_in(f"data/stage2-crops/batch{n}/crops", TRAIN)
built = boxes_table(lab, TRAIN)
table = boxes.set_index("crop_id").loc[built.crop_id].reset_index()
for c in ("crop_dir", "split", "label", "cw", "ch", "source_sha256"):
    assert (table[c].astype(str).values == built[c].astype(str).values).all(), f"boxes.csv column {c} differs from the patches"
assert np.abs(table[["bx1", "by1", "bx2", "by2"]].values - built[["bx1", "by1", "bx2", "by2"]].values).max() < 1e-6, "boxes differ"
print(f"A20 schema: boxes.csv = these {len(table)} patches (same fingerprints and boxes)")
masks = TRAIN / "masks"
if (REPRO / "masks.zip").exists() and not masks.exists():
    masks.mkdir(parents=True)
    zipfile.ZipFile(REPRO / "masks.zip").extractall(masks)
weights_sam = ROOT / "models" / "pretrained" / "sam2.1_b.pt"
assert file_sha256(weights_sam) == fin["sam"]["sha256"], "SAM weights differ from the frozen setup"
OUTLINE = dict(drop_pieces_below=0.02, fill_holes_below=0.01, dilate_fraction=0.02, centre_point=False)   # V2-0339 (Rai)
assert OUTLINE == fin["sam"]["outline"], "outline cleaning differs from the frozen setup"
(REPRO / "outline.json").write_text(json.dumps(OUTLINE, indent=1), encoding="utf-8")
mrec = sam_masks(table, masks, weights_sam, DEVICE, TRAIN, outline=OUTLINE)
assert mrec.crop_id.tolist() == table.crop_id.tolist(), "one outline per patch"
if (REPRO / "masks.csv").exists():   # resumed session: the outlines must be the ones recorded before (Codex A20 check)
    old = pd.read_csv(REPRO / "masks.csv").set_index("crop_id").sha256
    same = old.reindex(mrec.crop_id).values == mrec.sha256.values
    assert same.all(), f"{int((~same).sum())} outlines differ from masks.csv"
if not (REPRO / "masks.zip").exists():
    with zipfile.ZipFile(REPRO / "masks.zip.partial", "w", zipfile.ZIP_DEFLATED) as z:
        for c in table.crop_id:
            z.write(masks / f"{c}.png", f"{c}.png")
    (REPRO / "masks.zip.partial").replace(REPRO / "masks.zip")
mrec.to_csv(REPRO / "masks.csv", index=False)
make_caches(table, masks, TRAIN / "cache", TRAIN)
checks = 0   # Codex A20 check: the stored 224 px inputs give exactly the tensors of the original patch (train and eval transforms)
for row in list(table.itertuples())[::max(1, len(table) // 12)]:
    with PILImage.open(TRAIN / row.crop_dir / f"{row.crop_id}.jpg") as im:
        original = im.convert("RGB")
    mask = np.asarray(PILImage.open(masks / f"{row.crop_id}.png").convert("L")) > 127
    for mode, image in (("rgb", original), ("gray", composite(original, mask))):
        with PILImage.open(TRAIN / "cache" / mode / f"{row.crop_id}.png") as cached:
            cached = cached.convert("RGB")
        for training in (False, True):
            for seed in range(3):
                torch.manual_seed(seed); a = train_stage2.transforms(training, 224)(image)
                torch.manual_seed(seed); b = train_stage2.transforms(training, 224)(cached)
                assert torch.equal(a, b), f"stored input of {row.crop_id} ({mode}) changes the model input"
                checks += 1
for mode in ("rgb", "gray"):   # Codex A20 layout: data/a20/<mode>/labels.csv
    d = TRAIN / "data" / "a20" / mode
    d.mkdir(parents=True, exist_ok=True)
    cached_labels(lab, f"cache/{mode}").to_csv(d / "labels.csv", index=False)
print(f"stored inputs: {checks} exact tensor comparisons passed")
use_png_caches(train_stage2)
if LOCAL:
    for done in sorted((REPRO / "runs" / "stage2").glob("*/run.json")):
        shutil.copytree(done.parent, TRAIN / "runs" / "stage2" / done.parent.name, dirs_exist_ok=True)
train_stage2.V2, train_stage2.RESULTS = TRAIN, TRAIN / "stage2_runs.csv"
val = lab[(lab.status == "used") & (lab.split == "val")].reset_index(drop=True)
dev = torch.device("cuda" if DEVICE != "cpu" else "cpu")
new, rows = [], []
for s in fin["seeds"]:
    for task, mode in (("filter", "rgb"), ("health", "gray")):
        r = train_stage2.run_one(task, TRAIN / "data" / "a20" / mode / "labels.csv", TRAIN / "unused", s["seed"], DEVICE, QUICK_CHECK)
        run_dir = Path(r["best_weights"]).parent
        if not (TRAIN / run_dir / "val_outputs.npz").exists():
            from torchvision.models import resnet50
            m = resnet50()
            m.fc = torch.nn.Linear(m.fc.in_features, 2 if task == "filter" else 4)
            m.load_state_dict(torch.load(TRAIN / r["best_weights"], map_location="cpu", weights_only=True))
            np.savez_compressed(TRAIN / run_dir / "val_outputs.npz", crop_ids=val.crop_id.to_numpy(dtype=str),
                                probabilities=d8_outputs(m.to(dev), val, TRAIN / "cache" / mode, dev))
        if LOCAL:
            shutil.copytree(TRAIN / run_dir, REPRO / run_dir, dirs_exist_ok=True)
        w = REPRO / r["best_weights"]
        o = json.loads((RECORDS / "results" / "stage2_runs" / s[f"{task}_run"] / "run.json").read_text(encoding="utf-8"))
        new.append({"model": task, "input": mode, "seed": s["seed"], "run": r["run_id"], "weights": w.relative_to(ROOT).as_posix(),
                    "weights_sha256": file_sha256(w), "val_outputs": (w.parent / "val_outputs.npz").relative_to(ROOT).as_posix()})
        rows.append({"model": task, "input": mode, "seed": s["seed"], "run": r["run_id"],
                     "training / validation patches": f"{r['n_train']} / {r['n_val']}", "frozen run": s[f"{task}_run"],
                     "frozen": f"{o['n_train']} / {o['n_val']}", "rounds run (frozen)": f"{r['epochs_run']} ({o['epochs_run']})",
                     "best round (frozen)": f"{r['best_epoch']} ({o['best_epoch']})", "validation score": r["val_metric"],
                     "new": r["val_selected_max"], "frozen score": o["val_selected_max"], "GPU": r["gpu"],
                     "minutes": round(r["seconds"] / 60, 1)})
(REPRO / "new_stage2_runs.json").write_text(json.dumps(new, indent=1), encoding="utf-8")
(REPRO / "comparison.json").write_text(json.dumps(
    [{"step": "12", "measure": f"{x['model']} model ({x['input']}) seed {x['seed']}: validation {x['validation score'].replace('_', ' ')} "
      "(best round, optimistic; the same 1,245 validation patches)", "original": x["frozen score"], "new": x["new"]} for x in rows],
    indent=1), encoding="utf-8")
print(f"outlines: {len(mrec)}, whole patch kept in colour (SAM outline < 5% of the box): {int(mrec.whole_crop.sum())}")
pd.DataFrame(rows)
'''.replace("GPU_NEEDED_TEXT", repr(GPU_NEEDED.format(hours="2 hours (4-6 hours on a T4)", n="outlines and the six")))),
    ("md", """
The frozen and the new health runs train on 6,703 patches (`b20`, with labeller A's Batch 9 corrections) with the same outline
cleaning. **Training curves**: new runs (solid), frozen runs (dashed). One patch in colour and background-gray below.
"""),
    ("code", r'''
fig, axs = plt.subplots(1, 2, figsize=(10, 3.6))
for ax, task, metric in ((axs[0], "filter", "balanced_acc"), (axs[1], "health", "macro_f1")):
    for s, color in zip(fin["seeds"], SERIES):
        n = next(x for x in new if x["seed"] == s["seed"] and x["model"] == task)
        h = pd.read_csv((ROOT / n["weights"]).parent / "history.csv")
        ho = pd.read_csv(RECORDS / "results" / "stage2_runs" / s[f"{task}_run"] / "history.csv")
        ax.plot(h.epoch, h[metric], color=color, marker="o", markersize=2, label=f"seed {s['seed']}, new")
        ax.plot(ho.epoch, ho[metric], "--", color=color, label=f"seed {s['seed']}, frozen")
    ax.set(title=f"{task} model", xlabel="round of training (epoch)", ylabel=f"validation {metric.replace('_', ' ')}")
    ax.legend(fontsize=7)
plt.tight_layout()
plt.show()
c = val.crop_id.iloc[0]
fig, axs = plt.subplots(1, 2, figsize=(6, 3))
for ax, mode in zip(axs, ("rgb", "gray")):
    ax.imshow(PILImage.open(TRAIN / "cache" / mode / f"{c}.png"))
    ax.set_title(f"{c}: {'colour (filter)' if mode == 'rgb' else 'background gray (health)'}", fontsize=8)
    ax.axis("off")
plt.show()
'''),
])

U13 = dict(file="13_stage2_final_setup.ipynb", items=[
    head("13 · Stage 2: the final Gray setup with the new models, and its filter threshold", """
The final Stage 2 averages the models: every patch is shown to the 3 filter models (in colour) and the 3 health models (background
gray) in **8 versions** (the 4 rotations by 90 degrees, each also mirrored), and the class probabilities are averaged over the 3 seeds x
8 versions. The **cascade** then decides: if the averaged probability of OTHERS reaches the **filter threshold**, the patch is OTHERS;
otherwise the health model's most likely class. The threshold rule was written beforehand: the smallest threshold that keeps **at least
95% of the coral patches** (LC, PB, DC, DCA) away from OTHERS, here on the 1,245 reviewed validation patches.

The frozen Gray setup (`final_stage2_gray_b20.json`) scores a macro-F1 of 0.7837 on these patches (threshold 0.662589). Gray was
chosen because the health model judges the colony, not its surroundings.
""", """
The new models' saved outputs (notebook 12 of this set) are averaged and the threshold is set by the same rule; the frozen models' saved
outputs (`notebooks/records/results/gray_runs/`) are scored the same way and must give the frozen threshold and score. Both scores are
optimistic (the models stopped training on these patches and the threshold is set on them). The new setup is written as
`final_stage2_gray_new.json` (the layout of `final_stage2_gray_b20.json`), which notebook 14 of this set uses. Runs on a processor in
seconds.
"""),
    setup("13_stage2_final_setup"),
    *NB13["items"][2:4],
    ("slice", "ops/tools/stage2_a12_a14.py", ["cascade"], "## 3. The cascade (threshold rule on the given patches, then the score)"),
    ("md", "## Doing it with the new and the frozen models"),
    ("code", r'''
fin = json.loads((RECORDS / "configs" / "final_stage2_gray_b20.json").read_text(encoding="utf-8"))
new = json.loads(need(OUT_ROOT / "12_stage2_training" / "new_stage2_runs.json", "12").read_text(encoding="utf-8"))
key = pd.read_csv(need(OUT_ROOT / "11_stage2_labels" / "data/stage2-crops/validation_review20261107/labels.csv", "11"))
key = key[key.status == "used"].set_index("crop_id", drop=False)
fresh(REPRO)


def outputs(path):
    z = np.load(path)
    return z["probabilities"].mean(1), z["crop_ids"].tolist()


def ensemble(paths):
    got = [outputs(p) for p in paths]
    assert all(ids == got[0][1] for _, ids in got), "the runs' outputs are on different patches"
    return np.mean([p for p, _ in got], 0), got[0][1]


def runs(task):
    return [ROOT / x["val_outputs"] for x in sorted(new, key=lambda x: x["seed"]) if x["model"] == task]


def frozen(task):
    return [RECORDS / "results" / "gray_runs" / s[f"{task}_run"] / "predictions.npz" for s in fin["seeds"]]


pf_n, ids_n = ensemble(runs("filter"))
ph_n, _ = ensemble(runs("health"))
pf_o, ids_o = ensemble(frozen("filter"))
ph_o, _ = ensemble(frozen("health"))
d_n, d_o = key.loc[ids_n].reset_index(drop=True), key.loc[ids_o].reset_index(drop=True)
print(f"validation patches: new {len(d_n)}, frozen {len(d_o)}" + (" (QUICK CHECK: the numbers below mean nothing)" if QUICK_CHECK else ""))
sc_n, t_n = cascade(pf_n, ph_n, d_n)
sc_o, t_o = cascade(pf_o, ph_o, d_o)
assert abs(t_o - fin["filter_threshold_p_others"]) < 1e-9, "the frozen outputs do not give the frozen threshold"
rows = [{"setup": name, "patches": len(d), "threshold": round(t, 6), "macro-F1": round(sc["macro_f1"], 4),
         **{f"F1 {c}": round(sc["f1"][c], 4) for c in ("LC", "PB", "DC", "DCA")},
         "coral patches thrown away": round(sc["coral_rejected"], 4), "OTHERS patches caught": round(sc["others_rejected"], 4)}
        for name, d, sc, t in (("frozen Gray (final_stage2_gray_b20.json)", d_o, sc_o, t_o), ("new Gray (this set)", d_n, sc_n, t_n))]
for task_seed in sorted({x["seed"] for x in new}):
    f = next(ROOT / x["val_outputs"] for x in new if x["seed"] == task_seed and x["model"] == "filter")
    h = next(ROOT / x["val_outputs"] for x in new if x["seed"] == task_seed and x["model"] == "health")
    pf_s, ids = outputs(f)
    sc_s, t_s = cascade(pf_s, outputs(h)[0], key.loc[ids].reset_index(drop=True))
    rows.append({"setup": f"new seed {task_seed} alone (8 versions)", "patches": len(ids), "threshold": round(t_s, 6),
                 "macro-F1": round(sc_s["macro_f1"], 4), **{f"F1 {c}": round(sc_s["f1"][c], 4) for c in ("LC", "PB", "DC", "DCA")},
                 "coral patches thrown away": round(sc_s["coral_rejected"], 4), "OTHERS patches caught": round(sc_s["others_rejected"], 4)})
seeds_new = []
for s in fin["seeds"]:
    f = next(x for x in new if x["seed"] == s["seed"] and x["model"] == "filter")
    h = next(x for x in new if x["seed"] == s["seed"] and x["model"] == "health")
    seeds_new.append({"seed": s["seed"], "filter_run": f["run"], "filter_weights": f["weights"], "filter_weights_sha256": f["weights_sha256"],
                      "health_run": h["run"], "health_weights": h["weights"], "health_weights_sha256": h["weights_sha256"]})
setup_new = {"_status": "Made by notebook 13 of final_workflow from the models trained again in its notebook 12. Not the frozen Stage 2 "
                        "(notebooks/records/configs/final_stage2_gray_b20.json); never scored on a test.",
             **{k: fin[k] for k in ("detector", "crop", "cascade", "filter_input", "health_input", "filter_threshold_rule", "sam")},
             "filter_threshold_p_others": t_n, "seeds": seeds_new, "val_macro_f1_optimistic": round(sc_n["macro_f1"], 4), "n_val": len(d_n)}
outline_file = OUT_ROOT / "12_stage2_training" / "outline.json"           # the outline cleaning notebook 12 trained with (V2-0339)
if outline_file.exists():
    assert json.loads(outline_file.read_text(encoding="utf-8")) == fin["sam"]["outline"], "notebook 12 used another outline cleaning"
(REPRO / "final_stage2_gray_new.json").write_text(json.dumps(setup_new, indent=1), encoding="utf-8")
(REPRO / "comparison.json").write_text(json.dumps(
    [{"step": "13", "measure": "Stage 2 Gray: filter threshold (1,245 reviewed validation patches)", "original": round(t_o, 6), "new": round(t_n, 6)},
     {"step": "13", "measure": "Stage 2 Gray: macro-F1 on the 1,245 reviewed validation patches (optimistic)",
      "original": round(sc_o["macro_f1"], 4), "new": round(sc_n["macro_f1"], 4)}], indent=1), encoding="utf-8")
pd.DataFrame(rows)
'''),
    ("md", "The frozen row must show threshold 0.662589 and macro-F1 0.7837. The new setup's score shows that the Gray workflow "
           "trains again to the same level; it is not a claim (the threshold and the training stop used these patches)."),
])

U14 = dict(file="14_stage2_test.ipynb", items=[
    head("14 · The whole pipeline with the new models, and the comparison with the frozen ones", """
This notebook puts together the models of this set: **E3x combined** (the 3 seeds of the detector chosen by amendment A8, combined into
one, notebooks 07-08; the adopted detector) finds the colonies on a photo; each box is cut exactly like the training patches; the **RGB
filter** decides CORAL or OTHERS; **SAM 2.1** draws the colony's outline and the **background-gray health model** gives LC / PB / DC /
DCA (notebooks 12-13; the layout of the frozen Gray Stage 2, `final_stage2_gray_b20.json`). The same code runs the frozen pipeline on
any folder of photos: `ops/tools/stage2_a20.py --photos <folder> --out <colonies.csv>`.

**No test is run here.** The test results of the frozen setup are in `old_workflow` notebook 14. The comparison below is on
validation data only.
""", """
The whole pipeline runs on a validation photo of batch 1 with about 15 colonies (never a test photo). The comparison table collects what
notebooks 07, 08, 12 and 13 of this set measured.
"""),
    setup("14_stage2_test"),
    ("slice", "ops/tools/combined_detector.py", ["CombinedDetector"], """
## 0. The detector: E3x combined

`CombinedDetector` loads the 3 seeds named in a settings file (checking each model file's fingerprint), runs each on the whole photo
exactly as it was scored, combines their boxes with `combine` (notebook 08) and keeps the groups at or above the settings' threshold.
Here the settings are the ones notebook 08 of this set wrote for its own 3 seeds (`final_detector_e3x_combined_new.json`).
"""),
    ("slice", "ops/tools/stage2_a20.py", ["GrayStage2"], """
## 1. The Gray Stage 2 on one photo

`GrayStage2` loads the 3 filter and 3 health models and SAM named in a settings file (checking every fingerprint). For each box,
`colony_crop` cuts the patch exactly like the training patches (box + 10%, JPEG quality 95) with the box inside it; SAM draws the
outline; the filter sees the colour patch and the health model the background-gray patch, each averaged over 3 seeds x 8 versions
(`d8_mean`); the cascade applies the threshold. Each box is drawn in the colour of its answer.
"""),
    ("code", r'''
det_file = need(OUT_ROOT / "08_detector_thresholds" / "final_detector_e3x_combined_new.json", "08")
s2_file = need(OUT_ROOT / "13_stage2_final_setup" / "final_stage2_gray_new.json", "13")
c1 = pd.read_csv(ROOT / "data" / "stage2-crops" / "batch1" / "crops.csv")
qs = make_stage2_crops.quadrat_splits()
n_boxes = c1[c1.quadrat_key.isin(set(qs.loc[qs.split == "val", "quadrat_key"]))].groupby("image").size()
photo = (n_boxes - 15).abs().sort_values(kind="stable").index[0]
found = CombinedDetector(det_file).photo(make_stage2_crops.LIB / photo)
boxes = [list(map(float, b)) for b in found["boxes"]]
if QUICK_CHECK:
    boxes = boxes[:3]
    print("QUICK CHECK: 3 colonies only")
import torch
im = PILImage.open(make_stage2_crops.LIB / photo).convert("RGB")
s2 = GrayStage2(s2_file, "cuda" if torch.cuda.is_available() else "cpu", ROOT)
answers = s2.classify(im, boxes)
classes = HEALTH + ["OTHERS"]
colours = dict(zip(classes, ["#1baf7a", "#e3b505", "#8a8984", "#7a4fd6", "#2a78d6"]))
fig, ax = plt.subplots(figsize=(7, 7))
ax.imshow(im)
ax.axis("off")
for a in answers:
    ax.add_patch(plt.Rectangle((a["x1"], a["y1"]), a["x2"] - a["x1"], a["y2"] - a["y1"], fill=False, edgecolor=colours[a["label"]],
                               linewidth=1.8))
ax.legend(handles=[plt.Line2D([], [], color=colours[c], linewidth=3, label=c) for c in classes], loc="lower right", frameon=True)
ax.set_title(f"{photo}: {len(boxes)} colonies found by E3x combined of this set ({n_boxes[photo]} by the original detector, D3x seed 0)")
plt.show()
pd.DataFrame(answers, columns=["label", "p_others", "p_LC", "p_PB", "p_DC", "p_DCA", "mask_fraction_of_crop", "mask_fallback"]).round(3)
'''),
    ("md", """
## 2. The new models against the frozen ones

What notebooks 07, 08, 12 and 13 of this set measured, beside the frozen models' values: the quadrat validation pictures (07) and
det_val30 (08), where the new detector (E3x) is set beside the frozen one (D3x), and the Stage 2 validation patches (12, best round,
optimistic; 13, the final Gray setup on the 1,245 reviewed validation patches, optimistic), where each new model is set beside its
frozen one. For comparison, the three seeds of the frozen detector differ from each other by up to 0.033 in recall on the 10 det_val
photos: differences of that size are what chance alone gives. The frozen models stay the ones that are reported.
"""),
    ("code", r'''
comp = pd.concat([pd.DataFrame(json.loads(need(OUT_ROOT / step / "comparison.json", step[:2]).read_text(encoding="utf-8")))
                  for step in ("07_detector_training", "08_detector_thresholds", "12_stage2_training", "13_stage2_final_setup")],
                 ignore_index=True)
comp["new minus original"] = (pd.to_numeric(comp["new"], errors="coerce") - pd.to_numeric(comp["original"], errors="coerce")).round(4)
pd.set_option("display.max_rows", 100)
comp
'''),
    ("md", "The Stage 2 rows are on the very patches that stopped training and set the threshold, for the new and the frozen models "
           "alike, so they show that the workflow trains again to the same level, not that one setup is better."),
])

NB07["imports"] = []
NB12["imports"] = []
NB10["imports"] = ["make_stage2_crops"]
NB14["imports"] = ["make_stage2_crops"]
U10["imports"] = ["make_stage2_crops"]
U12["imports"] = ["train_stage2"]
U14["imports"] = ["make_stage2_crops"]
SETS = {
    "old_workflow": [NB01, NB02, NB03, NB04, NB05, NB06, NB07, NB08, NB09, NB10, NB11, NB12, NB13, NB14, NB00],
    "final_workflow": [NB01, NB02, NB03, NB04, U05, U06, U07, U08, NB09, U10, U11, U12, U13, U14, U00],
}
NOTEBOOKS = [spec for specs in SETS.values() for spec in specs]

# =====================================================================================================================================
LIBS_MD = """
**Shared code files.** The code in this notebook imports {n} shared code file(s): {names}. Copies of them sit in the notebooks folder
(`notebooks/lib/` for files from `ops/tools/`, `notebooks/` for files from `ops/`), identical to the working files (checked in notebook
`00_index`). The next cell makes this notebook import those copies; the last cell lists what it imported.
"""

LIBS_CODE = """
import sys

sys.dont_write_bytecode = True
sys.path[:0] = [str(ROOT / "notebooks" / "lib"), str(ROOT / "notebooks")]
{imports}
"""

IMPORTED_CODE = r'''
loaded = {n: Path(m.__file__).resolve() for n, m in list(sys.modules.items())
          if n not in ("__main__", "__mp_main__") and isinstance(getattr(m, "__file__", None), str) and Path(m.__file__).is_absolute()
          and Path(m.__file__).resolve().is_relative_to(ROOT) and "site-packages" not in Path(m.__file__).parts}
used = pd.DataFrame([{"module": n, "file": p.relative_to(ROOT).as_posix()} for n, p in sorted(loaded.items())])
print("all imported from the notebooks folder:", all(f.startswith("notebooks/") for f in used.file))
used
'''

README_HEAD = """# Process notebooks: the adopted workflow, step by step

This folder holds **only the workflow that produced the final results** of Pipeline-V2, one notebook per step (`01` to `14`), plus
`00_index` (overview and code checks), in **two sets**:

| Set | Models | GPU |
|---|---|---|
| `old_workflow/` | the trained models saved in `runs/` (the frozen, tested ones); every step is done again and checked against the original files | not needed |
| `final_workflow/` | trained again from their starting weights (`models/pretrained/`) with the frozen recipes and seeds; the detector also learns from 50 new boxed CoralNet photos and is chosen on 30 validation photos (amendment A8); every later step uses the new models, which are compared with the original ones on validation data | notebooks 07, 12 and 13 (Colab L4, about 3-3.5 hours) |

Options that were tried and not adopted are documented in the project log, not here.

## Running them

- **`ENVIRONMENT.md`** gives the exact setup (verified on a fresh virtual environment), the run commands, what "the same result" means,
  the expected differences on other systems, and how to run the GPU steps of `final_workflow` on Colab.
- Put `notebooks/`, `data/`, `runs/` and `models/` side by side in one folder. Install Python 3.12 and the packages in
  `requirements.txt` (`pip install --no-deps -r requirements.txt`). Run the notebooks of a set from inside its folder
  (`notebooks/old_workflow/` or `notebooks/final_workflow/`), in order.
- Each notebook **does its step again** and writes what it makes to `reproduction/<set>/<notebook>/` (next to `notebooks/`); the last
  cells compare the new files with the originals. Nothing in `data/`, `runs/`, `models/` or `records/` is changed. `reproduction/` can
  be deleted at any time.
- No notebook runs a test: `old_workflow` notebook 08 shows the saved detector test result, and notebook 14 recomputes the Stage 2
  test scores from the saved test predictions. The new models of `final_workflow` are compared on validation data only; if amendment
  A8 chooses the new detector, its single test (with the project owner's approval phrase) is a separate step outside the notebooks.

## What is in this folder

- `old_workflow/`: the notebooks, saved with their outputs.
- `final_workflow/`: the notebooks, saved without outputs (they need a GPU for notebooks 07, 12 and 13; `00_index` of the set explains
  the order and where each one runs).
- `records/`: the frozen settings (`configs/`) and the saved results the notebooks need (`results/`): the detector and Stage 2 run
  records and training histories of the final models, the det_val predictions on the processor, the detector test result, the Stage 2
  test predictions and result, and the six Stage 2 models' outputs on the validation and set-aside patches.
- `lib/` and the two `.py` files in this folder: copies of the project's code files that the notebooks show or import (table below),
  shared by both sets. Each copy sits at the same depth below the project folder as its original (`ops/tools/x.py` ->
  `notebooks/lib/x.py`, `ops/x.py` -> `notebooks/x.py`), so it finds the project's data exactly like the original. They are identical
  to the working files (checked in `00_index`) and are refreshed whenever the notebooks are rebuilt; do not edit them here.
- `requirements.txt`: the package versions. `ENVIRONMENT.md`: setup and running.

`runs/` holds every training run of the project; `old_workflow` uses the nine named in `records/configs/` (3 detector runs, 3 filter
runs, 3 health runs). `data/` likewise holds more than this workflow uses; each notebook names the folders it reads.

## The code files

The step numbers are the same in both sets.

| File | What it does | Code shown in | Imported by |
|---|---|---|---|
"""

REQUIREMENTS = """# Exact copy of the Python environment that made the original files on the project laptop (Lenovo ThinkPad T480, Windows 11,
# Python 3.12.0). Install into a NEW virtual environment (see ENVIRONMENT.md):
#     python -m pip install --no-deps -r requirements.txt
# --no-deps keeps exactly these versions; in particular only the "headless" OpenCV below (Ultralytics would otherwise add a second
# OpenCV package). torch and torchvision come from the PyTorch package index for CUDA 13.0 (next line); they also run on a computer
# without a usable GPU.
--extra-index-url https://download.pytorch.org/whl/cu130
"""

ENVIRONMENT_MD = """# Running the process notebooks on another computer

Read this first (also meant for Claude Code on that computer). The notebooks in this folder re-run the adopted workflow of
Pipeline-V2 step by step, in two sets: `old_workflow/` uses the saved trained models and checks every step against the original
files; `final_workflow/` trains the models again from their starting weights and runs every later step with the new models. This
page says what to install, how to run them, what "the same result" means, which differences are expected, and how to run the GPU
steps of `final_workflow` on Colab.

## 1. What to copy

Put these four folders side by side in one folder (any drive; a short path without special characters, for example `C:\\Thesis`:
Windows refuses file paths longer than 260 characters, the longest path inside these folders is 111 characters, and the verified run
used a folder path of 132 characters, so keep the folder's own path under about 140 characters):

| Folder | Size | Holds |
|---|---|---|
| `notebooks/` | small | the two sets of notebooks, `records/` (frozen settings and saved results), code copies, this file |
| `data/` | 12.5 GB (as Windows reports it), without `data/_archive` | photos, the researchers' boxes and labels, the prepared datasets |
| `runs/` | 0.8 GB, without `runs/_archive` | the adopted trained models (3 detector runs, 6 Stage 2 runs) with their training records |
| `models/` | about 0.2 GB | the pretrained starting weights |

The notebooks write everything they make to `reproduction/` next to these folders (created automatically; it can be deleted at any
time): a full run of `old_workflow` writes about 3.7 GB, `final_workflow` a little more (its new models and the copies it trains
from). Nothing in `data/`, `runs/`, `models/` or `notebooks/records/` is ever changed. In all, the computer needs about 28 GB free:
about 14 GB for the four folders, about 4 GB for the virtual environment (section 2) and up to 10 GB for `reproduction/`.

Copying 14 GB with Explorer can stop half-way without saying which files are missing; `robocopy` resumes and keeps a log (exit codes
0-7 mean success; 8 or more means some files were not copied). From PowerShell, with `E:` standing for the SSD's drive letter:

```powershell
foreach ($f in 'notebooks', 'data', 'runs', 'models') {
    robocopy "E:\\Documents\\Thesis\\Pipeline-V2\\$f" "C:\\Thesis\\$f" /E /XD _archive /R:2 /W:5 /NP /LOG+:C:\\Thesis\\copy.log
}
```

`/XD _archive` leaves out `data/_archive` (7.1 GB) and `runs/_archive` (6.9 GB): the data folders and trained models of options
that were tried and not adopted, and of early pilots, which no notebook reads (each `README.md` lists them).

A file that is missing or damaged after the copy does not change a result silently: the comparison that uses it reports it as
different or missing, and the saved models are checked against their frozen fingerprints (`old_workflow` notebooks 07, 08, 10 and 12).

`data/` also holds the test material (the det_test boxes, the boxes of the 10 new test photos of amendment A8 and the Stage 2 test
labels); it keeps the folder complete. No notebook scores it: notebook 05 reads the two boxing exports, which also contain the det_test
boxes, and keeps only the det_val boxes (in `final_workflow` it also copies the new test photos' boxes into their place,
`labels/A_test2`, without looking at them); notebook 10 cuts the Part B test images again, without their labels; `old_workflow`
notebook 14 reads only the saved test predictions. Do not upload the whole `data/` folder to Google Drive (project rule on test material); section 5 lists what Colab needs.

## 2. The computer the results were made on, and the verified setup

- Original files: the project laptop, a **Lenovo ThinkPad T480, Windows 11, Python 3.12.0**, processor only (its MX150 graphics chip is
  not used: the installed torch build needs a newer GPU).
- **Verified**: on that laptop, a NEW virtual environment made only from `requirements.txt`, in a folder that held only `notebooks/`,
  `data/`, `runs/` and `models/` (no other project files), ran all notebooks of `old_workflow` with the results described in section
  4: all 15 ran without an error, and every comparison came out identical. `final_workflow` was checked on the same laptop with the
  quick check (section 3); its GPU steps have not been run yet.

Setup on Windows (PowerShell), from the folder that holds `notebooks/`:

```powershell
py -3.12 -m venv .venv                       # Python 3.12 from python.org; 3.12.0 was used
.venv\\Scripts\\python.exe -m pip install --no-deps -r notebooks\\requirements.txt
```

- `--no-deps` matters: it installs exactly the listed versions (the list is complete) and nothing else.
- The download is about 2 GB (torch is most of it). A warning about `cudaGetDeviceCount` or an old GPU is harmless: everything runs
  on the processor.

## 3. Running the notebooks

**`old_workflow`**: run them **in order, 01 to 14, then 00** (each can also run alone). Either open them in VS Code (Jupyter
extension, kernel = the `.venv` above) and *Run All*, or run them without opening them:

```powershell
cd notebooks\\old_workflow
..\\..\\.venv\\Scripts\\jupyter-execute.exe --inplace --timeout=-1 01_downloads.ipynb
```

The working folder must be the set's folder (the notebooks find the project folder two levels up; started from anywhere else,
the first cell stops with a message). VS Code does this by default; if notebooks stop there, set `jupyter.notebookFileRoot` back to
`${fileDirname}`. Times on the T480 (processor), in
minutes: 01: 0.8 · 02: 0.7 (about 3 with the outside reference folders) · 03: 3.1 · 04: 2.9 · 05: 0.7 · 06: 0.3 · 07: 0.1 · 08: 1.4 ·
09: 0.1 · 10: 12.5 · 11: 0.2 · 12: 0.5 · 13: 0.4 · 14: 18.5 · 00: 0.2; about 42 minutes in all. The slowest are 10 (cuts about 6,700
patches again) and 14 (2,000 resamples of the test scores).

**`final_workflow`**: in order, 01 to 14, then 00, each one after the earlier ones of the set (they use what those made). 07, 12 and
13 run on Colab (section 5); the others on the T480, as above, from `notebooks\\final_workflow`. On a computer without a GPU, 07 and 12
stop with a message.

**Quick check of `final_workflow`** (recommended before the Colab run, on the T480): with `V2_QUICK_CHECK=1`, notebooks 07 and 12
train one round on a handful of pictures and patches on the processor and 13 uses only a few patches, so every cell is checked in
minutes (about 35 minutes for the whole set, most of it notebook 10). Its numbers mean nothing; it writes to
`reproduction/final_workflow_quick_check/`. Run it without `--inplace`, so the notebooks stay clean:

```powershell
cd notebooks\\final_workflow
$env:V2_QUICK_CHECK = "1"
foreach ($n in '01','02','03','04','05','06','07','08','09','10','11','12','13','14','00') {
    ..\\..\\.venv\\Scripts\\jupyter-execute.exe --timeout=-1 (Get-ChildItem "${n}_*.ipynb").Name
}
Remove-Item Env:V2_QUICK_CHECK
```

## 4. What "the same result" means

Each notebook ends with comparisons. On the T480 with this setup every comparison of `old_workflow` is exact:

- files made again are **identical** to the originals (SHA-256 fingerprints), apart from the noted exceptions (label caches `*.cache`
  that the detector software writes during training are not compared; files the researchers filled in by hand are compared only in the
  columns the scripts write);
- run identities, model fingerprints, thresholds and scores equal the frozen ones (`notebooks/records/configs/`).

Expected differences elsewhere, all explained in the notebooks:

| Where | What differs | Why it does not matter |
|---|---|---|
| Linux (for example Colab) | text files (CSV, JSON, YAML, TXT) end their lines differently; paths in `data/detector/manifest.csv` use `/` | `compare` reports *same text, other line endings*; fingerprints are checked in their Windows form |
| another processor type | detector confidences may differ in the last digits (notebook 08 shows the largest difference) | thresholds and scores are compared with the frozen ones |
| `final_workflow` | GPU training is not bit-for-bit repeatable, so the new models, their thresholds and their scores differ a little from the original ones | they are compared with the original models on validation data (`final_workflow/14` collects the comparison); the original models stay the frozen, tested ones |

The data steps of `final_workflow` (01-06, 09-11) do the same as in `old_workflow` (05 and 06 also make the For_Boxing files and
set E of amendment A8; 11 also makes b17 of A16 and the later label files up to `b20`), so their comparisons are exact too.

## 5. The GPU steps of `final_workflow` on Colab (NVIDIA L4 until 2026-11-08; T4 High-RAM since 2026-11-09)

**Notebook 12 on the T4 (V2-0318):** in the project, `ops/tools/pack_untrained_colab.py --step 12 --drive "G:\My Drive\Thesis" --apply`
writes `V2-Colab/v2_t4_a21/` (zip, the b20 file of notebook 11, MANIFEST.json and `V2_T4_session_colab.ipynb`). Open that notebook
in Colab (T4 GPU, High-RAM), run its one cell and keep the tab open: it checks the zip, runs notebook 12 (saving the executed copy to
`executed/` after every cell), writes `SESSION_STATUS.json`, and ends the runtime itself when it finishes or fails. The steps below are
the general recipe (written for the L4).

Order: 01-06 on the T480, **07 on Colab** (about 2-2.5 hours), 08-11 on the T480 (08 about 10 minutes), **12 on Colab** (SAM outlines
and the six Gray runs, about 2 hours), 13, 14 and 00 on the T480 (14 is slow on a processor, about 20 s per colony): about 4-4.5
GPU-hours in all.

1. **On the T480, zip what Colab needs**, keeping the paths below the project folder. Leave out `notebooks/old_workflow/`,
   `notebooks/records/results/stage2_test/` and `notebooks/records/results/det_test/`: the saved Stage 2 test predictions hold the test
   labels, and no Colab step needs them (in the project, `ops/tools/pack_untrained_colab.py` makes the zip for 07 this way):
   - for 07: `notebooks/`, `models/`, `data/detector`, `data/detector-tint`, `data/detector-armC`, `data/detector-armD`,
     `data/detector-armE` and `data/detector-armE3x` (about 1.3 GB, without the `*.cache` files);
   - for 12: `notebooks/` (without `notebooks/records/results/stage2_test/`), `models/` (with `sam2.1_b.pt`),
     `data/stage2-crops/batch1` ... `batch9` (`crops/` and `crops.csv` of each) and, from notebook 11 of this set,
     `reproduction/final_workflow/11_stage2_labels/data/stage2-crops/b20/` (about 1.5 GB).

   Put the zip on Google Drive.
2. **In Colab** (Runtime > Change runtime type > L4 GPU), upload the notebook (`File > Upload notebook`, from
   `notebooks/final_workflow/`) and add one cell at the top (the zip and folder names are examples):

   ```python
   from google.colab import drive
   drive.mount("/content/drive")
   !unzip -q -n /content/drive/MyDrive/v2_untrained_07.zip -d /content/v2
   !mkdir -p /content/drive/MyDrive/v2_untrained/reproduction
   !ln -sfn /content/drive/MyDrive/v2_untrained/reproduction /content/v2/reproduction
   !pip install --no-deps ultralytics==8.4.173 ultralytics-thop==2.2.2
   import os
   os.environ["THESIS_WORKERS"] = str(min(8, os.cpu_count()))   # 8 data loader workers, as the original training runs
   os.environ["THESIS_MACHINE"] = "colab_l4"
   %cd /content/v2/notebooks/final_workflow
   ```

   Then run all cells. The link puts `reproduction/` on Google Drive, so a dropped session loses nothing: run the notebook again and
   07 continues each run from its last saved round, 12 keeps the outlines (`masks.zip`) and skips the runs that finished. Use Colab's own torch (the original training runs
   used **Python 3.13.15, torch 2.11.0+cu130, torchvision 0.26.0+cu130, Ultralytics 8.4.173** on Colab); `--no-deps` keeps Ultralytics
   from changing it.
3. **Bring the results back** into `reproduction/final_workflow/` on the T480: after 07, the folder `07_detector_training`; after 12,
   `12_stage2_training` (its `data/` copy of the patches can be left out). Save the executed
   notebooks (`File > Download`) into `notebooks/final_workflow/` to keep their outputs.

## 6. Rules that come with these notebooks

- The two tests were run **once**: no notebook runs them, and the new models of `final_workflow` are not scored on them in the
  notebooks. The only exception is amendment A8's single detector test (the 20 det_test photos and the 10 new test photos), which is
  run once, outside the notebooks, only after the A8 detector is frozen and the project owner types the approval phrase.
  `old_workflow` notebook 08 only shows the saved detector test result; notebook 14 recomputes the Stage 2 test scores from the
  saved predictions. Do not open the det_test boxes (`data/Detector-Boxing/eval/det_test_gt.json`, `labels/A`, `labels/B` beyond
  det_val), the new test boxes (`data/Detector-Boxing/labels/A_test2`) or the Stage 2 test labels for anything else.
- The notebooks show the working code; the copies in `notebooks/lib/` and `notebooks/*.py` must not be edited (`00_index` checks
  them). If code must change, it changes in the project's `ops/` folder and the notebooks are rebuilt there
  (`ops/tools/build_process_notebooks.py`).
- Write only into `reproduction/`.
"""

# notebooks/README.md: one row per code file copied into the notebooks folder
LIB_DOCS = {
    "stage2_a20": "The adopted Stage 2 after A16 (final Gray setup): the label steps S100, A17 (Batch 8), A18 (Batch 9) and A19 (labeller A's review) on the current files; the SAM 2.1 outlines, background-gray inputs and stored model inputs of A20; the Gray Stage 2 on a photo (`GrayStage2`) and the whole pipeline on a folder of photos.",
    "v2common": "Shared basics: finds the project folder on any drive letter; reads the list of inputs from outside the project "
                "(`data/external/external_inputs.json`); file fingerprints (SHA-256); comparable class names; recognises the same picture "
                "twice by its original file name or by a 64-bit look-alike code (difference hash, also for flipped and rotated copies); "
                "joins copies into groups; stops long writes if Windows reports disk errors.",
    "download_roboflow": "Downloads a dataset version from Roboflow (the access key is asked for at run time, never stored), unpacks it "
                         "safely and writes the download record.",
    "prepare_detector_data": "Builds the detector dataset from the two downloads: labels by class name, box cleaning, one class "
                             "*coral*, copies and near-duplicates, the 80/10/10 split by group, the CoralNet look-alike check, integrity "
                             "checks, report.",
    "crop_coralnet": "The square crop of the CoralNet photos (top 10% removed, centred square), keeping every metadata tag; logs every "
                     "crop.",
    "organize_coralnet": "Files the CoralNet photos as `<Site>/<Depth>/<YYYY-MM>/<Transect>/<photo>` from the survey metadata.",
    "jpeg_meta": "Saves an edited picture as a JPEG with the original's metadata and compression settings, and checks the metadata.",
    "build_tint_augmented": "Makes one CoralNet-coloured copy of every Roboflow training picture (colour transfer in LAB) and the "
                            "training list with the copies.",
    "build_boxing_v2": "Builds the 80-photo boxing package for the researchers from the square-cropped CoralNet photos.",
    "make_box_today": "Copies the det_test and det_val photos into one folder per boxer (the first hand-over).",
    "make_box_training": "Copies the 50 det_train photos into one folder per boxer.",
    "make_box_training2": "Selects and copies the 50 extra training photos (batch 6) for the boxers.",
    "eval_coralnet": "Scores the detector against the researchers' boxes: reads the boxes (det_test only with the approval phrase), runs "
                     "the detector, matches boxes (IoU >= 0.5), recall, precision, F1, AP50, best-F1 threshold, resampled 95% ranges.",
    "build_arm_c": "Training set C: the 50 det_train photos with the researchers' boxes, converted to the detector's format, with checks.",
    "build_arm_d": "Training set D (the 50 batch-6 photos) and the final training list D3x.",
    "make_for_boxing": "Selects and copies the 80 new CoralNet photos of amendment A8 (`data/For_Boxing`: 50 training, 20 validation, "
                       "10 test) for the boxers.",
    "for_boxing_labels": "Amendment A8: the hand-over folder for the two photos Hestia did not box; copies the researchers' boxes of the "
                         "new photos, checked and split by role, next to the earlier exports; joins the 30 det_val photos (det_val30).",
    "build_arm_e": "Amendment A8: training set E (the 50 new training photos) and the training list E3x.",
    "detector_a8": "Amendment A8: runs the detector on det_val30 (photos in two folders) and applies the rule that chooses between the "
                   "new and the frozen detector.",
    "combined_detector": "E3x combined (the adopted A8 detector claim): combines the 3 detector seeds into one (groups at IoU 0.50, score = "
                         "highest confidence x detectors / 3, all 3 must agree) and picks its threshold (highest recall with precision "
                         ">= 0.67 on det_val30).",
    "train_detector": "Trains the YOLOv8 detector with a recipe and a seed; works out the run identity; resumes interrupted runs; writes "
                      "the run record.",
    "make_stage2_crops": "The start of Stage 2: the photo pool, the train/validation split by quadrat, the frozen detector with its "
                         "exact settings and threshold, and the crop rule (box + 10%).",
    "exif_crop": "Saves a patch or a labeller's view with the photo's metadata (size tags updated, origin noted) and checks every tag.",
    "make_stage2_batch": "Builds labelling batch 1 and saves each patch with its labeller view.",
    "make_stage2_batch2": "The design of labelling batches 2-6 (random half and enriched half); shown, not run.",
    "run_stage2_test": "The single Stage 2 test and its scoring, plus the shared Stage 2 tools: loading a model, cutting a patch like "
                       "the training patches, the 8 rotations/flips, the cascade, macro-F1 and per-class scores.",
    "train_stage2": "Trains the Stage 2 filter and health models (ResNet50) and defines how a patch is prepared for them.",
    "stage2_labels": "Turns the researchers' label sheets into label files: codes, reference labeller, newer labels, status, split by "
                     "quadrat, agreement (Cohen's kappa); and labeller A's review of batches 4-6 (amendment A16).",
    "make_stage2_b16": "Builds the final Stage 2 training file b16 (batches 1-6) with its set-aside part, and checks it.",
    "make_stage2_b17": "Amendment A16: builds the training file b17 of the Stage 2 redo (batches 1-7, labeller A's labels and review, no "
                       "set-aside part) and checks it against b16.",
    "stage2_select": "The filter-threshold rule: the smallest threshold that keeps at least 95% of the coral patches.",
    "stage2_a12_a14": "Scores the Stage 2 cascade on validation patches from stored model outputs: loading patches, model outputs under "
                      "the 8 rotations/flips (cached), the cascade with the threshold rule.",
    "stage2_val_compare": "Finds the training runs that belong to a label file (`runs_for`); imported only because "
                          "`stage2_a12_a14.py` imports it, not called by the notebooks.",
}
