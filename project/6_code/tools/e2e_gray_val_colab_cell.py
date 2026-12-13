"""The Colab cell of V2-0320 (ops/tools/e2e_gray_val.py): check the bundle against MANIFEST.json, unzip, install Ultralytics without
dependencies, run the GPU step with its outputs on Google Drive (resumable). No runtime termination here: the driver notebook does it.
Use: from e2e_gray_val_colab_cell import COLAB_CELL (laptop), paste/insert the string as one code cell."""

COLAB_CELL = r'''# V2-0320: end-to-end validation of the final setup (E3x combined + Gray Stage 2) on Colab T4. Validation photos only.
import hashlib, json, pathlib, subprocess, sys
from google.colab import drive
if not pathlib.Path("/content/drive/MyDrive").exists():
    drive.mount("/content/drive")
E2E = pathlib.Path("/content/drive/MyDrive/Thesis/V2-Colab/v2_t4_a21/e2e")
man = json.loads((E2E / "MANIFEST.json").read_text())
h = hashlib.sha256()
with open(E2E / man["zip"], "rb") as f:
    for c in iter(lambda: f.read(1 << 24), b""):
        h.update(c)
assert h.hexdigest() == man["zip_sha256"], "bundle.zip does not match MANIFEST.json: wait until Google Drive has synced it"
subprocess.run(["unzip", "-q", "-o", str(E2E / man["zip"]), "-d", "/content/e2e"], check=True)
subprocess.run([sys.executable, "-m", "pip", "install", "-q", "--no-deps", "ultralytics==8.4.173", "ultralytics-thop==2.2.2"], check=True)
(E2E / "out").mkdir(exist_ok=True)
p = subprocess.Popen([sys.executable, "-u", "/content/e2e/ops/tools/e2e_gray_val.py", "--colab-run", "--bundle", "/content/e2e",
                      "--out", str(E2E / "out"), "--device", "cuda"], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
for line in p.stdout:
    print(line, end="")
if p.wait() != 0:
    raise RuntimeError(f"e2e_gray_val.py --colab-run failed (exit {p.returncode}); rerun this cell to resume")
print("E2E done:", (E2E / "out" / "DONE.json").read_text())
'''
