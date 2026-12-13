"""make_ch5_figures.py -- figures for thesis Chapter 5 (V2-0410), from saved records only.

No training, no new inference. Test data: only the stored Stage 2 test result (ops/results/stage2_test_b20/result.json,
confusion matrix). The detector PR curve and the detection examples use det_val30 (validation) only.

  & $env:THESIS_PY ops/tools/make_ch5_figures.py            -> writeup/figures/ch5/*.png + figures.json (numbers shown)
"""
from __future__ import annotations

import csv
import json
import random
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from PIL import Image, ImageDraw

V2 = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(V2 / "ops" / "tools"))
import combined_detector as cd   # noqa: E402
import eval_coralnet as ec       # noqa: E402

OUT = V2 / "writeup" / "figures" / "ch5"
DET = {"Seed 0": "d4741280c7", "Seed 1": "1c09c8c53f", "Seed 2": "8e2a325430"}
FILTER = {"Seed 0": "ed0581e850", "Seed 1": "e19aa5d68b", "Seed 2": "4cb476b7f9"}
HEALTH = {"Seed 0": "38bd59ff8c", "Seed 1": "f4972808ae", "Seed 2": "1c793f1886"}
CLS = ["LC", "PB", "DC", "DCA", "OTHERS"]
SEED_COL = {"Seed 0": "#1b6f8a", "Seed 1": "#c2602a", "Seed 2": "#5b8c3a"}
plt.rcParams.update({"font.family": "serif", "font.size": 10, "axes.spines.top": False, "axes.spines.right": False,
                     "savefig.dpi": 300, "savefig.bbox": "tight"})
info: dict = {}


def rows(p: Path) -> list[dict]:
    return list(csv.DictReader(open(p, encoding="utf-8")))


def detector_training() -> None:
    fig, ax = plt.subplots(1, 2, figsize=(7.5, 3.0))
    info["detector_training"] = {}
    for name, rid in DET.items():
        r = rows(V2 / "runs" / "detector" / rid / "results.csv")
        ep = [int(x["epoch"]) for x in r]
        tr = [float(x["train/box_loss"]) for x in r]; va = [float(x["val/box_loss"]) for x in r]
        m = [100 * float(x["metrics/mAP50(B)"]) for x in r]
        fit = [0.1 * float(x["metrics/mAP50(B)"]) + 0.9 * float(x["metrics/mAP50-95(B)"]) for x in r]
        b = int(np.argmax(fit))
        c = SEED_COL[name]
        ax[0].plot(ep, tr, color=c, lw=1.2, label=f"{name}, training")
        ax[0].plot(ep, va, color=c, lw=1.2, ls="--", label=f"{name}, validation")
        ax[1].plot(ep, m, color=c, lw=1.2, label=name)
        ax[1].plot(ep[b], m[b], "o", color=c, ms=5)
        info["detector_training"][name] = {"epochs": len(r), "best_epoch": ep[b], "map50_best_pct": round(m[b], 1)}
    ax[0].set(xlabel="Epoch", ylabel="Box loss"); ax[0].legend(fontsize=7, frameon=False, ncol=1)
    ax[1].set(xlabel="Epoch", ylabel="Validation mAP50 (%)"); ax[1].legend(fontsize=8, frameon=False)
    ax[0].set_title("(a) Box loss", fontsize=10, loc="left"); ax[1].set_title("(b) mAP50, best epoch marked", fontsize=10, loc="left")
    fig.tight_layout(); fig.savefig(OUT / "fig_detector_training.png"); plt.close(fig)


def classifier_training() -> None:
    fig, ax = plt.subplots(1, 3, figsize=(9.0, 2.9))
    info["classifier_training"] = {}
    for model, runs, col, lab, k in [("Filter", FILTER, "balanced_acc", "Filter balanced accuracy (%)", 1),
                                     ("Health classifier", HEALTH, "macro_f1", "Health classifier macro-F1 (%)", 2)]:
        for name, rid in runs.items():
            r = rows(V2 / "runs" / "stage2" / rid / "history.csv")
            best = json.load(open(V2 / "runs" / "stage2" / rid / "run.json"))["best_epoch"]
            ep = [int(x["epoch"]) for x in r]; loss = [float(x["train_loss"]) for x in r]; s = [100 * float(x[col]) for x in r]
            ls = "-" if model == "Filter" else "--"
            ax[0].plot(ep, loss, color=SEED_COL[name], ls=ls, lw=1.2)
            ax[k].plot(ep, s, color=SEED_COL[name], lw=1.2, label=name)
            ax[k].plot(best, s[best - 1], "o", color=SEED_COL[name], ms=5)
            info["classifier_training"][f"{model} {name}"] = {"epochs": len(r), "best_epoch": best, "score_at_best_pct": round(s[best - 1], 1)}
        ax[k].set(xlabel="Epoch", ylabel=lab); ax[k].legend(fontsize=7.5, frameon=False, loc="lower right")
    from matplotlib.lines import Line2D
    ax[0].legend([Line2D([], [], color="k", ls="-"), Line2D([], [], color="k", ls="--")], ["Filter", "Health classifier"], fontsize=7.5, frameon=False)
    ax[0].set(xlabel="Epoch", ylabel="Training loss")
    for a, t in zip(ax, ["(a) Training loss", "(b) Filter", "(c) Health classifier"]):
        a.set_title(t, fontsize=10, loc="left")
    fig.tight_layout(); fig.savefig(OUT / "fig_classifier_training.png"); plt.close(fig)


