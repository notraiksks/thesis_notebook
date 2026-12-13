"""
stage2_a20.py -- the adopted Stage 2 workflow after amendment A16, as one tool (V2-0315, 2026-11-09): the final Stage 2 is Gray
(ops/configs/final_stage2_gray.json, V2-0312).

Labels (each step checked against the original file in the project):
  b17 (A16) -> b17s100 (S100: used patches whose stored crop has a long side < 100 px are excluded)
            -> b18 (A17: the 300 unclear training patches relabelled, Batch 8's 1,268 PB / DC / DCA patches added)
            -> b19 (A18: Batch 9's 732 LC / OTHERS patches added)
            -> b19_review20261107 + validation_review20261107 (A19: Raiken's model-assisted review of 474 validation patches)
            -> b20 (Raiken's corrections of 370 Batch 9 training patches, data/correction/label_correction.csv; training file
                    of notebook 12 since 2026-11-10, V2-0338)
  The original tools (make_stage2_b18.py, make_stage2_b19.py, apply_raiken_model_review.py) read Batch 8 as it was before Batch 8 and
  Batch 9 were separated (V2-0289); these functions read the current files and give the same label files.
Gray models (A20; the recipe of ops/work/a20_colab/source/ops/a20_runtime.py):
  boxes_table -> sam_masks (SAM 2.1 base, the detector box inside the crop as prompt, mask < 5% of the box -> whole crop) ->
  make_caches (exact 224 px letterboxed PNGs: RGB, and background gray = colony in colour, the rest in grayscale) -> training with
  ops/train_stage2.py on the caches (CachedCrops) -> d8_outputs (8 versions) -> the cascade of stage2_a12_a14.py (threshold = 95% of the
  coral patches kept).

  & $env:THESIS_PY ops/tools/stage2_a20.py --check     re-make every label file in a temporary folder and compare with the project's
"""
from __future__ import annotations

import argparse
import hashlib
import sys
import tempfile
from pathlib import Path

import numpy as np
import pandas as pd
from PIL import Image, ImageOps

sys.path.insert(0, str(Path(__file__).resolve().parent))
import v2common as vc  # noqa: E402

V2 = vc.V2
S2 = V2 / "data" / "stage2-crops"
PKG = V2 / "data" / "Stage2-Labelling"
KEEP_NEW = ("PB", "DC", "DCA")
SMALL = "excluded: small (< 100 px)"
FALLBACK_FRACTION = 0.05
GRAY_PAD = (123, 116, 103)


def sha(p: Path) -> str:
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 22), b""):
            h.update(chunk)
    return h.hexdigest()


def crop_sides() -> dict:
    crops = pd.concat([pd.read_csv(S2 / f"batch{n}" / "crops.csv") for n in range(1, 10)], ignore_index=True)
    crops = crops[crops.cx1.notna()].drop_duplicates("crop_id")
    return dict(zip(crops.crop_id, np.maximum(crops.cx2 - crops.cx1, crops.cy2 - crops.cy1)))


def s100(b17: pd.DataFrame) -> pd.DataFrame:
    side = b17.crop_id.map(crop_sides())
    assert side.notna().all(), "a b17 patch without its crop record"
    out = b17.copy()
    out.loc[(out.status == "used") & (side < 100), "status"] = SMALL
    return out


def sheet(p: Path) -> pd.Series:
    d = pd.read_csv(p, dtype=str).fillna("")
    lab = d.label.str.strip().str.upper()
    assert not (lab == "").any() and set(lab) <= {"LC", "PB", "DC", "DCA", "OTHERS", "UNSURE"} and d.label_id.is_unique, p
    return pd.Series(lab.values, index=d.label_id)


