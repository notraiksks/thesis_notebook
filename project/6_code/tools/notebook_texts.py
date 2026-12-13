"""notebook_texts.py -- the text and results cells of the evidence notebooks (used by build_notebooks.py; a working tool, not evidence)."""

SETUP = r'''
import hashlib
import json
import warnings
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from IPython.display import Image as IPyImage, Markdown, display
from PIL import Image as PILImage

warnings.filterwarnings("ignore", message=".*cudaGetDeviceCount.*")
ROOT = Path.cwd().parent
SERIES = ["#2a78d6", "#eb6834", "#1baf7a"]
pd.set_option("display.max_columns", 40, "display.width", 200, "display.max_colwidth", 120, "styler.format.precision", 4)
plt.rcParams.update({"figure.dpi": 110, "figure.facecolor": "#fcfcfb", "axes.facecolor": "#fcfcfb", "axes.edgecolor": "#8a8984",
                     "axes.labelcolor": "#52514e", "axes.titlesize": 11, "axes.spines.top": False, "axes.spines.right": False,
                     "axes.grid": True, "grid.color": "#e6e6e3", "grid.linewidth": 0.8, "xtick.color": "#52514e",
                     "ytick.color": "#52514e", "font.size": 9.5, "lines.linewidth": 2, "legend.frameon": False})


def show_img(rel, width=760):
    display(IPyImage(filename=str(ROOT / rel), width=width))


def wrap(df):
    return df.style.set_properties(**{"text-align": "left", "white-space": "normal"}).hide(axis="index")


def sha256(p):
    return hashlib.sha256(Path(p).read_bytes()).hexdigest()
'''

READ = """
**How to read this notebook**
- Text cells (like this one) explain each step in plain words.
- Code cells hold the **actual code** that produced the results, copied from the project's working files with comments removed (the
  explanations are in the text cells instead). Notebook `00_index` checks, every time it runs, that this code is identical to the
  working code.
- Before each code file, one short line (`__file__ = ...`) tells the code where it sits in the project, so its file paths work exactly
  as when it runs on its own.
- Output cells show the **real saved results**. Where a number can be recomputed cheaply from saved files, the notebook does so live.
  Nothing is retrained here, and no test is run again.
"""


def head(title: str, what: str, short: str, files: str, history: str) -> tuple:
    return ("md", f"# {title}\n\n{what.strip()}\n\n**In short**\n{short.strip()}\n\n{READ.strip()}\n\n**Code in this notebook**\n"
                  f"{files.strip()}\n\n**Code version**\n{history.strip()}")


# =====================================================================================================================================
NB00 = dict(file="00_index.ipynb", items=[
    ("md", """
# Coral colony detection and health classification: evidence notebooks (Pipeline-V2)

This project finds hard-coral colonies in underwater quadrat photos and judges the health of each colony. It works in two stages:

1. **Stage 1 - detection.** A YOLOv8 object detector draws a box around every hard-coral colony in a photo (one class: *coral*).
2. **Stage 2 - health classification.** Each box is cut out as a small image (a *patch*). Two ResNet50 image classifiers then work
   one after the other (a *cascade*): the **filter** decides whether the patch is a gradeable hard-coral colony (CORAL) or something
   else (OTHERS); for CORAL patches, the **health model** chooses one of four classes:
   **LC** live coral, **PB** partially bleached, **DC** dead coral, **DCA** dead coral with algae.

The photos to analyse come from **CoralNet** (quadrat photos of four monitoring sites). The detector learned from two public
Roboflow datasets plus CoralNet photos boxed by marine biologists; the health labels were given by marine biologists.

**Rules that protect the results.** Every rule, metric and threshold was written down before the results it decides
(pre-registration). Choices were made on validation data only. Each final test was run **once**, after the setup was frozen and
after the project owner typed an approval phrase. Every run is logged.
"""),
    ("md", """
## The notebooks

| Notebook | Task | Main result |
|---|---|---|
| `01_detector_data` | Preparing the detector's training data: downloads, cleaning, duplicates, splits, CoralNet photos, biologists' boxes, colour | 279 Roboflow pictures (223 / 28 / 28) + tinted copies + 100 boxed CoralNet photos |
| `02_stage1_training` | Training the YOLOv8 detector | final detector: YOLOv8m, 1,280 px, 3 seeds |
| `03_stage1_evaluation` | Scoring the detector against the biologists' boxes; choosing the setup; the single detector test | test recall 0.558 [0.490, 0.614]; target 0.60 not met |
| `04_cropping` | From photos to patches: which photos, the frozen detector, the crop rule, the labelling batches | patches = detector box + 10% margin |
| `05_stage2_labels` | The biologists' health labels: sheets, agreement, splits, the training file | train 4,779 / validation 910 / set-aside 357 patches |
| `06_stage2_training` | Training the filter and health models | 3 filter + 3 health models |
| `07_stage2_selection` | Choosing the final Stage 2 setup on validation data only | 3-model average over 8 rotations/flips; set-aside score 0.732 |
| `08_stage2_test` | The single Stage 2 test | macro-F1 0.724 [0.693, 0.751]: PASS (>= 0.60) |

Run the notebooks in order. Each one starts from the project folder and needs no GPU. The notebook code imports a few shared code
files; copies of them are kept in the notebooks folder (`notebooks/lib/`, and one training script directly in `notebooks/`), and every
notebook imports those copies. `notebooks/README.md` describes each of these files and which notebook uses it, and why.
"""),
    ("code", SETUP),
    ("md", """
## Is the code in the notebooks the code that ran?

The cell below reads every notebook, collects the code cells copied from each working file, and compares them with that file. The
comparison uses the Python *syntax tree*, so it ignores comments and explanation strings but catches any change to what the code
does. The last column is a fingerprint (SHA-256) of the working file, so a later change to that file can be spotted.
"""),
    ("code", r'''
import ast


def without_docs(tree):
    for node in ast.walk(tree):
        if isinstance(node, (ast.Module, ast.FunctionDef, ast.AsyncFunctionDef, ast.ClassDef)):
            b = node.body
            if b and isinstance(b[0], ast.Expr) and isinstance(b[0].value, ast.Constant) and isinstance(b[0].value.value, str):
                node.body = b[1:] or [ast.Pass()]
    tree.body = [n for n in tree.body if not (isinstance(n, ast.If) and "__main__" in ast.unparse(n.test))]
    return tree


parts = {}
for nb in sorted((ROOT / "notebooks").glob("0[1-8]_*.ipynb")):
    for cell in json.loads(nb.read_text(encoding="utf-8"))["cells"]:
        v = cell.get("metadata", {}).get("v2", {})
        if "source" in v:
            src = "".join(cell["source"])
            if v.get("text_only"):
                src = src.split("```python\n", 1)[1].rsplit("```", 1)[0]
            parts.setdefault(v["source"], []).append((nb.stem, v["part"], v["of"], src))
rows = []
for rel, ps in sorted(parts.items(), key=lambda kv: (kv[1][0][0], kv[0])):
    ps.sort(key=lambda p: p[1])
    code = "\n\n".join(p[3] for p in ps)
    same = len(ps) == ps[0][2] and ast.dump(ast.parse(code)) == ast.dump(without_docs(ast.parse((ROOT / rel).read_text(encoding="utf-8"))))
    rows.append({"notebook": ps[0][0], "code file": rel, "code cells": len(ps), "identical to the working code": "yes" if same else "NO",
                 "SHA-256 of the working file": sha256(ROOT / rel)[:16]})
check = pd.DataFrame(rows)
print(f"{(check['identical to the working code'] == 'yes').sum()} of {len(check)} code files identical")
check
'''),
    ("md", """
**The copies of the shared code files.** Every `.py` file in the notebooks folder is compared byte for byte (SHA-256) with the working
file it was copied from.
"""),
    ("code", r'''
rows = []
for p in sorted([*(ROOT / "notebooks" / "lib").glob("*.py"), *(ROOT / "notebooks").glob("*.py")]):
    orig = ROOT / "ops" / ("tools" if p.parent.name == "lib" else "") / p.name
    rows.append({"copy in the notebooks folder": p.relative_to(ROOT).as_posix(), "working file": orig.relative_to(ROOT).as_posix(),
                 "identical": "yes" if orig.exists() and sha256(p) == sha256(orig) else "NO"})
copies = pd.DataFrame(rows)
print(f"{(copies.identical == 'yes').sum()} of {len(copies)} copies identical to the working files")
copies
'''),
    ("md", """
## Software

Versions on the machine that ran these notebooks (the laptop). The training and test runs used Google Colab (NVIDIA L4); their own
versions are recorded inside each run's record and shown in notebooks 02, 06 and 08.
"""),
    ("code", r'''
import platform
import sys

import torch
import torchvision
import ultralytics

pd.Series({"Python": platform.python_version(), "torch": torch.__version__, "torchvision": torchvision.__version__,
           "ultralytics": ultralytics.__version__, "pandas": pd.__version__, "numpy": np.__version__}, name="version").to_frame()
'''),
])

