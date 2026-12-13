"""
color_evidence2.py -- second look at colour (Rai, 2026-10-16): water tint and haze in CoralNet vs Roboflow, milder normalisation, and
tinting the Roboflow training pictures like CoralNet instead (colour transfer). Read-only on the data; outputs ops/reports/color2_<date>/.
"""
from __future__ import annotations

import json
import random
import sys
from datetime import date
from pathlib import Path

import cv2
import numpy as np
import pandas as pd
from PIL import Image, ImageDraw

sys.path.insert(0, str(Path(__file__).resolve().parent))
from color_evidence import small  # noqa: E402

V2 = Path(__file__).resolve().parents[2]
OUT = V2 / "ops" / "reports" / f"color2_{date.today():%Y%m%d}"


def lab(rgb):
    x = cv2.cvtColor(rgb, cv2.COLOR_RGB2LAB).astype(np.float32)
    return x[..., 0] * 100 / 255, x[..., 1] - 128, x[..., 2] - 128


def metrics(rgb: np.ndarray) -> dict:
    L, a, b = lab(rgb)
    dark = cv2.erode(rgb.min(axis=2), np.ones((15, 15), np.uint8))      # dark channel prior: high = hazy / milky
    sat = cv2.cvtColor(rgb, cv2.COLOR_RGB2HSV)[..., 1] / 255
    return dict(a=float(a.mean()), b=float(b.mean()), cast=float(np.hypot(a.mean(), b.mean())), contrast=float(L.std()),
                dark_channel=float(dark.mean() / 255), saturation=float(sat.mean()))


def gray_world_gains(rgb):
    m = rgb.reshape(-1, 3).astype(np.float32).mean(0)
    return np.clip(m.mean() / np.maximum(m, 1e-6), 0.7, 1.6)


def partial_normalize(rgb, alpha):
    """Gains moved only alpha of the way from 1 toward full gray-world (no CLAHE)."""
    g = 1 + alpha * (gray_world_gains(rgb) - 1)
    return np.clip(rgb.astype(np.float32) * g, 0, 255).astype(np.uint8)


def tint_like(src_rgb, ref_rgb):
    """Reinhard colour transfer on a*/b* only: give src the water tint (mean and spread of a*, b*) of ref; lightness untouched."""
    s = cv2.cvtColor(src_rgb, cv2.COLOR_RGB2LAB).astype(np.float32)
    r = cv2.cvtColor(ref_rgb, cv2.COLOR_RGB2LAB).astype(np.float32)
    for c in (1, 2):
        s[..., c] = (s[..., c] - s[..., c].mean()) / (s[..., c].std() + 1e-6) * r[..., c].std() + r[..., c].mean()
    return cv2.cvtColor(np.clip(s, 0, 255).astype(np.uint8), cv2.COLOR_LAB2RGB)


def row(images, labels, h=260):
    ims = [Image.fromarray(x).resize((int(x.shape[1] * h / x.shape[0]), h)) for x in images]
    t = Image.new("RGB", (sum(i.width for i in ims) + 10 * len(ims), h + 20), "white")
    x = 0
    for im, lb in zip(ims, labels):
        t.paste(im, (x, 0)); ImageDraw.Draw(t).text((x + 3, h + 4), lb, fill="black"); x += im.width + 10
    return t


