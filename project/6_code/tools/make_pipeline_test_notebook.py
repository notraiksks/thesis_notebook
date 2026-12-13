"""make_pipeline_test_notebook.py -- V2-0499: one-cell Colab notebook (T4) for the approved complete-pipeline run
(42f4825b65) from Drive V2-Colab/v2_pipeline_test (bundle made by e2e_gray_test.py --pack --apply; no test key inside).
Writes chunk outputs to the same Drive folder (resumable), SESSION_STATUS.json, ends the runtime (runtime.unassign()) unless stopped by hand.
Scoring is done on the laptop only (e2e_gray_test.py --score --out <copy of out>).
Use: & $env:THESIS_PY ops/tools/make_pipeline_test_notebook.py"""
import json
from pathlib import Path

V2 = Path(__file__).resolve().parents[2]
DRIVE = Path("G:/My Drive/Thesis/V2-Colab/v2_pipeline_test")

CELL = r'''# V2-0499: approved complete-pipeline run (42f4825b65) on a Colab GPU. No test key here; scoring is on the laptop.
import datetime, hashlib, json, pathlib, subprocess, sys, time, traceback
from google.colab import drive, runtime
if not pathlib.Path("/content/drive/MyDrive").exists():
    drive.mount("/content/drive")
D = pathlib.Path("/content/drive/MyDrive/Thesis/V2-Colab/v2_pipeline_test")
STATUS = {"started": datetime.datetime.now().isoformat(timespec="seconds"), "steps": {}}
end_runtime = True
def note(step, **kw):
    STATUS["steps"][step] = {"time": datetime.datetime.now().isoformat(timespec="seconds"), **kw}
    (D / "SESSION_STATUS.json").write_text(json.dumps(STATUS, indent=1))
    print(step, kw, flush=True)
try:
    gpu = subprocess.run(["nvidia-smi", "--query-gpu=name,memory.total", "--format=csv,noheader"], capture_output=True, text=True).stdout.strip()
    note("setup", gpu=gpu)
    man = json.loads((D / "MANIFEST.json").read_text())
    assert man["contains_test_key"] is False
    h = hashlib.sha256()
    with open(D / man["zip"], "rb") as f:
        for c in iter(lambda: f.read(1 << 24), b""):
            h.update(c)
    assert h.hexdigest() == man["zip_sha256"], "bundle.zip does not match MANIFEST.json: wait until Google Drive has synced it"
    if not pathlib.Path("/content/e2e/ops/tools/e2e_gray_test.py").exists():
        subprocess.run(["unzip", "-q", "-o", str(D / man["zip"]), "-d", "/content/e2e"], check=True)
    subprocess.run([sys.executable, "-m", "pip", "install", "-q", "--no-deps", "ultralytics==8.4.173", "ultralytics-thop==2.2.2"], check=True)
    t0 = time.time()
    p = subprocess.Popen([sys.executable, "-u", "/content/e2e/ops/tools/e2e_gray_test.py", "--approval", "APPROVE V2 TEST 42f4825b65",
                          "--infer", "--table", "/content/e2e/table.csv", "--device", "cuda", "--out", str(D / "out")], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
    for line in p.stdout:
        print(line, end="")
    if p.wait() != 0:
        raise RuntimeError(f"inference failed (exit {p.returncode}); re-run this cell to resume")
    note("inference", ok=True, minutes=round((time.time() - t0) / 60, 1))
    STATUS["finished_ok"] = True
except KeyboardInterrupt:
    end_runtime = False
    note("stopped_by_hand", ok=False)
except BaseException as e:
    note("error", ok=False, error=repr(e), trace=traceback.format_exc()[-3000:])
finally:
    STATUS["ended"] = datetime.datetime.now().isoformat(timespec="seconds")
    try:
        (D / "SESSION_STATUS.json").write_text(json.dumps(STATUS, indent=1))
        drive.flush_and_unmount()
    except Exception as e:
        print("Drive flush failed:", e)
    if end_runtime:
        print("Ending the runtime now (runtime.unassign()).", flush=True)
        runtime.unassign()
    else:
        print("Stopped by hand: the runtime is NOT ended. End it with Runtime > Disconnect and delete runtime.")
'''

MD = ("# V2-0499 · Complete pipeline on the 188 test images (42f4825b65) on a Colab GPU\n\n"
      "Runtime: **T4 GPU**, High-RAM. Run the one code cell and keep the tab open. It checks `bundle.zip` against `MANIFEST.json`, "
      "runs the complete pipeline on the 188 test images (outputs in `out/`, resumable), writes `SESSION_STATUS.json` and ends the runtime. "
      "The test key is not in this folder; scoring is done once on the laptop.")


def main() -> None:
    compile(CELL.replace("from google.colab import drive, runtime", ""), "cell", "exec")
    nb = {"nbformat": 4, "nbformat_minor": 5,
          "metadata": {"accelerator": "GPU", "colab": {"gpuType": "T4", "machine_shape": "hm", "provenance": []},
                       "kernelspec": {"display_name": "Python 3", "name": "python3"}, "language_info": {"name": "python"}},
          "cells": [{"cell_type": "markdown", "id": "intro", "metadata": {}, "source": MD},
                    {"cell_type": "code", "id": "run", "metadata": {}, "execution_count": None, "outputs": [], "source": CELL}]}
    local = V2 / "ops" / "work" / "e2e_gray_test" / "V2_pipeline_test_colab.ipynb"
    local.parent.mkdir(parents=True, exist_ok=True)
    local.write_text(json.dumps(nb, indent=1), encoding="utf-8")
    if DRIVE.is_dir():
        (DRIVE / local.name).write_text(local.read_text(encoding="utf-8"), encoding="utf-8")
        print("written", DRIVE / local.name)
    print("written", local)


if __name__ == "__main__":
    main()