# =====================================================================================================================================
NB01 = dict(file="01_detector_data.ipynb", items=[
    head("01 · Detector data: from downloads to training sets", """
The detector learns what a coral colony looks like from photos in which every colony already has a box. This notebook shows how
those training photos were prepared:
1. two public datasets were downloaded from Roboflow Universe (*Coral Quadrat 2* and *Coral Quadrat MD*, licence CC BY 4.0);
2. their labels were cleaned and merged into one class, *coral*; duplicate pictures were removed; the pictures were split into
   training, validation and test parts;
3. the CoralNet photos of the study sites were cropped to a square and filed by site, depth, month and transect;
4. marine biologists drew a box around every coral colony on 130 CoralNet photos: 10 for choosing between options, 20 for the single
   final test, and 100 for training;
5. because CoralNet photos are much more blue-green than the Roboflow pictures, every Roboflow training picture got one extra copy
   with a CoralNet-like water colour;
6. the final training set combines the Roboflow pictures, their tinted copies and the 100 boxed CoralNet photos.
""", """
- 469 pictures read; 190 copies of the same picture removed; **279 kept: 223 training, 28 validation, 28 test**, with 3,602 colony
  boxes.
- 7 growth-form classes merged into one class *coral*; the *mushroom* class removed (out of scope); boxes covering almost the whole
  frame removed (they mark a habitat, not a colony).
- No picture was found to be a CoralNet evaluation photo (automatic similarity screen plus a check by eye).
- 1,796 CoralNet photos square-cropped (top 10% and the blurry sides removed); photo metadata kept.
- 223 tinted training copies; final training set *D3x* = Roboflow pictures + tinted copies + the 100 boxed CoralNet photos counted
  three times.
""", """
`ops/tools/v2common.py` (shared helpers) · `download_roboflow.py` · `prepare_detector_data.py` · `crop_coralnet.py` ·
`organize_coralnet.py` · `build_boxing_v2.py` · `make_box_training.py` · `make_box_training2.py` · `color_evidence2.py` ·
`jpeg_meta.py` · `build_tint_augmented.py` · `build_arm_c.py` · `build_arm_c_variants.py` · `build_arm_d.py` (all in `ops/tools/`).
""", """
The code is the working code as of 2026-10-26. Most files are unchanged since they ran. Three were edited after the data they made:
- `download_roboflow.py`: options to download from a fork were added *before* the downloads that V2 uses (the fork downloads), so the
  code matches them.
- `prepare_detector_data.py`: after the detector data were written (2026-10-16 19:38), its look-alike screen was widened to also read
  the square-cropped boxing photos. The data were not rebuilt; the checks on the written data are repeated live below.
- `build_boxing_v2.py`: a function `refresh_from_cc` was added for a colour-normalisation trial that was **rejected**; the boxing
  photos were put back to their original colours.
- On 2026-10-26 the locations of three inputs outside the project folder (a list of excluded CoralNet photos, two folders of
  reference photos for the look-alike check, and the original selection of the 80 boxing photos) were moved out of the code into
  `ops/configs/external_inputs.json`, and the variables that hold them were given neutral names. The code reads the same files and
  gives the same results: the photo pool, the exclusions and the dry runs of the training-set builders were compared before and
  after the change and are identical (log V2-0155).
"""),
    ("code", SETUP),
    ("md", """
## 1. Shared helpers

Small tools used throughout the data preparation: where the project folder is, a file fingerprint (SHA-256, to prove that a file
did not change), and two ways of recognising the **same picture twice**: by its original file name, and by a compact 64-bit
summary of how it looks (a *difference hash*), also for flipped and rotated copies.
"""),
    ("module", "ops/tools/v2common.py", [
        (None, "**Paths, configuration and fingerprints.** Paths are worked out from where the code sits, so the project works "
               "whatever drive letter the external SSD gets."),
        ("_RF_RE", "**Copies by name.** Roboflow renames exported pictures `<original>_jpg.rf.<random>.jpg`; its extra copies of one "
                   "photo share `<original>`. `original_stem` recovers that original name, also across the two datasets."),
        ("_dhash_arr", "**Copies by look.** Two pictures whose difference hashes differ in only a few of the 64 bits look almost the "
                       "same. The hashes of all 8 flips and rotations are compared, so a mirrored or rotated copy is still caught."),
        ("new_disk_errors", "**Safety and grouping.** Long writes stop if Windows reports disk errors (the SSD had a USB fault on "
                            "2026-10-16). `UnionFind` joins pictures that are copies of each other into one group."),
    ]),
    ("md", """
## 2. Downloading the two datasets

The datasets were downloaded through Roboflow's web interface (API). The access key is typed in when the script runs; it is never
saved, printed or written to a log, and error messages are cleaned so that the key cannot leak. Each download leaves a record
(`download_info.json`) with the date, the version and a fingerprint of the zip file. Downloads are unpacked safely (no file can be
written outside the target folder).

V2 uses versions **without Roboflow's own augmentation**, made in the project owner's Roboflow workspace (*forks*): the detector
software augments during training anyway, and Roboflow's extra copies would only add near-duplicates.
"""),
    ("module", "ops/tools/download_roboflow.py", [
        (None, "**The access key and the requests.**"),
        ("list_versions", "**Listing versions, safe unpacking, downloading and recording.**"),
    ]),
    ("md", "**Result: the downloads on disk.** The two downloads from the project owner's Roboflow forks are the ones V2 uses (set "
           "in `ops/configs/datasets.json`); the other two are first downloads of the public versions, with augmentation, and are not "
           "used."),
    ("code", r'''
used = {d["name"]: d.get("download") for d in json.loads((ROOT / "ops/configs/datasets.json").read_text(encoding="utf-8"))["datasets"]}
rows = []
for p in sorted((ROOT / "data/raw").glob("*/*/download_info.json")):
    i = json.loads(p.read_text(encoding="utf-8"))
    use = used.get(p.parts[-3]) == p.parent.name
    rows.append({"dataset": p.parts[-3], "source": "fork in the owner's workspace" if use else "public version",
                 "Roboflow project": i.get("project"), "version": i.get("version"),
                 "downloaded": str(i.get("downloaded_at", ""))[:16].replace("T", " "), "files": i.get("files_extracted"),
                 "used in V2": "yes" if use else "no"})
pd.DataFrame(rows)
'''),
    ("md", """
## 3. Cleaning, merging, removing duplicates and splitting

`prepare_detector_data.py` turns the two downloads into one dataset:
- **Labels by name.** Class numbers are matched by class *name*, never by position, and an unexpected class name stops the script.
  Outlines (polygons) become boxes.
- **Boxes.** The *mushroom* class is dropped (out of scope); boxes covering more than 85% of the width and height are dropped (they
  mark a habitat, not a colony); every remaining box becomes class 0, *coral*. Pictures left without boxes stay as examples of
  "no coral".
- **Copies.** The same picture can appear twice (in both datasets, or as Roboflow copies). One copy is kept.
- **Groups and split.** Copies and near-duplicates form a group; a group always goes to one part. The groups are split 80/10/10 into
  training, validation and test, with a fixed random seed.
- **Look-alike check.** Every picture is compared with CoralNet reference photos that must never leak into the detector data (CoralNet
  test photos and all Detector-Boxing photos). Close matches are excluded unless a check by eye showed a different scene.
"""),
    ("module", "ops/tools/prepare_detector_data.py", [
        (None, "**Reading the downloads.**"),
        ("clean_boxes", "**Cleaning the boxes.**"),
        ("link_copies_and_groups", "**Finding copies and near-duplicates, and keeping one copy** (preferably the one Roboflow never "
                                   "augmented)."),
        ("assign_splits", "**Splitting by group (80/10/10).**"),
        ("coralnet_reference_images", "**The CoralNet look-alike check.**"),
        ("build", "**Putting it together: the integrity checks, the report and writing the dataset** (the dataset is only written "
                  "with `--apply`, and an existing dataset is never overwritten)."),
    ]),
    ("md", "**Result: the dataset report** (`data/detector/report.json`, written when the dataset was built)."),
    ("code", r'''
rep = json.loads((ROOT / "data/detector/report.json").read_text(encoding="utf-8"))
display(pd.DataFrame([
    ["pictures read from both downloads", rep["images_read"]],
    ["removed: copy of a picture already kept", rep["excluded"].get("copy_of_kept_image", 0)],
    ["removed: looks like a CoralNet evaluation photo", rep["excluded"].get("coralnet_lookalike", 0)],
    ["close matches checked by eye (different scenes, kept)", sum(r["reviewed_not_coralnet"] for r in rep["coralnet_lookalikes"])],
    ["pictures kept", rep["kept_images"]]], columns=["step", "pictures"]))
splits = pd.DataFrame({s: {"pictures": rep["kept_by_split"][s], "colony boxes": rep["boxes_by_split"][s]["n_boxes"],
                           "pictures without coral": rep["empty_images_by_split"].get(s, 0)} for s in ("train", "val", "test")}).T
splits.loc["total"] = splits.sum()
splits
'''),
    ("md", "**The original classes** (boxes per class in each download, before cleaning) and what became of them."),
    ("code", r'''
st = pd.Series(rep["label_stats"])
cls = st[st.index.str.contains(r"\|class\|")]
idx = pd.MultiIndex.from_tuples([tuple(k.split("|class|")) for k in cls.index], names=["download", "class"])
tab = pd.Series(cls.to_numpy(), index=idx).unstack(0).fillna(0).astype(int)
tab["became"] = ["removed (out of scope)" if n == "mushroom" else "coral" for n in tab.index]
tab
'''),
    ("md", "**Live check of the written dataset.** The files on disk are counted again, and the cell confirms that no identical "
           "picture and no duplicate group sits in two parts, and that every box has class 0 (*coral*)."),
    ("code", r'''
man = pd.read_csv(ROOT / "data/detector/manifest.csv")
kept = man[man.kept]
rows = []
for s in ("train", "val", "test"):
    imgs = [p for p in (ROOT / "data/detector/images" / s).iterdir() if p.suffix.lower() in {".jpg", ".jpeg", ".png"}]
    labs = list((ROOT / "data/detector/labels" / s).glob("*.txt"))
    boxes = [ln.split()[0] for p in labs for ln in p.read_text().splitlines() if ln.strip()]
    rows.append({"part": s, "pictures on disk": len(imgs), "label files": len(labs), "boxes": len(boxes),
                 "class ids used": sorted(set(boxes)), "pictures in the manifest": int((kept.split == s).sum())})
display(pd.DataFrame(rows))
print("identical files in two parts:", int((kept.groupby("sha256").split.nunique() > 1).sum()))
print("duplicate groups spread over two parts:", int((kept.groupby("group").split.nunique() > 1).sum()))
'''),
    ("md", """
## 4. The CoralNet photos

The 1,796 CoralNet photos were cropped to a square: the top 10% of the height is removed and the centred square of the remaining
height is kept. This removes the blurriest edges and, in most photos, the measuring tape. The photo's metadata (camera, date and
time, GPS) is kept; only the image size tags are updated. Every crop is logged with its offsets, so any point in a cropped photo maps
back to the original. The photos were then filed as `<Site>/<Depth>/<YYYY-MM>/<Transect>/<photo>` from the survey metadata; photo
file names were never changed.
"""),
    ("module", "ops/tools/crop_coralnet.py", [
        (None, "**The crop rule.**"),
        ("GPS_IFD", "**Keeping the photo's metadata** (every tag is compared before and after)."),
        ("process", "**Processing all photos** (resumable; every crop is logged)."),
    ]),
    ("module", "ops/tools/organize_coralnet.py", [
        (None, "**Folder layout from the survey metadata** (site, depth, month, transect)."),
        ("plan", "**Planning and moving** (a map of new and old paths is written first)."),
    ]),
    ("md", "**Result: the crop log, the photo collection and one before/after example.** PSNR compares each crop with an exact cut "
           "of the original; about 40 dB means the difference is not visible."),
    ("code", r'''
cl = pd.read_csv(ROOT / "data/Coralnet/crop_log.csv")
display(cl.groupby(["orig_width", "orig_height", "side"]).size().rename("photos").reset_index()
        .rename(columns={"orig_width": "original width", "orig_height": "original height", "side": "square side after the crop"}))
print(f"photos cropped: {len(cl)} | quality (PSNR): median {cl.psnr_db.median():.1f} dB, lowest {cl.psnr_db.min():.1f} dB"
      f" | metadata tags kept per photo: {cl.exif_tags_kept.min()} to {cl.exif_tags_kept.max()}")
pm = pd.read_csv(ROOT / "data/Coralnet/path_map.csv")
display(pm.pivot_table(index=["site", "depth"], columns="month", values="photo", aggfunc="count", fill_value=0, margins=True,
                       margins_name="total"))
show_img("ops/reports/coralnet_crop_20261016/samples/before_after_1.jpg")
'''),
    ("md", """
## 5. The biologists' boxes on CoralNet photos

80 square-cropped CoralNet photos were packed for two marine biologists (boxer A and boxer B), who drew one box per coral colony:
**10 photos for choosing between options (det_val)**, **20 for the single final test (det_test)** and **50 for training
(det_train)**. 10 of the photos were boxed by both biologists, to measure how much two experts agree. Later, 50 more photos (batch 6)
were selected for training: new quadrats only, never a quadrat of the det_val or det_test photos, one photo per quadrat, spread over
the six site and depth groups.
"""),
    ("module", "ops/tools/build_boxing_v2.py", [(None, "**The boxing package** (the copies are checked against the crop log).")]),
    ("module", "ops/tools/make_box_training.py", [(None, "**The 50 training photos of the first package, one folder per boxer.**")]),
    ("module", "ops/tools/make_box_training2.py", [(None, "**The 50 extra training photos (batch 6): selection rules and copies.**")]),
    ("md", "**Result: who boxed which photos.**"),
    ("code", r'''
sel = pd.read_csv(ROOT / "data/Detector-Boxing/selection.csv")
display(pd.crosstab(sel.det_split.rename("role of the photo"), sel.boxer.rename("boxed by"), margins=True, margins_name="total"))
s2 = pd.read_csv(ROOT / "data/Detector-Boxing/Box-Training-2/selection2.csv")
pd.crosstab([s2.site, s2.depth], s2.boxer.rename("boxed by"), margins=True, margins_name="total")
'''),
    ("md", """
## 6. Colour: CoralNet is blue-green, the Roboflow pictures are not

The colour of the photos was measured first. CoralNet photos carry a strong blue-green water tint; the Roboflow pictures are almost
neutral but often hazier. Changing the colours of the CoralNet photos was tried and **rejected** (the biologists and the models work
on the original colours). Instead, the gap is closed on the training side: every Roboflow training picture gets **one extra copy with
the water colour of a real CoralNet photo** (colour transfer on the two colour channels of the LAB colour space; brightness, shapes
and haze stay as they are). Validation and test pictures stay unchanged. The colour donors are CoralNet photos that are not det_val or
det_test photos (only their average colour is used). Twelve of the 159 donors were later drawn at random as Stage 2 test photos (Part
B, notebook 08); they gave nothing but their average colour, to the detector's training.
"""),
    ("module", "ops/tools/color_evidence2.py", [(None, "**Measuring tint and haze** (read-only on the data).")]),
    ("md", "**Result: the measurements.** *Colour cast* is the distance from neutral grey in the two colour channels (a\\*: "
           "green-red, b\\*: blue-yellow); *haze* is the dark-channel value (higher = hazier)."),
    ("code", r'''
s = json.loads((ROOT / "ops/reports/color2_20261016/summary.json").read_text())
m = pd.DataFrame(s["median_by_source"]).T[["cast", "a", "b", "contrast", "saturation", "dark_channel"]]
m.columns = ["colour cast", "a* (green-red)", "b* (blue-yellow)", "contrast", "saturation", "haze (dark channel)"]
display(m.round(2).rename_axis("median over the photos of"))
show_img("ops/reports/color2_20261016/tint_haze_contrast.png")
show_img("ops/reports/color2_20261016/roboflow_tinted_like_coralnet.jpg")
'''),
    ("module", "ops/tools/jpeg_meta.py", [(None, "**Saving a processed picture with its metadata** (shared helper; every tag is "
                                                 "checked).")]),
    ("module", "ops/tools/build_tint_augmented.py", [
        (None, "**The colour transfer.**"),
        ("excluded_photos", "**Which CoralNet photos may lend their colour** (never an evaluation photo)."),
        ("main", "**Writing the tinted copies and the training list.**"),
    ]),
    ("code", r'''
tl = pd.read_csv(ROOT / "data/detector-tint/tint_log.csv")
refs = pd.read_csv(ROOT / "data/detector-tint/references.csv")
print(f"tinted training copies: {len(tl)} (one per training picture) | CoralNet photos that lent their colour: "
      f"{tl.reference.nunique()} (pool of {len(refs)})")
'''),
    ("md", """
## 7. Adding the biologists' CoralNet boxes to training

Three training sets add the boxed CoralNet photos to the Roboflow pictures and their tinted copies; each was compared on det_val under
a rule written beforehand (notebook 03):
- **arm C**: + the 50 det_train photos; **arm C25**: + 25 of them (does more CoralNet data help?); **arm C3x**: the 50 photos listed
  three times (each is seen three times as often per round of training);
- **arm D3x** (the final one): + the 50 det_train photos and the 50 batch-6 photos, each listed three times.

Before writing, every photo is checked: present exactly once in its boxer's export, one category *coral*, image size as recorded, and
never a det_val or det_test photo or quadrat.
"""),
    ("module", "ops/tools/build_arm_c.py", [(None, "**Arm C** (boxes converted from the annotation tool's format to the detector's "
                                                   "format).")]),
    ("module", "ops/tools/build_arm_c_variants.py", [(None, "**Arms C25 and C3x.**")]),
    ("module", "ops/tools/build_arm_d.py", [(None, "**Batch 6 and arm D3x.**")]),
    ("md", "**Result: the boxed CoralNet photos in training, and the list of training folders of the final set D3x.**"),
    ("code", r'''
rows = []
for name, what in (("detector-armC", "50 det_train photos"), ("detector-armD", "50 batch-6 photos")):
    b = pd.read_csv(ROOT / "data" / name / "boxes_log.csv")
    for boxer, g in b.groupby("boxer"):
        rows.append({"photos": what, "boxed by": boxer, "photos boxed": len(g), "colony boxes": int(g.n_boxes.sum()),
                     "photos with no colony": int((g.n_boxes == 0).sum())})
display(pd.DataFrame(rows))
print((ROOT / "data/detector-armD3x/data.yaml").read_text())
'''),
])

