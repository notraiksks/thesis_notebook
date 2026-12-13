"""
train_stage2.py -- Stage 2 classifiers (ops/configs/preregistration_stage2.json, DRAFT until frozen with the adviser):
  --task filter : CORAL (LC/PB/DC/DCA) vs OTHERS        metric: balanced accuracy on val
  --task health : LC / PB / DC / DCA (CORAL crops only)  metric: macro-F1 on val
ResNet50 (ImageNet IMAGENET1K_V2 weights from models/pretrained), 224 px (long side resized, padded to square with the ImageNet mean),
AdamW lr 1e-4 wd 1e-4, batch 32, <= 40 epochs, early stopping on the val metric (patience 8), inverse-frequency class weights;
augmentation: flips, 90-degree rotations, small scale/translate, brightness/contrast +-10% (no hue/saturation change: health is colour).
Inputs: labels.csv from ops/tools/stage2_labels.py (status 'used', split train/val) + the crops folder. Never test labels.
Output: runs/stage2/<run_id>/ (best.pt, history.csv, val_predictions.csv, run.json) + one row in ops/results/stage2_runs.csv.

  & $env:THESIS_PY ops/train_stage2.py --task health --labels data/stage2-crops/batch1/labels.csv --seeds 0 1 2 --device 0
  smoke test (synthetic labels, nothing logged): --smoke
"""
from __future__ import annotations

import argparse
import contextlib
import hashlib
import json
import os
import random
import sys
import tempfile
import time
from datetime import datetime
from pathlib import Path

import numpy as np
import pandas as pd
import torch
import torchvision
from PIL import Image
from torch import nn
from torch.utils.data import DataLoader, Dataset, WeightedRandomSampler
from torchvision import transforms as T
from torchvision.models import resnet50

V2 = Path(__file__).resolve().parents[1]
WEIGHTS = V2 / "models" / "pretrained" / "resnet50-11ad3fa6.pth"
RESULTS = V2 / "ops" / "results" / "stage2_runs.csv"
HEALTH = ["LC", "PB", "DC", "DCA"]
CLASSES = {"filter": ["CORAL", "OTHERS"], "health": HEALTH, "five": HEALTH + ["OTHERS"]}
MEAN, STD = (0.485, 0.456, 0.406), (0.229, 0.224, 0.225)
RECIPE = dict(arch="resnet50", weights="IMAGENET1K_V2", imgsz=224, optimizer="AdamW", lr=1e-4, weight_decay=1e-4, batch=32,
              epochs=40, patience=8, class_weights="inverse_frequency", aug="flip+rot90+affine(0.05,0.9-1.1)+bc0.1")
# Amendments A1-A3 of preregistration_stage2.json (V2-0073): overrides on top of RECIPE; "base" = RECIPE unchanged (same run_ids)
VARIANTS = {"base": {},
            "px320": dict(imgsz=320),
            "gentle": dict(lr=3e-5, label_smoothing=0.1, translate=0.10, scale=(0.8, 1.2), aug="flip+rot90+affine(0.10,0.8-1.2)+bc0.1"),
            "balanced": dict(sampler="balanced", class_weights="none")}     # A5 L2: balanced batches replace the loss weights


