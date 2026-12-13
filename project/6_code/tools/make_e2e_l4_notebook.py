"""make_e2e_l4_notebook.py -- V2-0350: one-cell Colab notebook that runs the end-to-end validation (e2e_gray_val.py --colab-run) for
BOTH Stage 2 setups (frozen Gray 95643e7e62 and the b20 + outline-D retrain) on one GPU from the bundle in
Drive V2-Colab/v2_l4_e2e (packed with `e2e_gray_val.py --pack --setups frozen,new --drive-sub V2-Colab/v2_l4_e2e --apply`).
Validation photos only. Resumable per photo (re-run the cell). Ends the runtime itself (runtime.unassign()) unless stopped by hand.
Use: & $env:THESIS_PY ops/tools/make_e2e_l4_notebook.py [--out <file>]   (default: Drive folder + ops/work/e2e_gray_val/)"""
import argparse
import json
import shutil
from pathlib import Path

V2 = Path(__file__).resolve().parents[2]

CELL = r'''# V2-0350: end-to-end validation, frozen Gray + new Gray, on one Colab GPU (L4). Validation photos only. Re-run this cell to resume.
import datetime, hashlib, json, pathlib, subprocess, sys, time, traceback
from google.colab import drive, runtime
if not pathlib.Path("/content/drive/MyDrive").exists():
    drive.mount("/content/drive")
E2E = pathlib.Path("/content/drive/MyDrive/Thesis/V2-Colab/v2_l4_e2e")
STATUS = {"started": datetime.datetime.now().isoformat(timespec="seconds"), "steps": {}}
end_runtime = True
def note(step, **kw):
    STATUS["steps"][step] = {"time": datetime.datetime.now().isoformat(timespec="seconds"), **kw}
    (E2E / "SESSION_STATUS.json").write_text(json.dumps(STATUS, indent=1))
    print(step, kw, flush=True)
try:
    gpu = subprocess.run(["nvidia-smi", "--query-gpu=name,memory.total", "--format=csv,noheader"], capture_output=True, text=True).stdout.strip()
    note("setup", gpu=gpu)
    man = json.loads((E2E / "MANIFEST.json").read_text())
    h = hashlib.sha256()
    with open(E2E / man["zip"], "rb") as f:
        for c in iter(lambda: f.read(1 << 24), b""):
            h.update(c)
    assert h.hexdigest() == man["zip_sha256"], "bundle.zip does not match MANIFEST.json: wait until Google Drive has synced it"
    if not pathlib.Path("/content/e2e/table.csv").exists():
        subprocess.run(["unzip", "-q", "-o", str(E2E / man["zip"]), "-d", "/content/e2e"], check=True)
    subprocess.run([sys.executable, "-m", "pip", "install", "-q", "--no-deps", "ultralytics==8.4.173", "ultralytics-thop==2.2.2"], check=True)
    import torch
    note("environment", torch=torch.__version__, cuda=torch.cuda.is_available())
    for setup in ("frozen", "new"):
        out = E2E / f"out_{setup}"
        if (out / "DONE.json").exists():
            note(setup, ok=True, skipped="already done")
            continue
        t0 = time.time()
        p = subprocess.Popen([sys.executable, "-u", "/content/e2e/ops/tools/e2e_gray_val.py", "--colab-run", "--bundle", "/content/e2e",
                              "--out", str(out), "--device", "cuda", "--setup", setup],
                             stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
        for line in p.stdout:
            print(line, end="")
        if p.wait() != 0:
            raise RuntimeError(f"e2e_gray_val.py --colab-run --setup {setup} failed (exit {p.returncode}); re-run this cell to resume")
        note(setup, ok=True, minutes=round((time.time() - t0) / 60, 1))
    STATUS["finished_ok"] = True
except KeyboardInterrupt:
    end_runtime = False
    note("stopped_by_hand", ok=False)
except BaseException as e:
    note("error", ok=False, error=repr(e), trace=traceback.format_exc()[-3000:])
finally:
    STATUS["ended"] = datetime.datetime.now().isoformat(timespec="seconds")
    try:
        (E2E / "SESSION_STATUS.json").write_text(json.dumps(STATUS, indent=1))
        drive.flush_and_unmount()
    except Exception as e:
        print("Drive flush failed:", e)
    if end_runtime:
        print("Ending the runtime now (runtime.unassign()).", flush=True)
        runtime.unassign()
    else:
        print("Stopped by hand: the runtime is NOT ended. End it with Runtime > Disconnect and delete runtime.")
'''


def notebook() -> dict:
    md = ("# V2-0350 · End-to-end validation on Colab L4: frozen Gray and the retrained Gray\n\n"
          "Runtime: **L4 GPU**, High-RAM. Run the one code cell and keep the tab open. It checks `bundle.zip` against `MANIFEST.json`, "
          "runs E3x combined -> Gray Stage 2 on the 268 Stage 2 validation photos for both setups (outputs in `out_frozen/`, "
          "`out_new/`, resumable per photo), writes `SESSION_STATUS.json` and ends the runtime itself. No test photo is in the bundle.")
    return {"nbformat": 4, "nbformat_minor": 5,
            "metadata": {"accelerator": "GPU", "colab": {"gpuType": "L4", "machine_shape": "hm", "provenance": []},
                         "kernelspec": {"display_name": "Python 3", "name": "python3"}, "language_info": {"name": "python"}},
            "cells": [{"cell_type": "markdown", "id": "intro", "metadata": {}, "source": md},
                      {"cell_type": "code", "id": "run", "metadata": {}, "execution_count": None, "outputs": [], "source": CELL}]}


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--drive", type=Path, default=Path("G:/My Drive/Thesis"))
    a = ap.parse_args()
    compile(CELL.replace("from google.colab import drive, runtime", ""), "cell", "exec")
    local = V2 / "ops" / "work" / "e2e_gray_val" / "V2_L4_e2e_colab.ipynb"
    local.write_text(json.dumps(notebook(), indent=1), encoding="utf-8")
    dst = a.drive / "V2-Colab" / "v2_l4_e2e"
    if dst.is_dir():
        shutil.copyfile(local, dst / local.name)
        print("written", dst / local.name)
    print("written", local)


if __name__ == "__main__":
    main()
