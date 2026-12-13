"""Fig. 4 of the camera-ready paper, same values and layout, larger text, vector PDF at printed size (embedded TrueType fonts)."""
import numpy as np, pandas as pd, matplotlib
matplotlib.use("Agg"); matplotlib.rcParams.update({"pdf.fonttype": 42, "font.family": "Times New Roman"})
import matplotlib.pyplot as plt
C = ["LC", "PB", "DC", "DCA", "OTHERS"]
t = pd.read_csv("ops/results/stage2_test_b20/predictions.csv")
m = pd.crosstab(pd.Categorical(t.label, C), pd.Categorical(t.pred, C), dropna=False).to_numpy(); p = m / m.sum(1, keepdims=True)
assert m.sum() == 1025
f, a = plt.subplots(figsize=(2.75, 2.05)); a.imshow(p, cmap="Blues", vmin=0, vmax=1, aspect="auto")
for i in range(5):
    for j in range(5):
        a.text(j, i, f"{m[i, j]}\n{100 * p[i, j]:.1f}%", ha="center", va="center", fontsize=7.5, linespacing=0.95, color="white" if p[i, j] > .5 else "black")
a.set_xticks(range(5), C, fontsize=7.5); a.set_yticks(range(5), [f"{c} ({n})" for c, n in zip(C, m.sum(1))], fontsize=7.5)
a.tick_params(length=2, pad=2); a.set_xlabel("Model's answer", fontsize=8, labelpad=2); a.set_ylabel("Researchers' label (patches)", fontsize=8, labelpad=2)
for s in a.spines.values(): s.set_visible(False)
f.savefig("writeup/docs/IEEE_Conference_Template/fig_confusion_cr.pdf", bbox_inches="tight", pad_inches=.01)
f.savefig("ops/work/fig4_preview.png", dpi=250, bbox_inches="tight", pad_inches=.01)