def letterbox(im: Image.Image, size: int) -> Image.Image:
    im = im.convert("RGB")
    s = size / max(im.size)
    im = im.resize((max(1, round(im.size[0] * s)), max(1, round(im.size[1] * s))), Image.BILINEAR)
    out = Image.new("RGB", (size, size), tuple(int(255 * m) for m in MEAN))
    out.paste(im, ((size - im.size[0]) // 2, (size - im.size[1]) // 2))
    return out


class Letterbox:
    def __init__(self, size: int):
        self.size = size

    def __call__(self, im):
        return letterbox(im, self.size)


class Rot90:
    """Random multiple of 90 degrees from torch's RNG (seeded per worker and epoch by the DataLoader generator)."""
    def __call__(self, x):
        return torch.rot90(x, int(torch.randint(0, 4, (1,))), dims=(1, 2))


def transforms(train: bool, size: int, translate: float = 0.05, scale: tuple = (0.9, 1.1)):
    base = [Letterbox(size)]
    if train:
        base += [T.RandomHorizontalFlip(), T.RandomVerticalFlip(), T.RandomAffine(0, translate=(translate, translate), scale=scale,
                                                                                    fill=tuple(int(255 * m) for m in MEAN)),
                 T.ColorJitter(brightness=0.1, contrast=0.1)]
    base += [T.ToTensor()] + ([Rot90()] if train else []) + [T.Normalize(MEAN, STD)]
    return T.Compose(base)


class Crops(Dataset):
    def __init__(self, df: pd.DataFrame, crops_dir: Path, tf):
        dirs = [V2 / d for d in df.crop_dir] if "crop_dir" in df else [crops_dir] * len(df)     # crop_dir: combined batches (A4)
        self.p, self.y, self.tf = [d / f"{c}.jpg" for d, c in zip(dirs, df.crop_id)], df.y.to_numpy(), tf

    def __len__(self):
        return len(self.p)

    def __getitem__(self, i):
        return self.tf(Image.open(self.p[i])), int(self.y[i])


def task_frame(labels: pd.DataFrame, task: str) -> pd.DataFrame:
    d = labels[labels.status == "used"].copy()
    if task == "filter":
        d["cls"] = np.where(d.label == "OTHERS", "OTHERS", "CORAL")
    elif task == "five":
        d = d[d.label.isin(CLASSES["five"])].copy()
        d["cls"] = d.label
    else:
        d = d[d.label.isin(HEALTH)].copy()
        d["cls"] = d.label
    d["y"] = d.cls.map({c: i for i, c in enumerate(CLASSES[task])})
    return d


def metrics(y: np.ndarray, p: np.ndarray, k: int) -> dict:
    cm = np.zeros((k, k), int)
    np.add.at(cm, (y, p), 1)
    rec = np.divide(np.diag(cm), cm.sum(1), out=np.zeros(k), where=cm.sum(1) > 0)
    prec = np.divide(np.diag(cm), cm.sum(0), out=np.zeros(k), where=cm.sum(0) > 0)
    f1 = np.divide(2 * prec * rec, prec + rec, out=np.zeros(k), where=(prec + rec) > 0)
    present = cm.sum(1) > 0
    return dict(macro_f1=float(f1[present].mean()), balanced_acc=float(rec[present].mean()), acc=float(np.trace(cm) / max(1, cm.sum())),
                recall=rec.round(4).tolist(), confusion=cm.tolist())


def run_one(task: str, labels_path: Path, crops_dir: Path, seed: int, device: str, smoke: bool, variant: str = "base") -> dict:
    recipe = RECIPE if variant == "base" else {**RECIPE, **VARIANTS[variant], "variant": variant}
    if "stage2-crops/test" in labels_path.as_posix() or "stage2-crops/test" in crops_dir.as_posix():
        sys.exit("refusing: Stage 2 test labels/crops are never used for training")
    labels = pd.read_csv(labels_path)
    df = task_frame(labels, task)
    tr, va = df[df.split == "train"], df[df.split == "val"]
    if smoke:
        tr, va = tr.head(48), va.head(24)
    labels_sha = hashlib.sha256(labels_path.read_bytes()).hexdigest()
    crops_csv = labels_path.parent / "crops.csv"
    cfg = dict(task=task, recipe=recipe, labels=labels_path.relative_to(V2).as_posix(), labels_sha256=labels_sha, seed=seed,
               crops_csv_sha256=hashlib.sha256(crops_csv.read_bytes()).hexdigest() if crops_csv.exists() else None,
               start_weights_sha256=hashlib.sha256(WEIGHTS.read_bytes()).hexdigest())
    run_id = hashlib.sha256(json.dumps(cfg, sort_keys=True).encode()).hexdigest()[:10]
    out = (V2 / "ops" / "work" / "stage2_smoke" if smoke else V2 / "runs" / "stage2") / run_id
    if (out / "run.json").exists() and not smoke:
        print(f"[skip] {run_id} done")
        return json.loads((out / "run.json").read_text())
    out.mkdir(parents=True, exist_ok=True)
    os.environ.setdefault("CUBLAS_WORKSPACE_CONFIG", ":4096:8")
    random.seed(seed); np.random.seed(seed); torch.manual_seed(seed)
    torch.backends.cudnn.deterministic, torch.backends.cudnn.benchmark = True, False
    torch.use_deterministic_algorithms(True, warn_only=True)
    dev = torch.device("cpu" if device == "cpu" else f"cuda:{device}")
    k = len(CLASSES[task])
    g = torch.Generator().manual_seed(seed)
    workers = 0 if smoke else 2
    counts = np.bincount(tr.y, minlength=k).astype(float)
    sampler = None
    if recipe.get("sampler") == "balanced":
        sampler = WeightedRandomSampler(torch.tensor(1.0 / counts[tr.y.to_numpy()], dtype=torch.double), num_samples=len(tr),
                                        replacement=True, generator=g)
    dl_tr = DataLoader(Crops(tr, crops_dir, transforms(True, recipe["imgsz"], recipe.get("translate", 0.05), tuple(recipe.get("scale", (0.9, 1.1))))),
                       batch_size=recipe["batch"], shuffle=sampler is None, sampler=sampler, generator=g,
                       num_workers=workers)
    dl_va = DataLoader(Crops(va, crops_dir, transforms(False, recipe["imgsz"])), batch_size=64, num_workers=workers)
    model = resnet50()
    model.load_state_dict(torch.load(WEIGHTS, map_location="cpu"))
    model.fc = nn.Linear(model.fc.in_features, k)
    model.to(dev)
    w = np.divide(counts.sum(), k * counts, out=np.zeros(k), where=counts > 0)
    if recipe["class_weights"] == "none":
        w = np.ones(k)
    loss_fn = nn.CrossEntropyLoss(weight=torch.tensor(w, dtype=torch.float32, device=dev), label_smoothing=recipe.get("label_smoothing", 0.0))
    opt = torch.optim.AdamW(model.parameters(), lr=recipe["lr"], weight_decay=recipe["weight_decay"])
    key = "balanced_acc" if task == "filter" else "macro_f1"
    val_counts = np.bincount(va.y, minlength=k).astype(int).tolist()
    if min(val_counts) < 10:
        print(f"WARNING: few validation crops per class {dict(zip(CLASSES[task], val_counts))}: the val metric is noisy; absent "
              "classes are left out of the macro average")
    best, best_ep, hist, t0 = -1.0, -1, [], time.time()
    for ep in range(1 if smoke else recipe["epochs"]):
        model.train()
        tl = 0.0
        for x, y in dl_tr:
            opt.zero_grad()
            loss = loss_fn(model(x.to(dev)), y.to(dev))
            loss.backward()
            opt.step()
            tl += float(loss.detach()) * len(y)
        model.eval()
        ps, ys, probs = [], [], []
        with torch.no_grad():
            for x, y in dl_va:
                pr = torch.softmax(model(x.to(dev)), 1).cpu()
                probs.append(pr); ps.append(pr.argmax(1)); ys.append(y)
        m = metrics(torch.cat(ys).numpy(), torch.cat(ps).numpy(), k)
        hist.append(dict(epoch=ep + 1, train_loss=tl / max(1, len(tr)), **{x: m[x] for x in ("macro_f1", "balanced_acc", "acc")}))
        print(f"[{run_id}] epoch {ep + 1} loss {hist[-1]['train_loss']:.4f} val {key} {m[key]:.4f}")
        if m[key] > best + 1e-9:
            best, best_ep, best_m = m[key], ep + 1, m
            torch.save(model.state_dict(), out / "best.pt")
            pv = torch.cat(probs).numpy()
            pd.DataFrame({"crop_id": va.crop_id.values, "y": va.y.values, **{f"p_{c}": pv[:, i] for i, c in enumerate(CLASSES[task])}}) \
                .to_csv(out / "val_predictions.csv", index=False)
        elif ep + 1 - best_ep >= recipe["patience"]:
            break
    pd.DataFrame(hist).to_csv(out / "history.csv", index=False)
    rec = dict(run_id=run_id, **cfg, variant=variant, classes=CLASSES[task], n_train=len(tr), n_val=len(va), train_counts=counts.astype(int).tolist(),
               val_counts=val_counts, epochs_run=len(hist), best_epoch=best_ep, val_metric=key,
               val_selected_max=round(best, 4), val_last=round(hist[-1][key], 4), val=best_m,
               val_note="val_selected_max is the maximum over epochs on the same val data used for early stopping: optimistic, not a "
                        "generalisation estimate", device=str(dev),
               gpu=torch.cuda.get_device_name(0) if dev.type == "cuda" else "cpu", torchvision=torchvision.__version__,
               seconds=round(time.time() - t0, 1), torch=torch.__version__, smoke=smoke, finished_at=datetime.now().isoformat(timespec="seconds"),
               best_weights=(out / "best.pt").relative_to(V2).as_posix())
    (out / "run.json").write_text(json.dumps(rec, indent=1), encoding="utf-8")
    if not smoke:
        row = pd.DataFrame([{x: rec[x] for x in ("run_id", "task", "seed", "labels", "labels_sha256", "n_train", "n_val", "epochs_run",
                                                  "best_epoch", "val_metric", "val_selected_max", "val_last", "seconds", "device", "finished_at")}])
        row["variant"] = variant
        with results_lock():
            old = pd.read_csv(RESULTS) if RESULTS.exists() else pd.DataFrame()
            if len(old) and "variant" not in old:
                old["variant"] = "base"
            pd.concat([old, row], ignore_index=True).to_csv(RESULTS, index=False)
    return rec


@contextlib.contextmanager
def results_lock(timeout: float = 120.0):
    """Runs started in parallel on one machine (V2-0131) append to the same stage2_runs.csv: one writer at a time. The lock lives in the
    local temp folder (RESULTS may sit on Google Drive, where exclusive creation is not reliable)."""
    lock = Path(tempfile.gettempdir()) / "stage2_runs.csv.lock"
    t0 = time.time()
    while True:
        try:
            fd = os.open(lock, os.O_CREAT | os.O_EXCL | os.O_WRONLY)
            break
        except FileExistsError:
            with contextlib.suppress(FileNotFoundError):
                if time.time() - os.path.getmtime(lock) > 600:              # a write takes ms: left by a killed run (review V2-0132)
                    os.remove(lock)
                    continue
            if time.time() - t0 > timeout:
                sys.exit(f"{lock} held for > {timeout:.0f} s: another run is writing or the lock is stale (delete it if no run is active)")
            time.sleep(0.2)
    try:
        yield
    finally:
        os.close(fd)
        os.remove(lock)


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--task", choices=["filter", "health", "five"], required=True)
    ap.add_argument("--variant", choices=list(VARIANTS), default="base", help="amendment variant (preregistration_stage2.json)")
    ap.add_argument("--labels", type=Path, required=True)
    ap.add_argument("--crops-dir", type=Path, help="default: <labels folder>/crops")
    ap.add_argument("--seeds", type=int, nargs="+", default=[0, 1, 2])
    ap.add_argument("--device", default="0")
    ap.add_argument("--smoke", action="store_true", help="1 epoch on 48/24 crops, nothing logged (code check only)")
    a = ap.parse_args()
    lp = a.labels if a.labels.is_absolute() else V2 / a.labels
    cd = a.crops_dir or lp.parent / "crops"
    for s in a.seeds:
        r = run_one(a.task, lp, cd if cd.is_absolute() else V2 / cd, s, a.device, a.smoke, a.variant)
        print(f"[done] {r['run_id']} seed {s}: val {r['val_metric']} max {r['val_selected_max']} last {r['val_last']} (best epoch {r['best_epoch']})")


if __name__ == "__main__":
    sys.exit(main())
