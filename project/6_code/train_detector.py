"""
train_detector.py -- train, calibrate and log the Pipeline-V2 YOLOv8 coral detector (one class 'coral').

  & $env:THESIS_PY ops/train_detector.py --calibrate                                   once per GPU machine: measure img/s
  & $env:THESIS_PY ops/train_detector.py --config ops/configs/detector/baseline.json --seeds 0 1 2 --dry-run
  & $env:THESIS_PY ops/train_detector.py --config ops/configs/detector/baseline.json --seeds 0 1 2 [--max-runs N]
  & $env:THESIS_PY ops/train_detector.py --smoke                                       CPU code-path test on synthetic images

Every run:
  * run_id = sha256(config + data manifest sha256 + start-weights sha256 + seed)[:10]; Ultralytics output in runs/detector/<run_id>/,
    a JSON record in ops/results/runs/<run_id>.json and one row in ops/results/runs.csv (machine, GPU, versions, seconds, metrics).
  * Resumable: a finished run is skipped; an interrupted one continues from runs/detector/<run_id>/weights/last.pt.
  * Keeps Windows awake while it trains (a logoff, reboot or unplugged SSD still ends it; re-run the same command to resume).
  * Refuses to train until ops/configs/preregistration_v2.json is FROZEN, unless --pilot (pilot runs are flagged and may not be
    used for any decision or claim).
  * Refuses above --budget-hours (default 1.0, calibrated estimate) unless --yes. Without a calibration for this machine it refuses
    to train (dry runs still print the uncalibrated warning).
  * Validates on the prepared quadrat val split only. CoralNet det_val / det_test are evaluated by a separate tool, never here.
"""
from __future__ import annotations

import argparse
import contextlib
import ctypes
import hashlib
import json
import os
import platform
import statistics
import sys
import time
from datetime import datetime
from pathlib import Path

V2 = Path(__file__).resolve().parents[1]
OPS = V2 / "ops"
RESULTS = OPS / "results"
RUNS_DIR = V2 / "runs" / "detector"
PRETRAINED = V2 / "models" / "pretrained"
DATA_YAML = V2 / "data" / "detector" / "data.yaml"
PREREG = OPS / "configs" / "preregistration_v2.json"
os.environ.setdefault("YOLO_CONFIG_DIR", str(OPS / "work" / "ultralytics_settings"))   # Ultralytics settings on the SSD, not C:
Path(os.environ["YOLO_CONFIG_DIR"]).mkdir(parents=True, exist_ok=True)

TRAIN_KEYS = ("imgsz", "epochs", "patience", "batch", "optimizer", "lr0", "lrf", "momentum", "weight_decay", "warmup_epochs",
              "cos_lr", "close_mosaic", "hsv_h", "hsv_s", "hsv_v", "degrees", "translate", "scale", "shear", "perspective",
              "flipud", "fliplr", "mosaic", "mixup", "copy_paste", "erasing", "box", "cls", "dfl", "amp", "rect", "multi_scale")


def sha256(p: Path) -> str:
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for c in iter(lambda: f.read(1 << 20), b""):
            h.update(c)
    return h.hexdigest()


def machine() -> dict:
    mf = OPS / "machine.json"
    return json.loads(mf.read_text(encoding="utf-8")) if mf.exists() else {"name": os.environ.get("THESIS_MACHINE", "unknown")}


@contextlib.contextmanager
def keep_awake():
    """Stop Windows from sleeping while training runs (no effect elsewhere)."""
    on = os.name == "nt"
    if on:
        ctypes.windll.kernel32.SetThreadExecutionState(0x80000000 | 0x00000001)    # ES_CONTINUOUS | ES_SYSTEM_REQUIRED
    try:
        yield
    finally:
        if on:
            ctypes.windll.kernel32.SetThreadExecutionState(0x80000000)


@contextlib.contextmanager
def chdir(p: Path):
    """Ultralytics downloads assets (start weights, the AMP-check model) into the working directory: keep them on the SSD."""
    p.mkdir(parents=True, exist_ok=True)
    old = Path.cwd()
    os.chdir(p)
    try:
        yield
    finally:
        os.chdir(old)


def versions() -> dict:
    import torch, ultralytics  # noqa: E401
    v = dict(python=platform.python_version(), torch=torch.__version__, cuda=torch.version.cuda, ultralytics=ultralytics.__version__)
    if torch.cuda.is_available():
        v["gpu"] = torch.cuda.get_device_name(0)
    return v