# =====================================================================================================================================
NB02 = dict(file="02_stage1_training.ipynb", items=[
    head("02 · Stage 1: training the coral detector", """
The detector is a **YOLOv8** model (Ultralytics), started from weights pre-trained on everyday photos (COCO) and trained to find one
class, *coral*. This notebook shows the training code, the recipe, every training run and how the final detector learned.

Each training run gets an ID made from its recipe, its training data, its starting weights and its random seed, so the same inputs
always give the same ID. Every run is recorded (a JSON record and a row in `ops/results/runs.csv`). A run is validated only on the
validation part of the Roboflow data; the CoralNet photos are scored separately (notebook 03). Training refuses to start before the
rules are frozen, and above a time budget unless approved.
""", """
- 27 training runs, all on Google Colab (NVIDIA L4); every option was trained with 3 seeds (0, 1, 2).
- Final detector: **YOLOv8m, trained at 1,280 px on training set D3x**, runs `1a74128a7c` (seed 0), `e835929ef5` (seed 1),
  `d2bd330e83` (seed 2).
""", """
`ops/train_detector.py` · recipe `ops/configs/detector/baseline_1280_m.json`.
""", """
`train_detector.py` was last edited on 2026-10-17 04:42, in its command line (`main`) only. The first three runs finished just before
that edit (04:28-04:39); every function that trains, times or records a run is the same for all 27 runs.
"""),
    ("code", SETUP),
    ("module", "ops/train_detector.py", [
        (None, "**Settings and bookkeeping**: folders, file fingerprints, which machine and which software versions, keeping Windows "
               "awake during a run."),
        ("synthetic_dataset", "**Speed calibration.** A model is trained for a few rounds on random synthetic pictures, only to "
                              "measure how fast the machine is (for time estimates); these pictures are never used for results."),
        ("start_weights", "**One training run**: the run ID, training with the recipe, reading the validation results, recording "
                          "the run (an interrupted run continues from its last saved state)."),
        ("smoke", "**Self-test and command line.**"),
    ]),
    ("md", "**The recipe of the final detector** and its record in `ops/configs/final_detector.json`."),
    ("code", r'''
fd = json.loads((ROOT / "ops/configs/final_detector.json").read_text(encoding="utf-8"))
recipe = json.loads((ROOT / fd["recipe"]).read_text(encoding="utf-8"))
print("model:", recipe["model"], "| training data:", fd["training_data"])
pd.Series(recipe["train"], name="setting").to_frame()
'''),
    ("md", "**Every detector training run.** Precision, recall and mAP50 are measured on the Roboflow validation part (28 "
           "pictures) at the best round of training."),
    ("code", r'''
runs = pd.read_csv(ROOT / "ops/results/runs.csv")
rec = {r: json.loads((ROOT / "ops/results/runs" / f"{r}.json").read_text(encoding="utf-8")) for r in runs.run_id}
runs["training data"] = [Path(rec[r]["data_yaml"]).parent.name for r in runs.run_id]
runs["model"] = [rec[r]["config"]["model"].replace(".pt", "") for r in runs.run_id]
runs["size (px)"] = [rec[r]["config"]["train"]["imgsz"] for r in runs.run_id]
runs["hours"] = (runs.wall_seconds / 3600).round(2)
final = {s["run_id"] for s in fd["seeds"]}
runs["final"] = runs.run_id.isin(final).map({True: "yes", False: ""})
print(f"{len(runs)} runs, {runs.wall_seconds.sum() / 3600:.2f} hours in total, machines: {', '.join(runs.machine.unique())}")
runs[["run_id", "training data", "model", "size (px)", "seed", "epochs_run", "best_epoch", "val_precision", "val_recall", "val_mAP50",
      "hours", "final"]].round(3)
'''),
    ("md", "**How the final detector learned** (mAP50 on the validation part after each round of training, 3 seeds)."),
    ("code", r'''
fig, ax = plt.subplots(figsize=(7.5, 3.6))
for color, s in zip(SERIES, sorted(fd["seeds"], key=lambda s: s["seed"])):
    h = pd.read_csv(ROOT / "runs/detector" / s["run_id"] / "results.csv")
    h.columns = [c.strip() for c in h.columns]
    ax.plot(h["epoch"], h["metrics/mAP50(B)"], color=color, label=f"seed {s['seed']} ({s['run_id']})")
ax.set(xlabel="round of training (epoch)", ylabel="mAP50, validation part", title="Final detector: training progress")
ax.legend()
plt.show()
'''),
    ("md", "**Speed calibration of the Colab L4** (used for the time estimates before each batch of runs)."),
    ("code", r'''
pd.Series(json.loads((ROOT / "ops/results/calibration_colab_l4.json").read_text()), name="value").to_frame()
'''),
])

