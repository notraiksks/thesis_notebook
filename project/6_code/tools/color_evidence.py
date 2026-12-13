"""
color_evidence.py -- does colour normalisation bring CoralNet and the Roboflow training pictures closer, and what does it do to white
areas? Read-only on the data (corrections computed in memory on downscaled copies). Outputs in ops/reports/color_<date>/.

  & $env:THESIS_PY ops/tools/color_evidence.py [--n-coralnet 300]
"""
from __future__ import annotations

import argparse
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
import color_normalize as cn  # noqa: E402

V2 = Path(__file__).resolve().parents[2]


def small(p: Path, side: int = 512) -> np.ndarray:
    with Image.open(p) as im:
        im.draft("RGB", (side * 2, side * 2))
        im = im.convert("RGB")
        im.thumbnail((side, side))
        return np.asarray(im)


def stats(rgb: np.ndarray) -> dict:
    lab = cv2.cvtColor(rgb, cv2.COLOR_RGB2LAB).astype(np.float32)
    L, a, b = lab[..., 0] * 100 / 255, lab[..., 1] - 128, lab[..., 2] - 128
    chroma = np.sqrt(a ** 2 + b ** 2)
    white = (L > 80) & (chroma < 12)
    return dict(L=float(L.mean()), a=float(a.mean()), b=float(b.mean()), chroma=float(chroma.mean()), white_frac=float(white.mean()))


def hist_ab(rows: pd.DataFrame) -> np.ndarray:
    h, _, _ = np.histogram2d(rows["a"], rows["b"], bins=24, range=[[-30, 30], [-40, 20]])
    return (h + 1e-9) / (h.sum() + 1e-9 * h.size)


def bhattacharyya(p: np.ndarray, q: np.ndarray) -> float:
    return float(-np.log(np.sum(np.sqrt(p * q))))