def b18(base: pd.DataFrame) -> pd.DataFrame:
    b = base.copy()
    unc_key = pd.read_csv(PKG / "Batch-8U" / "key.csv")
    lab = sheet(PKG / "Batch-8U" / "labels_A.csv")
    assert set(lab.index) == set(unc_key.label_id) and len(unc_key) == 300
    unc = unc_key.assign(new_label=unc_key.label_id.map(lab)).set_index("crop_id")
    rows = b.crop_id.isin(unc.index)
    assert rows.sum() == 300 and (b.loc[rows, "split"] == "train").all() and (b.loc[rows, "status"] == "used").all()
    newl = b.loc[rows, "crop_id"].map(unc.new_label)
    b.loc[rows, "labels"] = newl.values
    b.loc[rows, "label"] = np.where(newl == "UNSURE", "", newl)
    b.loc[rows, "status"] = np.where(newl == "UNSURE", "excluded: UNSURE", "used")
    key = pd.read_csv(S2 / "batch8" / "batch8_key.csv")
    key["new_label"] = key.label_id.map(sheet(PKG / "Batch-8" / "labels_A.csv"))
    new = key[key.kind == "new"].merge(pd.read_csv(S2 / "batch8" / "crops.csv"), on="crop_id", how="left", validate="one_to_one")
    assert new.image.notna().all() and new.new_label.isin(KEEP_NEW).all() and len(new) == 1268
    assert (np.maximum(new.cx2 - new.cx1, new.cy2 - new.cy1) >= 100).all()
    add = pd.DataFrame(dict(crop_id=new.crop_id, label=new.new_label, status="used", labels=new.new_label, double=False,
                            reference_override=False, image=new.image, site=new.site, depth=new.depth, month=new.month,
                            quadrat_key=new.quadrat_key, split="train", batch="batch8", crop_dir="data/stage2-crops/batch8/crops"))
    b = pd.concat([b, add[b.columns]], ignore_index=True)
    assert b.crop_id.is_unique
    assert base[base.split == "val"][["crop_id", "label", "status"]].fillna("").reset_index(drop=True).equals(
        b[b.split == "val"][["crop_id", "label", "status"]].fillna("").reset_index(drop=True)), "validation changed"
    return b


def b19(base: pd.DataFrame) -> pd.DataFrame:
    key = pd.read_csv(S2 / "batch9" / "batch9_key.csv")
    assert key.label_id.map(sheet(PKG / "Batch-9" / "labels_A.csv")).tolist() == key.label.tolist()
    sel = key.merge(pd.read_csv(S2 / "batch9" / "crops.csv"), on="crop_id", validate="one_to_one")
    assert len(sel) == 732 and set(sel.label) == {"LC", "OTHERS"} and (sel.split == "train").all()
    assert not sel.crop_id.isin(base.crop_id).any()
    assert (np.maximum(sel.cx2 - sel.cx1, sel.cy2 - sel.cy1) >= 100).all()
    add = pd.DataFrame(dict(crop_id=sel.crop_id, label=sel.label, status="used", labels=sel.label, double=False,
                            reference_override=False, image=sel.image, site=sel.site, depth=sel.depth, month=sel.month,
                            quadrat_key=sel.quadrat_key, split="train", batch="batch9", crop_dir="data/stage2-crops/batch9/crops"))
    out = pd.concat([base, add[base.columns]], ignore_index=True)
    assert out.crop_id.is_unique
    return out


def review_table() -> pd.DataFrame:
    p = PKG / "Review-Model-Disagreements"
    rev = pd.read_csv(p / "labels_A_model_assisted_review.csv", dtype=str).fillna("")
    key = pd.read_csv(p / "key.csv", dtype=str).fillna("")
    review = key[["label_id", "crop_id"]].merge(rev, on="label_id", validate="one_to_one")
    assert len(review) == 474 and review.labeller_name.nunique() == 1   # one researcher (A) reviewed all 474
    return review


def reviewed(base: pd.DataFrame, review: pd.DataFrame) -> pd.DataFrame:
    keyed = base.set_index("crop_id", drop=False)
    before = keyed.loc[review.crop_id]
    assert (before.split == "val").all() and (before.status == "used").all()
    assert before.label.tolist() == review.label_before.tolist()
    out = keyed.copy()
    for row in review.itertuples():
        out.loc[row.crop_id, "label"] = "" if row.label == "UNSURE" else row.label
        out.loc[row.crop_id, "labels"] = row.label
        out.loc[row.crop_id, "status"] = "excluded: UNSURE (model-assisted review)" if row.label == "UNSURE" else "used"
    out = out.reset_index(drop=True)
    assert base[base.split == "train"].reset_index(drop=True).equals(out[out.split == "train"].reset_index(drop=True))
    return out