# =====================================================================================================================================
NB03 = dict(file="03_stage1_evaluation.ipynb", items=[
    head("03 · Stage 1: scoring the detector on CoralNet", """
The detector is judged on what matters: CoralNet photos, against the biologists' boxes.
- **How a box counts.** A detector box matches a biologist's box when they overlap enough (IoU, the shared area divided by the
  combined area, at least 0.5). Each biologist's box can be matched once. **Recall** = share of the biologists' boxes found;
  **precision** = share of the detector's boxes that are real colonies; **F1** combines both; **AP50** summarises precision over all
  confidence levels.
- **Choosing.** Options were compared on the **10 det_val photos** only, under rules written before the results (amendments A1-A7).
  The confidence threshold of each final model is the one with the best F1 on det_val; it is then used unchanged.
- **The single test.** After the detector was frozen and the project owner typed the approval phrase, it was scored **once** on the
  **20 det_test photos**, on 2026-10-18.
""", """
- Final choice on det_val: training set D3x + YOLOv8m: **recall 0.661** (3 seeds), precision 0.626, F1 0.643, AP50 0.651.
- **Single test (det_test): mean recall 0.558, 95% range [0.490, 0.614]**; the pre-registered target of 0.60 was **not met**. On the
  10 photos boxed by both biologists, each finds about 0.85 of the other's colonies: a rough upper reference for this task (only 10
  photos).
""", """
`ops/tools/eval_coralnet.py` (scoring) · `seed_mean_ci.py` (range of the 3-seed mean) · `run_det_test.py` (the single test).
""", """
`eval_coralnet.py` (2026-10-17 18:22) and `run_det_test.py` (2026-10-18 11:17) are unchanged since before the det_val comparisons
and the test. `seed_mean_ci.py` was edited after the test, in its command line only; the function that computed the test's range
(`seed_mean_ci`) is unchanged.
"""),
    ("code", SETUP),
    ("module", "ops/tools/eval_coralnet.py", [
        (None, "**Settings and the test lock.** det_test can only be read with the approval phrase that matches the frozen "
               "configuration."),
        ("build_gt", "**The biologists' boxes** (read from the annotation tool's export)."),
        ("iou_matrix", "**Matching boxes**: overlap (IoU), one-to-one matching in order of confidence, removing double detections."),
        ("predict_image", "**Running the detector on a photo** (whole photo, or overlapping tiles plus the whole photo)."),
        ("per_image_records", "**Scoring**: recall, precision, F1, the best-F1 threshold, AP50 and the 95% range by resampling photos "
                              "(2,000 times)."),
        ("result_name", "**Comparing every finished run on det_val.**"),
    ]),
    ("module", "ops/tools/seed_mean_ci.py", [(None, "**The 95% range of the mean over the 3 seeds** (the same resampled photos for "
                                                    "every seed).")]),
    ("module", "ops/tools/run_det_test.py", [(None, "**The single test** (with a rehearsal mode on det_val that reads nothing from "
                                                    "det_test).")]),
    ("md", "**Result: every option on det_val** (mean of 3 seeds). *Inference* = whole photo or tiles; *test-time flips* = averaging "
           "over flipped copies."),
    ("code", r'''
dv = pd.read_csv(ROOT / "ops/results/det_val_summary.csv")
dv["training data"] = dv.data.map(lambda p: Path(p).parent.name)
dv["model"] = dv.model.str.replace(".pt", "", regex=False)
t = dv[["training data", "model", "imgsz", "mode", "infer_imgsz", "tta", "recall_mean", "recall_sd", "precision_mean", "f1_mean",
        "ap50_mean"]].copy()
t.columns = ["training data", "model", "trained at (px)", "inference", "inference size (px)", "test-time flips", "recall",
             "recall sd", "precision", "F1", "AP50"]
t.sort_values("recall", ascending=False).reset_index(drop=True).round(3)
'''),
    ("code", r'''
w = t[(t["inference"] == "whole") & (t["inference size (px)"] == t["trained at (px)"]) & ~t["test-time flips"]]
w = w.assign(option=w["training data"] + " · " + w["model"] + " · " + w["trained at (px)"].astype(str) + " px").sort_values("recall")
fig, ax = plt.subplots(figsize=(7.5, 3.8))
ax.barh(w.option, w.recall, xerr=w["recall sd"], color=SERIES[0], height=0.6, error_kw={"ecolor": "#52514e", "elinewidth": 1})
ax.axvline(0.60, color="#52514e", linestyle="--", linewidth=1)
ax.text(0.605, -0.6, "target 0.60", color="#52514e")
ax.set(xlabel="recall on det_val (mean of 3 seeds, bar = 1 sd)", title="Detector options on det_val (whole photo, training size)")
ax.grid(axis="y", visible=False)
plt.show()
'''),
    ("md", "**The pre-registered amendments A1-A7**: each rule was written before its result. *What it tested* is a short summary; "
           "*recorded result* is the text added to `ops/configs/preregistration_v2.json` after the result."),
    ("code", r'''
what = {"A1": "inference options for the best setup at the time: photo size 1,280 / 1,600 / 1,920 px, with and without test-time flips",
        "A2": "arm C: add the 50 det_train CoralNet photos boxed by the biologists to training",
        "A3": "smaller inference sizes: 864 / 960 / 1,088 px",
        "A4": "model size: YOLOv8m instead of YOLOv8s",
        "A5": "learning curve: 25 instead of 50 boxed CoralNet photos (arm C25)",
        "A6": "weighting: the 50 boxed photos listed three times (arm C3x)",
        "A7": "batch 6: 50 more boxed CoralNet photos; arm D3x = all 100 listed three times; YOLOv8s and YOLOv8m"}
p = json.loads((ROOT / "ops/configs/preregistration_v2.json").read_text(encoding="utf-8"))
wrap(pd.DataFrame([{"amendment": a["id"], "written": a["date"][:16], "what it tested": what[a["id"]], "recorded result": a.get("result")}
                   for a in p["amendments"]]))
'''),
    ("md", "**The frozen detector** (`ops/configs/final_detector.json`): one confidence threshold per seed, from det_val."),
    ("code", r'''
fd = json.loads((ROOT / "ops/configs/final_detector.json").read_text(encoding="utf-8"))
print("status:", fd["_status"])
pd.DataFrame(fd["seeds"])[["seed", "run_id", "det_val_threshold"]]
'''),
    ("md", "**The single test on det_test** (`ops/results/det_test/result.json`, 2026-10-18). Shown from the saved result: the test "
           "is not run again, and its ground truth can only be opened with the approval phrase."),
    ("code", r'''
r = json.loads((ROOT / "ops/results/det_test/result.json").read_text(encoding="utf-8"))
print(f"config_hash {r['config_hash']} | finished {r['finished_at']} | target recall {r['success_target_recall']} | "
      f"target met: {r['target_met']}")
ps = pd.json_normalize(r["per_seed"])
display(ps[["seed", "run_id", "score.conf", "score.recall", "score.precision", "score.f1", "score.ap50", "score.ci95.recall"]]
        .rename(columns={"score.conf": "threshold (from det_val)", "score.recall": "recall", "score.precision": "precision",
                         "score.f1": "F1", "score.ap50": "AP50", "score.ci95.recall": "recall, 95% range"}))
display(pd.DataFrame({k: r["mean"][k] for k in ("recall", "precision", "f1")}).T.rename_axis("mean of 3 seeds"))
display(pd.DataFrame({k: r["mean_protocol"][k] for k in ("recall", "precision", "f1")}).T.rename_axis("same, without boxes narrower than 1% of the photo"))
pd.Series(r["inter_boxer_ceiling"], name="two biologists compared").to_frame()
'''),
])

