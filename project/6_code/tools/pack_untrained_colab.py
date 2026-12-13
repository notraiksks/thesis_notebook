"""
pack_untrained_colab.py -- the Colab bundle for notebook 07 of notebooks/final_workflow (amendment A8; Rai, 2026-11-01, V2-0192), as
notebooks/ENVIRONMENT.md section 5 lists it: notebooks/, models/, data/detector, detector-tint, detector-armC, detector-armD,
detector-armE and detector-armE3x, paths kept below the project folder, without Ultralytics label caches (*.cache).

Left out of notebooks/: old_workflow/ (saved outputs show test results) and records/results/stage2_test, records/results/det_test
(the Stage 2 test predictions hold the test labels): notebook 07 needs none of them. Every packed notebook must be saved without
outputs. Nothing else from data/ is packed (no CoralNet photos, no biologists' labels, no test material).

Written to <drive>/V2-Colab/v2_untrained_a8/:
  v2_untrained_07.zip            STORED (JPEGs do not compress)
  MANIFEST.json                  sha256 and file count of the zip (the Colab setup cell refuses a zip that does not match, e.g. while
                                 Google Drive is still syncing), sha256 of the E3x list manifest and of the pre-registration
  V2_untrained_07_colab.ipynb    notebooks/final_workflow/07_detector_training.ipynb with ONE cell added at the top: mount Drive,
                                 check the zip, unzip to /content/v2, link reproduction/ to Drive (a dropped session loses nothing),
                                 install Ultralytics 8.4.173 without dependencies, set THESIS_WORKERS = min(8, CPUs) and
                                 THESIS_MACHINE = colab_l4 as the adopted Colab notebook does, start in notebooks/final_workflow.
                                 The other cells are unchanged.
  reproduction/                  the folder the link points to (07 writes its runs there)

  & $env:THESIS_PY ops/tools/pack_untrained_colab.py --drive "G:\\My Drive\\Thesis"            dry run (counts and sizes)
  & $env:THESIS_PY ops/tools/pack_untrained_colab.py --drive "G:\\My Drive\\Thesis" --apply

--step 12 (Gray workflow, V2-0318; Colab T4 High-RAM since 2026-11-09): to <drive>/V2-Colab/v2_t4_a21/:
  v2_untrained_12.zip   notebooks/ (same exclusions), models/pretrained/ (with sam2.1_b.pt), data/external/, quadrat_splits.csv and
                        crops/ + crops.csv of data/stage2-crops/batch1..9 (no test/ folder, no label sheet, no Part B patch)
  reproduction/final_workflow/11_stage2_labels/data/stage2-crops/b20/   from the laptop's real notebook 11 output
  MANIFEST.json, V2_T4_session_colab.ipynb (ONE cell: setup, the end-to-end validation step if ops/tools/e2e_gray_val_colab_cell.py
                        exists, notebook 12 run with nbclient (executed copy saved to executed/ after every cell), then
                        drive.flush_and_unmount() and runtime.unassign() whether it finished or failed; a manual Interrupt keeps the runtime)
  (The A16 bundle of V2-0259, notebooks 12 + 13 on b17, is history: ops/work/backups/pack_untrained_colab.py.*)
"""
from __future__ import annotations

import argparse
import json
import sys
from datetime import datetime
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from colab_sync import sha256, write_zip  # noqa: E402

V2 = Path(__file__).resolve().parents[2]
DATA_DIRS = ("detector", "detector-tint", "detector-armC", "detector-armD", "detector-armE", "detector-armE3x")
NB_SKIP = ("old_workflow", "records/results/stage2_test", "records/results/det_test")
FOLDER = "v2_untrained_a8"
DRIVE_DIR = f"/content/drive/MyDrive/Thesis/V2-Colab/{FOLDER}"
NOTEBOOK = V2 / "notebooks" / "final_workflow" / "07_detector_training.ipynb"

