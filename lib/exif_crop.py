"""
exif_crop.py -- save a crop (or a resized/annotated view) of a CoralNet JPEG with the source photo's EXIF kept (Rai, 2026-10-18, V2-0049).

Same metadata rule as ops/tools/crop_coralnet.py: every tag of IFD0, the Exif IFD (incl. the GoPro/Olympus MakerNote), GPS and
Interoperability IFDs is copied unchanged, except PixelXDimension / PixelYDimension (ExifImageWidth/Height), which are set to the
saved image's size. An optional DocumentName tag (0x010D; absent in the CoralNet photos, so nothing is overwritten) records the
provenance: source photo path and box. ICC profile and DPI are kept. Crops (no resize) are re-encoded with the source's own
quantization tables and chroma subsampling (near-lossless); views use quality 92. Every save is verified tag by tag.
"""
from __future__ import annotations

import io
import sys
from pathlib import Path

from PIL import Image, JpegImagePlugin

sys.path.insert(0, str(Path(__file__).resolve().parent))
from crop_coralnet import EXIF_IFD, PIX_X, PIX_Y, exif_tags  # noqa: E402

DOC_NAME = 0x010D


def save_with_exif(src: Image.Image, region: Image.Image, out: Path, document_name: str | None = None, quality: int | None = None) -> int:
    """Save region (cut from src, possibly resized/drawn on) to out with src's EXIF; returns the number of source tags kept."""
    exif = Image.Exif()                      # fresh copy from the file bytes: src.getexif() is cached and must not be modified
    exif.load(src.info["exif"])
    before = exif_tags(exif)
    if DOC_NAME in exif and document_name is not None:
        raise ValueError("source already has DocumentName; refusing to overwrite it")
    ifd = exif.get_ifd(EXIF_IFD)
    if ifd:
        ifd[PIX_X], ifd[PIX_Y] = region.size
    if document_name is not None:
        exif[DOC_NAME] = document_name
    kw = dict(format="JPEG", exif=exif.tobytes(), optimize=False)
    if quality is None:
        kw["qtables"] = src.quantization
        sub = JpegImagePlugin.get_sampling(src)
        if sub != -1:
            kw["subsampling"] = sub
    else:
        kw["quality"] = quality
    for k in ("icc_profile", "dpi"):
        if src.info.get(k) is not None:
            kw[k] = src.info[k]
    buf = io.BytesIO()
    region.convert("RGB").save(buf, **kw)
    after = exif_tags(Image.open(io.BytesIO(buf.getvalue())).getexif())
    changed = {k for k in before if before[k] != after.get(k)} - {f"exif:{PIX_X}", f"exif:{PIX_Y}"}
    missing = set(before) - set(after)
    if missing or changed:
        raise ValueError(f"{out.name}: EXIF not preserved: missing {sorted(missing)[:5]}, changed {sorted(changed)[:5]}")
    out.write_bytes(buf.getvalue())
    return len(before)