# =====================================================================================================================================
NB04 = dict(file="04_cropping.ipynb", items=[
    head("04 · From photos to patches (cropping)", """
Stage 2 works on **patches**: small images cut out around each colony the frozen detector finds. This notebook shows
- which CoralNet photos may be used (the **pool**): never a det_val or det_test photo or any photo of their quadrats, and never a
  photo on a fixed exclusion list (its location is set in `ops/configs/external_inputs.json`). Batches 1-3 and 7 come from this pool. Batches 4-6 were built on
  another device and, by the project owner's decision (amendment A8, log V2-0093/V2-0095), are used whole: in the final training file
  they hold 531 patches from 129 photos on the exclusion list and 111 patches from 24 photos taken in a det_val or det_test quadrat in
  the other survey month (never a det_val or det_test photo itself). A quadrat number does not mark the same patch of reef across
  months in this data: 7 of 7 quadrats checked showed different scenes in July and August;
- how the pool's quadrats were split once into training (80%) and validation (20%), per site and depth, so that every labelling
  batch shares the same split and no quadrat is in both;
- the frozen detector, run exactly as when it was scored;
- the crop rule: **the detector box enlarged by 10% on each side**, cut at full resolution and saved as a high-quality JPEG with the
  photo's metadata;
- how the labelling batches were drawn: random patches, and from batch 2 on also patches enriched for the rarer classes.
""", """
- Patch = detector box + 10% margin on each side (JPEG quality 95, original colours, photo metadata kept).
- Training and validation are split by **quadrat**, fixed once for every batch.
- 7 labelling batches; the biologists saw a larger view of each patch with the box drawn, under a random ID, and no model output.
""", """
`ops/tools/make_stage2_crops.py` · `exif_crop.py` · `stage2_exif_backfill.py` · `make_stage2_batch.py` · `make_stage2_batch2.py` ·
`make_stage2_batch7.py`. Batches 4-6 were built on another device with the batch 2 recipe (their settings are in `params.json`); that
device ran the frozen detector on a GPU, where its det_val threshold is 0.44718 instead of 0.44701 on the processor.
""", """
- `make_stage2_crops.py`: batch 1 was cut on 2026-10-18 with the version of that morning; the later edit changed only `main` (a
  stand-alone trial that now also keeps the photo metadata). The functions the batch builders use (`detector`, `crop_box`, the pool
  and the split) did not change in what they do.
- On 2026-10-26 the location of the exclusion list was moved out of `make_stage2_crops.py` into `ops/configs/external_inputs.json`
  and its variables were given neutral names; the photo pool and the split were compared before and after: identical (log V2-0155).
- The photo-metadata step (`exif_crop.py`, the `save_crop_and_view` function of `make_stage2_batch.py`) was added right after batch 1
  and the test package were cut. Those patches were then re-saved with the metadata by the one-off `stage2_exif_backfill.py`, from the
  same boxes and the same crop rectangles, and each re-saved patch was checked against the photo (PSNR >= 35 dB).
- `make_stage2_batch2.py` was generalised after batch 2 so that it could also build batch 3; the path for batch 2 is unchanged.
"""),
    ("code", SETUP),
    ("module", "ops/tools/make_stage2_crops.py", [
        (None, "**The photo pool.**"),
        ("quadrat_splits", "**The training/validation split by quadrat** (drawn once and saved; later calls read the saved file)."),
        ("detector", "**The frozen detector**, with exactly the settings used to score it, and its det_val threshold."),
        ("crop_box", "**The crop rule** (box + margin, clipped to the photo) and a small command line for a trial run."),
    ]),
    ("md", "**Result: the quadrat split** (number of quadrats)."),
    ("code", r'''
qs = pd.read_csv(ROOT / "data/stage2-crops/quadrat_splits.csv")
pd.crosstab([qs.site, qs.depth], qs.split, margins=True, margins_name="total")
'''),
    ("md", "**Live demonstration on one training photo of batch 1**: the frozen detector runs on the laptop's processor, the boxes "
           "are drawn, and the first patches are cut with the crop rule above."),
    ("code", r'''
photo = pd.read_csv(ROOT / "data/stage2-crops/batch1/images.csv").new_relpath.iloc[0]
seed_record, detect = detector(0, "cpu")
boxes, conf = detect(LIB / photo)
im = PILImage.open(LIB / photo).convert("RGB")
fig, ax = plt.subplots(figsize=(6.5, 6.5))
ax.imshow(im)
ax.axis("off")
for x1, y1, x2, y2 in boxes:
    ax.add_patch(plt.Rectangle((x1, y1), x2 - x1, y2 - y1, fill=False, edgecolor="#eb6834", linewidth=1.5))
ax.set_title(f"{photo}: {len(boxes)} colonies (confidence >= {seed_record['det_val_threshold']})")
plt.show()
crops = [im.crop(crop_box(b, *im.size, 0.10)) for b in boxes[:8]]
fig, axs = plt.subplots(1, len(crops), figsize=(1.9 * len(crops), 2.2))
for a, c in zip(np.atleast_1d(axs), crops):
    a.imshow(c)
    a.axis("off")
plt.show()
'''),
    ("module", "ops/tools/exif_crop.py", [(None, "**Saving a patch with the photo's metadata** (every tag checked; only the image "
                                                 "size tags change).")]),
    ("module", "ops/tools/make_stage2_batch.py", [
        (None, "**Batch 1: settings.** 300 photos (25 per site x depth x month), 4 random patches per photo; photos alternate between "
               "labeller A and B; 50 of each labeller's patches also go to the other, to measure agreement."),
        ("make_view", "**The labeller's view** (a larger area with the box drawn) **and the patch.**"),
        ("main", "**Building batch 1.**"),
    ]),
    ("module", "ops/tools/stage2_exif_backfill.py", [(None, "**One-off: re-saving batch 1 and the test patches with the photo's "
                                                            "metadata** (same boxes, same rectangles, checked).")]),
    ("module", "ops/tools/make_stage2_batch2.py", [(None, "**Batches 2 and 3**: new photos; half the patches drawn at random, half "
                                                          "from patches that an earlier model predicted as one of the rarer classes "
                                                          "(PB, DC, DCA, OTHERS), so the rare classes get enough examples. The "
                                                          "labellers never see that prediction.")]),
    ("module", "ops/tools/make_stage2_batch7.py", [(None, "**Batch 7**: one blind package mixing two kinds of patches the labeller "
                                                          "cannot tell apart: extra test patches (Part B, from 173 photos never used "
                                                          "before) and extra training patches (A11, from 43 photos used before only "
                                                          "for the detector: 28 det_train, 10 det_val and 5 batch-6 boxing photos; "
                                                          "A11 was not adopted, notebook 07).")]),
    ("md", "**Result: the seven batches** (from each batch's `params.json`, `images.csv` and `crops.csv`). Batch 7 lists the 41 "
           "of its 43 photos in which the detector found at least one colony; its Part B test patches are kept separately, in the "
           "test folder."),
    ("code", r'''
rows = []
for n in range(1, 8):
    d = ROOT / "data/stage2-crops" / f"batch{n}"
    prm = json.loads((d / "params.json").read_text(encoding="utf-8"))
    c = pd.read_csv(d / "crops.csv")
    rows.append({"batch": n, "photos": len(pd.read_csv(d / "images.csv")), "colonies found": len(c),
                 "patches given to the biologists": int(c.selected.sum()) if "selected" in c else len(c),
                 "random seed": prm.get("seed"), "margin": prm.get("pad")})
pd.DataFrame(rows).set_index("batch")
'''),
    ("md", "**Result: how big the patches are** (longest side in pixels, all patches given to the biologists in batches 1-7). The "
           "classifiers see every patch at 224 x 224 pixels."),
    ("code", r'''
sides = []
for n in range(1, 8):
    c = pd.read_csv(ROOT / "data/stage2-crops" / f"batch{n}" / "crops.csv")
    c = c[c.selected] if "selected" in c else c
    sides.append(np.maximum(c.cx2 - c.cx1, c.cy2 - c.cy1))
side = pd.concat(sides)
fig, ax = plt.subplots(figsize=(7.5, 3.4))
ax.hist(side, bins=np.arange(0, side.max() + 50, 25), color=SERIES[0], edgecolor="#fcfcfb", linewidth=0.6)
ax.axvline(224, color="#52514e", linestyle="--", linewidth=1)
ax.set_ylim(0, ax.get_ylim()[1] * 1.15)
ax.text(240, ax.get_ylim()[1] * 0.93, "224 px", color="#52514e")
ax.set(xlabel="longest side of the patch (pixels)", ylabel="patches", title="Patch sizes, batches 1-7")
plt.show()
print(f"{len(side)} patches; median {side.median():.0f} px; smaller than 224 px: {(side < 224).mean():.1%}")
'''),
    ("md", "**Twelve random patches of batch 1**, as the classifier receives them (before resizing). Their labels are in notebook 05."),
    ("code", r'''
c = pd.read_csv(ROOT / "data/stage2-crops/batch1/crops.csv")
pick = c[c.selected].sample(12, random_state=0)
fig, axs = plt.subplots(2, 6, figsize=(12, 4.4))
for a, cid in zip(axs.ravel(), pick.crop_id):
    a.imshow(PILImage.open(ROOT / "data/stage2-crops/batch1/crops" / f"{cid}.jpg"))
    a.axis("off")
plt.show()
'''),
])

# =====================================================================================================================================
NB05 = dict(file="05_stage2_labels.ipynb", items=[
    head("05 · Stage 2: the biologists' health labels", """
Marine biologists labelled every patch with one code: **LC** live coral, **PB** partially bleached, **DC** dead coral, **DCA** dead
coral with algae, **OTHERS** (not a single gradeable hard-coral colony) or **UNSURE**. They worked blind: they saw a larger view with
the box drawn, under a random ID, with no model output and no photo name.
- **Batches 1 and 2**: two biologists (labeller A = Matthew, labeller B); 100 patches per batch were labelled by both, to measure
  agreement. For training, one labeller's label is the reference where they differ (rule written beforehand).
- **Batches 3-7**: labeller A only; batch 3 also repeated some earlier patches, and his newer label replaces his earlier one.
- **Test boxes**: both labellers labelled all 391 test boxes independently (agreement below: their blind first pass). In the
  consensus meeting that followed, the second biologist agreed with labeller A on all 141 disagreements, so the test key equals
  labeller A's labels: **one expert's labels, confirmed by a second**. These labels are never used for training or choosing.
- **UNSURE** patches are left out. Patches are split by quadrat (notebook 04).

The training file of the final models (**b16**, batches 1-6) also has a **set-aside** part: half of the batch 3-6 validation quadrats
that hold no batch 1-2 patch. No model is trained or stopped on it. It is used to compare options and, with the validation part, to
set the filter threshold (notebook 07), so scores on it run somewhat high; the test (notebook 08) is the independent check.
""", """
- Agreement between the two biologists (Cohen's kappa, 0 = chance, 1 = perfect): batch 1: 0.51; batch 2: 0.78; test boxes (blind
  first pass): 0.42 (4 health classes: 0.54 / 0.79 / 0.45).
- Final training file b16: **train 4,779 / validation 910 / set-aside 357** patches.
- The b16 file is **rebuilt live** below from the label files and compared with the stored file.
""", """
`ops/tools/stage2_labels.py` · `make_stage2_test_labels.py` · `apply_label_corrections.py` (shown as text: it changes label files
when run) · `make_stage2_b16.py` · `make_stage2_lc.py`.
""", """
- `stage2_labels.py`: the label files of the final training file were made on 2026-10-24 (17:25) with this file as it was then; the
  only later change is the batch-7 import (`seven`) and its command line. Earlier per-batch files (2026-10-18, 10-21) were made with
  earlier versions, kept in `ops/work/backups/`.
- `make_stage2_b16.py`: later edits added the A12 and A15 files, an optional argument with the same default, and a batch-7 rule;
  the b16 file is unaffected, as the live rebuild below shows.
- `make_stage2_test_labels.py`: the photo-metadata step was added after the test package was cut (see notebook 04).
"""),
    ("code", SETUP),
    ("module", "ops/tools/stage2_labels.py", [
        (None, "**Label codes and reading the returned sheets.**"),
        ("kappa", "**Agreement between two labellers** (raw agreement and Cohen's kappa, which corrects for agreement by chance)."),
        ("split_by_quadrat", "**Split, final label and status of each patch** (used, or the reason it is left out)."),
        ("apply_a_updates", "**The batches**: two labellers (batches 1-2), one labeller (batches 3-6), batch 7."),
        ("test", "**The test labels**: the disagreements for the consensus session, then the final test labels."),
    ]),
    ("md", "**Result: every batch** (status of each patch, then the labels of the used patches)."),
    ("code", r'''
S2 = ROOT / "data/stage2-crops"
labs = pd.concat([pd.read_csv(S2 / f"batch{n}" / "labels.csv").assign(batch=n) for n in range(1, 8)], ignore_index=True)
display(pd.crosstab(labs.batch, labs.status, margins=True, margins_name="total"))
used = labs[labs.status == "used"]
pd.crosstab(used.batch, used.label, margins=True, margins_name="total")[["LC", "PB", "DC", "DCA", "OTHERS", "total"]]
'''),
    ("md", "**Result: agreement between the two biologists.**"),
    ("code", r'''
rows = []
for name, p in (("batch 1 (100 shared patches)", "batch1/agreement.json"), ("batch 2 (100 shared patches)", "batch2/agreement.json"),
                ("test boxes (all 391, blind first pass)", "test/agreement.json")):
    a = json.loads((S2 / p).read_text())
    rows.append({"labelled by both": name, "patches": a["n"], "same label": round(a["raw_agreement"], 3),
                 "kappa, 6 codes": round(a["kappa_6"], 3), "kappa, 4 health classes": round(a["kappa_health"], 3)})
wrap(pd.DataFrame(rows))
'''),
    ("module", "ops/tools/make_stage2_test_labels.py", [(None, "**The test labelling package**: every biologist box on the 20 det_test "
                                                               "photos, labelled by both labellers.")]),
    ("module_text", "ops/tools/apply_label_corrections.py", """
**Label corrections (2026-10-22).** After a review, labeller A corrected a few of his labels (5 in batch 1, 19 in the test package).
This one-off script brought the corrections in, with backups of every file it changed. It is shown as text only, because running it
would change the label files again.
"""),
    ("module", "ops/tools/make_stage2_b16.py", [
        (None, "**The b16 training file: sources and the set-aside quadrats.**"),
        ("A12_SOURCES", "**Combining the batches and checking the result** (one row per patch, every patch file present, splits as "
                        "fixed, no patch from a test photo)."),
        ("a12", "**Variants written later for amendments A12 and A15** (notebook 07)."),
    ]),
    ("md", "**Result: the b16 training file** (used patches only)."),
    ("code", r'''
b16 = pd.read_csv(S2 / "b16/labels_consensus.csv")
u = b16[b16.status == "used"]
display(pd.crosstab(u.split, u.label, margins=True, margins_name="total")[["LC", "PB", "DC", "DCA", "OTHERS", "total"]])
pd.crosstab(u.batch, u.split, margins=True, margins_name="total")
'''),
    ("md", "**Live rebuild.** The cell below rebuilds b16 in memory with the code above, from the per-batch label files, and "
           "compares it with the stored file, character by character. It also checks the file's fingerprint against the one recorded "
           "in the frozen Stage 2 setup."),
    ("code", r'''
df = combined()
h = holdout(df)
df.loc[df.quadrat_key.isin(h), "split"] = "holdout"
check(df)
stored = (OUT / "labels_consensus.csv").read_text(encoding="utf-8").replace("\r\n", "\n")
rebuilt = df.to_csv(index=False).replace("\r\n", "\n")
frozen = json.loads((ROOT / "ops/configs/final_stage2.json").read_text(encoding="utf-8"))["labels"]["labels_sha256"]
print(f"rebuilt rows: {len(df)} | identical to the stored file: {rebuilt == stored}")
print(f"stored file fingerprint = the one in final_stage2.json: {sha256(OUT / 'labels_consensus.csv') == frozen}")
'''),
    ("module", "ops/tools/make_stage2_lc.py", [(None, "**Learning-curve files (A13, a diagnostic only)**: 25 / 50 / 75% of the training "
                                                      "patches, same validation and set-aside.")]),
])