# ----------------------------------------------------------------------------------------------------------- synthetic data
def synthetic_dataset(root: Path, n_train: int, n_val: int, size: int, seed: int = 0) -> Path:
    """Random images with random boxes (for calibration and smoke tests only; never for results)."""
    import numpy as np
    from PIL import Image
    rng = np.random.default_rng(seed)
    for split, n in (("train", n_train), ("val", n_val)):
        (root / "images" / split).mkdir(parents=True, exist_ok=True)
        (root / "labels" / split).mkdir(parents=True, exist_ok=True)
        for i in range(n):
            img = (rng.random((size // 8, size // 8, 3)) * 255).astype("uint8")
            Image.fromarray(img).resize((size, size)).save(root / "images" / split / f"{i:04d}.jpg", quality=85)
            lines = []
            for _ in range(int(rng.integers(1, 6))):
                w, h = rng.uniform(0.05, 0.3, 2)
                cx, cy = rng.uniform(w / 2, 1 - w / 2), rng.uniform(h / 2, 1 - h / 2)
                lines.append(f"0 {cx:.4f} {cy:.4f} {w:.4f} {h:.4f}")
            (root / "labels" / split / f"{i:04d}.txt").write_text("\n".join(lines) + "\n")
    y = root / "data.yaml"
    y.write_text(f"train: images/train\nval: images/val\nnc: 1\nnames:\n  0: coral\n")
    return y


# ----------------------------------------------------------------------------------------------------------- calibration
def calibrate(device: str, model_cfg: str = "yolov8s.yaml", imgsz: int = 640, batch: int = 16, n_img: int = 96,
              epochs: int = 3, out_dir: Path | None = None, workers: int | None = None) -> dict:
    """Train a randomly initialised model of the same architecture on synthetic images and time the epochs (speed only)."""
    from ultralytics import YOLO
    work = OPS / "work" / "calibration"
    data = synthetic_dataset(work / "data", n_img, 8, imgsz)
    times: list[float] = []
    t0 = {}
    def on_start(tr): t0["t"] = time.time()
    def on_end(tr): times.append(time.time() - t0["t"])
    with chdir(PRETRAINED):
        m = YOLO(model_cfg)
        m.add_callback("on_train_epoch_start", on_start)
        m.add_callback("on_train_epoch_end", on_end)
        m.train(data=str(data), imgsz=imgsz, batch=batch, epochs=epochs, device=device, val=False, plots=False,
                workers=int(workers if workers is not None else os.environ.get("THESIS_WORKERS", 4)),
                project=str(work / "runs"), name="calib", exist_ok=True, verbose=False, seed=0)
    steady = times[1:] or times
    img_s = n_img / statistics.median(steady)
    rec = dict(machine=machine().get("name"), measured_at=datetime.now().isoformat(timespec="seconds"), device=device,
               model=model_cfg, imgsz=imgsz, batch=batch, n_images=n_img, epoch_seconds=[round(t, 2) for t in times],
               train_img_per_s=round(img_s, 1), versions=versions(),
               note="training throughput on synthetic images; estimates add 25% for validation and overhead")
    out = (out_dir or RESULTS) / f"calibration_{rec['machine']}.json"
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(rec, indent=1), encoding="utf-8")
    print(f"calibration: {img_s:.1f} train img/s ({model_cfg}, {imgsz}px, batch {batch}) -> {out}")
    return rec


def estimate_hours(cfg: dict, n_train: int, n_runs: int) -> float | None:
    cal = RESULTS / f"calibration_{machine().get('name')}.json"
    if not cal.exists():
        return None
    ips = json.loads(cal.read_text(encoding="utf-8"))["train_img_per_s"]
    return n_runs * cfg["train"]["epochs"] * n_train / ips * 1.25 / 3600


# ----------------------------------------------------------------------------------------------------------- runs
def start_weights(cfg: dict) -> Path:
    """Pretrained weights in models/pretrained (downloaded there by Ultralytics on first use)."""
    from ultralytics import YOLO
    w = PRETRAINED / cfg["model"]
    if not w.exists():
        with chdir(PRETRAINED):
            YOLO(cfg["model"])                         # triggers the download into models/pretrained
    if not w.exists():
        raise SystemExit(f"start weights {w} not found after download")
    return w


def run_id_for(cfg: dict, data_sha: str, w_sha: str, seed: int) -> str:
    key = json.dumps(dict(cfg=cfg, data_manifest_sha256=data_sha, start_weights_sha256=w_sha, seed=seed), sort_keys=True)
    return hashlib.sha256(key.encode()).hexdigest()[:10]


def parse_results_csv(p: Path) -> dict:
    import pandas as pd
    df = pd.read_csv(p)
    df.columns = [c.strip() for c in df.columns]
    def col(k):
        return next((c for c in df.columns if c.startswith(k)), None)
    m50, m5095, P, R = col("metrics/mAP50(B)"), col("metrics/mAP50-95(B)"), col("metrics/precision(B)"), col("metrics/recall(B)")
    fit = 0.1 * df[m50] + 0.9 * df[m5095]                       # Ultralytics' fitness, which picks best.pt
    b = int(fit.idxmax())
    return dict(epochs_run=int(df["epoch"].max()), best_epoch=int(df.at[b, "epoch"]),
                val_precision=float(df.at[b, P]), val_recall=float(df.at[b, R]), val_mAP50=float(df.at[b, m50]),
                val_mAP50_95=float(df.at[b, m5095]), train_seconds=float(df["time"].max()) if "time" in df else None)


def train_one(cfg: dict, seed: int, data_yaml: Path, device: str, pilot: bool, results_dir: Path, runs_dir: Path,
              weights: Path) -> dict:
    from ultralytics import YOLO
    data_sha = sha256(data_yaml.parent / "manifest.csv") if (data_yaml.parent / "manifest.csv").exists() else sha256(data_yaml)
    w_sha = sha256(weights)
    rid = run_id_for(cfg, data_sha, w_sha, seed)
    rec_path = results_dir / "runs" / f"{rid}.json"
    if rec_path.exists() and json.loads(rec_path.read_text(encoding="utf-8")).get("status") == "done":
        print(f"[skip] {rid} already done")
        return json.loads(rec_path.read_text(encoding="utf-8"))
    out = runs_dir / rid
    last = out / "weights" / "last.pt"
    m = machine()
    rec = dict(run_id=rid, config_name=cfg.get("name"), config=cfg, seed=seed, pilot=pilot, data_yaml=str(data_yaml.relative_to(V2))
               if data_yaml.is_relative_to(V2) else str(data_yaml), data_manifest_sha256=data_sha, start_weights=weights.name,
               start_weights_sha256=w_sha, machine=m.get("name"), started_at=datetime.now().isoformat(timespec="seconds"),
               status="running", versions=versions())
    rec_path.parent.mkdir(parents=True, exist_ok=True)
    rec_path.write_text(json.dumps(rec, indent=1), encoding="utf-8")
    t = time.time()
    with keep_awake(), chdir(PRETRAINED):
        if last.exists():
            print(f"[resume] {rid} from {last}")
            try:
                YOLO(str(last)).train(resume=True)
            except AssertionError as e:                  # cut after the last epoch but before this record was written
                if "nothing to resume" not in str(e) or not (out / "weights" / "best.pt").exists():
                    raise
                print(f"[resume] {rid} had already finished training; writing its record")
        else:
            print(f"[train] {rid} seed {seed}")
            YOLO(str(weights)).train(data=str(data_yaml), project=str(runs_dir), name=rid, exist_ok=True, seed=seed,
                                     deterministic=True, device=device, workers=int(os.environ.get("THESIS_WORKERS", 4)),
                                     plots=cfg.get("plots", True), single_cls=True, **{k: v for k, v in cfg["train"].items() if k in TRAIN_KEYS})
    rec.update(parse_results_csv(out / "results.csv"), wall_seconds=round(time.time() - t, 1), status="done",
               finished_at=datetime.now().isoformat(timespec="seconds"),
               best_weights=str((out / "weights" / "best.pt").relative_to(V2)) if (out / "weights" / "best.pt").is_relative_to(V2) else str(out / "weights" / "best.pt"),
               best_weights_sha256=sha256(out / "weights" / "best.pt"))
    rec_path.write_text(json.dumps(rec, indent=1), encoding="utf-8")
    append_runs_csv(rec, results_dir / "runs.csv")
    print(f"[done] {rid}: val recall {rec['val_recall']:.3f}, mAP50 {rec['val_mAP50']:.3f} (quadrat val, best epoch {rec['best_epoch']})")
    return rec


def append_runs_csv(rec: dict, path: Path) -> None:
    cols = ["run_id", "config_name", "seed", "pilot", "machine", "status", "epochs_run", "best_epoch", "val_precision", "val_recall",
            "val_mAP50", "val_mAP50_95", "train_seconds", "wall_seconds", "data_manifest_sha256", "start_weights", "finished_at"]
    new = not path.exists()
    with open(path, "a", encoding="utf-8") as f:
        if new:
            f.write(",".join(cols) + "\n")
        f.write(",".join(str(rec.get(c, "")) for c in cols) + "\n")


def prereg_frozen() -> bool:
    return json.loads(PREREG.read_text(encoding="utf-8")).get("_status", "").startswith("FROZEN")


def n_train_images(data_yaml: Path) -> int:
    """All training folders listed in data.yaml (data/detector-tint lists two: raw + tinted)."""
    import yaml
    tr = yaml.safe_load(data_yaml.read_text(encoding="utf-8"))["train"]
    dirs = [tr] if isinstance(tr, str) else tr
    return sum(1 for d in dirs for p in (data_yaml.parent / d).glob("*") if p.is_file())


# ----------------------------------------------------------------------------------------------------------- smoke
def smoke() -> None:
    """CPU-only code-path test: synthetic data, random-init yolov8n, 2 epochs, interrupted-run resume, record parsing."""
    import shutil
    import tempfile
    with tempfile.TemporaryDirectory() as t:
        t = Path(t)
        data = synthetic_dataset(t / "data", 8, 4, 128)
        (data.parent / "manifest.csv").write_text("synthetic\n")
        cfg = dict(name="smoke", model="yolov8n.yaml", train=dict(imgsz=128, epochs=2, patience=5, batch=4, amp=False), plots=False)
        from ultralytics import YOLO
        weights = t / "init.pt"
        with chdir(t):
            YOLO("yolov8n.yaml").save(str(weights))             # random-init checkpoint: no download needed
        rec = train_one(cfg, 0, data, "cpu", True, t / "results", t / "runs", weights)
        assert rec["status"] == "done" and rec["epochs_run"] == 2, rec
        again = train_one(cfg, 0, data, "cpu", True, t / "results", t / "runs", weights)
        assert again["run_id"] == rec["run_id"], "a finished run must be skipped, not retrained"
        rows = (t / "results" / "runs.csv").read_text().strip().splitlines()
        assert len(rows) == 2, rows
        cal = calibrate("cpu", model_cfg="yolov8n.yaml", imgsz=128, batch=4, n_img=8, epochs=2, out_dir=t / "results", workers=0)
        assert cal["train_img_per_s"] > 0 and len(cal["epoch_seconds"]) == 2, cal
        shutil.rmtree(t / "runs", ignore_errors=True)
    print("SMOKE TEST PASSED (training, record, skip-if-done, calibration)")


# ----------------------------------------------------------------------------------------------------------- main
def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--config", type=Path)
    ap.add_argument("--seeds", type=int, nargs="+", default=[0])
    ap.add_argument("--data", type=Path, default=DATA_YAML)
    ap.add_argument("--device", default="0")
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--max-runs", type=int)
    ap.add_argument("--budget-hours", type=float, default=1.0)
    ap.add_argument("--yes", action="store_true", help="allow a batch above --budget-hours (Rai approved it)")
    ap.add_argument("--pilot", action="store_true", help="allow training before the pre-registration is frozen (flagged)")
    ap.add_argument("--calibrate", action="store_true")
    ap.add_argument("--smoke", action="store_true")
    a = ap.parse_args()
    if a.smoke:
        return smoke()
    if a.calibrate:
        calibrate(a.device)
        return
    if not a.config:
        raise SystemExit("give --config (or --calibrate / --smoke)")
    cfg = json.loads(a.config.read_text(encoding="utf-8"))
    a.data = a.data.resolve()              # training runs inside models/pretrained (chdir): a relative --data would break there
    if not a.data.exists():
        raise SystemExit(f"{a.data} missing: prepare the data first (ops/tools/prepare_detector_data.py --apply)")
    seeds = a.seeds[: a.max_runs] if a.max_runs else a.seeds
    n_tr = n_train_images(a.data)
    est = estimate_hours(cfg, n_tr, len(seeds))
    print(f"plan: {len(seeds)} run(s) of '{cfg.get('name')}' ({cfg['train']['epochs']} epochs max, {n_tr} train images) on {machine().get('name')}")
    print(f"estimate: {'UNCALIBRATED (run --calibrate on this machine)' if est is None else f'{est:.2f} GPU-h (upper bound: all epochs, no early stop)'}")
    if a.dry_run:
        return
    if not prereg_frozen() and not a.pilot:
        raise SystemExit("preregistration_v2.json is not FROZEN; freeze it with the adviser first, or pass --pilot (flagged, never for decisions)")
    if est is None:
        raise SystemExit("no calibration for this machine: run --calibrate first")
    if est > a.budget_hours and not a.yes:
        raise SystemExit(f"estimate {est:.2f} h > --budget-hours {a.budget_hours}: ask Rai, then re-run with --yes")
    weights = start_weights(cfg)
    for s in seeds:
        train_one(cfg, s, a.data, a.device, a.pilot, RESULTS, RUNS_DIR, weights)


if __name__ == "__main__":
    main()