def batch9_corrections(base: pd.DataFrame, src: Path = V2) -> pd.DataFrame:
    """b20: labeller A's corrections of 370 Batch 9 training patches (data/correction/label_correction.csv, Rai 2026-11-10)."""
    corr = pd.read_csv(src / "data" / "correction" / "label_correction.csv", dtype=str)
    assert corr.crop_id.is_unique and len(corr) == 370 and corr.correct_label.isin(["LC", "PB", "DC", "DCA"]).all()
    out = base.set_index("crop_id", drop=False)
    rows = out.loc[corr.crop_id]
    assert (rows.batch == "batch9").all() and (rows.split == "train").all() and (rows.status == "used").all()
    new = corr.set_index("crop_id").correct_label
    out.loc[new.index, "label"] = new.values
    out.loc[new.index, "labels"] = new.values
    out = out.reset_index(drop=True)
    assert base[base.split == "val"].reset_index(drop=True).equals(out[out.split == "val"].reset_index(drop=True)), "validation changed"
    return out


def validation_key(s100_reviewed: pd.DataFrame, s100_original: pd.DataFrame) -> pd.DataFrame:
    ids = s100_original.loc[(s100_original.split == "val") & (s100_original.status == "used"), "crop_id"].tolist()
    return s100_reviewed.set_index("crop_id", drop=False).loc[ids]


def label_chain(out: Path, src: Path = V2) -> dict:
    """Write b17s100, b18, b19, their reviewed versions and the validation key under out/data/stage2-crops (same names)."""
    o = out / "data" / "stage2-crops"
    b17 = pd.read_csv(src / "data/stage2-crops/b17/labels_consensus.csv", dtype=str, keep_default_na=False)
    files = {}

    def write(frame: pd.DataFrame, rel: str) -> None:
        (o / rel).parent.mkdir(parents=True, exist_ok=True)
        frame.to_csv(o / rel, index=False)
        files[rel] = o / rel

    a = s100(b17)
    write(a, "b17s100/labels_consensus.csv")
    b = b18(pd.read_csv(o / "b17s100/labels_consensus.csv"))
    write(b, "b18/labels_consensus.csv")
    c = b19(pd.read_csv(o / "b18/labels_consensus.csv"))
    write(c, "b19/labels_consensus.csv")
    review = review_table()
    assert (review.label != review.label_before).sum() == 184 and (review.label == "UNSURE").sum() == 13
    ra = reviewed(pd.read_csv(o / "b17s100/labels_consensus.csv", dtype=str).fillna(""), review)
    write(ra, "b17s100_review20261107/labels_consensus.csv")
    rc = reviewed(pd.read_csv(o / "b19/labels_consensus.csv", dtype=str).fillna(""), review)
    write(rc, "b19_review20261107/labels_consensus.csv")
    write(batch9_corrections(pd.read_csv(o / "b19_review20261107/labels_consensus.csv", dtype=str).fillna(""), src),
          "b20/labels_consensus.csv")
    write(validation_key(ra, pd.read_csv(o / "b17s100/labels_consensus.csv", dtype=str).fillna("")),
          "validation_review20261107/labels.csv")
    return files


def boxes_table(labels: pd.DataFrame, root: Path = V2) -> pd.DataFrame:
    """Every used training and validation patch with its detector box inside the crop (the SAM prompt) and its file fingerprint."""
    used = labels[(labels.status == "used") & labels.split.isin(["train", "val"])]
    crops = pd.concat([pd.read_csv(root / f"data/stage2-crops/batch{n}/crops.csv") for n in range(1, 10)], ignore_index=True)
    crops = crops[crops.cx1.notna()].drop_duplicates("crop_id").set_index("crop_id").loc[used.crop_id]
    size = [Image.open(root / d / f"{c}.jpg").size for d, c in zip(used.crop_dir, used.crop_id)]
    t = pd.DataFrame(dict(crop_id=used.crop_id.values, crop_dir=used.crop_dir.values, split=used.split.values, label=used.label.values,
                          cw=[w for w, _ in size], ch=[h for _, h in size],
                          bx1=(crops.x1 - crops.cx1).values, by1=(crops.y1 - crops.cy1).values,
                          bx2=(crops.x2 - crops.cx1).values, by2=(crops.y2 - crops.cy1).values))
    t["source_sha256"] = [sha(root / d / f"{c}.jpg") for d, c in zip(t.crop_dir, t.crop_id)]
    return t


