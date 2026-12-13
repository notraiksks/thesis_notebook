"""
coralnet_photo_roles.py -- one row per CoralNet photo (data/Coralnet, 1,796): every role it has had in Pipeline-V2 (Rai, 2026-11-07).

  & $env:THESIS_PY ops/tools/coralnet_photo_roles.py

Roles (from the project's own selection files; read-only):
  detector: det_train (Detector-Boxing det_train 50 + Box-Training-2 50 + For_Boxing train 50), det_val (det_val 10 + For_Boxing val 20 =
            det_val30), det_test (det_test 20 + For_Boxing test 10 = the 30 A8 test photos)
  stage2:   s2_train / s2_val (photos with used patches in b17, A16), s2_test_partA (the 20 det_test photos), s2_test_partB (the 173 A10
            photos), s2_a11 (the 43 A11 photos: batch 7 training patches)
  unused:   no role at all
writes ops/results/coralnet_photo_roles.csv and coralnet_photo_roles_summary.json
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import v2common as vc  # noqa: E402

V2 = vc.V2
D = V2 / "data"
ROLES = ["det_train", "det_val", "det_test", "s2_train", "s2_val", "s2_test_partA", "s2_test_partB", "s2_a11"]


def main() -> None:
    pm = pd.read_csv(D / "Coralnet" / "path_map.csv")
    out = pm[["new_relpath", "site", "depth", "month", "station", "transect", "quadrat"]].copy()
    out["quadrat_key"] = pm.station + "|" + pm.transect.astype(str) + "|" + pm.quadrat.astype(str)
    sel = pd.read_csv(D / "Detector-Boxing" / "selection.csv")
    bt2 = pd.read_csv(D / "Detector-Boxing" / "Box-Training-2" / "selection2.csv")
    fb = pd.read_csv(D / "For_Boxing" / "selection.csv")
    b17 = pd.read_csv(D / "stage2-crops" / "b17" / "labels_consensus.csv")
    u = b17[b17.status == "used"]
    sets = {
        "det_train": set(sel.loc[sel.det_split == "det_train", "v2_relpath"]) | set(bt2.new_relpath) | set(fb.loc[fb.split == "train", "new_relpath"]),
        "det_val": set(sel.loc[sel.det_split == "det_val", "v2_relpath"]) | set(fb.loc[fb.split == "val", "new_relpath"]),
        "det_test": set(sel.loc[sel.det_split == "det_test", "v2_relpath"]) | set(fb.loc[fb.split == "test", "new_relpath"]),
        "s2_train": set(u.loc[u.split == "train", "image"]),
        "s2_val": set(u.loc[u.split == "val", "image"]),
        "s2_test_partA": set(sel.loc[sel.det_split == "det_test", "v2_relpath"]),
        "s2_test_partB": set(pd.read_csv(D / "stage2-crops" / "a10_test_photos.csv").image),
        "s2_a11": set(pd.read_csv(D / "stage2-crops" / "a11_train_photos.csv").image),
    }
    known = set(out.new_relpath)
    for k, s in sets.items():
        if s - known:
            sys.exit(f"{k}: {len(s - known)} photos not in data/Coralnet/path_map.csv, e.g. {sorted(s - known)[:2]}")
        out[k] = out.new_relpath.isin(s)
    out["roles"] = out[ROLES].apply(lambda r: "+".join(k for k in ROLES if r[k]) or "unused", axis=1)
    out["any_test"] = out.det_test | out.s2_test_partA | out.s2_test_partB
    out.to_csv(V2 / "ops" / "results" / "coralnet_photo_roles.csv", index=False)
    summ = {"photos": len(out), **{k: int(out[k].sum()) for k in ROLES}, "unused": int((out.roles == "unused").sum()),
            "any_test": int(out.any_test.sum()), "role_combinations": out.roles.value_counts().to_dict()}
    (V2 / "ops" / "results" / "coralnet_photo_roles_summary.json").write_text(json.dumps(summ, indent=1), encoding="utf-8")
    print(json.dumps(summ, indent=1))


if __name__ == "__main__":
    main()