# =====================================================================================================================================
NB06 = dict(file="06_stage2_training.ipynb", items=[
    head("06 · Stage 2: training the filter and health models", """
Two **ResNet50** image classifiers, each started from weights pre-trained on everyday photos (ImageNet):
- the **filter** decides CORAL (any of LC, PB, DC, DCA) or OTHERS; it is judged by **balanced accuracy** on validation (the average of
  the recall of the two classes);
- the **health model** chooses LC, PB, DC or DCA for coral patches; it is judged by **macro-F1** on validation (the average F1 of the
  four classes, so each class counts the same however rare it is).

Recipe (written before training): each patch is resized to 224 pixels on its long side and padded to a square; training uses
flips, 90-degree rotations, small shifts and scale changes and +-10% brightness and contrast (**no colour change: health is
colour**); rare classes get more weight; up to 40 rounds of training, stopping when validation stops improving (8 rounds of
patience); the best round on validation is kept. Three seeds per model. Never test labels.
""", """
- Final models: trained 2026-10-24 on Google Colab (NVIDIA L4), training file b16 (4,779 training / 910 validation patches).
- 3 filter + 3 health models (seeds 0, 1, 2); filter seed *i* + health seed *i* = cascade *i*.
""", """
`ops/train_stage2.py`.
""", """
The final models were trained on 2026-10-24 with the version kept in `ops/work/backups/train_stage2.py.20261025-235532`. Since then
only one change: writing the row in `ops/results/stage2_runs.csv` is wrapped in a lock (`results_lock`), so that runs trained in
parallel cannot write at the same time. Training itself is unchanged.
"""),
    ("code", SETUP),
    ("module", "ops/train_stage2.py", [
        (None, "**The recipe values and the classes of each task.**"),
        ("letterbox", "**Preparing the patches**: resize and pad to a square, the augmentations, loading patches and labels."),
        ("task_frame", "**What each task learns and how it is scored.**"),
        ("run_one", "**One training run** (and the lock for the shared run table)."),
    ]),
    ("md", "**Result: the six final models** (from `ops/results/stage2_runs.csv`). *val_selected_max* is the validation value at "
           "the round that was kept."),
    ("code", r'''
fs = json.loads((ROOT / "ops/configs/final_stage2.json").read_text(encoding="utf-8"))
ids = [s[f"{k}_run"] for s in fs["seeds"] for k in ("filter", "health")]
sr = pd.read_csv(ROOT / "ops/results/stage2_runs.csv").drop_duplicates("run_id", keep="last").set_index("run_id").loc[ids]
t = sr[["task", "seed", "n_train", "n_val", "epochs_run", "best_epoch", "val_metric", "val_selected_max", "device"]].copy()
t["minutes"] = (sr.seconds / 60).round(1)
t
'''),
    ("md", "**How the six models learned** (validation score after each round; the dot marks the round that was kept)."),
    ("code", r'''
fig, axs = plt.subplots(1, 2, figsize=(11, 3.6))
for ax, task, metric, label in ((axs[0], "filter", "balanced_acc", "balanced accuracy (validation)"),
                                (axs[1], "health", "macro_f1", "macro-F1 (validation)")):
    for color, s in zip(SERIES, fs["seeds"]):
        rid = s[f"{task}_run"]
        h = pd.read_csv(ROOT / "runs/stage2" / rid / "history.csv")
        best = json.loads((ROOT / "runs/stage2" / rid / "run.json").read_text(encoding="utf-8"))["best_epoch"]
        ax.plot(h.epoch, h[metric], color=color, label=f"seed {s['seed']}")
        ax.plot(best, h.set_index("epoch").loc[best, metric], "o", color=color, markersize=8, markeredgecolor="#fcfcfb")
    ax.set(title=f"{task} model", xlabel="round of training (epoch)", ylabel=label)
axs[1].legend()
plt.show()
'''),
    ("md", "**All Stage 2 training runs** (every option tried, by training file, recipe variant and task)."),
    ("code", r'''
allr = pd.read_csv(ROOT / "ops/results/stage2_runs.csv").drop_duplicates("run_id", keep="last")
allr["training file"] = allr["labels"].str.replace("data/stage2-crops/", "", regex=False)
allr["variant"] = allr["variant"].fillna("base")
print(f"{len(allr)} Stage 2 runs, all on {', '.join(allr.device.unique())}; their run times add up to "
      f"{allr.seconds.sum() / 3600:.2f} hours (in the last session four runs shared the GPU at a time, so the GPU time used was lower)")
allr.groupby(["training file", "variant", "task"]).size().unstack(fill_value=0)
'''),
])