SETUP_TEMPLATE = '''# Colab setup, added by ops/tools/pack_untrained_colab.py (notebooks/ENVIRONMENT.md, section 5). Runtime: L4 GPU.
import hashlib, json, os, pathlib, subprocess
from google.colab import drive
drive.mount("/content/drive")
B = pathlib.Path("DRIVE_DIR")
man = json.loads((B / "MANIFEST.json").read_text())
h = hashlib.sha256()
with open(B / "ZIP_NAME", "rb") as f:
    for c in iter(lambda: f.read(1 << 24), b""):
        h.update(c)
assert h.hexdigest() == man["zip_sha256"], "ZIP_NAME does not match MANIFEST.json: wait until Google Drive has synced it"
subprocess.run(["unzip", "-q", "-n", str(B / "ZIP_NAME"), "-d", "/content/v2"], check=True)
(B / "reproduction").mkdir(exist_ok=True)
link = pathlib.Path("/content/v2/reproduction")
if not link.exists():
    link.symlink_to(B / "reproduction", target_is_directory=True)
subprocess.run(["pip", "install", "-q", "--no-deps", "ultralytics==8.4.173", "ultralytics-thop==2.2.2"], check=True)
os.environ["THESIS_WORKERS"] = str(min(8, os.cpu_count()))   # as the adopted Colab notebook, cell 5 (frozen D3x runs: workers 8)
os.environ["THESIS_MACHINE"] = "colab_l4"
os.chdir("/content/v2/notebooks/final_workflow")
import torch
print("machine colab_l4 | CPUs", os.cpu_count(), "| data loader workers", os.environ["THESIS_WORKERS"])
print(os.getcwd(), "| torch", torch.__version__, "| GPU", torch.cuda.get_device_name(0) if torch.cuda.is_available() else "NONE")
'''


def setup_cell(folder: str, zip_name: str) -> str:
    return SETUP_TEMPLATE.replace("DRIVE_DIR", f"/content/drive/MyDrive/Thesis/V2-Colab/{folder}").replace("ZIP_NAME", zip_name)


SETUP_CELL = setup_cell(FOLDER, "v2_untrained_07.zip")

# --step 12 (Gray workflow, V2-0318; replaces the A16 bundle of V2-0259): notebook 12 on Colab T4 High-RAM, one session, driver
# notebook that runs 12 (and the end-to-end validation step when its tool exists) and always ends the runtime (runtime.unassign()).
FOLDER_12 = "v2_t4_a21"
ZIP_12 = "v2_untrained_12.zip"
SETUP_CELL_12 = setup_cell(FOLDER_12, ZIP_12).replace("Runtime: L4 GPU.", "Runtime: T4 GPU, High-RAM.").replace(
    "colab_l4", "colab_t4")
NOTEBOOKS_12 = [V2 / "notebooks" / "final_workflow" / "12_stage2_training.ipynb"]
B19_REL = "reproduction/final_workflow/11_stage2_labels/data/stage2-crops/b20"   # b20 = b19_review + Batch 9 corrections (V2-0338)
STAGE2_BATCHES = [f"batch{n}" for n in range(1, 10)]


def notebook_files() -> list[Path]:
    nb = V2 / "notebooks"
    out = [p for p in sorted(nb.rglob("*")) if p.is_file()
           and not any(s in ("__pycache__", ".ipynb_checkpoints") for s in p.relative_to(nb).parts)
           and not any(p.relative_to(nb).as_posix() == s or p.relative_to(nb).as_posix().startswith(s + "/") for s in NB_SKIP)]
    for p in out:
        if p.suffix == ".ipynb" and any(c.get("outputs") for c in json.loads(p.read_text(encoding="utf-8"))["cells"]):
            sys.exit(f"{p} holds outputs: pack only notebooks saved without outputs")
    return out + sorted(p for p in (V2 / "models" / "pretrained").iterdir() if p.is_file())


def files() -> list[Path]:
    out = notebook_files()
    for d in DATA_DIRS:
        if not (V2 / "data" / d).is_dir():
            sys.exit(f"data/{d} missing")
        out += sorted(p for p in (V2 / "data" / d).rglob("*") if p.is_file() and p.suffix != ".cache")
    return out


