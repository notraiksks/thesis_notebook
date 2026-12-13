"""
stage2_a12_a14.py -- amendments A12 and A14 (ops/configs/preregistration_stage2.json) in ONE GPU session (Colab L4, V2-0131).
  train : the runs of one label file trained IN PARALLEL: several train_stage2.py processes share the one GPU (a single run is limited by
          its 2-worker data loader, not by the L4). Same recipe, seeds, run_ids and results as one after the other.
  a12   : A12 rule on the holdout (357 crops): per seed, identity view, filter threshold by the 95%-CORAL-kept rule on the holdout itself
          (as V2-0109), cascade macro-F1 over LC/PB/DC/DCA; b1-6+A11 replaces b1-6 only if its 3-seed mean > 0.6744 + 0.02 (A12 text).
          Reported beside the rule, never deciding: b1-6 re-scored on this device (flag if it differs from 0.6744 by > 0.005), and both
          arms on the holdout without the quadrats that A11 training crops share (other months; review V2-0132).
  a14   : for the kept setup: (a) 3-seed ensemble D8 vs L3 on the holdout, D8 kept unless lower; (b) 5 vs 3 seeds with the views of (a),
          5 kept unless lower; then the A8 threshold rule (95%-CORAL-kept) on all 1,267 val crops: ensemble (chosen views and seeds) and
          per seed (identity view, for the per-seed rows of the test). Rules compare unrounded values.
  a15   : A15 (V2-0133): the 'S224' version (patches < 224 px removed from every split, label file <kept>_s224, seeds 0-4, A14 rules
          within it, key 'a14_s224') vs the normal final ensemble on the SAME holdout crops >= 224 px (288); S224 replaces the normal
          setup only if > +0.02 (unrounded).
  all   : preflight (A8 runs and weights present) -> train A12 (seeds 0-2) -> a12 -> train seeds 3-4 of the kept setup together with
          S224 seeds 0-4 -> a14 (normal) -> a14 (S224) -> a15 -> ops/results/stage2_a12_a14.DONE (the notebook's watchdog then releases
          the L4); any error or the time budget -> .FAILED.
Every scored crop's softmax (8 views) is cached in ops/results/stage2_a12_a14_probs.npz under '<split>|<run_id>|<hash of the crop list>',
so every number can be re-derived on the laptop.
--smoke: code check on 8 val crops with the A8 runs (CPU is fine; train: 1-epoch smoke runs, nothing logged), writes only to
ops/work/stage2_a12_a14_smoke/.
  python ops/tools/stage2_a12_a14.py all --device 0
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
import shutil
import subprocess
import sys
import time
import traceback
from datetime import datetime
from pathlib import Path

import numpy as np
import pandas as pd
import torch
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parent))
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import train_stage2 as ts  # noqa: E402
from run_stage2_test import HEALTH, load_net, scores  # noqa: E402
from stage2_select import filter_threshold  # noqa: E402
from stage2_val_compare import runs_for  # noqa: E402

V2 = ts.V2
B16 = "data/stage2-crops/b16/labels_consensus.csv"
A12 = "data/stage2-crops/b16a11/labels_consensus.csv"
S224 = {B16: "data/stage2-crops/b16_s224/labels_consensus.csv", A12: "data/stage2-crops/b16a11_s224/labels_consensus.csv"}   # A15
B16_HOLDOUT_MEAN, MARGIN, DEVICE_GAP = 0.6744, 0.02, 0.005    # V2-0109; A12 / A15 selection margin; flag only
SIZES = {"normal": (357, 1267), "s224": (288, 1046)}           # holdout, val + holdout crops (V2-0131, V2-0133)
L3, D8 = [0, 4], list(range(8))                               # view indices of dihedral(): 0 identity, 4 horizontal flip
RES = V2 / "ops" / "results"
OUT, PROBS, LOGS = RES / "stage2_a12_a14.json", RES / "stage2_a12_a14_probs.npz", V2 / "ops" / "logs" / "stage2_a12_a14"
DONE, FAILED = RES / "stage2_a12_a14.DONE", RES / "stage2_a12_a14.FAILED"
SMOKE = False


def dihedral(x: torch.Tensor) -> list[torch.Tensor]:
    """identity, rot90, rot180, rot270, then the same four of the horizontally flipped crop (index 4 = the A5 L3 flip)."""
    f = torch.flip(x, dims=[3])
    return [torch.rot90(x, k, dims=[2, 3]) for k in range(4)] + [torch.rot90(f, k, dims=[2, 3]) for k in range(4)]


def out_path() -> Path:
    return OUT if not SMOKE else V2 / "ops" / "work" / "stage2_a12_a14_smoke" / OUT.name


def save(key: str, value) -> None:
    out = out_path()
    out.parent.mkdir(parents=True, exist_ok=True)
    res = json.loads(out.read_text(encoding="utf-8")) if out.exists() else {}
    res[key] = value
    out.write_text(json.dumps(res, indent=1), encoding="utf-8")
    print(key, json.dumps(value)[:600], flush=True)


def train(plan: list[tuple[str, list[int]]], device: str, parallel: int, deadline: float) -> None:
    """plan: [(label file, seeds), ...]; all their unfinished runs share the GPU, `parallel` at a time."""
    jobs = []
    for labels, seeds in plan:
        done = {t: runs_for(t, "base", labels) for t in ("filter", "health")}
        jobs += [(labels, t, s) for t in ("health", "filter") for s in seeds if s not in done[t]]
    p = parallel or min(4, max(2, (os.cpu_count() or 4) // 2))
    print(f"[train] {[lab for lab, _ in plan]}: {len(jobs)} runs, {p} at a time ({os.cpu_count()} CPUs)", flush=True)
    LOGS.mkdir(parents=True, exist_ok=True)
    running, failed, t0 = [], [], time.time()
    try:
        while jobs or running:
            while jobs and len(running) < p:
                if time.time() > deadline:
                    raise RuntimeError("time budget reached before all runs started")
                labels, t, s = jobs.pop(0)
                log = LOGS / f"{Path(labels).parent.name}_{t}_s{s}{'_smoke' if SMOKE else ''}.log"
                f = open(log, "w")
                pr = subprocess.Popen([sys.executable, "ops/train_stage2.py", "--task", t, "--labels", labels, "--seeds", str(s),
                                       "--device", device] + (["--smoke"] if SMOKE else []), cwd=V2, stdout=f, stderr=subprocess.STDOUT)
                running.append((pr, f, log, t, s))
                print(f"[start] {Path(labels).parent.name} {t} seed {s} ({len(running)} running, {time.time() - t0:.0f} s)", flush=True)
            time.sleep(5)
            for item in list(running):
                pr, f, log, t, s = item
                if pr.poll() is None:
                    continue
                f.close()
                running.remove(item)
                if not SMOKE:
                    (RES / "colab_logs").mkdir(parents=True, exist_ok=True)
                    shutil.copy(log, RES / "colab_logs" / log.name)      # logs are written locally, copied to Drive when closed
                if pr.returncode:
                    failed.append(log.stem)
                print(f"[{'FAIL' if pr.returncode else 'done'}] {log.stem} rc {pr.returncode} ({time.time() - t0:.0f} s)", flush=True)
    finally:
        for pr, f, *_ in running:                                       # never leave runs writing to Drive behind
            pr.kill()
            pr.wait()
            f.close()
    if failed:
        raise RuntimeError(f"failed runs {failed}; logs in ops/results/colab_logs")


def load_crops(labels: str, splits: list[str]) -> tuple[pd.DataFrame, torch.Tensor]:
    lab = pd.read_csv(V2 / labels)
    d = lab[(lab.status == "used") & lab.split.isin(["val"] if SMOKE else splits)].reset_index(drop=True)
    if SMOKE:
        d = d.head(8)
    tf = ts.transforms(False, 224)
    return d, torch.stack([tf(Image.open(V2 / r.crop_dir / f"{r.crop_id}.jpg")) for r in d.itertuples()])


def probs(run: dict, x: torch.Tensor, dev: torch.device) -> np.ndarray:
    """softmax under the 8 views: (n, 8, k)."""
    assert run["recipe"]["imgsz"] == 224 and run.get("variant", "base") == "base", run["run_id"]
    net = load_net(V2 / run["best_weights"], len(run["classes"])).to(dev)
    out = []
    with torch.no_grad():
        for i in range(0, len(x), 128):
            b = x[i:i + 128].to(dev)
            out.append(torch.stack([torch.softmax(net(v), 1) for v in dihedral(b)], 1).cpu().numpy())
    return np.concatenate(out).astype(np.float32)


def cascade(pf: np.ndarray, ph: np.ndarray, d: pd.DataFrame) -> tuple[dict, float]:
    """pf (n, 2), ph (n, 4), already averaged; threshold = 95%-CORAL-kept on these crops (stage2_select.filter_threshold)."""
    coral = (d.label != "OTHERS").to_numpy()
    t = filter_threshold(pd.DataFrame(dict(y=np.where(coral, 0, 1), p_OTHERS=pf[:, 1])))
    pred = ["OTHERS" if pf[i, 1] >= t else HEALTH[ph[i].argmax()] for i in range(len(d))]
    return scores(pd.DataFrame(dict(image=d.image, label=d.label, pred=pred))), t


def summary(sc: dict, t: float) -> dict:
    return dict(macro_f1=round(sc["macro_f1"], 4), f1={c: round(float(sc["f1"][c]), 4) for c in HEALTH},
                coral_rejected=round(sc["coral_rejected"], 4), others_rejected=round(sc["others_rejected"], 4), threshold=round(t, 6))


class Cache:
    def __init__(self):
        self.p = dict(np.load(PROBS)) if PROBS.exists() and not SMOKE else {}

    def get(self, split: str, run: dict, d: pd.DataFrame, x: torch.Tensor, dev: torch.device) -> np.ndarray:
        k = f"{split}|{run['run_id']}|{hashlib.sha256('|'.join(d.crop_id).encode()).hexdigest()[:10]}"
        if k not in self.p:
            self.p[k] = probs(run, x, dev)
            if not SMOKE:
                np.savez_compressed(PROBS.with_suffix(".tmp.npz"), **self.p)
                os.replace(PROBS.with_suffix(".tmp.npz"), PROBS)
        assert self.p[k].shape[0] == len(d), k
        return self.p[k]


def seeds_of(labels: str, seeds: list[int]) -> tuple[dict, dict]:
    fr, hr = runs_for("filter", "base", labels), runs_for("health", "base", labels)
    if SMOKE:
        if not fr:                                                      # smoke: the A8 runs stand in for runs not trained yet
            fr, hr = runs_for("filter", "base", B16), runs_for("health", "base", B16)
        seeds = [s for s in seeds if s in fr and s in hr]
    missing = [s for s in seeds if s not in fr or s not in hr]
    if missing:
        raise RuntimeError(f"{labels}: no finished filter+health runs for seeds {missing}")
    for r in [fr[s] for s in seeds] + [hr[s] for s in seeds]:
        if not (V2 / r["best_weights"]).exists():
            raise RuntimeError(f"{r['best_weights']} missing")
    return {s: fr[s] for s in seeds}, {s: hr[s] for s in seeds}


def a12(dev: torch.device, cache: Cache) -> str:
    d, x = load_crops(A12, ["holdout"])
    ref = pd.read_csv(V2 / B16).set_index("crop_id")
    assert (ref.loc[d.crop_id, "label"].to_numpy() == d.label.to_numpy()).all(), "holdout labels differ between b16 and b16a11"
    lab = pd.read_csv(V2 / A12)
    shared = sorted(set(d.quadrat_key) & set(lab.loc[(lab.batch == "batch7") & (lab.status == "used"), "quadrat_key"]))
    keep = ~d.quadrat_key.isin(shared).to_numpy()
    if not SMOKE:
        assert len(d) == 357, len(d)
    res, raw, raw_sub = {}, {}, {}
    for name, labels in (("b1-6 (reference, re-scored)", B16), ("b1-6+A11", A12)):
        fr, hr = seeds_of(B16 if SMOKE else labels, [0, 1, 2])            # smoke: no A12 runs exist yet; the A8 runs stand in
        per, raw[name], raw_sub[name] = {}, [], []
        for s in fr:
            pf, ph = cache.get("holdout", fr[s], d, x, dev)[:, 0], cache.get("holdout", hr[s], d, x, dev)[:, 0]   # identity, as V2-0109
            sc, t = cascade(pf, ph, d)
            per[s] = summary(sc, t)
            raw[name].append(sc["macro_f1"])
            ds = d[keep].reset_index(drop=True)
            raw_sub[name].append(cascade(pf[keep], ph[keep], ds)[0]["macro_f1"])
        res[name] = dict(labels=labels, runs={str(s): f"{fr[s]['run_id']}+{hr[s]['run_id']}" for s in fr},
                         per_seed={str(s): v for s, v in per.items()}, macro_f1_mean=round(float(np.mean(raw[name])), 4),
                         macro_f1_sd=round(float(np.std(raw[name], ddof=1)), 4) if len(raw[name]) > 1 else None)
    new = float(np.mean(raw["b1-6+A11"]))
    adopt = bool(new > B16_HOLDOUT_MEAN + MARGIN)
    res["rule"] = f"b1-6+A11 holdout mean {new:.4f} > {B16_HOLDOUT_MEAN} + {MARGIN} = {B16_HOLDOUT_MEAN + MARGIN:.4f}: {adopt}"
    res["adopted"], res["kept_labels"] = adopt, A12 if adopt else B16
    gap = float(np.mean(raw["b1-6 (reference, re-scored)"])) - B16_HOLDOUT_MEAN
    res["device_check"] = dict(b16_rescored_minus_v2_0109=round(gap, 4), flag=bool(abs(gap) > DEVICE_GAP))
    sub = {k: float(np.mean(v)) for k, v in raw_sub.items()}
    res["without_shared_quadrats"] = dict(
        quadrats=shared, n_holdout=int(keep.sum()), macro_f1_mean={k: round(v, 4) for k, v in sub.items()},
        difference=round(sub["b1-6+A11"] - sub["b1-6 (reference, re-scored)"], 4),
        full_holdout_difference=round(new - float(np.mean(raw["b1-6 (reference, re-scored)"])), 4),
        note="report only (review V2-0132): A11 trains on other-month photos of these holdout quadrats; the A12 rule above decides")
    res["n_holdout"], res["device"] = len(d), str(dev)
    save("a12", res)
    return res["kept_labels"]


def a14(dev: torch.device, cache: Cache, kept: str, key: str = "a14", sizes: tuple[int, int] = SIZES["normal"]) -> None:
    fr, hr = seeds_of(kept, [0, 1, 2, 3, 4])
    dh, xh = load_crops(kept, ["holdout"])
    da, xa = load_crops(kept, ["val", "holdout"])
    if not SMOKE:
        assert (len(dh), len(da)) == sizes, (len(dh), len(da), sizes)

    def avg(split, d, x, seeds, views):
        pf = np.mean([cache.get(split, fr[s], d, x, dev)[:, views].mean(1) for s in seeds], 0)
        ph = np.mean([cache.get(split, hr[s], d, x, dev)[:, views].mean(1) for s in seeds], 0)
        return pf, ph

    s3, s5 = [s for s in (0, 1, 2) if s in fr], sorted(fr)
    a_l3, a_d8 = cascade(*avg("holdout", dh, xh, s3, L3), dh), cascade(*avg("holdout", dh, xh, s3, D8), dh)
    views = D8 if a_d8[0]["macro_f1"] >= a_l3[0]["macro_f1"] else L3                  # unrounded (review V2-0132)
    b3 = a_d8 if views == D8 else a_l3
    b5 = cascade(*avg("holdout", dh, xh, s5, views), dh)
    seeds = s5 if b5[0]["macro_f1"] >= b3[0]["macro_f1"] else s3
    pf, ph = avg("all_val", da, xa, seeds, views)
    sc_all, t_ens = cascade(pf, ph, da)
    per_seed = {}
    for s in seeds:
        sc, t = cascade(cache.get("all_val", fr[s], da, xa, dev)[:, 0], cache.get("all_val", hr[s], da, xa, dev)[:, 0], da)
        per_seed[str(s)] = dict(run=f"{fr[s]['run_id']}+{hr[s]['run_id']}", **summary(sc, t))
    on_val = da.split.eq("val").to_numpy()
    pred = np.array(["OTHERS" if pf[i, 1] >= t_ens else HEALTH[ph[i].argmax()] for i in range(len(da))])
    val_only = scores(pd.DataFrame(dict(image=da.image[on_val], label=da.label[on_val], pred=pred[on_val])))
    vname = "D8" if views == D8 else "L3"
    save(key, dict(
        kept_labels=kept, holdout=dict(n=len(dh), a_ensemble3_L3=summary(*a_l3), a_ensemble3_D8=summary(*a_d8), views=vname,
                                       b_ensemble3=summary(*b3), b_ensemble5=summary(*b5), seeds=seeds,
                                       rule="(a) D8 kept unless lower than L3; (b) 5 seeds kept unless lower than 3 (A14); unrounded"),
        final=dict(views=vname, view_indices=views, seeds=seeds, runs={str(s): f"{fr[s]['run_id']}+{hr[s]['run_id']}" for s in seeds},
                   ensemble_threshold_p_others=round(t_ens, 6), all_val=summary(sc_all, t_ens),
                   val_only_macro_f1=round(val_only["macro_f1"], 4), per_seed_identity_all_val=per_seed, n_all_val=len(da),
                   note="all_val and val numbers are optimistic (val chose the epochs; all 1,267 set the threshold)"),
        device=str(dev)))


def a15(dev: torch.device, cache: Cache, kept: str) -> None:
    """A15: normal final ensemble vs S224 final ensemble on the same holdout crops >= 224 px; threshold re-derived on them for both."""
    r = json.loads(out_path().read_text(encoding="utf-8"))
    s_lab = S224[kept]
    d, x = load_crops(s_lab, ["holdout"])
    if not SMOKE:
        assert len(d) == SIZES["s224"][0], len(d)
    arms = {}
    for name, labels, fin in (("normal", kept, r["a14"]["final"]), ("S224", s_lab, r["a14_s224"]["final"])):
        fr, hr = seeds_of(labels, fin["seeds"])
        v = fin["view_indices"]
        pf = np.mean([cache.get("holdout", fr[s], d, x, dev)[:, v].mean(1) for s in fin["seeds"]], 0)
        ph = np.mean([cache.get("holdout", hr[s], d, x, dev)[:, v].mean(1) for s in fin["seeds"]], 0)
        arms[name] = cascade(pf, ph, d)
    new, old = arms["S224"][0]["macro_f1"], arms["normal"][0]["macro_f1"]
    adopt = bool(new > old + MARGIN)
    save("a15", dict(n_holdout_ge_224=len(d), normal=summary(*arms["normal"]), s224=summary(*arms["S224"]),
                     rule=f"S224 {new:.4f} > normal {old:.4f} + {MARGIN}: {adopt} (same {len(d)} holdout crops >= 224 px; unrounded)",
                     adopted=adopt, final_labels=s_lab if adopt else kept, final_key="a14_s224" if adopt else "a14", device=str(dev)))


def preflight() -> None:
    """Fail in seconds, not after an hour of training: the A8 runs (on Drive) and all label files must be in place."""
    seeds_of(B16, [0, 1, 2])
    for f in (B16, A12, *S224.values()):
        assert (V2 / f).exists(), f
    print("[preflight] A8 runs and weights present; label files present", flush=True)


def main() -> None:
    global SMOKE
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("step", choices=["train", "a12", "a14", "a15", "all"])
    ap.add_argument("--labels", default=A12, help="train: the label file")
    ap.add_argument("--seeds", type=int, nargs="+", default=[0, 1, 2], help="train: seeds")
    ap.add_argument("--kept", help="a14/a15: the kept label file (default: from the a12 result); a14 with an *_s224 file = the S224 arm")
    ap.add_argument("--device", default="0")
    ap.add_argument("--parallel", type=int, default=0, help="runs at a time (0: by CPU count, 2 to 4)")
    ap.add_argument("--max-hours", type=float, default=3.0, help="no new run starts after this (the notebook watchdog has its own limit)")
    ap.add_argument("--smoke", action="store_true")
    a = ap.parse_args()
    SMOKE = a.smoke
    dev = torch.device("cpu" if a.device == "cpu" or not torch.cuda.is_available() else f"cuda:{a.device}")
    deadline, t0 = time.time() + a.max_hours * 3600, time.time()
    cache = Cache()
    try:
        kept = a.kept or (json.loads(out_path().read_text(encoding="utf-8"))["a12"]["kept_labels"] if a.step in ("a14", "a15") else None)
        if a.step == "train":
            train([(a.labels, a.seeds)], a.device, a.parallel, deadline)
        elif a.step == "a12":
            a12(dev, cache)
        elif a.step == "a14":
            s = kept in S224.values()
            a14(dev, cache, kept, "a14_s224" if s else "a14", SIZES["s224" if s else "normal"])
        elif a.step == "a15":
            a15(dev, cache, kept)
        else:
            for f in (DONE, FAILED):
                f.unlink(missing_ok=True)
            preflight()
            train([(A12, [0, 1, 2])], a.device, a.parallel, deadline)
            kept = a12(dev, cache)
            train([(kept, [3, 4]), (S224[kept], [0, 1, 2, 3, 4])], a.device, a.parallel, deadline)   # A14 seeds + A15 together
            a14(dev, cache, kept)
            a14(dev, cache, S224[kept], "a14_s224", SIZES["s224"])
            a15(dev, cache, kept)
            save("session", dict(finished_at=datetime.now().isoformat(timespec="seconds"), seconds=round(time.time() - t0),
                                 gpu=torch.cuda.get_device_name(0) if dev.type == "cuda" else "cpu", torch=torch.__version__,
                                 cpus=os.cpu_count()))
            DONE.write_text(datetime.now().isoformat(timespec="seconds"), encoding="utf-8")
            print("ALL DONE", flush=True)
    except BaseException:
        if a.step == "all":
            FAILED.write_text(traceback.format_exc(), encoding="utf-8")
        raise


if __name__ == "__main__":
    main()
