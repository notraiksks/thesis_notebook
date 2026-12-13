"""Tests for ops/tools/coraldac_api.py that need no models (V2-0327)."""
import io
import sys
import tempfile
from pathlib import Path

from PIL import Image

V2 = Path(__file__).resolve().parents[2]
sys.path[:0] = [str(V2 / "ops" / "tools")]
import coraldac_api as api  # noqa: E402
import crop_coralnet as cc  # noqa: E402


def jpeg(w, h):
    b = io.BytesIO()
    Image.new("RGB", (w, h), (30, 90, 120)).save(b, format="JPEG", quality=90)
    return b.getvalue()


def test_square_matches_project_crop():
    for w, h in ((4924, 2936), (3800, 2265), (1000, 700)):
        assert api.square_b(w, h) == cc.crop_box(w, h)


def test_prepare_nonsquare_jpeg():
    tmp_path = Path(tempfile.mkdtemp())
    p, info = api.prepare(jpeg(1000, 700), tmp_path)
    x0, y0, x1, y1 = info["analysed_region"]
    assert (x0, y0, x1, y1) == cc.crop_box(1000, 700)
    assert Image.open(p).size == (x1 - x0, y1 - y0)
    assert info["width"] == 1000 and info["height"] == 700


def test_prepare_square_and_png():
    tmp_path = Path(tempfile.mkdtemp())
    p, info = api.prepare(jpeg(640, 640), tmp_path)
    assert info["analysed_region"] == [0, 0, 640, 640] and Image.open(p).size == (640, 640)
    b = io.BytesIO()
    Image.new("RGB", (800, 600)).save(b, format="PNG")
    p, info = api.prepare(b.getvalue(), tmp_path)
    assert info["analysed_region"] == list(cc.crop_box(800, 600))


def test_raw_camera_photo_one_cut():
    # V2-0471: raw CoralNet sizes -> the earlier trim reproduces the trimmed sizes, then crop "B" with the crop_log offsets
    for (w, h), trimmed, off in (((5184, 3888), (4924, 2936), (1141, 294)), ((4000, 3000), (3800, 2265), (880, 226))):
        tx0, ty0, tx1, ty1 = api.raw_trim(w, h)
        assert (tx1 - tx0, ty1 - ty0) == trimmed
        assert cc.crop_box(*trimmed)[:2] == off
        x0, y0, x1, y1 = api.raw_box(w, h)
        assert (x0, y0) == (tx0 + off[0], ty0 + off[1]) and x1 - x0 == y1 - y0 == trimmed[1] - round(0.1 * trimmed[1])
    tmp_path = Path(tempfile.mkdtemp())
    p, info = api.prepare(jpeg(5184, 3888), tmp_path)
    assert info["analysed_region"] == [1271, 391, 3913, 3033] and Image.open(p).size == (2642, 2642)
    p, info = api.prepare(jpeg(4924, 2936), tmp_path)               # an already trimmed photo keeps the plain crop "B"
    assert info["analysed_region"] == list(cc.crop_box(4924, 2936))


def test_parse_multipart():
    data = jpeg(10, 10)
    bnd = "XyZ"
    body = (f"--{bnd}\r\nContent-Disposition: form-data; name=\"file\"; filename=\"a.jpg\"\r\nContent-Type: image/jpeg\r\n\r\n"
            .encode() + data + f"\r\n--{bnd}--\r\n".encode())
    assert api.parse_file({"Content-Type": f"multipart/form-data; boundary={bnd}"}, body) == data


if __name__ == "__main__":
    tests = [v for k, v in dict(globals()).items() if k.startswith("test_")]
    for t in tests:
        t()
        print("ok  ", t.__name__)
    print(f"{len(tests)} tests passed")
