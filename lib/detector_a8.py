"""
detector_a8.py -- amendment A8 of the detector (Rai, 2026-11-01; ops/LOG.md V2-0192; preregistration_v2.json A8): running the
detector on det_val30, whose photos sit in two folders, and the rule that chooses between the new detector (E3x, trained on the
For_Boxing training photos too) and the frozen one (D3x).

The scoring itself is eval_coralnet's, unchanged (IoU >= 0.5, max pooled F1 threshold, recall/precision/F1/AP50, image bootstrap).
"""
from __future__ import annotations

import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import v2common as vc  # noqa: E402
import eval_coralnet as ec  # noqa: E402

V2 = vc.V2
MARGIN = 0.02


def predict_files(weights: str, gt: dict, mode: str, imgsz: int, device: str, out: Path) -> dict:
    """eval_coralnet.predict on every photo of a box file whose entries name their photo file ("file", relative to Pipeline-V2): one
    call per folder, joined into one prediction file of the same layout."""
    folders: dict[str, dict] = {}
    for name, e in gt["images"].items():
        f = Path(e["file"])
        if f.name != name:
            sys.exit(f"{name}: its file {f} has another name")
        folders.setdefault(f.parent.as_posix(), {})[name] = e
    out, part = Path(out), Path(out).with_name(Path(out).name + ".part")
    preds = None
    for folder, images in sorted(folders.items()):
        p = ec.predict(weights, {**gt, "images": images}, mode, imgsz, device, part, images_dir=V2 / folder)
        preds = p if preds is None else {**preds, "images": {**preds["images"], **p["images"]}}
    part.unlink()
    preds["images"] = dict(sorted(preds["images"].items()))
    out.write_text(json.dumps(preds), encoding="utf-8")
    return preds


def a8_choice(new_recall: list[float], old_recall: list[float], new_map50: list[float], old_map50: list[float]) -> dict:
    """The A8 rule: E3x replaces D3x if its mean det_val30 recall over the 3 seeds is MORE than 0.02 higher. A difference within
    0.02 in either direction (exactly 0.02 included) is a tie, broken by the higher mean quadrat val mAP50; if that is also equal, D3x
    stays. E3x lower by more than 0.02: D3x stays. Means are rounded to 4 decimals before comparing (Rai, V2-0192)."""
    nr, orr = round(sum(new_recall) / len(new_recall), 4), round(sum(old_recall) / len(old_recall), 4)
    nm, om = round(sum(new_map50) / len(new_map50), 4), round(sum(old_map50) / len(old_map50), 4)
    d = round(nr - orr, 4)
    if d > MARGIN:
        sel, why = "E3x", f"mean det_val30 recall {nr} vs {orr}: {d:+.4f} > +{MARGIN}"
    elif d < -MARGIN:
        sel, why = "D3x", f"mean det_val30 recall {nr} vs {orr}: {d:+.4f}, D3x higher by more than {MARGIN}"
    elif nm > om:
        sel, why = "E3x", f"tie (recall {nr} vs {orr}, {d:+.4f}); mean quadrat val mAP50 {nm} > {om}"
    else:
        sel, why = "D3x", f"tie (recall {nr} vs {orr}, {d:+.4f}); mean quadrat val mAP50 {nm} <= {om}, D3x stays"
    return {"selected": sel, "reason": why, "recall_mean": {"E3x": nr, "D3x": orr}, "recall_difference": d,
            "quadrat_val_mAP50_mean": {"E3x": nm, "D3x": om}, "margin": MARGIN}