def files_12() -> list[Path]:
    """Notebook 12: crops/ and crops.csv of batches 1-9 only (no test/ folder, no label sheet, no Part B patch)."""
    out = notebook_files() + sorted(p for p in (V2 / "data" / "external").rglob("*") if p.is_file())
    out.append(V2 / "data" / "stage2-crops" / "quadrat_splits.csv")
    s2 = V2 / "data" / "stage2-crops"
    part_b = {p.stem for p in (s2 / "test" / "part_b" / "crops").glob("*.jpg")}       # file names only, to refuse any Part B patch
    for b in STAGE2_BATCHES:
        crops = sorted(p for p in (s2 / b / "crops").glob("*.jpg"))
        if not crops:
            sys.exit(f"data/stage2-crops/{b}/crops is empty")
        if {p.stem for p in crops} & part_b:
            sys.exit(f"{b}/crops holds a Part B test patch")
        out += crops + [s2 / b / "crops.csv"]
    a20 = [V2 / "data" / "a20" / n for n in ("boxes.csv", "labels_source.csv", "README.md")]      # A20 schema (V2-0324)
    if sha256(a20[1]) != sha256(V2 / "data" / "stage2-crops" / "b20" / "labels_consensus.csv"):
        sys.exit("data/a20/labels_source.csv is not the b20 training file byte for byte")
    out += a20
    for p in out:
        rel = p.relative_to(V2).as_posix()
        if rel == "data/a20/labels_source.csv":
            continue
        if "/test/" in f"/{rel}" or "Stage2-Labelling" in rel or p.name.startswith("labels"):
            sys.exit(f"refusing to pack {rel}: test material or a label sheet")
    return out


def b19_files() -> list[Path]:
    d = V2 / B19_REL
    if not (d / "labels_consensus.csv").exists():
        sys.exit(f"{B19_REL}/labels_consensus.csv missing: run notebook 11 of final_workflow for real first")
    if sha256(d / "labels_consensus.csv") != sha256(V2 / "data" / "stage2-crops" / "b20" / "labels_consensus.csv"):
        sys.exit("notebook 11's b20 differs from data/stage2-crops/b20/labels_consensus.csv")
    return sorted(d.glob("*.csv")) + sorted(d.glob("*.json"))


def colab_notebook(path: Path = NOTEBOOK, setup: str = SETUP_CELL) -> dict:
    nb = json.loads(path.read_text(encoding="utf-8"))
    cell = {"cell_type": "code", "execution_count": None, "id": "colab-setup", "metadata": {}, "outputs": [],
            "source": setup.splitlines(keepends=True)}
    nb["cells"] = [cell] + nb["cells"]
    nb["metadata"]["accelerator"] = "GPU"
    nb["metadata"]["colab"] = {"gpuType": "L4", "provenance": []}
    return nb


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--drive", type=Path, required=True, help='the Thesis folder on Google Drive, e.g. "G:\\My Drive\\Thesis"')
    ap.add_argument("--apply", action="store_true")
    ap.add_argument("--step", choices=["07", "12"], default="07", help="07: detector (A8); 12: notebook 12, Gray, Colab T4 (V2-0318)")
    ap.add_argument("--no-e2e", action="store_true", help="--step 12: leave the end-to-end validation step out of the driver")
    a = ap.parse_args()
    if a.step == "12":
        return main_12(a)
    fs = files()
    by = {}
    for p in fs:
        top = "/".join(p.relative_to(V2).parts[:2])
        n, s = by.get(top, (0, 0))
        by[top] = (n + 1, s + p.stat().st_size)
    for k, (n, s) in by.items():
        print(f"{k:28s} {n:5d} files {s / 1e6:8.1f} MB")
    print(f"total {len(fs)} files, {sum(s for _, s in by.values()) / 1e9:.2f} GB")
    if not a.apply:
        print("dry run: add --apply")
        return
    base = a.drive / "V2-Colab" / FOLDER
    (base / "reproduction").mkdir(parents=True, exist_ok=True)
    zsha = write_zip(fs, base / "v2_untrained_07.zip")
    man = {"created": datetime.now().isoformat(timespec="seconds"), "zip": "v2_untrained_07.zip", "zip_sha256": zsha, "files": len(fs),
           "notebook_07_sha256": sha256(NOTEBOOK), "e3x_manifest_sha256": sha256(V2 / "data" / "detector-armE3x" / "manifest.csv"),
           "preregistration_sha256": sha256(V2 / "ops" / "configs" / "preregistration_v2.json")}
    (base / "MANIFEST.json").write_text(json.dumps(man, indent=1), encoding="utf-8")
    (base / "V2_untrained_07_colab.ipynb").write_text(json.dumps(colab_notebook(), indent=1, ensure_ascii=False), encoding="utf-8")
    print(f"written to {base}: v2_untrained_07.zip ({(base / 'v2_untrained_07.zip').stat().st_size / 1e9:.2f} GB, sha256 {zsha[:12]}), "
          "MANIFEST.json, V2_untrained_07_colab.ipynb\nWait until Google Drive for desktop shows the files as synced before starting Colab.")


