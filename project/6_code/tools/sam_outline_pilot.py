"""
sam_outline_pilot.py -- V2-0339: visual pilot of the SAM outline options on TRAINING patches only (no labels shown, no scores).
For 60 random used training patches of b20 (seed 0) it draws three outlines with SAM 2.1 base on the laptop CPU:
  A  current (box prompt, 5% rule)                      = the frozen final_stage2_gray.json behaviour
  B  cleaned (largest piece, holes filled, widened 2%)  = row 4
  C  cleaned + centre point                             = rows 3 + 4
  D  gentle: drop pieces < 2% of the outline, fill holes < 1% of the box, widen 2%, no centre point
and writes ops/results/sam_outline_pilot/: sheet_1..3.jpg (20 patches each: patch with box | A | B | C | D, background gray as the
health model sees it) and outlines.csv (outline share of the box and whole-patch fallback per option).

  & $env:THESIS_PY ops/tools/sam_outline_pilot.py
"""
from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pandas as pd
from PIL import Image, ImageDraw

sys.path.insert(0, str(Path(__file__).resolve().parent))
import stage2_a20 as s  # noqa: E402

V2 = s.V2
OUT = V2 / "ops" / "results" / "sam_outline_pilot"
OPTIONS = {"A current": None,
           "B cleaned": dict(largest_piece=True, fill_holes=True, dilate_fraction=0.02, centre_point=False),
           "C cleaned + centre point": dict(largest_piece=True, fill_holes=True, dilate_fraction=0.02, centre_point=True),
           "D gentle": dict(drop_pieces_below=0.02, fill_holes_below=0.01, dilate_fraction=0.02, centre_point=False)}
TILE = 240


def tile(im: Image.Image, box=None, title="") -> Image.Image:
    im = im.copy()
    if box is not None:
        ImageDraw.Draw(im).rectangle(box, outline=(255, 0, 0), width=max(2, round(max(im.size) / 150)))
    t = s.letterbox(im).resize((TILE, TILE))
    ImageDraw.Draw(t).text((4, 4), title, fill=(255, 255, 0))
    return t


def main() -> None:
    from ultralytics import SAM
    OUT.mkdir(parents=True, exist_ok=True)
    lab = pd.read_csv(V2 / "data/stage2-crops/b20/labels_consensus.csv")
    pick = lab[(lab.status == "used") & (lab.split == "train")].sample(60, random_state=0)
    table = s.boxes_table(pick)
    model = SAM(str(V2 / "models/pretrained/sam2.1_b.pt"))
    rows, tiles = [], []
    for i, r in enumerate(table.itertuples(), 1):
        box = [float(r.bx1), float(r.by1), float(r.bx2), float(r.by2)]
        with Image.open(V2 / r.crop_dir / f"{r.crop_id}.jpg") as im:
            image = im.convert("RGB")
        row_tiles = [tile(image, box, f"{i}")]
        rec = dict(n=i, crop_id=r.crop_id)
        for name, opt in OPTIONS.items():
            m, frac, fb = s.sam_outline(model, image, box, "cpu", opt)
            rec[f"{name[0]}_share_of_box"], rec[f"{name[0]}_whole_patch"] = round(frac, 3), fb
            row_tiles.append(tile(s.composite(image, m), None, name + (" (whole)" if fb else "")))
        rows.append(rec)
        tiles.append(row_tiles)
        print(f"{i}/60", flush=True)
    for k in range(3):
        part = tiles[20 * k:20 * (k + 1)]
        sheet = Image.new("RGB", ((1 + len(OPTIONS)) * TILE, len(part) * TILE), (255, 255, 255))
        for y, rt in enumerate(part):
            for x, t in enumerate(rt):
                sheet.paste(t, (x * TILE, y * TILE))
        sheet.save(OUT / f"sheet_{k + 1}.jpg", quality=88)
    pd.DataFrame(rows).to_csv(OUT / "outlines.csv", index=False)
    print(pd.DataFrame(rows).describe().round(3).to_string())


if __name__ == "__main__":
    main()