def stack(rows, path):
    s = Image.new("RGB", (max(r.width for r in rows), sum(r.height for r in rows)), "white")
    y = 0
    for r in rows:
        s.paste(r, (0, y)); y += r.height
    s.save(path, quality=85)


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    rng = random.Random(20261016)
    cnet = sorted((V2 / "data" / "Coralnet").rglob("*.JPG"))
    rflow = sorted(p for p in (V2 / "data" / "detector" / "images").rglob("*") if p.suffix.lower() in (".jpg", ".jpeg", ".png"))
    imgs, rows = {}, []
    for src, p in [("CoralNet", p) for p in rng.sample(cnet, 300)] + [("Roboflow", p) for p in rflow]:
        x = small(p, 384)
        imgs[str(p)] = x
        rows.append(dict(source=src, file=str(p.relative_to(V2)), **metrics(x)))
    df = pd.DataFrame(rows)
    df.to_csv(OUT / "image_metrics.csv", index=False)
    q = df.groupby("source")[["cast", "contrast", "dark_channel", "saturation"]].describe(percentiles=[0.1, 0.5, 0.9]).round(3)
    cn90 = df[df.source == "CoralNet"].dark_channel.quantile(0.9)
    rf = df[df.source == "Roboflow"]
    summ = {
        "median_by_source": df.groupby("source")[["a", "b", "cast", "contrast", "dark_channel", "saturation"]].median().round(3).to_dict(orient="index"),
        "roboflow_hazier_than_coralnet_p90": dict(threshold=round(float(cn90), 3), n=int((rf.dark_channel > cn90).sum()), of=len(rf)),
        "cast_strength_p10_p50_p90": {s: [round(float(v), 2) for v in df[df.source == s].cast.quantile([0.1, 0.5, 0.9])] for s in ("CoralNet", "Roboflow")},
    }
    # colour gap vs strength of (partial) normalisation applied to CoralNet only, Roboflow left raw
    rf_ab = rf[["a", "b"]].mean().values
    gap = {}
    for alpha in (0, 0.25, 0.5, 0.75, 1.0):
        ab = [lab(partial_normalize(imgs[str(V2 / f)], alpha)) for f in df[df.source == "CoralNet"].file]
        m = np.array([[a.mean(), b.mean()] for _, a, b in ab]).mean(0)
        gap[str(alpha)] = round(float(np.linalg.norm(m - rf_ab)), 2)
    summ["gap_coralnet_partial_vs_roboflow_raw"] = gap
    (OUT / "summary.json").write_text(json.dumps(summ, indent=1), encoding="utf-8")
    print(json.dumps(summ, indent=1))

    # sheets: (1) hazy and clear Roboflow pictures; (2) CoralNet raw / 0.5 / 1.0 (no CLAHE); (3) Roboflow tinted like CoralNet
    hz = rf.sort_values("dark_channel")
    stack([row([imgs[str(V2 / f)] for f in hz.file.tail(4)], [f"hazy, dark-ch {v:.2f}" for v in hz.dark_channel.tail(4)]),
           row([imgs[str(V2 / f)] for f in hz.file.head(4)], [f"clear, dark-ch {v:.2f}" for v in hz.dark_channel.head(4)])],
          OUT / "roboflow_hazy_vs_clear.jpg")
    cs = df[df.source == "CoralNet"].sort_values("cast")
    picks = list(cs.file.iloc[[30, 120, 200, 270, 295]])
    stack([row([imgs[str(V2 / f)], partial_normalize(imgs[str(V2 / f)], 0.5), partial_normalize(imgs[str(V2 / f)], 1.0)],
               ["raw", "half strength (no CLAHE)", "full strength (no CLAHE)"]) for f in picks], OUT / "coralnet_partial_normalisation.jpg")
    refs = [imgs[str(V2 / f)] for f in rng.sample(list(df[df.source == "CoralNet"].file), 4)]
    rsel = rng.sample(list(rf.file), 4)
    stack([row([imgs[str(V2 / f)], tint_like(imgs[str(V2 / f)], ref), ref], ["Roboflow raw", "tinted like the CoralNet image ->", "CoralNet reference"])
           for f, ref in zip(rsel, refs)], OUT / "roboflow_tinted_like_coralnet.jpg")

    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    fig, ax = plt.subplots(1, 3, figsize=(15, 4))
    for k, (col, lbl) in enumerate((("cast", "water tint strength (distance from neutral)"), ("dark_channel", "haze (dark channel, higher = milkier)"),
                                    ("contrast", "contrast (std of lightness)"))):
        for src, c in (("CoralNet", "#1f77b4"), ("Roboflow", "#d62728")):
            ax[k].hist(df[df.source == src][col], bins=30, alpha=0.55, color=c, label=src, density=True)
        ax[k].set_title(lbl); ax[k].legend()
    fig.tight_layout(); fig.savefig(OUT / "tint_haze_contrast.png", dpi=110)
    print("outputs in", OUT)


if __name__ == "__main__":
    main()