def effective_mask(raw: np.ndarray, box: list) -> tuple[np.ndarray, float, bool]:
    raw = np.asarray(raw, dtype=bool)
    area = max((box[2] - box[0]) * (box[3] - box[1]), 1e-6)
    frac = float(raw.sum() / area)
    fallback = frac < FALLBACK_FRACTION
    return (np.ones_like(raw) if fallback else raw), frac, fallback


def clean_outline(raw: np.ndarray, box: list, outline: dict) -> np.ndarray:
    """Outline cleaning (Rai, 2026-11-10, V2-0339): keep the largest piece, fill holes, widen by a fraction of the box's long side."""
    import cv2
    m = np.asarray(raw, dtype=np.uint8)
    if not m.any():
        return m.astype(bool)
    if outline.get("largest_piece"):
        n, lab, stats, _ = cv2.connectedComponentsWithStats(m, connectivity=8)
        if n > 2:
            m = (lab == 1 + int(np.argmax(stats[1:, cv2.CC_STAT_AREA]))).astype(np.uint8)
    speck = float(outline.get("drop_pieces_below", 0))          # share of the outline's area
    if speck > 0:
        n, lab, stats, _ = cv2.connectedComponentsWithStats(m, connectivity=8)
        keep = [i for i in range(1, n) if stats[i, cv2.CC_STAT_AREA] >= speck * m.sum()]
        m = np.isin(lab, keep).astype(np.uint8)
    hole = float(outline.get("fill_holes_below", 0))            # share of the box's area
    if outline.get("fill_holes") or hole > 0:
        pad = np.pad(m, 1)
        flood = pad.copy()
        cv2.floodFill(flood, np.zeros((pad.shape[0] + 2, pad.shape[1] + 2), np.uint8), (0, 0), 1)
        holes = (1 - flood)[1:-1, 1:-1].astype(np.uint8)
        if hole > 0:
            limit = hole * max((box[2] - box[0]) * (box[3] - box[1]), 1)
            n, lab, stats, _ = cv2.connectedComponentsWithStats(holes, connectivity=4)
            holes = np.isin(lab, [i for i in range(1, n) if stats[i, cv2.CC_STAT_AREA] < limit]).astype(np.uint8)
        m = m | holes
    frac = float(outline.get("dilate_fraction", 0))
    if frac > 0:
        k = max(2, round(frac * max(box[2] - box[0], box[3] - box[1])))
        m = cv2.dilate(m, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * k + 1, 2 * k + 1)))
    return m.astype(bool)


def sam_outline(model, image: Image.Image, box: list, device: str, outline: dict | None = None) -> tuple[np.ndarray, float, bool]:
    """The one SAM call of training and inference: box prompt (+ centre point if set), optional cleaning, then the 5% rule.
    outline=None is the frozen behaviour of final_stage2_gray.json (95643e7e62)."""
    kw = dict(bboxes=[box])
    if outline and outline.get("centre_point"):
        kw.update(points=[[[(box[0] + box[2]) / 2, (box[1] + box[3]) / 2]]], labels=[[1]])
    pred = model.predict(np.ascontiguousarray(np.asarray(image)[..., ::-1]), device=device, verbose=False, **kw)[0]
    raw = (np.zeros((image.height, image.width), bool) if pred.masks is None or len(pred.masks.data) == 0
           else pred.masks.data[0].cpu().numpy() > 0.5)
    if outline:
        raw = clean_outline(raw, box, outline)
    return effective_mask(raw, box)