DRIVER_TEMPLATE = r'''# V2 T4 session (V2-0318), written by ops/tools/pack_untrained_colab.py --step 12. Runtime: T4 GPU, High-RAM.
# Runs: setup -> [end-to-end validation of the frozen final setup] -> notebook 12 (SAM outlines + six Gray runs).
# The runtime is ENDED in every case when this cell stops (finished or failed); only a manual stop (Interrupt) keeps it.
import datetime, json, os, pathlib, sys, time, traceback
from google.colab import drive, runtime
B = pathlib.Path("DRIVE_DIR")
STATUS = {"started": datetime.datetime.now().isoformat(timespec="seconds"), "steps": {}}
def note(step, **kw):
    STATUS["steps"][step] = {"time": datetime.datetime.now().isoformat(timespec="seconds"), **kw}
    print(f"[{STATUS['steps'][step]['time']}] {step}: { {k: v for k, v in kw.items() if k != 'trace'} }", flush=True)
    try:
        (B / "SESSION_STATUS.json").write_text(json.dumps(STATUS, indent=1))
    except Exception:
        pass
end_runtime = True
try:
SETUP_BLOCK
    note("setup", ok=True, gpu=torch.cuda.get_device_name(0) if torch.cuda.is_available() else "NONE")
    assert torch.cuda.is_available(), "no GPU: Runtime > Change runtime type > T4 GPU"
CALIB_BLOCK
E2E_BLOCK
    import nbformat
    from nbclient import NotebookClient
    src = pathlib.Path("/content/v2/notebooks/final_workflow/12_stage2_training.ipynb")
    out = B / "executed" / "12_stage2_training.ipynb"
    out.parent.mkdir(exist_ok=True)
    nb = nbformat.read(src, as_version=4)
    t0 = time.time()
    def saved(cell=None, cell_index=None, execute_reply=None, **_):
        nbformat.write(nb, out)
        if cell_index is not None:
            print(f"  notebook 12: cell {cell_index + 1}/{len(nb.cells)} done, {(time.time() - t0) / 60:.1f} min", flush=True)
    client = NotebookClient(nb, timeout=None, kernel_name="python3", resources={"metadata": {"path": str(src.parent)}},
                            on_cell_executed=saved)
    try:
        client.execute()
    finally:
        saved()
    note("notebook_12", ok=True, minutes=round((time.time() - t0) / 60, 1), executed_copy=str(out))
    STATUS["finished_ok"] = True
except KeyboardInterrupt:
    end_runtime = False
    note("stopped_by_hand", ok=False)
except BaseException as e:
    note("error", ok=False, error=repr(e), trace=traceback.format_exc()[-3000:])
finally:
    STATUS["ended"] = datetime.datetime.now().isoformat(timespec="seconds")
    try:
        (B / "SESSION_STATUS.json").write_text(json.dumps(STATUS, indent=1))
        drive.flush_and_unmount()
    except Exception as e:
        print("Drive flush failed:", e)
    if end_runtime:
        print("Ending the runtime now (runtime.unassign()).", flush=True)
        runtime.unassign()
    else:
        print("Stopped by hand: the runtime is NOT ended. End it with Runtime > Disconnect and delete runtime.")
'''