# =====================================================================================================================================
NB07 = dict(file="07_stage2_selection.ipynb", items=[
    head("07 · Stage 2: choosing the final setup (validation data only)", """
Every choice for Stage 2 was made on validation data, under rules written before the results (amendments A1-A15 of
`ops/configs/preregistration_stage2.json`):
- **The filter threshold.** A patch is called OTHERS when the filter's probability of OTHERS is at or above a threshold. The threshold
  is chosen so that at least **95% of the coral patches are kept** (the filter may throw away at most 5% of real coral).
- **The cascade score.** Macro-F1 over LC, PB, DC and DCA, after the filter (a coral patch the filter rejects counts as an error).
- **Comparing options** on the **set-aside** patches (357; no model trained or stopped on them), with a margin written beforehand.
  Each comparison also sets the filter threshold on these patches, so the set-aside scores run somewhat high; the test (notebook 08)
  is the independent check.
- **Combining models.** The final prediction averages the 3 seeds' probabilities, and also over 8 rotated and flipped copies of each
  patch (D8).
""", """
- A8: batches 1-6 replace batches 1-2: set-aside 0.674 vs 0.622 (needed: more than +0.02).
- A12: adding the batch-7 training patches: 0.690, needed more than 0.694: **not adopted**.
- A14: averaging over 8 views (D8) instead of 2 (L3): 0.732 vs 0.714: **kept**; 5 seeds instead of 3: 0.726, lower: **3 kept**.
- A15: removing patches smaller than 224 px: 0.718 vs 0.714 (needed more than +0.02): **not adopted**.
- Final filter threshold of the ensemble: **0.736611** (95% of coral kept on all 1,267 validation + set-aside patches).
- The A14 numbers and the final threshold are **re-derived live** below from the saved model outputs.
""", """
`ops/tools/stage2_select.py` (threshold rule and proposals) · `stage2_val_compare.py` (amendments A1-A8) · `stage2_a12_a14.py`
(amendments A12, A14, A15).
""", """
- `stage2_select.py`: the proposal for A12-A15 (`propose_a14`) was added later; the threshold rule (`filter_threshold`) is unchanged.
- `stage2_val_compare.py`: its scoring functions (`runs_for`, `predict`) are unchanged since 2026-10-21 13:18; later edits (last
  2026-10-24 18:01) added options to `main` (which label file, which split). The A8 comparison shown here ran with exactly this
  version; the earlier A1-A7 comparisons ran with earlier versions, kept in `ops/work/backups/`.
- `stage2_a12_a14.py` (2026-10-26 00:23) is unchanged since before the session that made the A12-A15 comparisons.
"""),
    ("code", SETUP),
    ("module", "ops/tools/stage2_select.py", [
        (None, "**The threshold rule**: the smallest threshold that keeps at least 95% of the coral patches."),
        ("A5_LABELS", "**Writing the proposals** of the final setup (the last one became `final_stage2.json` after approval)."),
    ]),
    ("module", "ops/tools/stage2_val_compare.py", [
        (None, "**Scoring the cascade on validation patches** (per seed, and the ensemble)."),
        ("main", "**The comparisons of amendments A1-A8.**"),
    ]),
    ("md", "**The amendments A1-A15** (`ops/configs/preregistration_stage2.json`; each written before its result). The two text "
           "columns are short summaries; the numbers are cascade macro-F1 on validation or set-aside patches, and those of A8, A12, "
           "A14 and A15 are shown from the result files further down."),
    ("code", r'''
summary = [
    ("A1", "patches at 320 px instead of 224 px", "not adopted (0.501 vs 0.513)"),
    ("A2", "gentler training: lower learning rate, label smoothing, milder shifts", "not adopted (0.510 vs 0.513)"),
    ("A3", "one 5-class model instead of the filter + health cascade", "not adopted (0.517 vs 0.513, within the margin)"),
    ("A4", "labelling batch 2: new photos, half random patches, half enriched for rarer predicted classes",
     "adopted (batches 1+2: 0.596 vs batch 1: 0.527)"),
    ("A5", "Stage 2 must pass the test (macro-F1 >= 0.60); three levers: labeller A as reference (L1), class balancing (L2), "
           "3-seed average with flips (L3)", "L1 and L3 adopted; L2 not (+0.005)"),
    ("A6", "a reference labeller per batch where the two labellers disagree (batch 1: A, batch 2: B)", "applied to the training labels"),
    ("A7", "labelling batch 3, same design as batch 2", "its comparison was replaced by A8"),
    ("A8", "batches 3-6 (labeller A) join training; wider photo pool; a set-aside part for comparisons",
     "adopted (batches 1-6: 0.674 vs batches 1-2: 0.622)"),
    ("A9", "batch-2 disagreements take labeller A's label (17 patches)", "future training only; the final models are unchanged"),
    ("A10", "test enlarged with Part B (patches from 173 never-used photos); pass rule on Part A + B together",
     "applied in the test (notebook 08)"),
    ("A11", "patches of the 43 photos used only for the detector become training candidates", "tested in A12"),
    ("A12", "retrain with the A11 patches; adopt if more than +0.02", "not adopted (0.690, needed more than 0.694)"),
    ("A13", "learning curve with 25 / 50 / 75% of the training patches", "diagnostic only; no model adopted"),
    ("A14", "average over 8 rotations/flips instead of 2; 5 seeds instead of 3",
     "8 views kept (0.732 vs 0.714); 3 seeds kept (5 seeds: 0.726)"),
    ("A15", "remove patches smaller than 224 px everywhere", "not adopted (0.718 vs 0.714)"),
]
p = json.loads((ROOT / "ops/configs/preregistration_stage2.json").read_text(encoding="utf-8"))
written = {a["id"]: a["date"][:16] for a in p["amendments"]}
wrap(pd.DataFrame([{"amendment": i, "written": written[i], "what it changes": w, "outcome": o} for i, w, o in summary]))
'''),
    ("md", "**A8: batches 1-6 against batches 1-2** (cascade macro-F1 on the 357 set-aside patches)."),
    ("code", r'''
vc = json.loads((ROOT / "ops/results/stage2_val_compare.json").read_text())
new, old = vc["base@b16/labels_consensus[holdout]"], vc["base@b16/labels_consensus<trained_on:b12/labels_consensus[holdout]"]
a8 = pd.DataFrame({"trained on batches 1-6 (b16)": new["macro_f1_per_seed"] + [new["macro_f1_mean"]],
                   "trained on batches 1-2 (b12)": old["macro_f1_per_seed"] + [old["macro_f1_mean"]]},
                  index=["seed 0", "seed 1", "seed 2", "mean"])
print(f"rule: adopt batches 1-6 if the mean is more than 0.02 higher -> {new['macro_f1_mean'] - old['macro_f1_mean']:+.4f}: "
      f"{'adopted' if new['macro_f1_mean'] > old['macro_f1_mean'] + 0.02 else 'not adopted'}")
a8
'''),
    ("module", "ops/tools/stage2_a12_a14.py", [
        (None, "**Settings, the 8 views and saving results** (one Colab session, 2026-10-25/26)."),
        ("train", "**Training several runs at once on the one GPU.**"),
        ("load_crops", "**Scoring helpers**: loading patches, the probabilities under the 8 views (saved, so every number can be "
                       "re-derived without the GPU), the cascade with its threshold."),
        ("a12", "**The rules of A12, A14 and A15.**"),
        ("preflight", "**Checks before the session and the session itself.**"),
    ]),
    ("md", "**Result: A12, A14 and A15** (`ops/results/stage2_a12_a14.json`; set-aside patches)."),
    ("code", r'''
a = json.loads((ROOT / "ops/results/stage2_a12_a14.json").read_text())
ho = a["a14"]["holdout"]
wrap(pd.DataFrame([
    {"amendment": "A12", "question": "add the 848 batch-7 training patches?", "result": a["a12"]["rule"],
     "decision": "adopted" if a["a12"]["adopted"] else "not adopted"},
    {"amendment": "A14 (a)", "question": "average over 8 views (D8) instead of 2 (L3)?",
     "result": f"D8 {ho['a_ensemble3_D8']['macro_f1']} vs L3 {ho['a_ensemble3_L3']['macro_f1']} (kept unless lower)",
     "decision": ho["views"]},
    {"amendment": "A14 (b)", "question": "5 seeds instead of 3?",
     "result": f"5 seeds {ho['b_ensemble5']['macro_f1']} vs 3 seeds {ho['b_ensemble3']['macro_f1']} (kept unless lower)",
     "decision": f"{len(ho['seeds'])} seeds"},
    {"amendment": "A15", "question": "remove patches smaller than 224 px everywhere?", "result": a["a15"]["rule"],
     "decision": "adopted" if a["a15"]["adopted"] else "not adopted"}]))
'''),
    ("md", "**Live re-derivation.** The cell below recomputes the A14 comparison and the final threshold from the saved "
           "probabilities (no model is loaded and nothing is trained), using the code above, and sets them beside the saved results "
           "and the frozen setup."),
    ("code", r'''
cache = Cache()
fr, hr = seeds_of(B16, [0, 1, 2])
lab = pd.read_csv(V2 / B16)


def rows_of(splits):
    return lab[(lab.status == "used") & lab.split.isin(splits)].reset_index(drop=True)


def ensemble(split, d, views):
    pf = np.mean([cache.get(split, fr[s], d, None, None)[:, views].mean(1) for s in fr], 0)
    ph = np.mean([cache.get(split, hr[s], d, None, None)[:, views].mean(1) for s in fr], 0)
    return pf, ph


dh, da = rows_of(["holdout"]), rows_of(["val", "holdout"])
l3, d8 = cascade(*ensemble("holdout", dh, L3), dh)[0], cascade(*ensemble("holdout", dh, D8), dh)[0]
all_val, t = cascade(*ensemble("all_val", da, D8), da)
fs = json.loads((ROOT / "ops/configs/final_stage2.json").read_text(encoding="utf-8"))
pd.DataFrame([
    ["set-aside macro-F1, L3 (2 views)", round(l3["macro_f1"], 4), ho["a_ensemble3_L3"]["macro_f1"]],
    ["set-aside macro-F1, D8 (8 views)", round(d8["macro_f1"], 4), ho["a_ensemble3_D8"]["macro_f1"]],
    ["final threshold (all 1,267 patches)", round(t, 6), fs["ensemble"]["filter_threshold_p_others"]],
    ["macro-F1 on all 1,267 patches", round(all_val["macro_f1"], 4), a["a14"]["final"]["all_val"]["macro_f1"]],
], columns=["number", "recomputed now", "saved / frozen"])
'''),
    ("md", "**The frozen Stage 2 setup** (`ops/configs/final_stage2.json`, approved 2026-10-26)."),
    ("code", r'''
print("status:", fs["_status"])
print("ensemble:", fs["ensemble"]["combine"], "| threshold", fs["ensemble"]["filter_threshold_p_others"])
pd.DataFrame(fs["seeds"])[["seed", "filter_run", "health_run", "filter_threshold_p_others"]]
'''),
])

# =====================================================================================================================================
NB08 = dict(file="08_stage2_test.ipynb", items=[
    head("08 · Stage 2: the single test", """
The frozen Stage 2 setup was tested **once**, on 2026-10-26, after the project owner typed the approval phrase
`APPROVE V2 TEST ec3a352fb8` (the first 10 characters of the frozen setup's fingerprint). The test has two parts, scored together:
- **Part A**: the 20 det_test photos. The frozen detector runs on each photo; each of the biologists' 391 boxes is matched to a
  detector box (overlap IoU >= 0.5); a matched box is cut with the crop rule and classified. A box the detector misses has no
  prediction; it is left out of macro-F1 but counts as an error in the end-to-end recall. The 20 photos were never trained on; the
  training patches include 69 from their quadrats photographed in the other survey month (amendment A8; notebook 04).
- **Part B**: 636 patches from 168 photos never used before (173 were drawn; 5 had no colony), up to 4 per photo, labelled blind
  (batch 7), classified as they are. None of these photos is in training; 80 of their 147 quadrats also appear in the training
  patches from the other survey month (a quadrat number does not mark the same patch of reef across months: notebook 04).

**Pass rule (amendment A10, written before the test):** the cascade's macro-F1 over LC, PB, DC and DCA on Part A + Part B together
is at least **0.60**. The 95% range comes from resampling photos 2,000 times. Also reported: Part A and Part B on their own, each
model on its own, and the score on patches of at least 224 px (A15).

The test ran on Google Colab (classifiers on an NVIDIA L4, detector on the processor as frozen); every finished photo and patch batch
was saved at once, so a stopped run could continue (it did not stop).
""", """
- **Macro-F1 on Part A + B: 0.724, 95% range [0.693, 0.751]: PASS** (the whole range is above 0.60).
- Part B 0.749; patches >= 224 px 0.721.
- **Part A is weaker on its own:** 0.6535, range [0.559, 0.706] (it dips below 0.60); the three single models average 0.5875 there.
  The detector matched only 217 of the 391 boxes: counting the missed ones, 21-46% of each class's colonies end up correctly labelled
  (end-to-end recall). The pass covers the patches the detector delivers, not the full photo-to-health chain.
- The cell below re-checks the fingerprints and recomputes the scores from the saved predictions.
""", """
`ops/tools/run_stage2_test.py`. Its `main()` is shown but not called: the test is spent.
""", """
The test recorded the fingerprint of the runner it used (`runner_sha256` in `run_info.json`); the first cell after the code compares
it with the working file now.
"""),
    ("code", SETUP),
    ("module", "ops/tools/run_stage2_test.py", [
        (None, "**Settings, the 8 views, fingerprints and loading a model.**"),
        ("match", "**Matching the detector's boxes to the biologists' boxes, and cutting a patch** exactly like the training patches."),
        ("scores", "**Scores**: macro-F1 over LC/PB/DC/DCA, per-class recall, how much coral the filter throws away, and the 95% range "
                   "by resampling photos."),
        ("reference", "**The test inputs** (Part A boxes and Part B patches, every file checked against its recorded fingerprint)."),
        ("classify", "**Classifying**: each model on its own, and the ensemble (average over 3 seeds x 8 views)."),
        ("checks", "**Checks before the test, and scoring from the saved prediction files.**"),
        ("runner_sha", "**Checkpoints**: each finished unit is saved at once; a stopped run can only continue with the same setup, "
                       "and only if a recomputed unit comes out the same."),
        ("label", "**One unit of work**: one Part A photo or one batch of Part B patches."),
        ("main", "**The test procedure** (with the approval lock). Not called here."),
    ]),
    ("md", "**Integrity.** The fingerprints recorded when the test ran, compared with the files now."),
    ("code", r'''
info = json.loads((ROOT / "ops/results/stage2_test/run_info.json").read_text(encoding="utf-8"))
fs = json.loads((ROOT / "ops/configs/final_stage2.json").read_text(encoding="utf-8"))
keys = [ROOT / fs["test_labels"], ROOT / fs["part_b"]["labels"], ROOT / fs["part_b"]["crops_csv"]]
chk = pd.DataFrame([["frozen setup (config hash)", info["config_hash"], sha256(ROOT / "ops/configs/final_stage2.json")[:10]],
                    ["test runner code", info["runner_sha256"][:16], sha256(ROOT / "ops/tools/run_stage2_test.py")[:16]],
                    *[[f"answer key {i + 1}", info["answer_keys_sha256"][i][:16], sha256(p)[:16]] for i, p in enumerate(keys)]],
                   columns=["item", "recorded when the test ran", "file now"])
chk["same"] = (chk.iloc[:, 1] == chk.iloc[:, 2]).map({True: "yes", False: "NO"})
display(chk)
print({k: info[k] for k in ("started_at", "device_name", "torch", "views", "classifier_device", "detector_device", "resumed_at")},
      "(Colab clock, UTC)")
'''),
    ("md", "**The result** (`ops/results/stage2_test/result.json`). *3-model average* = the frozen ensemble; *single models* = the mean "
           "of the three cascades on their own."),
    ("code", r'''
r = json.loads((ROOT / "ops/results/stage2_test/result.json").read_text(encoding="utf-8"))
parts = {"Part A (20 photos, through the detector)": r["part_a"], "Part B (636 patches)": r["part_b"],
         "Part A + B (pass rule A10)": r["pooled"], "Part A + B, patches >= 224 px (A15)": r["pooled_ge224"]}
display(wrap(pd.DataFrame([{"set": k, "reference boxes / patches": b["n_reference"], "scored": b["n_scored"],
                            "macro-F1, 3-model average": round(b["ensemble"]["scores"]["macro_f1"], 4),
                            "95% range": b["ensemble"]["ci95"]["macro_f1"], "macro-F1, single models (mean)": b["mean"]["macro_f1"]}
                           for k, b in parts.items()])))
print(f"A10: macro-F1 {r['headline_macro_f1']} >= 0.60 -> {r['a10_verdict']}")
'''),
    ("md", "**Each model on its own** (cascade *i* = filter seed *i* + health seed *i*)."),
    ("code", r'''
pd.DataFrame({k: {f"cascade {s}": round(v["macro_f1"], 4) for s, v in b["per_seed"].items()} for k, b in parts.items()}).T
'''),
    ("md", "**Per class** (3-model average). *Recall, matched* = share of a class's patches labelled correctly among those that "
           "were scored; *recall, end to end* also counts the boxes the detector missed. Part A holds only 2 matched OTHERS boxes, "
           "so its OTHERS figure says little."),
    ("code", r'''
cls = ["LC", "PB", "DC", "DCA"]
rows = []
for k, b in list(parts.items())[:3]:
    e = b["ensemble"]["scores"]
    for c in cls:
        rows.append({"set": k, "class": c, "F1": round(e["f1"][c], 3), "recall, matched": round(e["recall_matched"][c], 3),
                     "recall, end to end": round(e["recall_end_to_end"][c], 3)})
per_class = pd.DataFrame(rows)
display(per_class.pivot(index="class", columns="set", values="F1").loc[cls, list(parts)[:3]])
fig, ax = plt.subplots(figsize=(7.5, 3.6))
for i, (k, color) in enumerate(zip(list(parts)[:3], SERIES)):
    v = per_class[per_class.set == k].set_index("class").loc[cls, "F1"]
    ax.bar(np.arange(4) + (i - 1) * 0.26, v, width=0.24, color=color, label=k)
ax.set_xticks(range(4), cls)
ax.set(ylabel="F1", ylim=(0, 1), title="F1 per health class on the test")
ax.grid(axis="x", visible=False)
ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.12), ncol=3, fontsize=8)
plt.show()
for k, b in list(parts.items())[:3]:
    e = b["ensemble"]["scores"]
    print(f"{k}: coral thrown away by the filter {e['coral_rejected']:.3f}, OTHERS correctly rejected {e['others_rejected']:.3f}")
'''),
    ("md", "**Confusion matrices** (3-model average; rows = the biologists' label, columns = the prediction; Part A counts only the "
           "boxes the detector found)."),
    ("code", r'''
codes = ["LC", "PB", "DC", "DCA", "OTHERS"]
fig, axs = plt.subplots(1, 3, figsize=(13, 4.2))
for ax, (k, b) in zip(axs, list(parts.items())[:3]):
    m = np.array(b["ensemble"]["scores"]["confusion"])
    ax.imshow(m, cmap="Blues")
    ax.grid(False)
    for i in range(5):
        for j in range(5):
            ax.text(j, i, m[i, j], ha="center", va="center", color="#fcfcfb" if m[i, j] > m.max() / 2 else "#0b0b0b", fontsize=9)
    ax.set_xticks(range(5), codes)
    ax.set_yticks(range(5), codes)
    ax.set(title=k.split(" (")[0], xlabel="predicted", ylabel="biologists' label")
plt.tight_layout()
plt.show()
'''),
    ("md", "**Live recomputation.** The scores are recomputed now from the saved prediction files with the code above (the test "
           "itself is not run again)."),
    ("code", r'''
E = read_pred(ROOT / "ops/results/stage2_test/predictions_ensemble.csv")
now = {"Part A": scores(E[E.part == "A"])["macro_f1"], "Part B": scores(E[E.part == "B"])["macro_f1"], "Part A + B": scores(E)["macro_f1"],
       "Part A + B, >= 224 px": scores(E[E.long_side >= MIN_SIDE])["macro_f1"]}
saved = [r[k]["ensemble"]["scores"]["macro_f1"] for k in ("part_a", "part_b", "pooled", "pooled_ge224")]
pd.DataFrame({"recomputed now": now, "saved result": dict(zip(now, saved))}).round(4)
'''),
])

