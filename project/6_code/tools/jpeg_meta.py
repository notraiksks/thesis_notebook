"""
jpeg_meta.py -- save a processed JPEG with the source's metadata, checked tag by tag (shared by Pipeline-V2 image tools).

save_like(src_im, new_rgb_or_im, size_changed) -> bytes
  * EXIF kept (IFD0, Exif, GPS, Interop; GoPro / Olympus MakerNote); PixelXDimension/PixelYDimension set to the new size;
  * ICC profile, XMP, DPI kept; source quantization tables and chroma subsampling reused (near-lossless re-encode);
  * raises ValueError if any EXIF tag (other than the two dimensions) is missing or changed in the output.
"""
from __future__ import annotations

import io

from PIL import Image, JpegImagePlugin

EXIF_IFD, GPS_IFD, INTEROP_IFD = 0x8769, 0x8825, 0xA005
PIX_X, PIX_Y = 0xA002, 0xA003
POINTERS = {EXIF_IFD, GPS_IFD, INTEROP_IFD}           # values are file offsets: compared by the content they point to


def exif_tags(exif) -> dict:
    out = {f"0:{k}": repr(v) for k, v in exif.items() if k not in POINTERS}
    out.update({f"exif:{k}": repr(v) for k, v in exif.get_ifd(EXIF_IFD).items() if k not in POINTERS})
    for name, tag in (("gps", GPS_IFD), ("interop", INTEROP_IFD)):
        try:
            sub = exif.get_ifd(tag)
        except KeyError:                                  # Pillow raises when the Exif IFD has no pointer to this block
            sub = {}
        out.update({f"{name}:{k}": repr(v) for k, v in sub.items()})
    return out


def save_like(src: Image.Image, new, check: bool = True) -> bytes:
    """`src`: the opened source JPEG (not converted); `new`: PIL image or HxWx3 uint8 RGB array to save."""
    if not isinstance(new, Image.Image):
        new = Image.fromarray(new)
    exif = src.getexif()
    before = exif_tags(exif)
    ifd = exif.get_ifd(EXIF_IFD)
    if ifd:
        ifd[PIX_X], ifd[PIX_Y] = new.size
    kw = dict(format="JPEG", exif=exif.tobytes(), qtables=src.quantization, optimize=False)
    sub = JpegImagePlugin.get_sampling(src)
    if sub != -1:
        kw["subsampling"] = sub
    for k in ("icc_profile", "dpi", "xmp", "progressive"):
        if src.info.get(k) is not None:
            kw[k] = src.info[k]
    out = io.BytesIO()
    new.save(out, **kw)
    data = out.getvalue()
    if check:
        after = exif_tags(Image.open(io.BytesIO(data)).getexif())
        changed = {k for k in before if before[k] != after.get(k)} - {f"exif:{PIX_X}", f"exif:{PIX_Y}"}
        missing = set(before) - set(after)
        if missing or changed:
            raise ValueError(f"EXIF not preserved: missing {sorted(missing)[:5]}, changed {sorted(changed)[:5]}")
    return data