def val_combined():
    cfg = json.loads(cd.CFG.read_text(encoding="utf-8")); c = cfg["combine"]
    gt = ec.load_gt(ec.EVAL / "det_val30_gt.json")
    assert gt["split"] == "det_val" and len(gt["images"]) == 30
    saved = [json.loads((cd.VAL_PREDS / f"{d['run_id']}_whole.preds.json").read_text(encoding="utf-8")) for d in cfg["detectors"]]
    preds = cd.combine_all(saved, gt["images"], c["box_iou"], c["min_detectors"])
    return cfg, gt, preds


def detector_pr(cfg, gt, preds) -> None:
    recs = ec.per_image_records(preds, gt, False)
    ts = np.unique(np.concatenate([r["conf"] for r in recs]))[::-1]
    pts = [ec.prf(*ec.counts_at(recs, t))[:2] for t in ts]
    rr = [100 * p[0] for p in pts]; pp = [100 * p[1] for p in pts]
    R, P, F = ec.prf(*ec.counts_at(recs, cfg["threshold"]))
    info["detector_pr_val30"] = {"threshold": cfg["threshold"], "recall_pct": round(100 * R, 1), "precision_pct": round(100 * P, 1),
                                 "ap50_pct": round(100 * ec.ap50(recs), 1)}
    fig, ax = plt.subplots(figsize=(4.2, 3.4))
    ax.plot(rr, pp, color="#1b6f8a", lw=1.4)
    ax.plot(100 * R, 100 * P, "o", color="#c2602a", ms=6)
    ax.annotate(f"Chosen threshold {cfg['threshold']:.3f}\nrecall {100*R:.1f}%, precision {100*P:.1f}%", (100 * R, 100 * P),
                xytext=(-140, -45), textcoords="offset points", fontsize=8, arrowprops=dict(arrowstyle="-", lw=0.7))
    ax.set(xlabel="Recall (%)", ylabel="Precision (%)", xlim=(0, 100), ylim=(0, 100))
    fig.savefig(OUT / "fig_detector_pr_val.png"); plt.close(fig)