NOTEBOOKS = [NB01, NB02, NB03, NB04, NB05, NB06, NB07, NB08, NB00]

# =====================================================================================================================================
# notebooks/README.md: one row per shared code file copied into the notebooks folder (what it does, why the notebooks need it).
LIB_DOCS = {
    "v2common": (
        "Shared basics for the whole project. Finds the project folder on whatever drive letter the SSD gets; reads settings files, "
        "including the list of inputs outside the project folder (`ops/configs/external_inputs.json`); makes file fingerprints "
        "(SHA-256) to prove a file did not change; makes class names comparable; recognises the same picture twice, by its original "
        "file name or by a 64-bit look-alike code (a difference hash, also for flipped and rotated copies); joins copies into groups; "
        "stops long writes if Windows reports disk errors.",
        "Almost every data step takes the project paths and file fingerprints from it. In 01 it also does the duplicate and look-alike "
        "detection behind the detector dataset."),
    "eval_coralnet": (
        "Scores the detector against the biologists' boxes on CoralNet photos. Reads their boxes; runs the detector on a photo (whole "
        "photo, or overlapping tiles); matches each detector box to at most one biologist's box (overlap IoU >= 0.5); computes recall, "
        "precision, F1 and AP50, with a 95% range by resampling photos 2,000 times. The det_test photos can only be opened with the "
        "approval phrase.",
        "03: the single detector test and the 3-seed range reuse its matching and scoring. 04 and 08: the frozen detector runs exactly "
        "as it was scored (its prediction function), and the Stage 2 test matches boxes with its overlap function. 05 and 07: loaded "
        "only because other shared files import it (`make_stage2_crops.py`, and in 07 also `run_stage2_test.py`)."),
    "seed_mean_ci": (
        "Computes the 95% range of the detector's recall averaged over its 3 seeds: each resample draws the photos once and applies "
        "the same draw to every seed, each seed keeping its own threshold.",
        "03: the single detector test (`run_det_test.py`) uses it for the range of the mean recall."),
    "crop_coralnet": (
        "Crops each CoralNet photo to a square (removes the top 10% of the height and the blurry sides) and keeps the photo's metadata "
        "(camera, date and time, GPS), checked tag by tag; logs every crop so that a point in a cropped photo maps back to the "
        "original.",
        "Not run by any notebook. 04, 05, 07 and 08 load it only because `exif_crop.py` borrows its list of metadata tags and its "
        "tag-reading function."),
    "jpeg_meta": (
        "Saves an edited picture as a JPEG with the original photo's metadata, almost without loss (it reuses the original's "
        "compression settings), and checks that no metadata tag was lost or changed.",
        "01: the tinted training copies are saved with it (`build_tint_augmented.py`); `color_normalize.py` imports it too."),
    "color_normalize": (
        "Colour normalisation of CoralNet photos (grey-world colour balance plus local contrast). Tried and rejected on 2026-10-16: "
        "the biologists and the models use the original colours. Kept only as a record.",
        "01: loaded only because `color_evidence.py` imports it. Not used for any data, model or result."),
    "color_evidence": (
        "First colour comparison of CoralNet and Roboflow pictures (would normalisation close the colour gap, and what does it do to "
        "white areas?). Read-only on the data. Contains `small`, which reads a picture quickly at a reduced size for measuring.",
        "01: the colour measurements (`color_evidence2.py`) use its `small` function."),
    "build_arm_c": (
        "Builds training set *arm C*: the Roboflow pictures with their tinted copies plus the 50 det_train CoralNet photos boxed by the "
        "biologists. Converts the biologists' boxes from the annotation tool's format (COCO) to the detector's format (YOLO) and checks "
        "every photo first (each boxed once, sizes as recorded, never a det_val or det_test photo or quadrat).",
        "01: the batch-6 builder (`build_arm_d.py`) reuses its box converter (`coco_to_yolo`)."),
    "exif_crop": (
        "Saves a patch (or a labeller's view) cut from a CoralNet photo with the photo's metadata kept and the image size tags "
        "updated, notes where the patch came from (photo and box), and checks every tag.",
        "04: every patch and labeller view of the batches is saved with it. 05, 07 and 08: loaded only because other shared files "
        "import it (`make_stage2_crops.py`, and in 05 also `make_stage2_batch.py`)."),
    "make_stage2_crops": (
        "The starting point of Stage 2: which CoralNet photos may be used (the pool), the training/validation split by quadrat (drawn "
        "once and saved), the frozen detector with exactly the settings and threshold it was scored with, and the crop rule (the "
        "detector box plus a 10% margin on each side).",
        "04: every batch builder takes the detector, the pool, the split and the crop rule from it. 05: the label tools take the "
        "quadrat split from it, and the test-label package its crop rule. 07 and 08: the test code runs the frozen detector and cuts "
        "patches with it."),
    "make_stage2_batch": (
        "Builds labelling batch 1 and defines how each patch is saved together with the biologist's view (a larger area of the photo "
        "with the box drawn, under a random ID).",
        "04: the builders of batches 2, 3 and 7 and the one-off metadata re-save use its saving function and settings. 05: the test "
        "labelling package uses them too."),
    "run_stage2_test": (
        "The single Stage 2 test, plus shared Stage 2 tools: loading a trained model, cutting a patch exactly like the training "
        "patches, and the scores (macro-F1 over LC/PB/DC/DCA, per-class recall, how much coral the filter throws away).",
        "07: the comparisons on validation data use its scoring and its model loading. 04: the builder of batches 2 and 3 uses its "
        "model loading and patch cutting (an earlier model picked the patches enriched for rarer classes)."),
    "stage2_select": (
        "The filter-threshold rule (the smallest threshold that keeps at least 95% of the coral patches) and the writers of the "
        "proposed final Stage 2 setup.",
        "07: the comparison code applies its threshold rule."),
    "stage2_val_compare": (
        "Scores the Stage 2 cascade on validation patches for amendments A1-A8 (each seed and the 3-model average), and finds the "
        "trained runs that belong to a label file.",
        "07: the A12-A15 code uses its run finder (`runs_for`)."),
    "train_stage2": (
        "Trains the two Stage 2 models (filter and health, ResNet50) and defines how a patch is prepared for them: resized to 224 "
        "pixels on its long side, padded to a square, normalised.",
        "04, 07 and 08: patches are prepared for the models exactly as in training (its `transforms`); 07 also takes the project "
        "folder from it. (06 shows this file's code itself.)"),
}