CALIB_TEMPLATE = r'''try:
    # T4 calibration (V2-0322): the frozen recipe's settings (fp32, cudnn deterministic, benchmark off, batch 32, 224 px, 2 loader
    # workers as in train_stage2.py), measured on this machine; nothing here changes how the models are trained.
    import glob, subprocess as sp
    from torchvision.models import resnet50
    from PIL import Image
    torch.backends.cudnn.deterministic, torch.backends.cudnn.benchmark = True, False
    dev = torch.device("cuda")
    def timed(fn, n, warm):
        for _ in range(warm):
            fn()
        torch.cuda.synchronize(); t = time.time()
        for _ in range(n):
            fn()
        torch.cuda.synchronize(); return (time.time() - t) / n
    m = resnet50().to(dev); opt = torch.optim.AdamW(m.parameters(), lr=1e-4); lf = torch.nn.CrossEntropyLoss()
    xb, yb = torch.randn(32, 3, 224, 224, device=dev), torch.randint(0, 4, (32,), device=dev)
    def step():
        opt.zero_grad(); lf(m(xb), yb).backward(); opt.step()
    train_ips = 32 / timed(step, 40, 8)
    m.eval(); xe = torch.randn(64, 3, 224, 224, device=dev)
    with torch.no_grad():
        eval_ips = 64 / timed(lambda: m(xe), 30, 5)
    peak_gb = torch.cuda.max_memory_allocated() / 1e9
    del m, opt, xb, xe; torch.cuda.empty_cache()
    sys.path.insert(0, "/content/v2/notebooks")
    import train_stage2 as ts
    crops = sorted(glob.glob("/content/v2/data/stage2-crops/batch1/crops/*.jpg"))[:200]
    small = [ts.Letterbox(224)(Image.open(p).convert("RGB")) for p in crops]
    tf = ts.transforms(True, 224)
    t = time.time()
    for im in small:
        tf(im)
    cpu_ms = (time.time() - t) / len(small) * 1000
    loader_ips = 2 * 1000 / cpu_ms
    from ultralytics import SAM
    sam = SAM("/content/v2/models/pretrained/sam2.1_b.pt")
    def sam_one(p):
        im = Image.open(p).convert("RGB"); w, h = im.size
        sam.predict(np.ascontiguousarray(np.asarray(im)[..., ::-1]), bboxes=[[0.1 * w, 0.1 * h, 0.9 * w, 0.9 * h]], device="cuda", verbose=False)
    import numpy as np
    for p in crops[:3]:
        sam_one(p)
    t = time.time()
    for p in crops[3:23]:
        sam_one(p)
    sam_s = (time.time() - t) / 20
    del sam; torch.cuda.empty_cache()
    WORK = WORKLOAD
    eff = min(train_ips, loader_ips)
    est = {"sam_outlines_h": 8844 * sam_s / 3600, "caches_h": 8844 * 2 * 0.012 / 3600,
           "training_h": sum(e * nt for e, nt, nv in WORK) / eff / 3600,
           "validation_h": sum(e * nv for e, nt, nv in WORK) / min(eval_ips, loader_ips * 3) / 3600,
           "d8_outputs_h": sum(8 * nv for e, nt, nv in WORK) / eval_ips / 3600}
    est["notebook_12_h"] = round(sum(est.values()) * 1.15, 2)
    gpu = sp.run(["nvidia-smi", "--query-gpu=name,memory.total,driver_version", "--format=csv,noheader"], capture_output=True, text=True).stdout.strip()
    ram = os.sysconf("SC_PAGE_SIZE") * os.sysconf("SC_PHYS_PAGES") / 1e9
    cal = {"machine": "colab_t4", "measured_at": datetime.datetime.now().isoformat(timespec="seconds"), "gpu": gpu,
           "cpus": os.cpu_count(), "ram_gb": round(ram, 1), "torch": torch.__version__,
           "resnet50_fp32_deterministic": {"train_img_per_s_b32": round(train_ips, 1), "eval_img_per_s_b64": round(eval_ips, 1),
                                          "peak_gpu_memory_gb": round(peak_gb, 2)},
           "loader": {"cpu_ms_per_train_image": round(cpu_ms, 2), "img_per_s_with_2_workers": round(loader_ips, 1),
                      "bottleneck": "data loading" if loader_ips < train_ips else "GPU"},
           "sam21_base_s_per_patch": round(sam_s, 3), "workload_from_frozen_runs": WORK,
           "estimate_hours": {k: round(v, 2) for k, v in est.items()},
           "note": "estimate assumes the new runs stop after as many rounds as the frozen L4 runs; +15% overhead"}
    (B / "calibration_colab_t4.json").write_text(json.dumps(cal, indent=1))
    note("calibration", ok=True, train_img_per_s=round(train_ips, 1), eval_img_per_s=round(eval_ips, 1),
         loader_img_per_s=round(loader_ips, 1), sam_s_per_patch=round(sam_s, 3), notebook_12_estimate_h=est["notebook_12_h"],
         cpus=os.cpu_count(), ram_gb=round(ram, 1))
except Exception as e:
    note("calibration", ok=False, error=repr(e), trace=traceback.format_exc()[-1500:])
'''