def detection_examples(cfg, gt, preds) -> None:
    thr = cfg["threshold"]; scored = []
    for name, g in sorted(gt["images"].items()):
        p = preds["images"][name]; pb = np.asarray(p["boxes"], float).reshape(-1, 4); pc = np.asarray(p["conf"], float)
        keep = pc >= thr; pb, pc = pb[keep], pc[keep]
        gb = np.asarray(g["boxes"][g["assigned"]], float).reshape(-1, 4)
        tp = ec.match(pb, pc, gb)
        rec = float(tp.sum()) / max(len(gb), 1); prec = float(tp.sum()) / max(len(pb), 1)
        scored.append((2 * rec * prec / max(rec + prec, 1e-9), name, pb, pc, tp, gb, rec, prec))
    scored.sort(key=lambda s: s[0])
    # a strong image and a weaker one; the weaker one was picked by Rai's request (V2-0414) from the images just
    # below the median F1, for showing both error types (missed colonies, unmatched boxes) in a readable scene
    picks = [scored[-1], next(s for s in scored if s[1] == "DB030_GOPR5082.JPG")]
    fig, ax = plt.subplots(1, 2, figsize=(7.5, 3.9))
    info["detection_examples_val30"] = []
    for a, (f1, name, pb, pc, tp, gb, rec, prec) in zip(ax, picks):
        im = Image.open(V2 / gt["images"][name]["file"]).convert("RGB"); d = ImageDraw.Draw(im); w = max(4, im.width // 300)
        ious = ec.iou_matrix(gb, pb) if len(pb) and len(gb) else np.zeros((len(gb), 0))
        for i, b in enumerate(gb):
            found = ious.shape[1] and (ious[i] >= 0.5).any()
            d.rectangle(list(b), outline=(255, 255, 255) if found else (255, 214, 0), width=w)
        for b, t in zip(pb, tp):
            d.rectangle(list(b), outline=(40, 200, 90) if t else (230, 50, 50), width=w)
        a.imshow(im); a.axis("off")
        a.set_title(f"Recall {100*rec:.0f}%, precision {100*prec:.0f}%", fontsize=9)
        info["detection_examples_val30"].append({"image": name, "recall_pct": round(100 * rec), "precision_pct": round(100 * prec)})
    fig.tight_layout(); fig.savefig(OUT / "fig_detection_examples_val.png"); plt.close(fig)


def confusion_test() -> None:
    r = json.load(open(V2 / "ops" / "results" / "stage2_test_b20" / "result.json", encoding="utf-8"))
    cm = np.array(r["pooled"]["confusion"]); assert cm.sum() == 1025
    pct = 100 * cm / cm.sum(1, keepdims=True)
    fig, ax = plt.subplots(figsize=(5.0, 4.2))
    ax.imshow(pct, cmap="Blues", vmin=0, vmax=100)
    for i in range(5):
        for j in range(5):
            ax.text(j, i, f"{cm[i, j]}\n{pct[i, j]:.1f}%", ha="center", va="center", fontsize=8,
                    color="white" if pct[i, j] > 55 else "black")
    ax.set_xticks(range(5), CLS); ax.set_yticks(range(5), [f"{c} ({n})" for c, n in zip(CLS, cm.sum(1))])
    ax.set(xlabel="Model's answer", ylabel="Annotators' label (patches)")
    for s in ax.spines.values(): s.set_visible(False)
    fig.savefig(OUT / "fig_confusion_test.png"); plt.close(fig)
    info["confusion_test"] = {"matrix": cm.tolist(), "row_totals": cm.sum(1).tolist(), "accuracy_pct": round(100 * np.trace(cm) / cm.sum(), 1)}


def patches_by_class(n: int = 3) -> None:
    lab = [x for x in rows(V2 / "data" / "stage2-crops" / "b20" / "labels_consensus.csv") if x["status"] == "used" and x["split"] == "train"]
    rnd = random.Random(0); fig, ax = plt.subplots(n, 5, figsize=(7.5, 4.8)); info["patches_by_class"] = {}
    for j, c in enumerate(CLS):
        pool = []
        for x in lab:
            if x["label"] != c: continue
            p = V2 / x["crop_dir"] / f"{x['crop_id']}.jpg"
            if p.exists(): pool.append(p)
        pool.sort(); picks = []
        for p in rnd.sample(pool, min(len(pool), 40)):
            w, h = Image.open(p).size
            if min(w, h) >= 200 and 0.75 <= w / h <= 1.33: picks.append(p)
            if len(picks) == n: break
        info["patches_by_class"][c] = [p.name for p in picks]
        for i, p in enumerate(picks):
            im = Image.open(p).convert("RGB"); s = max(im.size); sq = Image.new("RGB", (s, s), (255, 255, 255)); sq.paste(im, ((s - im.width) // 2, (s - im.height) // 2))
            ax[i, j].imshow(sq); ax[i, j].set_xticks([]); ax[i, j].set_yticks([])
            for sp in ax[i, j].spines.values(): sp.set_visible(False)
        ax[0, j].set_title(c, fontsize=10)
    fig.tight_layout(); fig.savefig(OUT / "fig_patches_by_class.png"); plt.close(fig)


HEALTH_COL = {"LC": (43, 196, 154), "PB": (242, 178, 58), "DC": (226, 56, 56), "DCA": (169, 133, 208), "OTHERS": (190, 190, 190)}


def pipeline_example(photo: str = "GOPR3883", src: str = "ch5_fig17_survey") -> None:
    """Saved output of the final pipeline (config 42f4825b65) on a Stage 2 validation photo: the Colab survey run for the web app
    (V2-0386, copied from coraldac_survey/out to ops/results/ch5_fig17_survey, V2-0416; earlier ops/results/coraldac_demo, V2-0357).
    No new inference and no labels read. Colours follow the web application (dark theme), except DC in red so it differs from PB in print."""
    r = json.load(open(V2 / "ops" / "results" / src / f"{photo}.json", encoding="utf-8"))
    assert "42f4825b65" in r["models"]["classifier"]
    im = Image.open(V2 / "data" / "Coralnet" / r["photo"]).convert("RGB")
    assert [im.width, im.height] == [r["image"]["width"], r["image"]["height"]]
    d = ImageDraw.Draw(im); w = max(5, im.width // 260); n = {}
    for x in sorted(r["detections"], key=lambda x: x["filter"] == "CORAL"):     # OTHERS first, colonies on top
        c = x["health"] if x["filter"] == "CORAL" else "OTHERS"; n[c] = n.get(c, 0) + 1
        bx, by, bw, bh = x["box"]
        d.rectangle([bx, by, bx + bw, by + bh], outline=HEALTH_COL[c], width=w if c != "OTHERS" else max(3, w // 2))
    im.thumbnail((2400, 2400)); im.save(OUT / "fig_pipeline_example_val.png")
    info["pipeline_example_val"] = {"photo": r["photo"], "counts": n}


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    detector_training(); classifier_training()
    cfg, gt, preds = val_combined(); detector_pr(cfg, gt, preds); detection_examples(cfg, gt, preds)
    confusion_test(); patches_by_class(); pipeline_example()
    (OUT / "figures.json").write_text(json.dumps(info, indent=1), encoding="utf-8")
    print(json.dumps(info, indent=1)[:3000])
