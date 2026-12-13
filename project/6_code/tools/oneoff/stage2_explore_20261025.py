"""
stage2_explore_20261025.py -- CPU caches for the Stage 2 improvement search (V2-0123; diagnostics only, nothing is adopted from here).
  features : frozen ImageNet ResNet50 (models/pretrained, the training start point) 2048-d pooled features of all 6,046 used crops of
             b16/labels_consensus.csv (letterboxed 224 px, no augmentation) -> ops/work/explore_20261025/feat_imagenet.npz
  dihedral : softmax of the six A8 models (filter + health, seeds 0/1/2) under the 8 rotations/flips of the crop, on the 910 VAL crops only
             (the 357 holdout crops are not touched) -> ops/work/explore_20261025/dihedral_val.npz
  & $env:THESIS_PY ops/tools/oneoff/stage2_explore_20261025.py features dihedral
"""
from __future__ import annotations

import json
import os
import sys
import time
from pathlib import Path

import numpy as np
import pandas as pd
import torch
from PIL import Image
from torch import nn
from torchvision.models import resnet50

sys.path.insert(0, str(Path(__file__).resolve().parents[2]))
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import train_stage2 as ts  # noqa: E402
from run_stage2_test import load_net  # noqa: E402

V2 = ts.V2
OUT = V2 / "ops" / "work" / "explore_20261025"
LABELS = V2 / "data" / "stage2-crops" / "b16" / "labels_consensus.csv"
PROPOSAL = V2 / "ops" / "configs" / "final_stage2.proposed.json"
torch.set_num_threads(os.cpu_count() or 4)


def crops(df: pd.DataFrame) -> list[Path]:
    return [V2 / r.crop_dir / f"{r.crop_id}.jpg" for r in df.itertuples()]


def batches(paths: list[Path], size: int = 32):
    tf = ts.transforms(False, 224)
    for i in range(0, len(paths), size):
        yield i, torch.stack([tf(Image.open(p)) for p in paths[i:i + size]])


def dihedral(x: torch.Tensor) -> list[torch.Tensor]:
    """identity, rot90, rot180, rot270, then the same four of the horizontally flipped crop (index 4 = the A5 L3 flip)."""
    f = torch.flip(x, dims=[3])
    return [torch.rot90(x, k, dims=[2, 3]) for k in range(4)] + [torch.rot90(f, k, dims=[2, 3]) for k in range(4)]


def features(lab: pd.DataFrame) -> None:
    net = resnet50()
    net.load_state_dict(torch.load(ts.WEIGHTS, map_location="cpu"))
    net.fc = nn.Identity()
    net.eval()
    paths, out, t0 = crops(lab), [], time.time()
    with torch.inference_mode():
        for i, x in batches(paths):
            out.append(net(x).numpy().astype(np.float32))
            if i % 640 == 0:
                print(f"features {i}/{len(paths)} {time.time() - t0:.0f}s", flush=True)
    np.savez_compressed(OUT / "feat_imagenet.npz", crop_id=lab.crop_id.to_numpy(), feat=np.concatenate(out))
    print(f"features done {len(paths)} crops {time.time() - t0:.0f}s", flush=True)


def dihedral_cache(lab: pd.DataFrame) -> None:
    va = lab[lab.split == "val"].reset_index(drop=True)
    prop = json.loads(PROPOSAL.read_text(encoding="utf-8"))
    runs = {}
    for p in (V2 / "runs" / "stage2").glob("*/run.json"):
        r = json.loads(p.read_text(encoding="utf-8"))
        runs[r["run_id"]] = r
    ids = ["266638b880", "8192cbfa2c", "00e56e4d5e", "4fb1e84a99", "4b35ec5398", "13de0a676f"]   # V2-0110: filter+health seeds 0/1/2
    assert all(i in json.dumps(prop) for i in ids), "proposal does not list the six A8 runs"
    paths, res, t0 = crops(va), {}, time.time()
    for rid in ids:
        r = runs[rid]
        assert r["labels"] == "data/stage2-crops/b16/labels_consensus.csv" and r.get("variant", "base") == "base", rid
        net = load_net(V2 / r["best_weights"], len(r["classes"]))
        out = []
        with torch.inference_mode():
            for i, x in batches(paths):
                out.append(np.stack([torch.softmax(net(v), 1).numpy() for v in dihedral(x)], 1))   # (n, 8, k)
        res[f"{r['task']}_s{r['seed']}"] = np.concatenate(out).astype(np.float32)
        print(f"dihedral {rid} {r['task']} seed {r['seed']} done {time.time() - t0:.0f}s", flush=True)
    np.savez_compressed(OUT / "dihedral_val.npz", crop_id=va.crop_id.to_numpy(), **res)


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    lab = pd.read_csv(LABELS)
    lab = lab[lab.status == "used"].reset_index(drop=True)
    assert len(lab) == 6046 and set(lab.split) == {"train", "val", "holdout"}
    for step in sys.argv[1:]:
        {"features": features, "dihedral": dihedral_cache}[step](lab)


if __name__ == "__main__":
    main()