def composite(image: Image.Image, mask: np.ndarray) -> Image.Image:
    rgb = np.asarray(image.convert("RGB"))
    mask = np.asarray(mask, dtype=bool)
    assert mask.shape == rgb.shape[:2], "mask and crop differ in size"
    gray = np.asarray(ImageOps.grayscale(image.convert("RGB")).convert("RGB"))
    return Image.fromarray(np.where(mask[..., None], rgb, gray).astype(np.uint8))


def sam_masks(table: pd.DataFrame, masks: Path, weights: Path, device: str, root: Path = V2,
              outline: dict | None = None) -> pd.DataFrame:
    """One mask per patch (PNG, 255 = colony); patches with a mask already in `masks` are skipped (resume)."""
    from ultralytics import SAM
    masks.mkdir(parents=True, exist_ok=True)
    model, rows = None, []
    for i, row in enumerate(table.itertuples(), 1):
        target = masks / f"{row.crop_id}.png"
        box = [float(row.bx1), float(row.by1), float(row.bx2), float(row.by2)]
        if not target.exists():
            model = model or SAM(str(weights))
            with Image.open(root / row.crop_dir / f"{row.crop_id}.jpg") as im:
                image = im.convert("RGB")
            eff, _, _ = sam_outline(model, image, box, device, outline)
            Image.fromarray(eff.astype(np.uint8) * 255).save(target)
        m = np.asarray(Image.open(target).convert("L")) > 127
        rows.append(dict(crop_id=row.crop_id, mask_fraction_of_crop=float(m.mean()), whole_crop=bool(m.all()), sha256=sha(target)))
        if i % 500 == 0:
            print(f"masks {i}/{len(table)}", flush=True)
    return pd.DataFrame(rows)


