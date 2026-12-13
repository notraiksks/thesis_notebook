"""
crop_coralnet.py -- square-crop the Pipeline-V2 CoralNet images (Rai, 2026-10-16, crop "B"):
remove the top 10% of the height, then take the centred square of side (H - top) over the full remaining height.
4924 x 2936 -> 2642 x 2642 (x 1141-3783, y 294-2936); 3800 x 2265 -> 2039 x 2039. Removes the blurriest edges (sharpness map,
ops/reports/coralnet_crop_20261016/) and the measuring tape when it lies in the outer ~23% of the width.

Metadata: the EXIF block is kept (camera, DateTimeOriginal, GoPro MakerNote, ...) with PixelXDimension/PixelYDimension updated; the
ICC profile, XMP, DPI are kept; the JPEG is re-encoded with the source's own quantization tables and chroma subsampling (near-lossless);
the file's modification/access times are restored. Every crop is recorded in data/Coralnet/crop_log.csv (offsets map any coordinate in
a cropped image back to the original: x_orig = x + x0, y_orig = y + y0). metadata.csv is not changed.

  & $env:THESIS_PY ops/tools/crop_coralnet.py --check N        crop N sample images into ops/work/crop_check and verify (writes nothing in data/)
  & $env:THESIS_PY ops/tools/crop_coralnet.py --apply          crop data/Coralnet in place (resumable; already-cropped images are skipped)
Source: the bottom-cropped copy <Thesis>/data/Coralnet-Final (not kept with Pipeline-V2; raw originals in Rai's
[Original] CoralNet.7z). crop_log.csv records each source path, crop box and sha256.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import io
import os
import random
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path

import numpy as np
from PIL import Image, JpegImagePlugin

V2 = Path(__file__).resolve().parents[2]
DIR = V2 / "data" / "Coralnet"
LOG = DIR / "crop_log.csv"
TOP_FRAC = 0.10
FIELDS = ["file", "orig_width", "orig_height", "x0", "y0", "x1", "y1", "side", "sha256_before", "sha256_after", "psnr_db", "exif_tags_kept"]
EXIF_IFD, PIX_X, PIX_Y, MAKERNOTE = 0x8769, 0xA002, 0xA003, 0x927C


def crop_box(w: int, h: int) -> tuple[int, int, int, int]:
    top = round(TOP_FRAC * h)
    s = h - top
    x0 = (w - s) // 2
    return x0, top, x0 + s, h


def sha256(b: bytes) -> str:
    return hashlib.sha256(b).hexdigest()


GPS_IFD, INTEROP_IFD = 0x8825, 0xA005
POINTERS = {EXIF_IFD, GPS_IFD, INTEROP_IFD}           # their values are file offsets, which change on any rewrite


def exif_tags(exif) -> dict:
    """Every tag of IFD0, the Exif IFD, the GPS IFD and the Interoperability IFD as {tag: repr(value)}; pointer offsets are
    replaced by the content they point to, so the comparison checks the information, not its position in the file."""
    out = {f"0:{k}": repr(v) for k, v in exif.items() if k not in POINTERS}
    ex = exif.get_ifd(EXIF_IFD)
    out.update({f"exif:{k}": repr(v) for k, v in ex.items() if k not in POINTERS})
    for name, tag in (("gps", GPS_IFD), ("interop", INTEROP_IFD)):
        out.update({f"{name}:{k}": repr(v) for k, v in exif.get_ifd(tag).items()})
    return out


def crop_bytes(src_bytes: bytes) -> tuple[bytes, dict]:
    im = Image.open(io.BytesIO(src_bytes))
    if im.format != "JPEG":
        raise ValueError("not a JPEG")
    w, h = im.size
    if w == h:
        raise ValueError("already square")
    x0, y0, x1, y1 = crop_box(w, h)
    exif = im.getexif()
    before = exif_tags(exif)
    ifd = exif.get_ifd(EXIF_IFD)
    if ifd:
        ifd[PIX_X], ifd[PIX_Y] = x1 - x0, y1 - y0
    qt, sub = im.quantization, JpegImagePlugin.get_sampling(im)
    info = im.info
    out = io.BytesIO()
    kw = dict(format="JPEG", exif=exif.tobytes(), qtables=qt, optimize=False)
    if sub != -1:
        kw["subsampling"] = sub
    for k in ("icc_profile", "dpi", "xmp", "progressive"):
        if info.get(k) is not None:
            kw[k] = info[k]
    region = im.crop((x0, y0, x1, y1))
    region.save(out, **kw)
    res = out.getvalue()
    after = exif_tags(Image.open(io.BytesIO(res)).getexif())
    changed = {k for k in before if before[k] != after.get(k)} - {f"exif:{PIX_X}", f"exif:{PIX_Y}"}
    missing = set(before) - set(after)
    if missing or changed:
        raise ValueError(f"EXIF not preserved: missing {sorted(missing)[:5]}, changed {sorted(changed)[:5]}")
    a = np.asarray(region.convert("RGB"), dtype=np.float32)
    b = np.asarray(Image.open(io.BytesIO(res)).convert("RGB"), dtype=np.float32)
    mse = float(((a - b) ** 2).mean())
    psnr = 99.0 if mse == 0 else 10 * np.log10(255 ** 2 / mse)
    return res, dict(orig_width=w, orig_height=h, x0=x0, y0=y0, x1=x1, y1=y1, side=x1 - x0, psnr_db=round(psnr, 2),
                     exif_tags_kept=len(before))


def process(path_str: str, out_str: str | None = None) -> dict:
    p = Path(path_str)
    st = p.stat()
    src = p.read_bytes()
    res, rec = crop_bytes(src)
    dst = Path(out_str) if out_str else p
    tmp = dst.with_suffix(dst.suffix + ".tmp")
    tmp.write_bytes(res)
    os.replace(tmp, dst)                                   # atomic: a cut session never leaves a half-written image
    os.utime(dst, ns=(st.st_atime_ns, st.st_mtime_ns))
    rec.update(file=str(p.relative_to(DIR)).replace("\\", "/") if p.is_relative_to(DIR) else p.name,
               sha256_before=sha256(src), sha256_after=sha256(res))
    return rec


def done_files() -> set:
    if not LOG.exists():
        return set()
    with open(LOG, encoding="utf-8") as f:
        return {r["file"] for r in csv.DictReader(f)}


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--check", type=int, metavar="N")
    ap.add_argument("--apply", action="store_true")
    ap.add_argument("--workers", type=int, default=max(1, min(4, (os.cpu_count() or 2) // 2)))
    a = ap.parse_args()
    files = sorted(p for p in DIR.rglob("*") if p.suffix.upper() == ".JPG")
    if a.check:
        out = V2 / "ops" / "work" / "crop_check"
        out.mkdir(parents=True, exist_ok=True)
        picks = random.Random(20261016).sample(files, a.check)
        for p in picks:
            r = process(str(p), str(out / p.name))
            print(f"{r['file']}: {r['orig_width']}x{r['orig_height']} -> {r['side']}x{r['side']} at ({r['x0']},{r['y0']}); "
                  f"PSNR {r['psnr_db']} dB; EXIF tags kept {r['exif_tags_kept']}")
        print(f"check OK: {len(picks)} images cropped into {out} (data/ untouched)")
        return
    if not a.apply:
        raise SystemExit("give --check N or --apply")
    done = done_files()
    todo = [p for p in files if str(p.relative_to(DIR)).replace("\\", "/") not in done]
    print(f"{len(files)} images, {len(done)} already in crop_log.csv, {len(todo)} to crop, {a.workers} workers")
    new = not LOG.exists()
    with open(LOG, "a", newline="", encoding="utf-8") as f, ProcessPoolExecutor(a.workers) as ex:
        w = csv.DictWriter(f, fieldnames=FIELDS)
        if new:
            w.writeheader()
        for k, rec in enumerate(ex.map(process, [str(p) for p in todo], chunksize=4), 1):
            w.writerow(rec)
            f.flush()
            if k % 100 == 0:
                print(f"{k}/{len(todo)} cropped", flush=True)
    print("done")


if __name__ == "__main__":
    main()