E2E_TEMPLATE = '''try:
    os.chdir("/content/v2")
E2E_CODE
    note("end_to_end_validation", ok=True)
except Exception as e:
    note("end_to_end_validation", ok=False, error=repr(e), trace=traceback.format_exc()[-2000:])
finally:
    os.chdir("/content/v2/notebooks/final_workflow")
'''


def indent(code: str, n: int) -> str:
    return "\n".join((" " * n + line) if line.strip() else "" for line in code.strip("\n").splitlines())


def e2e_code() -> str | None:
    """The end-to-end validation step (ops/tools/e2e_gray_val_colab_cell.py, V2-0320), if that tool exists."""
    try:
        sys.path.insert(0, str(V2 / "ops" / "tools"))
        from e2e_gray_val_colab_cell import COLAB_CELL
        return COLAB_CELL
    except ImportError:
        return None


def driver_source(folder: str = FOLDER_12, with_e2e: bool = True) -> str:
    setup = SETUP_CELL_12.split("\n", 1)[1].replace("from google.colab import drive\n", "")
    e2e = e2e_code() if with_e2e else None
    block = (indent(E2E_TEMPLATE.replace("E2E_CODE", indent(e2e, 4)), 4) if e2e
             else '    note("end_to_end_validation", ok=None, skipped="tool not packed")')
    return (DRIVER_TEMPLATE.replace("DRIVE_DIR", f"/content/drive/MyDrive/Thesis/V2-Colab/{folder}")
            .replace("SETUP_BLOCK", indent(setup, 4))
            .replace("CALIB_BLOCK", indent(CALIB_TEMPLATE.replace("WORKLOAD", repr(workload())), 4))
            .replace("E2E_BLOCK", block))


def workload() -> list[list[int]]:
    """[rounds run, training patches, validation patches] per frozen Gray run (final_stage2_gray_b20.json, V2-0354), with the b20
    health counts (6,703 / 1,051): what notebook 12 is expected to process."""
    fin = json.loads((V2 / "ops" / "configs" / "final_stage2_gray_b20.json").read_text(encoding="utf-8"))
    out = []
    for s in fin["seeds"]:
        for task in ("filter", "health"):
            r = json.loads((V2 / "runs" / "stage2" / s[f"{task}_run"] / "run.json").read_text(encoding="utf-8"))
            out.append([int(r["epochs_run"]), 7599 if task == "filter" else 6703, 1245 if task == "filter" else 1051])
    return out


