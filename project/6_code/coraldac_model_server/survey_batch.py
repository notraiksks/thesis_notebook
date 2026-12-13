"""
survey_batch.py -- V2-0386: analyse the CoralNet survey photos for the CoralDAC web app on a Colab GPU instead of the Modal worker
(Rai, 2026-11-13: Modal is only for photos that visitors upload; the survey photos are analysed in one Colab session and loaded
into the database as results).

Runs the FINAL pipeline through ops/tools/coraldac_api.Pipeline from the model bundle of the Modal worker (make_bundle.py,
ops/work/modal_bundle/<id>: E3x combined detector -> Gray b20 Stage 2, final_stage2_gray_b20.json 42f4825b65), i.e. the code and the
weights a visitor's upload goes through. No labels are read anywhere and nothing is scored: this is not an evaluation.

  laptop : & $env:THESIS_PY webapp/serving/survey_batch.py --pack [--subset non-test] [--limit N] [--apply]
           -> <Drive>/V2-Colab/coraldac_survey/{bundle.zip, MANIFEST.json, CoralDAC_survey_colab.ipynb}
  Colab  : the notebook runs  survey_batch.py --colab-run --bundle /content/survey --out <that Drive folder>/out
           -> out/chunk_000.zip ... (per photo: json/<id>.json = the pipeline answer, display/<id>.webp, thumb/<id>.webp), DONE.json
  laptop : webapp/serving/survey_ingest.py loads the chunks into R2 + Supabase.

Subsets: "non-test" (default) = every photo that is not a test photo (ops/results/coralnet_photo_roles.csv, names and roles only).
"test" / "all" put model output on the test photos on public display: gate G1, needs --approval "APPROVE V2 TEST 42f4825b65"
typed by Rai. The photos' file stems are their ids in the web app (unique over the whole survey).
"""
from __future__ import annotations

import argparse
import hashlib
import io
import json
import shutil
import sys
import tempfile
import time
import zipfile
from datetime import datetime
from pathlib import Path

HERE = Path(__file__).resolve().parent
V2 = HERE.parents[1]
BUNDLE_ID = "134563ead9"
MODEL_BUNDLE = V2 / "ops" / "work" / "modal_bundle" / BUNDLE_ID
ROLES = V2 / "ops" / "results" / "coralnet_photo_roles.csv"
TEST_COLS = ["det_test", "s2_test_partA", "s2_test_partB", "any_test"]
PHRASE = "APPROVE V2 TEST 42f4825b65"
DRIVE_SUB = {"non-test": "V2-Colab/coraldac_survey", "test": "V2-Colab/coraldac_survey_test", "all": "V2-Colab/coraldac_survey_all"}
CHUNK = 100
SIDES = (("display", 2048), ("thumb", 480))          # = modal_app.Worker.analyse


def sha256_file(p: Path) -> str:
    """1 MB reads, each retried: a 16 MB read from the Google Drive folder failed with OSError 22 on the laptop (V2-0386)"""
    h = hashlib.sha256()
    with open(p, "rb") as f:
        while True:
            pos = f.tell()
            for attempt in range(6):
                try:
                    b = f.read(1 << 20)
                    break
                except OSError:
                    if attempt == 5:
                        raise
                    time.sleep(5 * (attempt + 1))
                    f.seek(pos)
            if not b:
                break
            h.update(b)
    return h.hexdigest()


# ------------------------------------------------------------------------------------------------------------- pack (laptop)
def photo_table(subset: str):
    import pandas as pd
    r = pd.read_csv(ROLES)
    cols = [c for c in TEST_COLS if c in r.columns]
    assert "any_test" in cols and len(cols) == len(TEST_COLS), f"role columns missing in {ROLES}"
    r["is_test"] = r[cols].fillna(False).astype(bool).any(axis=1)
    r["id"] = [Path(p).stem for p in r.new_relpath]
    assert r.id.str.upper().is_unique, "file stems are not unique: they cannot be photo ids"
    keep = r if subset == "all" else r[r.is_test] if subset == "test" else r[~r.is_test]
    return keep[["id", "new_relpath", "is_test"]].sort_values("new_relpath").reset_index(drop=True)