def sheet(pairs: list[tuple[np.ndarray, np.ndarray, str]], out: Path) -> None:
    tiles = []
    for raw, cc, label in pairs:
        h = 300
        r = Image.fromarray(raw).resize((int(raw.shape[1] * h / raw.shape[0]), h))
        c = Image.fromarray(cc).resize(r.size)
        t = Image.new("RGB", (r.width * 2 + 20, h + 22), "white")
        t.paste(r, (0, 0)); t.paste(c, (r.width + 20, 0))
        ImageDraw.Draw(t).text((4, h + 4), label[:120] + "   raw | normalised", fill="black")
        tiles.append(t)
    W = max(t.width for t in tiles)
    s = Image.new("RGB", (W, sum(t.height for t in tiles)), "white")
    y = 0
    for t in tiles:
        s.paste(t, (0, y)); y += t.height
    s.save(out, quality=85)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--n-coralnet", type=int, default=300)
    a = ap.parse_args()
    out = V2 / "ops" / "reports" / f"color_{date.today():%Y%m%d}"
    out.mkdir(parents=True, exist_ok=True)
    rng = random.Random(20261016)
    cnet = sorted((V2 / "data" / "Coralnet").rglob("*.JPG"))
    rflow = sorted(p for p in (V2 / "data" / "detector" / "images").rglob("*") if p.suffix.lower() in (".jpg", ".jpeg", ".png"))
    sample = [("CoralNet", p) for p in rng.sample(cnet, a.n_coralnet)] + [("Roboflow", p) for p in rflow]
    rows, keep = [], {}
    for src, p in sample:
        raw = small(p)
        cc, gains = cn.normalize(raw)
        for version, img in (("raw", raw), ("normalised", cc)):
            rows.append(dict(source=src, file=str(p.relative_to(V2)), version=version, gain_r=gains[0], gain_g=gains[1], gain_b=gains[2],
                             **stats(img)))
        keep[str(p)] = (raw, cc)
    df = pd.DataFrame(rows)
    df.to_csv(out / "color_stats.csv", index=False)
    summ = {}
    for v in ("raw", "normalised"):
        d = df[df.version == v]
        g = d.groupby("source")[["L", "a", "b", "chroma", "white_frac"]].mean().round(2)
        cen = g[["a", "b"]]
        summ[v] = dict(means_by_source=g.to_dict(orient="index"),
                       centroid_distance_ab=round(float(np.linalg.norm(cen.loc["CoralNet"] - cen.loc["Roboflow"])), 2),
                       bhattacharyya_ab=round(bhattacharyya(hist_ab(d[d.source == "CoralNet"]), hist_ab(d[d.source == "Roboflow"])), 3))
    gains = df[df.version == "raw"].groupby("source")[["gain_r", "gain_g", "gain_b"]].describe().round(2)
    summ["gains"] = {s: {c: dict(median=gains.loc[s, (c, "50%")], max=gains.loc[s, (c, "max")]) for c in ("gain_r", "gain_g", "gain_b")}
                     for s in gains.index}
    w = df.pivot_table(index=["source", "file"], columns="version", values="white_frac").reset_index()
    w["white_change"] = w["normalised"] - w["raw"]
    summ["white_area"] = dict(by_source=w.groupby("source")[["raw", "normalised", "white_change"]].mean().round(4).to_dict(orient="index"),
                              largest_losses=w.nsmallest(8, "white_change")[["file", "raw", "normalised"]].round(3).to_dict(orient="records"))
    (out / "summary.json").write_text(json.dumps(summ, indent=1, default=float), encoding="utf-8")
    print(json.dumps(summ, indent=1, default=float))

    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    fig, ax = plt.subplots(1, 3, figsize=(15, 4.5))
    for k, v in enumerate(("raw", "normalised")):
        d = df[df.version == v]
        for src, col in (("CoralNet", "#1f77b4"), ("Roboflow", "#d62728")):
            s = d[d.source == src]
            ax[k].scatter(s.a, s.b, s=8, alpha=0.5, color=col, label=src)
        ax[k].axhline(0, color="grey", lw=0.5); ax[k].axvline(0, color="grey", lw=0.5)
        ax[k].set_xlim(-30, 30); ax[k].set_ylim(-40, 20)
        ax[k].set_xlabel("a*  (green -  / + red)"); ax[k].set_ylabel("b*  (blue -  / + yellow)")
        ax[k].set_title(f"Average colour per image, {v}\n(neutral = 0,0; distance between sources {summ[v]['centroid_distance_ab']})")
        ax[k].legend()
    piv = df.groupby(["source", "version"]).chroma.mean().unstack()[["raw", "normalised"]]
    piv.plot.bar(ax=ax[2], color=["#999999", "#2ca02c"], rot=0)
    ax[2].set_title("Colourfulness (mean chroma)"); ax[2].set_ylabel("chroma")
    fig.tight_layout(); fig.savefig(out / "color_gap.png", dpi=110)

    pm = pd.read_csv(V2 / "data" / "Coralnet" / "path_map.csv").set_index("source_relpath")
    picks = ["Coral Garden/JULY 2024_CG_D/CG-D_T1/GOPR2931.JPG", "Coral Garden/2024_AUG_CG_S/2024_AUG_CG_S_T2/GOPR4923.JPG",
             "Giant Clam (Shallow Only)/2024_JUL_GC_D/2024_JUL_GC-D_T3/GOPR3487.JPG", "Giant Clam (Shallow Only)/2024_AUG_GC_D/2024_AUG_GC_T1/GOPR4378.JPG",
             "Harka Piloto/2024_HP_JUL_S/HP_S_T1/GOPR3886.JPG", "Harka Piloto/2024_AUG_HPFS_S/2024_AUG_HPFS_S_T3/GOPR5611.JPG",
             "Sapangan (Deep Only)/2024_JUL_SAP_D/SAP-D_T2/GOPR3273.JPG", "Sapangan (Deep Only)/2024_AUG_SAP_D/2024_AUG_S_T2/GOPR4809.JPG",
             "Sapangan (Deep Only)/2024_JUL_SAP_D/SAP-D_T1/P7031673.JPG", "Coral Garden/2024_AUG_CG_S/2024_AUG_CG_S_T3/GOPR4977.JPG"]
    cpairs = []
    for old in picks:
        p = V2 / "data" / "Coralnet" / pm.loc[old, "new_relpath"]
        raw = small(p, 700); cc, g = cn.normalize(raw)
        cpairs.append((raw, cc, f"{pm.loc[old, 'new_relpath']}  gains R {g[0]} G {g[1]} B {g[2]}"))
    sheet(cpairs[:5], out / "coralnet_raw_vs_normalised_1.jpg"); sheet(cpairs[5:], out / "coralnet_raw_vs_normalised_2.jpg")
    rpairs = []
    for p in random.Random(7).sample(rflow, 10):
        raw = small(p, 700); cc, g = cn.normalize(raw)
        rpairs.append((raw, cc, f"{p.name}  gains R {g[0]} G {g[1]} B {g[2]}"))
    sheet(rpairs[:5], out / "roboflow_raw_vs_normalised_1.jpg"); sheet(rpairs[5:], out / "roboflow_raw_vs_normalised_2.jpg")
    print("outputs in", out)


if __name__ == "__main__":
    main()
