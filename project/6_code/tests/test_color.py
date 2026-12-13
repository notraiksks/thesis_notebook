"""Unit tests for colour normalisation and metadata-preserving JPEG saving (synthetic images; no project data).
Run: & $env:THESIS_PY Pipeline-V2\\ops\\tests\\test_color.py"""
import io
import sys
import tempfile
from pathlib import Path

import numpy as np
from PIL import Image

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "tools"))
import color_normalize as cn  # noqa: E402
import jpeg_meta  # noqa: E402


def blue_cast(seed=0, size=200):
    rng = np.random.default_rng(seed)
    base = rng.uniform(60, 200, (size // 10, size // 10, 1)).repeat(3, axis=2)
    img = np.asarray(Image.fromarray(base.astype(np.uint8)).resize((size, size)), dtype=np.float32)
    img *= np.array([0.55, 0.85, 1.15])                   # water cast: red absorbed, blue strong
    return np.clip(img, 0, 255).astype(np.uint8)


def test_blue_cast_becomes_neutral():
    x = blue_cast()
    y, gains = cn.normalize(x, clahe=False)
    mx, my = x.reshape(-1, 3).mean(0), y.reshape(-1, 3).mean(0)
    assert (mx.max() - mx.min()) > 40, "input should have a strong cast"
    assert (my.max() - my.min()) < 0.35 * (mx.max() - mx.min()), (mx, my)
    assert gains[0] > 1.0 and gains[2] < 1.0


def test_gains_bounded():
    for scale in ([0.1, 1.0, 1.0], [1.0, 1.0, 3.0], [0.3, 0.3, 1.0]):
        x = np.clip(blue_cast(1).astype(np.float32) * np.array(scale), 0, 255).astype(np.uint8)
        _, g = cn.normalize(x, clahe=False)
        assert all(cn.MIN_GAIN <= v <= cn.MAX_GAIN for v in g), g


def test_clip_safe():
    x = blue_cast(2)
    y, _ = cn.normalize(x, clahe=False)
    for c in range(3):
        assert (y[..., c] == 255).mean() <= cn.CLIP_PCT / 100 + 0.01


def test_clahe_only_changes_lightness_and_size():
    x = blue_cast(3)
    y0, g0 = cn.normalize(x, clahe=False)
    y1, g1 = cn.normalize(x, clahe=True)
    assert g0 == g1 and y1.shape == x.shape and y1.dtype == np.uint8


def test_jpeg_meta_keeps_exif_and_sets_size():
    with tempfile.TemporaryDirectory() as t:
        src = Image.fromarray(blue_cast(4, 160))
        ex = Image.Exif()
        ex[0x010F] = "TestMake"; ex[0x0110] = "TestModel"
        ifd = ex.get_ifd(0x8769); ifd[0x9003] = "2024:07:02 10:00:00"; ifd[0x927C] = b"MAKERNOTE-BYTES"; ifd[0xA002] = 160; ifd[0xA003] = 160
        p = Path(t) / "s.jpg"
        src.save(p, exif=ex.tobytes(), quality=90)
        im = Image.open(p)
        out = Image.open(io.BytesIO(jpeg_meta.save_like(im, np.asarray(im.convert("RGB"))[:100, :120])))
        e = out.getexif(); x = e.get_ifd(0x8769)
        assert out.size == (120, 100) and e[0x010F] == "TestMake" and x[0x9003] == "2024:07:02 10:00:00"
        assert x[0x927C] == b"MAKERNOTE-BYTES" and (x[0xA002], x[0xA003]) == (120, 100)


def test_process_file_writes_copy_and_keeps_source():
    with tempfile.TemporaryDirectory() as t:
        p = Path(t) / "a.jpg"
        Image.fromarray(blue_cast(5)).save(p, quality=90)
        before = p.read_bytes()
        rec = cn.process_file(p, Path(t) / "out" / "a.jpg")
        assert p.read_bytes() == before and (Path(t) / "out" / "a.jpg").exists()
        assert rec["gain_r"] > 1 and len(rec["sha256_cc"]) == 64


def test_tint_matches_reference_and_keeps_lightness():
    import cv2
    import build_tint_augmented as bt
    x = np.asarray(Image.fromarray(blue_cast(6)).convert("RGB"))
    x = np.clip(x.astype(np.float32) * np.array([1.6, 1.0, 0.7]), 0, 255).astype(np.uint8)   # make it warm (neutral-ish -> reddish)
    ref = (110.0, 4.0, 115.0, 5.0)                                                              # a green-blue water tint in OpenCV LAB
    y = bt.tint(x, ref)
    s = bt.ab_stats(y)
    assert abs(s[0] - ref[0]) < 2 and abs(s[2] - ref[2]) < 2, s
    Lx = cv2.cvtColor(x, cv2.COLOR_RGB2LAB)[..., 0].astype(int)
    Ly = cv2.cvtColor(y, cv2.COLOR_RGB2LAB)[..., 0].astype(int)
    assert np.abs(Lx - Ly).mean() < 3, "lightness (shapes, haze) must stay"


if __name__ == "__main__":
    fns = [v for k, v in sorted(globals().items()) if k.startswith("test_")]
    for f in fns:
        f()
        print("ok  ", f.__name__)
    print(f"{len(fns)} tests passed")