def pack(drive: Path, subset: str, approval: str, limit: int, apply: bool, finish: bool = False) -> None:
    if subset != "non-test" and approval != PHRASE:
        sys.exit(f'subset "{subset}" shows model output on test photos (gate G1): it needs --approval "{PHRASE}" typed by Rai')
    tab = photo_table(subset)
    if subset == "non-test":
        assert not tab.is_test.any()
    if limit:
        tab = tab.groupby(tab.new_relpath.str.split("/").str[:2].str.join("/"), group_keys=False).head(max(1, limit // 6)).head(limit)
    man_models = json.loads((MODEL_BUNDLE / "MANIFEST.json").read_text(encoding="utf-8"))
    files: list[tuple[Path, str]] = [(MODEL_BUNDLE / rel, rel) for rel in man_models["files"]]
    for p, rel in files:
        assert p.is_file(), f"model bundle file missing: {rel} (run make_bundle.py)"
    files.append((MODEL_BUNDLE / "MANIFEST.json", "MODEL_MANIFEST.json"))
    files.append((Path(__file__).resolve(), "survey_batch.py"))
    photos = [(V2 / "data" / "Coralnet" / rel, f"data/Coralnet/{rel}") for rel in tab.new_relpath]
    for p, rel in photos:
        assert p.is_file(), f"photo missing: {rel}"
    size = sum(p.stat().st_size for p, _ in files + photos)
    print(f"subset {subset}: {len(tab)} photos ({int(tab.is_test.sum())} test photos), model bundle {BUNDLE_ID} "
          f"({len(man_models['files'])} files), total {size / 1e9:.2f} GB")
    dst = drive / DRIVE_SUB[subset]
    if not apply:
        print(f"dry run: add --apply to write {dst}")
        return
    # an interrupted pack leaves only bundle.zip (MANIFEST.json is written last): that zip is overwritten
    if dst.exists() and any(p.name != "bundle.zip" for p in dst.iterdir()):
        sys.exit(f"{dst} is not empty: remove it or move it away first")
    dst.mkdir(parents=True, exist_ok=True)
    z = dst / "bundle.zip"
    want = {rel: p.stat().st_size for p, rel in files + photos}
    if finish:
        # --finish: the zip was written but the manifest step failed; check the zip's contents instead of writing 6 GB again
        with zipfile.ZipFile(z) as zf:
            got = {i.filename: i.file_size for i in zf.infolist()}
            assert zf.read("photos.csv").decode() == tab.to_csv(index=False).replace("\r\n", "\n") or \
                zf.read("photos.csv").decode().replace("\r\n", "\n") == tab.to_csv(index=False).replace("\r\n", "\n"), "photos.csv differs"
        got.pop("photos.csv")
        got.pop("survey_batch.py"); want.pop("survey_batch.py")   # this script may have been edited since (its run code is what the zip holds)
        assert got == want, f"bundle.zip does not hold the expected files ({len(got)} vs {len(want)}): pack again without --finish"
        print(f"bundle.zip holds the expected {len(want)} files (names and sizes) + photos.csv", flush=True)
    else:
        with zipfile.ZipFile(z, "w", zipfile.ZIP_STORED) as zf:
            for p, rel in files + photos:
                zf.write(p, rel)
            zf.writestr("photos.csv", tab.to_csv(index=False))
    man = {"made_at": datetime.now().isoformat(timespec="seconds"), "entry": "V2-0386", "subset": subset, "zip": "bundle.zip",
           "zip_sha256": sha256_file(z), "zip_bytes": z.stat().st_size, "n_photos": len(tab), "n_test_photos": int(tab.is_test.sum()),
           "model_bundle": BUNDLE_ID, "stage2_config_hash": man_models.get("stage2_config_hash"), "chunk": CHUNK}
    (dst / "MANIFEST.json").write_text(json.dumps(man, indent=1), encoding="utf-8")
    (dst / "CoralDAC_survey_colab.ipynb").write_text(json.dumps(notebook(DRIVE_SUB[subset], len(tab)), indent=1), encoding="utf-8")
    print(json.dumps(man, indent=1))
    print(f"written {dst}")


# ------------------------------------------------------------------------------------------------------------- run (Colab)
def webps(data: bytes) -> dict[str, bytes]:
    """display and thumbnail copies, made exactly as the Modal worker makes them"""
    from PIL import Image, ImageOps
    im = ImageOps.exif_transpose(Image.open(io.BytesIO(data))).convert("RGB")
    out = {}
    for kind, side in SIDES:
        c = im.copy()
        c.thumbnail((side, side))
        buf = io.BytesIO()
        c.save(buf, format="WEBP", quality=85)
        out[kind] = buf.getvalue()
    return out


def colab_run(bundle: Path, out: Path, device: str, limit: int = 0) -> None:
    import csv
    sys.path[:0] = [str(bundle / "ops" / "tools"), str(bundle / "ops")]
    import coraldac_api
    assert Path(coraldac_api.V2).resolve() == bundle.resolve(), f"code root {coraldac_api.V2} is not the bundle {bundle}"
    with open(bundle / "photos.csv", newline="", encoding="utf-8") as f:
        photos = list(csv.DictReader(f))
    if limit:
        photos = photos[:limit]
    out.mkdir(parents=True, exist_ok=True)
    t_load = time.time()
    pipe = coraldac_api.Pipeline(device)
    if device.startswith("cuda"):                       # the detector config says cpu (laptop); same weights on the GPU (as e2e_gray_val)
        import eval_coralnet as ec
        pipe.det.fns = [ec.ultralytics_predict_fn(str(bundle / d["weights"]), "0") for d in pipe.det.cfg["detectors"]]
    t_load = time.time() - t_load
    chunks = [photos[i:i + CHUNK] for i in range(0, len(photos), CHUNK)]
    t0, n_new, n_det, errors = time.time(), 0, 0, []
    for k, chunk in enumerate(chunks):
        final = out / f"chunk_{k:03d}.zip"
        if final.exists():
            print(f"chunk {k + 1}/{len(chunks)}: already done", flush=True)
            continue
        tmp = Path(tempfile.gettempdir()) / f"coraldac_chunk_{k:03d}.zip"          # local disk first, then one copy to Drive
        chunk_errors = []
        with zipfile.ZipFile(tmp, "w", zipfile.ZIP_STORED) as zf:
            for ph in chunk:
                try:
                    data = (bundle / "data" / "Coralnet" / ph["new_relpath"]).read_bytes()
                    res = pipe.classify(data)
                    res.update(id=ph["id"], relpath=ph["new_relpath"], sha256=hashlib.sha256(data).hexdigest(), model_bundle=BUNDLE_ID,
                               device=device)
                    pics = webps(data)
                    zf.writestr(f"json/{ph['id']}.json", json.dumps(res))
                    for kind, b in pics.items():
                        zf.writestr(f"{kind}/{ph['id']}.webp", b)
                    n_new += 1
                    n_det += len(res["detections"])
                except Exception as e:  # noqa: BLE001  one bad photo must not end the session
                    chunk_errors.append({"id": ph["id"], "error": f"{type(e).__name__}: {e}"[:500]})
            zf.writestr("errors.json", json.dumps(chunk_errors))
        errors += chunk_errors
        shutil.copyfile(tmp, out / (final.name + ".part"))
        (out / (final.name + ".part")).rename(final)
        tmp.unlink()
        rate = (time.time() - t0) / max(n_new, 1)
        print(f"chunk {k + 1}/{len(chunks)}: {len(chunk) - len(chunk_errors)} photos, {len(chunk_errors)} errors | "
              f"{rate:.1f} s/photo so far", flush=True)
    done = {"finished": datetime.now().isoformat(timespec="seconds"), "photos": len(photos), "chunks": len(chunks),
            "analysed_this_session": n_new, "detections_this_session": n_det, "errors": errors, "device": device,
            "load_seconds": round(t_load, 1), "run_seconds": round(time.time() - t0, 1), "models": pipe.models,
            "model_bundle": BUNDLE_ID}
    (out / "DONE.json").write_text(json.dumps(done, indent=1), encoding="utf-8")
    print(json.dumps({k: v for k, v in done.items() if k != "errors"}, indent=1), f"\nerrors: {len(errors)}", flush=True)


# ------------------------------------------------------------------------------------------------------------- notebook
CELL = r'''# V2-0386: CoralDAC survey photos through the final pipeline on one Colab GPU. No labels, no scoring. Re-run this cell to resume.
import datetime, hashlib, json, pathlib, subprocess, sys, time, traceback
from google.colab import drive, runtime
if not pathlib.Path("/content/drive/MyDrive").exists():
    drive.mount("/content/drive")
HOME = pathlib.Path("/content/drive/MyDrive/Thesis/__DRIVE_SUB__")
STATUS = {"started": datetime.datetime.now().isoformat(timespec="seconds"), "steps": {}}
end_runtime = True
def note(step, **kw):
    STATUS["steps"][step] = {"time": datetime.datetime.now().isoformat(timespec="seconds"), **kw}
    (HOME / "SESSION_STATUS.json").write_text(json.dumps(STATUS, indent=1))
    print(step, kw, flush=True)
try:
    gpu = subprocess.run(["nvidia-smi", "--query-gpu=name,memory.total", "--format=csv,noheader"], capture_output=True, text=True).stdout.strip()
    note("setup", gpu=gpu)
    man = json.loads((HOME / "MANIFEST.json").read_text())
    if not pathlib.Path("/content/survey/photos.csv").exists():
        h = hashlib.sha256()
        with open(HOME / man["zip"], "rb") as f:
            for c in iter(lambda: f.read(1 << 24), b""):
                h.update(c)
        assert h.hexdigest() == man["zip_sha256"], "bundle.zip does not match MANIFEST.json: wait until Google Drive has synced it"
        subprocess.run(["unzip", "-q", "-o", str(HOME / man["zip"]), "-d", "/content/survey"], check=True)
    subprocess.run([sys.executable, "-m", "pip", "install", "-q", "--no-deps", "ultralytics==8.4.173", "ultralytics-thop==2.2.2"], check=True)
    import torch
    note("environment", torch=torch.__version__, cuda=torch.cuda.is_available())
    assert torch.cuda.is_available(), "no GPU: choose Runtime > Change runtime type > GPU"
    t0 = time.time()
    p = subprocess.Popen([sys.executable, "-u", "/content/survey/survey_batch.py", "--colab-run", "--bundle", "/content/survey",
                          "--out", str(HOME / "out"), "--device", "cuda"], stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
    for line in p.stdout:
        print(line, end="")
    if p.wait() != 0:
        raise RuntimeError(f"survey_batch.py --colab-run failed (exit {p.returncode}); re-run this cell to resume")
    note("survey", ok=True, minutes=round((time.time() - t0) / 60, 1))
    STATUS["finished_ok"] = True
except KeyboardInterrupt:
    end_runtime = False
    note("stopped_by_hand", ok=False)
except BaseException as e:
    note("error", ok=False, error=repr(e), trace=traceback.format_exc()[-3000:])
finally:
    STATUS["ended"] = datetime.datetime.now().isoformat(timespec="seconds")
    try:
        (HOME / "SESSION_STATUS.json").write_text(json.dumps(STATUS, indent=1))
        drive.flush_and_unmount()
    except Exception as e:
        print("Drive flush failed:", e)
    if end_runtime:
        print("Ending the runtime now (runtime.unassign()).", flush=True)
        runtime.unassign()
    else:
        print("Stopped by hand: the runtime is NOT ended. End it with Runtime > Disconnect and delete runtime.")
'''


def notebook(drive_sub: str, n: int) -> dict:
    cell = CELL.replace("__DRIVE_SUB__", drive_sub)
    compile(cell.replace("from google.colab import drive, runtime", ""), "cell", "exec")
    md = ("# V2-0386 · CoralDAC survey photos on Colab\n\n"
          "Runtime: **GPU (L4 or T4), High-RAM**. Run the one code cell and keep the tab open. It checks `bundle.zip` against "
          f"`MANIFEST.json`, runs the final pipeline (E3x combined detector, Gray b20 Stage 2) on {n} survey photos, writes "
          "`out/chunk_###.zip` (100 photos each, resumable: re-run the cell) and `out/DONE.json`, then ends the runtime itself. "
          "No labels are read and nothing is scored.")
    return {"nbformat": 4, "nbformat_minor": 5,
            "metadata": {"accelerator": "GPU", "colab": {"gpuType": "L4", "machine_shape": "hm", "provenance": []},
                         "kernelspec": {"display_name": "Python 3", "name": "python3"}, "language_info": {"name": "python"}},
            "cells": [{"cell_type": "markdown", "id": "intro", "metadata": {}, "source": md},
                      {"cell_type": "code", "id": "run", "metadata": {}, "execution_count": None, "outputs": [], "source": cell}]}


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--pack", action="store_true")
    ap.add_argument("--colab-run", action="store_true")
    ap.add_argument("--subset", choices=sorted(DRIVE_SUB), default="non-test")
    ap.add_argument("--approval", default="", help=f'for --subset test/all: "{PHRASE}"')
    ap.add_argument("--drive", type=Path, default=Path("G:/My Drive/Thesis"))
    ap.add_argument("--limit", type=int, default=0, help="pack or run only N photos (pilot / check)")
    ap.add_argument("--apply", action="store_true")
    ap.add_argument("--finish", action="store_true", help="with --pack --apply: bundle.zip exists, only check it and write the manifest")
    ap.add_argument("--bundle", type=Path)
    ap.add_argument("--out", type=Path)
    ap.add_argument("--device", default="cuda")
    a = ap.parse_args()
    if a.pack:
        pack(a.drive, a.subset, a.approval, a.limit, a.apply, a.finish)
    elif a.colab_run:
        assert a.bundle and a.out, "--colab-run needs --bundle and --out"
        colab_run(a.bundle, a.out, a.device, a.limit)
    else:
        ap.print_help()


if __name__ == "__main__":
    main()