def letterbox(image: Image.Image) -> Image.Image:
    im = image.convert("RGB")
    scale = 224 / max(im.size)
    im = im.resize((max(1, round(im.width * scale)), max(1, round(im.height * scale))), Image.Resampling.BILINEAR)
    out = Image.new("RGB", (224, 224), GRAY_PAD)
    out.paste(im, ((224 - im.width) // 2, (224 - im.height) // 2))
    return out


def make_caches(table: pd.DataFrame, masks: Path, cache_root: Path, root: Path = V2) -> None:
    """cache_root/rgb/<crop>.png and cache_root/gray/<crop>.png: the exact 224 px model inputs before augmentation."""
    for mode in ("rgb", "gray"):
        (cache_root / mode).mkdir(parents=True, exist_ok=True)
    for row in table.itertuples():
        if (cache_root / "gray" / f"{row.crop_id}.png").exists() and (cache_root / "rgb" / f"{row.crop_id}.png").exists():
            continue
        with Image.open(root / row.crop_dir / f"{row.crop_id}.jpg") as im:
            image = im.convert("RGB")
        mask = np.asarray(Image.open(masks / f"{row.crop_id}.png").convert("L")) > 127
        letterbox(image).save(cache_root / "rgb" / f"{row.crop_id}.png", compress_level=1)
        letterbox(composite(image, mask)).save(cache_root / "gray" / f"{row.crop_id}.png", compress_level=1)


def cached_labels(labels: pd.DataFrame, cache_dir: str) -> pd.DataFrame:
    return labels.assign(crop_dir=cache_dir)


def use_png_caches(train_stage2) -> None:
    """Make train_stage2.Crops read <crop_id>.png from the cache folders (same pixels as the letterboxed JPEG crops)."""
    original = train_stage2.Crops
    if getattr(original, "png_cache", False):
        return

    class CachedCrops(original):
        png_cache = True

        def __init__(self, df, crops_dir, tf):
            super().__init__(df, crops_dir, tf)
            self.p = [path.with_suffix(".png") for path in self.p]

    train_stage2.Crops = CachedCrops


def d8_outputs(model, frame: pd.DataFrame, cache_dir: Path, device) -> np.ndarray:
    """(n, 8, k) softmax outputs: the 4 rotations of the patch and of its mirror image (D8)."""
    import torch
    import train_stage2 as ts
    tf, outs = ts.transforms(False, 224), []
    model.eval()
    with torch.inference_mode():
        for start in range(0, len(frame), 64):
            x = torch.stack([tf(Image.open(cache_dir / f"{c}.png")) for c in frame.crop_id.iloc[start:start + 64]]).to(device)
            fl = x.flip(3)
            views = [torch.rot90(x, k, [2, 3]) for k in range(4)] + [torch.rot90(fl, k, [2, 3]) for k in range(4)]
            outs.append(np.stack([model(v).softmax(1).cpu().numpy() for v in views], axis=1))
    return np.concatenate(outs)


HEALTH = ["LC", "PB", "DC", "DCA"]


def crop_box(b, w: int, h: int, pad: float) -> tuple[int, int, int, int]:
    x1, y1, x2, y2 = b
    px, py = pad * (x2 - x1), pad * (y2 - y1)
    return int(max(0, np.floor(x1 - px))), int(max(0, np.floor(y1 - py))), int(min(w, np.ceil(x2 + px))), int(min(h, np.ceil(y2 + py)))


def colony_crop(photo: Image.Image, box, pad: float = 0.10) -> tuple[Image.Image, list]:
    """The patch exactly like the training patches (box + 10%, clipped, JPEG quality 95) and the box inside it (the SAM prompt)."""
    import io
    c = crop_box(box, *photo.size, pad)
    buf = io.BytesIO()
    photo.crop(c).save(buf, format="JPEG", quality=95)
    crop = Image.open(io.BytesIO(buf.getvalue())).convert("RGB")
    return crop, [box[0] - c[0], box[1] - c[1], box[2] - c[0], box[3] - c[1]]


def mask_polygon(m: np.ndarray, offset=(0, 0), eps: float = 1.5) -> list[list[float]]:
    """Outline of the largest piece of a boolean mask as a polygon [[x, y], ...] (pixels, shifted by offset); for display only
    (the classifier uses the mask itself). Douglas-Peucker simplification with eps pixels. Empty mask -> []."""
    import cv2
    cs, _ = cv2.findContours(np.ascontiguousarray(m, dtype=np.uint8), cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
    if not cs:
        return []
    c = cv2.approxPolyDP(max(cs, key=cv2.contourArea), eps, True).reshape(-1, 2)
    return [[round(float(x) + offset[0], 1), round(float(y) + offset[1], 1)] for x, y in c]


def load_resnet(path: Path, k: int):
    import torch
    from torchvision.models import resnet50
    m = resnet50()
    m.fc = torch.nn.Linear(m.fc.in_features, k)
    m.load_state_dict(torch.load(path, map_location="cpu", weights_only=True))
    return m.eval()


def d8_mean(models: list, x, device) -> np.ndarray:
    """Softmax averaged over the models (seeds) and the 8 versions of each patch: (n, k)."""
    import torch
    x = x.to(device)
    fl = x.flip(3)
    views = [torch.rot90(x, k, [2, 3]) for k in range(4)] + [torch.rot90(fl, k, [2, 3]) for k in range(4)]
    with torch.inference_mode():
        return np.mean([np.mean([m(v).softmax(1).cpu().numpy() for v in views], 0) for m in models], 0)


class GrayStage2:
    """The frozen Stage 2 (final_stage2_gray.json or a file of the same layout): RGB filter on the patch, SAM mask, background-gray
    health model, 3 seeds x 8 versions, cascade with the filter threshold."""

    def __init__(self, config: Path, device: str = "cpu", root: Path = V2):
        import json
        from ultralytics import SAM
        self.cfg = json.loads(Path(config).read_text(encoding="utf-8"))
        self.device = device
        for s in self.cfg["seeds"]:
            for t in ("filter", "health"):
                assert sha(root / s[f"{t}_weights"]) == s[f"{t}_weights_sha256"], f"{s[f'{t}_weights']}: fingerprint differs"
        assert sha(root / self.cfg["sam"]["weights"]) == self.cfg["sam"]["sha256"], "SAM weights differ"
        self.filters = [load_resnet(root / s["filter_weights"], 2).to(device) for s in self.cfg["seeds"]]
        self.healths = [load_resnet(root / s["health_weights"], 4).to(device) for s in self.cfg["seeds"]]
        self.sam = SAM(str(root / self.cfg["sam"]["weights"]))
        self.threshold = self.cfg["filter_threshold_p_others"]

    def mask(self, crop: Image.Image, box: list) -> tuple[np.ndarray, bool]:
        m, _, fallback = sam_outline(self.sam, crop, box, self.device if self.device != "cuda" else "0",
                                     self.cfg["sam"].get("outline"))       # no "outline" key = the frozen behaviour
        return m, fallback

    def classify(self, photo: Image.Image, boxes, return_masks: bool = False) -> list[dict]:
        """return_masks=True adds 'mask_polygon' (the outline used for the gray background, photo pixels) to each row;
        labels and probabilities are the same either way."""
        import torch
        import train_stage2 as ts
        tf, rgb, gray, info = ts.transforms(False, 224), [], [], []
        for b in boxes:
            crop, inner = colony_crop(photo, b)
            m, fallback = self.mask(crop, inner)
            rgb.append(tf(letterbox(crop)))
            gray.append(tf(letterbox(composite(crop, m))))
            info.append(dict(mask_fraction_of_crop=float(m.mean()), mask_fallback=fallback))
            if return_masks:
                info[-1]["mask_polygon"] = mask_polygon(m, crop_box(b, *photo.size, 0.10)[:2])
        if not boxes:
            return []
        pf = d8_mean(self.filters, torch.stack(rgb), self.device)
        ph = d8_mean(self.healths, torch.stack(gray), self.device)
        out = []
        for j, b in enumerate(boxes):
            label = "OTHERS" if pf[j, 1] >= self.threshold else HEALTH[int(ph[j].argmax())]
            out.append(dict(x1=b[0], y1=b[1], x2=b[2], y2=b[3], label=label, p_others=float(pf[j, 1]),
                            **{f"p_{c}": float(ph[j, i]) for i, c in enumerate(HEALTH)}, **info[j]))
        return out


def run_pipeline(photos: list[Path], out_csv: Path, device: str = "cpu", detector: Path | None = None,
                 stage2: Path | None = None) -> pd.DataFrame:
    """The whole pipeline: E3x combined finds the colonies, the Gray Stage 2 labels each one. One row per colony."""
    from combined_detector import CombinedDetector
    det = CombinedDetector(detector or V2 / "ops/configs/final_detector_e3x_combined.json")
    s2 = GrayStage2(stage2 or V2 / "ops/configs/final_stage2_gray_b20.json", device)   # V2-0354 final
    rows = []
    for p in photos:
        found = det.photo(p)
        boxes = [list(map(float, b)) for b in found["boxes"]]
        with Image.open(p) as im:
            photo = im.convert("RGB")
        for r, conf in zip(s2.classify(photo, boxes), found["conf"]):
            rows.append(dict(photo=str(p), detector_conf=float(conf), **r))
        print(f"{p.name}: {len(boxes)} colonies", flush=True)
    table = pd.DataFrame(rows)
    out_csv.parent.mkdir(parents=True, exist_ok=True)
    table.to_csv(out_csv, index=False)
    return table


def check() -> None:
    with tempfile.TemporaryDirectory() as tmp:
        files = label_chain(Path(tmp))
        for rel, p in files.items():
            print(f"{rel:50s} same bytes as the project file: {sha(p) == sha(S2 / rel)}")


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--check", action="store_true", help="re-make the label files in a temporary folder and compare")
    ap.add_argument("--photos", type=Path, help="run the whole pipeline on every .jpg in this folder (never a test photo)")
    ap.add_argument("--out", type=Path, help="CSV of the colonies (with --photos)")
    ap.add_argument("--device", default="cpu")
    a = ap.parse_args()
    if a.check:
        check()
    if a.photos:
        assert a.out, "--out is needed with --photos"
        run_pipeline(sorted(p for p in a.photos.iterdir() if p.suffix.lower() in (".jpg", ".jpeg")), a.out, a.device)