def driver_notebook(with_e2e: bool = True) -> dict:
    md = ("# V2 T4 session: retrain the final Stage 2 (Gray) with notebook 12\n\n"
          "1. Runtime > Change runtime type > **T4 GPU**, **High-RAM** on.\n"
          "2. Wait until Google Drive shows the `v2_t4_a21` files as synced.\n"
          "3. Run the one code cell below and keep this tab open. Progress is printed and written to `SESSION_STATUS.json` "
          "on Drive; the executed notebook 12 is saved to `executed/` after every cell.\n"
          "4. When everything is done (or if a step fails) the cell ends the runtime by itself. Running it again resumes: "
          "the outlines (`masks.zip`) and finished runs are kept in `reproduction/` on Drive.\n")
    src = driver_source(with_e2e=with_e2e)
    compile(src.replace("%cd", "#cd"), "driver", "exec")
    return {"cells": [{"cell_type": "markdown", "id": "intro", "metadata": {}, "source": md.splitlines(keepends=True)},
                      {"cell_type": "code", "execution_count": None, "id": "session", "metadata": {}, "outputs": [],
                       "source": src.splitlines(keepends=True)}],
            "metadata": {"accelerator": "GPU", "colab": {"gpuType": "T4", "machine_shape": "hm", "provenance": []},
                         "kernelspec": {"display_name": "Python 3", "name": "python3"}, "language_info": {"name": "python"}},
            "nbformat": 4, "nbformat_minor": 5}


def main_12(a) -> None:
    import shutil
    fs, b19 = files_12(), b19_files()
    by = {}
    for p in fs:
        top = "/".join(p.relative_to(V2).parts[:3])
        n, s = by.get(top, (0, 0))
        by[top] = (n + 1, s + p.stat().st_size)
    for k, (n, s) in by.items():
        print(f"{k:40s} {n:5d} files {s / 1e6:8.1f} MB")
    print(f"zip: {len(fs)} files, {sum(s for _, s in by.values()) / 1e9:.2f} GB; + {B19_REL}: {[p.name for p in b19]}")
    nb = driver_notebook(not a.no_e2e)
    print("driver notebook compiles; end-to-end step:", "included" if (e2e_code() and not a.no_e2e) else "not included")
    if not a.apply:
        print("dry run: add --apply (uploads to Google Drive)")
        return
    base = a.drive / "V2-Colab" / FOLDER_12
    if (base / ZIP_12).exists():
        sys.exit(f"{base / ZIP_12} exists: remove it or use another folder name")
    dst = base / B19_REL
    dst.mkdir(parents=True, exist_ok=True)
    for p in b19:
        shutil.copyfile(p, dst / p.name)                                # Drive for desktop: plain copy (V2 lesson: no Copy-Item)
    zsha = write_zip(fs, base / ZIP_12)
    man = {"created": datetime.now().isoformat(timespec="seconds"), "zip": ZIP_12, "zip_sha256": zsha, "files": len(fs),
           "notebooks_sha256": {p.name: sha256(p) for p in NOTEBOOKS_12},
           "labels_b20_sha256": sha256(dst / "labels_consensus.csv"),
           "final_stage2_gray_b20_sha256": sha256(V2 / "ops" / "configs" / "final_stage2_gray_b20.json"),
           "preregistration_stage2_sha256": sha256(V2 / "ops" / "configs" / "preregistration_stage2.json")}
    (base / "MANIFEST.json").write_text(json.dumps(man, indent=1), encoding="utf-8")
    (base / "V2_T4_session_colab.ipynb").write_text(json.dumps(nb, indent=1, ensure_ascii=False), encoding="utf-8")
    print(f"written to {base}: {ZIP_12} ({(base / ZIP_12).stat().st_size / 1e9:.2f} GB, sha256 {zsha[:12]}), b20 labels, "
          "MANIFEST.json, V2_T4_session_colab.ipynb\nWait until Google Drive for desktop shows the files as synced.")


if __name__ == "__main__":
    main()
