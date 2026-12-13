"""
v2common.py -- shared paths and helpers for Pipeline-V2 (no torch import).

Paths are found from this file's location, so they follow the SSD whatever its drive letter.
"""
from __future__ import annotations

import hashlib
import json
import re
from pathlib import Path

import numpy as np
from PIL import Image

V2 = Path(__file__).resolve().parents[2]            # <Thesis>/Pipeline-V2
THESIS = V2.parent                                  # <Thesis>
OPS = V2 / "ops"
CONFIGS = OPS / "configs"
RAW = V2 / "data" / "raw"
DETECTOR_DATA = V2 / "data" / "detector"
EXTERNAL = json.loads((V2 / "data" / "external" / "external_inputs.json").read_text(encoding="utf-8"))   # read-only inputs
EXCLUDED_PHOTOS = V2 / EXTERNAL["excluded_photos"]
LOOKALIKE_FOLDERS = [(V2 / p).resolve() for p in EXTERNAL["lookalike_reference_folders"]]
BOXING_SOURCE = V2 / EXTERNAL["boxing_selection_source"]

IMG_EXT = {".jpg", ".jpeg", ".png", ".bmp", ".webp"}


def load_config(path: Path | None = None) -> dict:
    return json.loads(Path(path or CONFIGS / "datasets.json").read_text(encoding="utf-8"))


def sha256_file(p: Path) -> str:
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for chunk in iter(lambda: f.read(1 << 20), b""):
            h.update(chunk)
    return h.hexdigest()


def norm_class(name: str) -> str:
    """'Non-acropora branching' / 'Acropora_Branching' -> 'non acropora branching'."""
    return re.sub(r"[^a-z0-9]+", " ", str(name).lower()).strip()


_RF_RE = re.compile(r"\.rf\.[0-9a-f]{8,}$", re.I)
_EXT_TAIL = re.compile(r"_(jpe?g|png|bmp|webp)$", re.I)


def original_stem(filename: str) -> str:
    """Roboflow export names look like '<original>_jpg.rf.<hash>.jpg'; augmented copies of one original share <original>.
    Returns the lower-case original stem, so copies of one photograph (within or across datasets) get the same key."""
    stem = Path(filename).stem
    stem = _RF_RE.sub("", stem)
    stem = _EXT_TAIL.sub("", stem)
    return stem.lower()


def _dhash_arr(a: np.ndarray) -> int:
    """64-bit difference hash of a 8x9 grayscale array."""
    bits = (a[:, 1:] > a[:, :-1]).flatten()
    return int(np.packbits(bits).view(">u8")[0])


def dhashes(path: Path, variants: bool = True) -> list[int]:
    """dHash of the image; with variants=True also of its 7 other flips/rotations (index 0 = the image itself).
    Images are reduced with PIL draft mode first, so large JPEGs decode fast."""
    with Image.open(path) as im:
        im.draft("L", (256, 256))
        g = im.convert("L").resize((64, 64), Image.BILINEAR)
    base = np.asarray(g, dtype=np.float32)
    arrs = [base]
    if variants:
        arrs += [np.rot90(base, k) for k in (1, 2, 3)]
        f = base[:, ::-1]
        arrs += [f] + [np.rot90(f, k) for k in (1, 2, 3)]
    out = []
    for a in arrs:
        small = np.asarray(Image.fromarray(a).resize((9, 8), Image.BILINEAR), dtype=np.float32)
        out.append(_dhash_arr(small))
    return out


_POPCOUNT = np.array([bin(i).count("1") for i in range(256)], dtype=np.uint8)


def hamming_matrix(a: np.ndarray, b: np.ndarray, chunk: int = 512) -> np.ndarray:
    """Pairwise Hamming distances between uint64 arrays a (n,) and b (m,) -> (n, m) uint8, computed in row chunks."""
    a = np.asarray(a, dtype=np.uint64)
    b = np.asarray(b, dtype=np.uint64)
    out = np.empty((len(a), len(b)), dtype=np.uint8)
    for s in range(0, len(a), chunk):
        x = np.bitwise_xor(a[s:s + chunk, None], b[None, :])
        out[s:s + chunk] = _POPCOUNT[x.view(np.uint8).reshape(x.shape + (8,))].sum(-1)
    return out


def min_dihedral_distance(h_a: np.ndarray, h_b_variants: np.ndarray) -> np.ndarray:
    """h_a (n,) identity hashes; h_b_variants (m, 8) hashes of the 8 flips/rotations -> (n, m) minimum distance."""
    d = None
    for k in range(h_b_variants.shape[1]):
        dk = hamming_matrix(h_a, h_b_variants[:, k])
        d = dk if d is None else np.minimum(d, dk)
    return d


def new_disk_errors(since) -> int:
    """Count Windows disk/NTFS/USB-storage error events since `since` (datetime), ignoring 'volume healthy' (Ntfs 98).
    Long writes stop when this becomes > 0 (the SSD had a USB hardware failure on 2026-10-16)."""
    import os
    import subprocess
    if os.name != "nt":
        return 0
    ps = ("(Get-WinEvent -FilterHashtable @{LogName='System'; StartTime='%s'} -ErrorAction SilentlyContinue | "
          "Where-Object { $_.ProviderName -match '^disk$|Ntfs|UASPStor' -and $_.Id -ne 98 }).Count" % since.strftime("%Y-%m-%dT%H:%M:%S"))
    out = subprocess.run(["powershell", "-NoProfile", "-Command", ps], capture_output=True, text=True).stdout.strip()
    return int(out or 0)


class UnionFind:
    def __init__(self, n: int):
        self.p = list(range(n))

    def find(self, i: int) -> int:
        while self.p[i] != i:
            self.p[i] = self.p[self.p[i]]
            i = self.p[i]
        return i

    def union(self, i: int, j: int) -> None:
        ri, rj = self.find(i), self.find(j)
        if ri != rj:
            self.p[max(ri, rj)] = min(ri, rj)
